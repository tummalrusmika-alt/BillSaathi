
import json
import os
import logging
import time
from google.genai import errors
from io import BytesIO

import fitz
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from google import genai
from google.genai import types
from PIL import Image
from pydantic import ValidationError
from dotenv import load_dotenv

from schemas import Bill
from .bill_service import calculate_bill_hash, verify_bill_hash
from .rules import run_audit
from tts.router import router as tts_router

load_dotenv()

app = FastAPI(
    title="BillSaathi API",
    description="Hospital bill understanding and clarification",
    version="2.0.0",
)

app.include_router(tts_router)

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PAGES = 10
LOW_CONFIDENCE_THRESHOLD = 0.6

ALLOWED_MIME = {
    "application/pdf",
    "image/jpeg",
    "image/png",
}

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def error_response(status, code, message_key, details=None):
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message_key": message_key,
                "details": details or {},
            }
        },
    )


def detect_file_type(content):
    if content.startswith(b"%PDF-"):
        return "application/pdf"

    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    return None


def prepare_file(content, mime_type):
    if mime_type == "application/pdf":
        try:
            document = fitz.open(stream=content, filetype="pdf")

            if document.needs_pass:
                document.close()
                raise ValueError("PDF_PASSWORD_PROTECTED")

            if document.page_count > MAX_PAGES:
                document.close()
                raise ValueError("TOO_MANY_PAGES")

            if document.page_count == 0:
                document.close()
                raise ValueError("PDF_CORRUPTED")

            document.close()

        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("PDF_CORRUPTED") from exc

        return

    try:
        image = Image.open(BytesIO(content))
        image.verify()
    except Exception as exc:
        raise ValueError("UNSUPPORTED_FILE_TYPE") from exc



def gemini_extract(content, mime_type):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    client = genai.Client(api_key=api_key)

    prompt = """
Read this hospital bill and return ONLY valid JSON.

Use this exact structure:
{
  "hospital": null,
  "bill_no": null,
  "admission_date": null,
  "discharge_date": null,
  "items": [
    {
      "id": "i1",
      "category": null,
      "description": "description as printed",
      "date": null,
      "qty": null,
      "unit_rate": null,
      "amount": null,
      "confidence": 0.0
    }
  ],
  "subtotal": null,
  "discount": null,
  "tax": null,
  "grand_total": null,
  "advance": null,
  "balance": null
}

Rules:
- Dates must be ISO format yyyy-mm-dd.
- Money must be strings with exactly two decimal places.
- Unknown values must be null, never empty strings.
- Quantity must be a number or null.
- Confidence must be from 0 to 1 and describe reading confidence.
- Do not calculate or invent missing values.
- Preserve item order.
- Categories must be Room, Pharmacy, Lab, Procedure,
  Consultation, Consumables, Other, or null.
- Item dates must be read from the bill where available.
- Do not invent a patient name.
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[
                    types.Part.from_bytes(
                        data=content,
                        mime_type=mime_type,
                    ),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            break

        except errors.ServerError as exc:
            if attempt == 2 or exc.code not in (500, 502, 503, 504):
                raise

            wait_seconds = 2 ** (attempt + 1)

            logging.warning(
                "Gemini temporarily unavailable. "
                "Retrying in %s seconds (attempt %s/3).",
                wait_seconds,
                attempt + 1,
            )

            time.sleep(wait_seconds)

    if not response.text:
        raise RuntimeError("Empty extraction response")

    return json.loads(response.text)



LETTER_TEXT = {
    "te": {
        "to": "కు",
        "department": "ఆసుపత్రి బిల్లింగ్ విభాగం",
        "subject_label": "విషయం",
        "subject": "ఆసుపత్రి బిల్లులో ఎంపిక చేసిన అంశాలపై వివరణ కోరుతూ",
        "greeting": "గౌరవనీయమైన ఆసుపత్రి బృందానికి,",
        "intro": "నా ఆసుపత్రి బిల్లులోని కొన్ని అంశాల గురించి వివరణ కోరుతున్నాను. దయచేసి క్రింద పేర్కొన్న అంశాలను పరిశీలించి ధృవీకరించండి.",
        "patient": "రోగి పేరు",
        "hospital": "ఆసుపత్రి పేరు",
        "bill_no": "బిల్లు నంబర్",
        "heading": "వివరణ కోరుతున్న అంశాలు",
        "reference": "వివరణ",
        "category": "పరిశీలన రకం",
        "amount": "పరిశీలించాల్సిన మొత్తం",
        "explanation": "వివరణ",
        "calculation": "లెక్కల వివరాలు",
        "quantity": "పరిమాణం",
        "unit_rate": "యూనిట్ ధర",
        "calculated_amount": "లెక్కించిన మొత్తం",
        "printed_amount": "బిల్లులో ముద్రించిన మొత్తం",
        "difference": "వ్యత్యాసం",
        "duplicate_note": "తర్వాత వచ్చిన సరిపోలే నమోదు పరిశీలన కోసం చేర్చబడింది.",
        "c1_explanation": "పరిమాణాన్ని యూనిట్ ధరతో గుణించినప్పుడు వచ్చే మొత్తం, బిల్లులో ముద్రించిన మొత్తంతో సరిపోలడం లేదు.",
        "c4_explanation": "ఈ నమోదులు ఒకేలా కనిపిస్తున్నాయి. రెండూ ఉద్దేశపూర్వకంగా చేర్చబడ్డాయో లేదో దయచేసి ధృవీకరించండి.",
        "request": "దయచేసి పై అంశాలను పరిశీలించి, సంబంధిత లెక్కలు మరియు ఛార్జీలకు సంబంధించిన వివరాలను అందించండి.",
        "disclaimer": "ఈ అంశాలు స్థిరమైన తనిఖీ నియమాల ద్వారా గుర్తించిన సంభావ్య వ్యత్యాసాలు మాత్రమే. ఇవి నిర్ధారిత తప్పులు కావు. దయచేసి ధృవీకరించి వివరణ ఇవ్వండి.",
        "closing": "మీ సహకారానికి ధన్యవాదాలు.",
        "signature": "భవదీయులు",
        "not_specified": "పేర్కొనలేదు",
        "checks": {
            "C1": "పరిమాణం × యూనిట్ ధర మరియు బిల్లులోని మొత్తం మధ్య వ్యత్యాసం",
            "C2": "బిల్లు అంశాల మొత్తం మరియు పేర్కొన్న ఉపమొత్తం మధ్య వ్యత్యాసం",
            "C3": "మొత్తం లేదా చెల్లించాల్సిన బ్యాలెన్స్‌లో వ్యత్యాసం",
            "C4": "ఒకే వివరాలతో పునరావృతమైన నమోదు",
            "C5": "ఒకే తేదీ మరియు మొత్తంతో ఉన్న భిన్నమైన నమోదులు",
            "C6": "ఒకే వివరణతో ఉన్న కానీ భిన్నమైన నమోదులు",
            "C7": "ఆసుపత్రి చేరిక కాలానికి వెలుపల ఉన్న తేదీ",
            "C8": "గది లేదా బెడ్ ఛార్జీల రోజుల సంఖ్యను ధృవీకరించాలి",
        },
    },
    "hi": {
        "to": "सेवा में,",
        "department": "अस्पताल बिलिंग विभाग",
        "subject_label": "विषय",
        "subject": "अस्पताल के बिल में चुनी गई प्रविष्टियों के संबंध में स्पष्टीकरण का अनुरोध",
        "greeting": "आदरणीय अस्पताल टीम,",
        "intro": "मैं अपने अस्पताल के बिल में कुछ प्रविष्टियों के संबंध में स्पष्टीकरण चाहता/चाहती हूँ। कृपया नीचे दी गई प्रविष्टियों की जाँच करके पुष्टि करें।",
        "patient": "मरीज़ का नाम",
        "hospital": "अस्पताल का नाम",
        "bill_no": "बिल नंबर",
        "heading": "स्पष्टीकरण के लिए चुनी गई प्रविष्टियाँ",
        "reference": "विवरण",
        "category": "जाँच का प्रकार",
        "amount": "जाँच के लिए राशि",
        "explanation": "स्पष्टीकरण",
        "calculation": "गणना का विवरण",
        "quantity": "मात्रा",
        "unit_rate": "प्रति इकाई दर",
        "calculated_amount": "गणना की गई राशि",
        "printed_amount": "बिल में छपी राशि",
        "difference": "अंतर",
        "duplicate_note": "बाद में मिली समान प्रविष्टि को जाँच के लिए शामिल किया गया है।",
        "c1_explanation": "मात्रा को प्रति इकाई दर से गुणा करने पर प्राप्त राशि, बिल में छपी राशि से मेल नहीं खाती।",
        "c4_explanation": "ये प्रविष्टियाँ एक जैसी दिखाई देती हैं। कृपया पुष्टि करें कि क्या दोनों प्रविष्टियाँ आवश्यक थीं।",
        "request": "कृपया ऊपर दी गई प्रविष्टियों की जाँच करें और संबंधित गणनाओं तथा शुल्कों का विवरण प्रदान करें।",
        "disclaimer": "ये प्रविष्टियाँ निश्चित जाँच नियमों द्वारा पहचानी गई संभावित विसंगतियाँ हैं। इन्हें पुष्टि की गई गलतियाँ नहीं माना जाना चाहिए। कृपया जाँच करके स्पष्टीकरण दें।",
        "closing": "आपके समय और सहयोग के लिए धन्यवाद।",
        "signature": "सादर",
        "not_specified": "उल्लेख नहीं किया गया",
        "checks": {
            "C1": "मात्रा × प्रति इकाई दर और बिल में दी गई राशि के बीच अंतर",
            "C2": "बिल की सभी प्रविष्टियों के योग और बताए गए उप-योग के बीच अंतर",
            "C3": "कुल राशि या शेष भुगतान में अंतर",
            "C4": "एक जैसे विवरण वाली दोहराई गई प्रविष्टि",
            "C5": "एक ही तारीख और राशि वाली अलग-अलग प्रविष्टियाँ",
            "C6": "एक ही विवरण वाली लेकिन अलग-अलग प्रविष्टियाँ",
            "C7": "अस्पताल में भर्ती की अवधि से बाहर की तारीख",
            "C8": "कमरे या बेड के शुल्क के दिनों की संख्या की जाँच आवश्यक है",
        },
    },
}


def format_letter_money(value):
    if value is None:
        return "Not specified"
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return str(value)


def build_local_letter(bill, patient_name, selected_flags, valid_by_id, lang):
    lines = []
    item_lookup = {item.id: item for item in bill.items}

    for selected in selected_flags:
        flag = valid_by_id[selected["id"]]
        check = flag.get("check")
        item_ids = flag.get("item_ids") or []
        descriptions = [
            item_lookup[item_id].description
            for item_id in item_ids
            if item_id in item_lookup
        ]
        item_description = ", ".join(descriptions) or lang["not_specified"]

        if check == "C1":
            explanation = lang["c1_explanation"]
        elif check == "C4":
            explanation = lang["c4_explanation"]
        else:
            explanation = flag.get("message", "Please verify this entry.")

        entry_lines = [
            f"- {lang['reference']}: {item_description}",
            f"  {lang['category']}: {lang['checks'].get(check, check)}",
            f"  {lang['explanation']}: {explanation}",
        ]

        if check == "C1" and item_ids:
            item = item_lookup.get(item_ids[0])
            if item is not None:
                qty = item.qty
                rate = item.unit_rate
                printed = item.amount
                if qty is not None and rate is not None and printed is not None:
                    calculated = float(qty) * float(rate)
                    difference = abs(calculated - float(printed))
                    entry_lines.extend([
                        f"  {lang['calculation']}:",
                        f"    {lang['quantity']}: {qty}",
                        f"    {lang['unit_rate']}: {format_letter_money(rate)}",
                        f"    {lang['calculated_amount']}: {format_letter_money(calculated)}",
                        f"    {lang['printed_amount']}: {format_letter_money(printed)}",
                        f"    {lang['difference']}: {format_letter_money(difference)}",
                    ])
        elif check == "C4":
            entry_lines.extend([
                f"  {lang['calculation']}:",
                f"    {lang['duplicate_note']}",
            ])
        else:
            calculation = flag.get("calculation") or []
            if calculation:
                entry_lines.append(f"  {lang['calculation']}:")
                entry_lines.extend(f"    {line}" for line in calculation)

        review_amount = flag.get("review_amount")
        if review_amount is not None:
            entry_lines.append(
                f"  {lang['amount']}: {format_letter_money(review_amount)}"
            )
        lines.append("\n".join(entry_lines))

    return f"""{lang['to']}
{lang['department']}

{lang['subject_label']}: {lang['subject']}

{lang['greeting']}

{lang['intro']}

{lang['patient']}: {patient_name}
{lang['hospital']}: {bill.hospital or lang['not_specified']}
{lang['bill_no']}: {bill.bill_no or lang['not_specified']}

{lang['heading']}:

{chr(10).join(lines)}

{lang['request']}

{lang['disclaimer']}

{lang['closing']}

{lang['signature']},
{patient_name}
"""


@app.get("/")
def home():
    return {
        "message": "BillSaathi API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/extract")
async def extract_bill(file: UploadFile = File(...)):
    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            return error_response(
                422,
                "INVALID_BILL",
                "errors.invalid_bill",
            )

        if len(content) > MAX_FILE_SIZE:
            return error_response(
                413,
                "FILE_TOO_LARGE",
                "errors.file_too_large",
                {"max_mb": 10},
            )

        actual_type = detect_file_type(content)

        if actual_type not in ALLOWED_MIME:
            return error_response(
                415,
                "UNSUPPORTED_FILE_TYPE",
                "errors.unsupported_file_type",
            )

        if file.content_type and file.content_type != actual_type:
            return error_response(
                415,
                "UNSUPPORTED_FILE_TYPE",
                "errors.unsupported_file_type",
            )

        prepare_file(content, actual_type)

        extracted = gemini_extract(content, actual_type)
        bill = Bill.model_validate(extracted)

        bill_data = bill.model_dump(mode="json")

        warnings = []

        for item in bill_data.get("items", []):
            confidence = item.get("confidence")

            if (
                confidence is not None
                and confidence <= LOW_CONFIDENCE_THRESHOLD
            ):
                warnings.append({
                    "code": "LOW_ITEM_CONFIDENCE",
                    "item_id": item.get("id"),
                    "field": item.get("description"),
                })

        return {
            "bill": bill_data,
            "warnings": warnings,
        }

    except ValueError as exc:
        code = str(exc)

        if code == "PDF_PASSWORD_PROTECTED":
            return error_response(
                422,
                code,
                "errors.pdf_password_protected",
            )

        if code == "TOO_MANY_PAGES":
            return error_response(
                422,
                code,
                "errors.too_many_pages",
                {"max_pages": MAX_PAGES},
            )

        if code == "PDF_CORRUPTED":
            return error_response(
                422,
                code,
                "errors.pdf_corrupted",
            )

        return error_response(
            422,
            "INVALID_BILL",
            "errors.invalid_bill",
            {"reason": code},
        )

    except (json.JSONDecodeError, ValidationError) as exc:
        details = {}

        if isinstance(exc, ValidationError):
            details["validation_errors"] = exc.errors()

        return error_response(
            502,
            "EXTRACTION_FAILED",
            "errors.extraction_failed",
            details,
        )

    except Exception:
        logging.exception("Bill extraction failed")

        return error_response(
            502,
            "EXTRACTION_FAILED",
            "errors.extraction_failed",
        )

    finally:
        await file.close()



@app.post("/api/audit")
async def audit_bill(payload: dict):
    try:
        if not isinstance(payload, dict) or "bill" not in payload:
            return error_response(
                422,
                "INVALID_BILL",
                "errors.invalid_bill",
                {"reason": "Missing bill object in request"},
            )

        bill = Bill.model_validate(payload["bill"])
        result = run_audit(bill)
        result["bill_hash"] = calculate_bill_hash(bill)
        return result
    except ValidationError as exc:
        return error_response(
            422,
            "INVALID_BILL",
            "errors.invalid_bill",
            {"validation_errors": exc.errors()},
        )

    except Exception:
        logging.exception("Bill audit failed")

        return error_response(
            500,
            "AUDIT_FAILED",
            "errors.audit_failed",
        )
@app.post("/api/letter")
async def create_letter(payload: dict):
    try:
        if not isinstance(payload, dict) or "bill" not in payload:
            return error_response(
                422,
                "INVALID_BILL",
                "errors.invalid_bill",
                {"reason": "Missing bill object in request"},
            )

        bill = Bill.model_validate(payload["bill"])

    except ValidationError as exc:
        return error_response(
            422,
            "INVALID_BILL",
            "errors.invalid_bill",
            {"validation_errors": exc.errors()},
        )

    expected_hash = payload.get("bill_hash")

    if not verify_bill_hash(bill, expected_hash):
        return error_response(
            409,
            "BILL_CHANGED",
            "errors.bill_changed",
        )

    patient = payload.get("patient") or {}
    patient_name = str(patient.get("name", "")).strip()

    if not patient_name:
        return error_response(
            422,
            "MISSING_REQUIRED_FIELDS",
            "errors.missing_required_fields",
        )

    lang_code = payload.get("lang", "en")

    if lang_code not in {"en", "te", "hi"}:
        return error_response(
            400,
            "UNSUPPORTED_LANGUAGE",
            "errors.unsupported_language",
        )

    selected_flags = payload.get("flags") or []

    if not selected_flags:
        return error_response(
            422,
            "MISSING_REQUIRED_FIELDS",
            "errors.missing_required_fields",
        )

    valid_flags = run_audit(bill)["flags"]

    valid_by_id = {
        flag["id"]: flag
        for flag in valid_flags
    }

    for flag in selected_flags:
        if (
            not isinstance(flag, dict)
            or flag.get("id") not in valid_by_id
        ):
            return error_response(
                422,
                "INVALID_FLAG",
                "errors.invalid_flag",
            )

    item_lookup = {item.id: item.description for item in bill.items}
    letter_entries = []

    for selected in selected_flags:
        flag = valid_by_id[selected["id"]]
        descriptions = [
            item_lookup[item_id]
            for item_id in (flag.get("item_ids") or [])
            if item_id in item_lookup
        ]
        item_text = ", ".join(descriptions) or "Not specified"
        entry = [
            f"Item: {item_text}",
            f"Check: {flag.get('check', 'Not specified')}",
            f"Explanation: {flag.get('message', 'Please verify this entry.')}",
        ]

        review_amount = flag.get("review_amount")
        if review_amount is not None:
            entry.append(f"Amount to review: {format_letter_money(review_amount)}")

        calculation = flag.get("calculation") or []
        if calculation:
            entry.append("Calculation details:")
            entry.extend(f"  - {line}" for line in calculation)

        letter_entries.append("\n".join(entry))

    details = "\n\n".join(letter_entries)

    english = f"""To
The Hospital Billing Department

Subject: Request for clarification regarding hospital bill

Dear Hospital Team,

I am requesting clarification regarding the following entries in my hospital bill.

Patient name: {patient_name}
Hospital: {bill.hospital or "Not provided"}
Bill number: {bill.bill_no or "Not provided"}

Entries selected for clarification:

{details}

Please review these entries and provide an explanation of the corresponding calculations and charges.

I understand that these are potential discrepancies identified by automated checks and that they may be legitimate. I request you to verify the entries and clarify the details.

Thank you for your time and assistance.

Sincerely,
{patient_name}
"""

    local = None
    if lang_code == "te":
        local = build_local_letter(
            bill, patient_name, selected_flags, valid_by_id, LETTER_TEXT["te"]
        )
    elif lang_code == "hi":
        local = build_local_letter(
            bill, patient_name, selected_flags, valid_by_id, LETTER_TEXT["hi"]
        )

    return {
        "en": english,
        "local": local,
    }

