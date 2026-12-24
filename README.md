# BillSaathi

**BillSaathi** helps patients and their families understand hospital bills and prepare clarification requests for charges that may need verification.

The application extracts bill details, lets the patient review and correct them, runs deterministic checks, explains potential discrepancies, and generates a clarification letter.

> **Important:** A flagged item is a potential discrepancy for review, not proof of an incorrect charge or fraud. The hospital should verify it.

## Features

- Upload a hospital bill in PDF, JPG, or PNG format.
- Extract bill details using the Gemini API.
- Review and correct extracted information before the audit.
- Run eight deterministic checks (C1–C8).
- Mark each flag as checked against the bill, and choose which go in the letter.
- Enter a bill by hand, or use a saved sample, if extraction is unavailable.
- View audit results and calculation details.
- Detect when a report is out of date after bill edits.
- Generate clarification letters in English, Telugu, and Hindi.
- Listen to explanations using the voice feature.
- Use synthetic demo bills for testing and presentations.

## Technology

- **Frontend:** React, Vite
- **Backend:** Python, FastAPI
- **Bill extraction:** Google Gemini API
- **Validation:** Pydantic
- **PDF processing:** PyMuPDF
- **Image processing:** Pillow
- **Voice:** Browser speech synthesis / the project's TTS endpoint

## Requirements

Install these before running the project:

- Python 3.10 or later
- Node.js and npm
- Git
- A Gemini API key for bill extraction

## Project structure

The main project components are organised as follows (some supporting files may be present too):

```text
BillSaathi/
├── backend/
│   └── app/
│       ├── main.py
│       ├── bill_service.py
│       └── rules.py
├── frontend/
│   ├── package.json
│   └── src/
├── tts/
├── schemas.py
├── start.bat
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/tummalrusmika-alt/BillSaathi.git
cd BillSaathi
```

### 2. Configure the backend

Create and activate a Python virtual environment from the project root:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.8-flash
```

Keep `.env` private. Do not commit API keys or other secrets to GitHub.

### 3. Configure the frontend

Open a terminal in the frontend folder:

```bash
cd frontend
npm install
```

Return to the project root after installation:

```bash
cd ..
```

## Run the application

From the project root, write this in terminal     ".\start.bat."

It opens separate command windows for:

- **Backend:** `http://127.0.0.1:8000`
- **Frontend:** Vite prints the local frontend URL (normally `http://localhost:5173`).

Keep both command windows open while using the application. Open the frontend URL in your browser. If the browser tab is already open, refresh it after the frontend server starts.

Backend health check: `http://127.0.0.1:8000/health`

API documentation: `http://127.0.0.1:8000/docs`

## Typical workflow

1. Upload a hospital bill.
2. Review the extracted hospital and item details.
3. Correct any extraction mistakes.
4. Run the audit.
5. Review the C1–C8 findings and their calculation details.
6. Select the findings that need clarification.
7. Enter the patient's name and generate the clarification letter.
8. Choose English, Telugu, or Hindi and use the voice explanation where required.

## Audit and responsible use

- AI is used to read the uploaded bill; the audit checks are deterministic.
- The audit should not be treated as a medical, legal, or financial determination.
- A flag means that an entry needs human verification. It does not establish that a hospital made an error.
- Use synthetic or properly authorised data for demonstrations and testing.
- Avoid uploading real patient information to public repositories, issue trackers, or demo recordings.

## Tests and evaluation

Run from the project root:

```bash
pytest                          # unit and API tests
python -m datagen.validate_dataset
python -m eval.rules_eval       # rules only, no API key needed
python -m eval.extraction_eval --split dev      # needs GEMINI_API_KEY
python -m eval.extraction_eval --split heldout
```

Extraction accuracy has not been measured with the current code. Run the two
commands above and quote only those results.

## Demo without the AI service

"Try Discrepancy Sample" and "Try Clean Sample" load saved values, so the demo
works when Gemini is unavailable. To show real extraction, open "View PDF",
save the file and upload it. "Enter the bill myself" covers any other failure.

## Known gaps

- Hindi and Telugu text has not been signed off by a named fluent reviewer.
- Voice on the report page uses the browser's voices. `/tts` is a placeholder
  that returns a fixed English sample.

## Limitations

- Extraction quality depends on the clarity and layout of the uploaded bill.
- The system's checks identify possible issues for review; they do not determine whether a charge is legitimate.
- The application is a prototype and should not be used as a replacement for professional billing review.
- Do not use real patient bills in a public demo unless you have permission and have protected personal information.

## Security

- Store API keys only in the backend `.env` file.
- Keep `.env`, virtual environments, `node_modules`, and generated private bill data out of version control.
- Do not publish patient names, bill numbers, or identifiable medical information.

## Team

Built for **QNH 2027**.

## License

Add the project's chosen license here before distributing or reusing the code.