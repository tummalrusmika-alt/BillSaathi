# BillSaathi

**Live application:** https://billsaathi-chi.vercel.app

BillSaathi helps patients and their families understand hospital bills and prepare clarification requests for charges that may need verification.

The application extracts bill details, lets the patient review and correct them, runs deterministic checks, explains potential discrepancies, and generates a clarification letter.

> A flagged item is a potential discrepancy for review, not proof of an incorrect charge or fraud. The hospital should verify it.

## Features

- Upload a hospital bill in PDF, JPG, or PNG format.
- Extract bill details using the Gemini API.
- Review and correct extracted information before the audit.
- Run eight deterministic checks (C1–C8).
- Highlight values that do not add up on the review screen, before the patient confirms.
- Mark findings as checked against the bill.
- Choose which findings to include in a clarification letter.
- Enter a bill manually or use saved sample bills.
- View audit results and calculation details.
- Detect outdated reports after bill edits.
- Generate clarification letters in English, Telugu, and Hindi.
- Listen to explanations using the voice feature.
- Use synthetic demo bills for testing and presentations.

## Technology

- Frontend: React, Vite
- Backend: Python, FastAPI
- Bill extraction: Google Gemini API
- Validation: Pydantic
- PDF processing: PyMuPDF
- Image processing: Pillow
- Voice: Browser speech synthesis and project TTS endpoint

## Requirements

- Windows
- Python 3.11 or later
- Node.js 20.19 or later (includes npm)
- Gemini API key for bill extraction

## Setup

Clone or download the repository:

```bash
git clone https://github.com/tummalrusmika-alt/BillSaathi.git
cd BillSaathi
```

## Run the application

From the project root, double-click `start.bat` or run:

```bat
.\start.bat
```

The launcher handles the setup and startup automatically:

1. Checks that Python, Node.js, and npm are installed.
2. Creates the Python virtual environment if it does not exist.
3. Installs the backend dependencies.
4. Creates the `.env` file on the first run and opens it in Notepad. Add your Gemini API key, save the file, close Notepad, and press a key in the command window to continue.
5. Installs frontend dependencies if they are not already installed.
6. Starts the backend and frontend in separate command windows.
7. Opens BillSaathi in your default web browser.

**The first launch can take a few minutes** while dependencies are installed. Let the process finish and do not close the setup window or either server window. On later launches, the existing environment and dependencies are reused, so startup should be quicker.

If the browser opens before the frontend is ready, wait briefly for the frontend command window to display its local URL, then refresh the browser page.

Keep both the backend and frontend command windows open while using the application. Closing them stops the local servers.

- Backend: http://127.0.0.1:8000
- Frontend: http://localhost:5173
- Health check: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs

## Typical workflow

1. Upload a hospital bill.
2. Review the extracted hospital and item details.
3. Correct extraction mistakes.
4. Run the audit.
5. Review the C1–C8 findings and calculations.
6. Mark findings checked against the bill where appropriate.
7. Select findings for the clarification letter.
8. Enter the patient's name and generate the letter.
9. Choose English, Telugu, or Hindi.
10. Use the voice explanation where required.

## Audit and responsible use

- AI is used to read the uploaded bill.
- The audit checks are deterministic.
- A flag means an entry needs human verification.
- A flag does not establish that a hospital made an error.
- The audit is not a medical, legal, or financial determination.
- Use synthetic or properly authorised data for demonstrations and testing.
- Do not publish identifiable patient information.

## Tests and evaluation

Run from the project root:

```bash
pytest
python -m datagen.validate_dataset
python -m eval.rules_eval
python -m eval.extraction_eval --split dev
python -m eval.extraction_eval --split heldout
```

Extraction evaluation requires a configured Gemini API key.

Do not claim extraction accuracy until the evaluation has actually been run. Report the dataset split and results alongside any accuracy figure.

## Demo without the AI service

The saved discrepancy and clean samples allow the demo to run when Gemini is unavailable.

Use the manual bill-entry option if extraction is unavailable.

## Known limitations

- Hindi and Telugu translations are marked beta: no named reviewer has signed them off yet.
- Voice availability depends on browser speech support. The `/tts` endpoint may use placeholder audio.
- Extraction quality depends on the clarity and layout of the uploaded bill.
- Room-day counting can differ between hospitals.
- This is a prototype, not a replacement for professional billing review.

## Security

- Store API keys only in the backend `.env` file.
- Keep `.env`, virtual environments, `node_modules`, and private bill data out of version control.
- Do not publish patient names, bill numbers, or identifiable medical information.
- Use synthetic demo data unless you have permission to use real bills.

## Team

Built for QNH 2027.

## License

Add the project's chosen license before distributing or reusing the code.
