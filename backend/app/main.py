
import re
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from pypdf import PdfReader

from backend.app.charge_analyzer import analyze_charges
from backend.app.ocr_service import extract_text_with_ocr

# TTS router integration
from tts.router import router as tts_router


app = FastAPI(
    title="BillSaathi API",
    description="AI-powered bill understanding and assistance",
    version="1.0.0"
)

# Register TTS router exactly once
app.include_router(tts_router)


UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png"
}


@app.get("/")
def home():
    return {
        "message": "Welcome to BillSaathi!",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# STEP 1: Upload Bill
@app.post("/upload-bill")
async def upload_bill(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG and PNG files are allowed"
        )

    if file.content_type != ALLOWED_TYPES[extension]:
        raise HTTPException(
            status_code=400,
            detail="File type does not match its extension"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="File is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds 10 MB"
        )

    valid_signature = (
        (extension == ".pdf" and content.startswith(b"%PDF-"))
        or (
            extension == ".png"
            and content.startswith(b"\x89PNG\r\n\x1a\n")
        )
        or (
            extension in [".jpg", ".jpeg"]
            and content.startswith(b"\xff\xd8\xff")
        )
    )

    if not valid_signature:
        raise HTTPException(
            status_code=400,
            detail="Invalid file content"
        )

    file_id = str(uuid.uuid4())
    saved_name = file_id + extension

    file_path = UPLOAD_DIR / saved_name
    file_path.write_bytes(content)

    return {
        "message": "Bill uploaded successfully",
        "file_id": file_id,
        "filename": file.filename,
        "file_type": extension,
        "file_size": len(content),
        "status": "uploaded"
    }


# STEP 2: Extract text from PDF
@app.post("/extract-bill/{file_id}")
def extract_bill(file_id: str):

    try:
        valid_id = str(uuid.UUID(file_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file ID"
        )

    file_path = UPLOAD_DIR / f"{valid_id}.pdf"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="PDF bill not found"
        )

    try:
        reader = PdfReader(str(file_path))

        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported"
            )

        extracted_pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]

        full_text = "\n".join(extracted_pages).strip()

        if not full_text:
            return {
                "message": "No selectable text found. OCR will be needed.",
                "file_id": valid_id,
                "total_pages": len(reader.pages),
                "extracted_text": ""
            }

        return {
            "message": "Bill text extracted successfully",
            "file_id": valid_id,
            "total_pages": len(reader.pages),
            "extracted_text": full_text[:30000]
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read this PDF file"
        )


# STEP 3: Automatically identify bill details
@app.post("/analyze-bill/{file_id}")
def analyze_bill(file_id: str):

    try:
        valid_id = str(uuid.UUID(file_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file ID"
        )

    file_path = None

    for extension in ALLOWED_TYPES:
        possible_path = UPLOAD_DIR / f"{valid_id}{extension}"

        if possible_path.exists():
            file_path = possible_path
            break

    if file_path is None:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    text = ""

    if file_path.suffix.lower() == ".pdf":
        try:
            reader = PdfReader(str(file_path))

            if reader.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Encrypted PDF"
                )

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        except HTTPException:
            raise

        except Exception:
            text = ""

    if not text.strip():
        try:
            text = extract_text_with_ocr(file_path)

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        except RuntimeError as error:
            raise HTTPException(
                status_code=502,
                detail=str(error)
            )

        except FileNotFoundError:
            raise HTTPException(
                status_code=404,
                detail="Bill file not found"
            )

    def find_value(pattern):
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )
        return match.group(1).strip() if match else None

    details = {
        "provider": find_value(
            r"Provider\s*:?\s*([^\n]+)"
        ),
        "customer_name": find_value(
            r"Customer name\s*:?\s*([^\n]+)"
        ),
        "consumer_id": find_value(
            r"Consumer ID\s*:?\s*([^\s]+)"
        ),
        "bill_date": find_value(
            r"Bill date\s*:?\s*([^\n]+)"
        ),
        "due_date": find_value(
            r"Due date\s*:?\s*([^\n]+)"
        ),
        "units_consumed": find_value(
            r"Units consumed\s*:?\s*([\d.]+\s*kWh)"
        ),
        "total_amount": find_value(
            r"Total amount\s*[^\d\n]*([\d,]+(?:\.\d{1,2})?)"
        )
    }

    return {
        "message": "Bill analysis completed",
        "file_id": valid_id,
        "bill_details": details
    }


# STEP 4: Analyze charges
@app.post("/analyze-charges/{file_id}")
def analyze_bill_charges(file_id: str):

    try:
        valid_id = str(uuid.UUID(file_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file ID"
        )

    file_path = None

    for extension in ALLOWED_TYPES:
        possible_path = UPLOAD_DIR / f"{valid_id}{extension}"

        if possible_path.exists():
            file_path = possible_path
            break

    if file_path is None:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    text = ""

    if file_path.suffix.lower() == ".pdf":
        try:
            reader = PdfReader(str(file_path))

            if reader.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Encrypted PDF"
                )

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        except HTTPException:
            raise

        except Exception:
            text = ""

    if not text.strip():
        try:
            text = extract_text_with_ocr(file_path)

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        except RuntimeError as error:
            raise HTTPException(
                status_code=502,
                detail=str(error)
            )

        except FileNotFoundError:
            raise HTTPException(
                status_code=404,
                detail="Bill file not found"
            )

    def find_value(pattern):
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )
        return match.group(1).strip() if match else None

    bill_details = {
        "units_consumed": find_value(
            r"Units consumed\s*:?\s*([\d.]+\s*kWh)"
        ),
        "total_amount": find_value(
            r"Total amount\s*[^\d\n]*([\d,]+(?:\.\d{1,2})?)"
        )
    }

    result = analyze_charges(bill_details)

    return {
        "message": "Charge analysis completed",
        "file_id": valid_id,
        "charge_analysis": result
    }


# STEP 5: OCR for scanned PDFs and bill images
@app.post("/ocr-bill/{file_id}")
def ocr_bill(file_id: str):

    try:
        valid_id = str(uuid.UUID(file_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file ID"
        )

    file_path = None

    for extension in ALLOWED_TYPES:
        possible_path = UPLOAD_DIR / f"{valid_id}{extension}"

        if possible_path.exists():
            file_path = possible_path
            break

    if file_path is None:
        raise HTTPException(
            status_code=404,
            detail="Uploaded bill not found"
        )

    try:
        extracted_text = extract_text_with_ocr(file_path)

        return {
            "message": "OCR completed successfully",
            "file_id": valid_id,
            "filename": file_path.name,
            "extracted_text": extracted_text[:30000]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Bill file not found"
        )
