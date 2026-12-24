import logging

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from extraction.errors import ExtractionError
from extraction.file_validator import (
    MAX_FILE_MB,
    MAX_PAGES,
    FileValidationError,
)
from extraction.pipeline import ExtractionPipeline
from schemas import Bill
from tts.router import router as tts_router

from .bill_service import calculate_bill_hash, verify_bill_hash
from .letter import build_letter
from .messages import LANGUAGES, localise
from .rules import run_audit
from .c9_insurance import find_c9_candidates

app = FastAPI(
    title="BillSaathi API",
    description="Hospital bill understanding and clarification",
    version="2.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tts_router)

pipeline = ExtractionPipeline()

FILE_STATUS = {"FILE_TOO_LARGE": 413, "UNSUPPORTED_FILE_TYPE": 415}


def error_response(status, code, details=None):
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message_key": f"errors.{code.lower()}",
                "details": details or {},
            }
        },
    )


def parse_bill(payload):
    """Return (bill, lang, None) or (None, None, error response)."""
    lang = payload.get("lang", "en")
    if lang not in LANGUAGES:
        return None, None, error_response(400, "UNSUPPORTED_LANGUAGE")

    try:
        bill = Bill.model_validate(payload.get("bill"))
    except ValidationError as exc:
        fields = [".".join(map(str, e["loc"])) for e in exc.errors()]
        return None, None, error_response(422, "INVALID_BILL", {"fields": fields})

    ids = [item.id for item in bill.items]
    if len(ids) != len(set(ids)):
        return None, None, error_response(422, "INVALID_BILL", {"fields": ["items.id"]})

    if not any(item.amount is not None for item in bill.items):
        return None, None, error_response(
            422, "MISSING_REQUIRED_FIELDS", {"fields": ["items.amount"]}
        )

    return bill, lang, None


@app.get("/")
def home():
    return {"message": "BillSaathi API", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/extract")
def extract_bill(file: UploadFile = File(...)):
    content = file.file.read(MAX_FILE_MB * 1024 * 1024 + 1)

    try:
        return pipeline.extract(content)
    except FileValidationError as exc:
        return error_response(
            FILE_STATUS.get(exc.code, 422),
            exc.code,
            {"max_mb": MAX_FILE_MB, "max_pages": MAX_PAGES},
        )
    except ExtractionError as exc:
        logging.error("Extraction failed: %s %s", exc.code, exc.details.get("reason"))
        return error_response(502, "EXTRACTION_FAILED")


@app.post("/api/audit")
def audit_bill(payload: dict):
    bill, lang, error = parse_bill(payload)
    if error:
        return error

    result = run_audit(bill)

    # Send every language at once so the page can switch without another request.
    for flag in result["flags"]:
        flag["i18n"] = {}
        for code in LANGUAGES:
            text = localise([dict(flag)], code)[0]
            flag["i18n"][code] = {
                "message": text["message"],
                "calculation": text["calculation"],
            }

    localise(result["flags"], lang)

    # C9 stays separate from C1-C8.
    bill_items = [
        item.model_dump(mode="python")
        for item in bill.items
    ]

    result["insurance_review_items"] = find_c9_candidates(
        bill_items,
        policy_exclusions=[],
    )

    result["lang"] = lang
    result["bill_hash"] = calculate_bill_hash(bill)
    return result


@app.post("/api/letter")
def create_letter(payload: dict):
    bill, lang, error = parse_bill(payload)
    if error:
        return error

    if not verify_bill_hash(bill, payload.get("bill_hash")):
        return error_response(409, "BILL_CHANGED")

    patient = payload.get("patient")
    name = str(patient.get("name", "")).strip() if isinstance(patient, dict) else ""
    selected = payload.get("flag_ids")
    checked = payload.get("checked_flag_ids", [])

    if not name or not isinstance(selected, list) or not selected:
        return error_response(422, "MISSING_REQUIRED_FIELDS")

    if (
        any(not isinstance(flag_id, str) for flag_id in selected)
        or len(selected) != len(set(selected))
    ):
        return error_response(422, "INVALID_FLAG")

    if (
        not isinstance(checked, list)
        or any(not isinstance(flag_id, str) for flag_id in checked)
        or len(checked) != len(set(checked))
    ):
        return error_response(422, "INVALID_FLAG")

    # Recompute flags on the server; never trust flag text from the client.
    flags = run_audit(bill)["flags"]
    known = {flag["id"] for flag in flags}

    if any(flag_id not in known for flag_id in selected):
        return error_response(422, "INVALID_FLAG")

    if any(flag_id not in selected for flag_id in checked):
        return error_response(422, "INVALID_FLAG")

    letters = {}
    for code in dict.fromkeys(("en", lang)):
        chosen = [dict(flag) for flag in flags if flag["id"] in selected]
        letters[code] = build_letter(
            bill,
            name,
            localise(chosen, code),
            code,
            checked_flag_ids=checked,
        )

    return {"en": letters["en"], "local": letters[lang] if lang != "en" else None}