# BillSaathi
### Hospital Bill Checking Assistant

BillSaathi helps patients and their families understand hospital bills by extracting bill details, checking entries using predefined rules, and preparing clarification letters for selected items.

Our goal is to make hospital bills easier to understand and help patients identify entries that may need clarification.

---

## 1. Key Features

- **Bill Upload:** Upload hospital bills in PDF, JPG or PNG format.
- **AI-Based Extraction:** Uses Google Gemini to extract information from hospital bills.
- **Patient Review:** Review and edit extracted bill details before auditing.
- **Rule-Based Audit:** Checks bill entries using eight predefined validation rules.
- **Clear Explanations:** Explains why particular entries may need review.
- **Clarification Letter:** Generates letters for selected entries so patients can request explanations from the hospital.
- **Multilingual Support:** Supports English, Telugu and Hindi.
- **Voice Support:** Provides browser-based text-to-speech for supported content.

**Important:** AI is used to extract information from the bill. Audit decisions are made using predefined rules, not AI-generated judgments.

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Build Tool | Vite |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| AI Extraction | Google Gemini API |
| PDF Processing | PyMuPDF, pypdf |
| Image Processing | Pillow, pytesseract |
| Voice | Browser Speech Synthesis |

---

## 3. Project Structure

```text
BillSaathi/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── bill_service.py
│       └── rules.py
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── schemas.py
├── tts/
│   └── router.py
│
├── requirements.txt
├── .env.example
├── .gitignore
├── start.bat
└── README.md
```

---

## 4. System Requirements

Before running BillSaathi, make sure your computer has:

- Windows 10 or Windows 11
- Python 3.11 or newer
- Node.js 20.19 or newer
- npm
- Internet connection for installing dependencies and using the Gemini API

---

## 5. How to Run BillSaathi on Windows

We provide a launcher to simplify the application setup and startup process.

### Step 1: Download the project

1. Open the BillSaathi GitHub repository.
2. Click **Code → Download ZIP**.
3. Extract the downloaded ZIP file.
4. Open the extracted `BillSaathi` folder.

### Step 2: Configure the Gemini API key

BillSaathi uses the Google Gemini API for bill extraction.

1. Open the main `BillSaathi` folder.
2. Find the `.env` file.
3. Add your own Gemini API key in this format:

```env
GEMINI_API_KEY=your_gemini_api_key
```

If `.env` does not exist, the launcher will create it using `.env.example` and prompt you to enter your API key.

Save the file before continuing.

**Note:** Every user running the project must provide their own Gemini API key for live extraction.

### Step 3: Start the application

1. Open the main `BillSaathi` folder in File Explorer.
2. Click the address bar at the top of the folder window.
3. Type `powershell` and press Enter.
4. In the PowerShell terminal, run:

```powershell
.\start.bat
```

5. Press Enter and wait while the launcher checks and installs the required dependencies.
6. Two Command Prompt windows will open:
   - Backend server
   - Frontend development server
7. BillSaathi will open automatically in your default browser.

**You do not need to manually start the frontend and backend servers.**

### Step 4: Access the application

If the browser does not open automatically, visit:

**Frontend:** http://localhost:5173

**Backend health check:** http://127.0.0.1:8000/health

**API documentation:** http://127.0.0.1:8000/docs

The health check should return:

```json
{
  "status": "healthy"
}
```

**Important:** Keep the PowerShell terminal and both server windows open while using BillSaathi. Closing the server windows stops the application.

---

## 6. Manual Setup (Alternative)

If you prefer to start the application manually, follow these instructions.

### Backend setup

Open a terminal in the main project folder.

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

Install backend dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the backend:

```bash
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

### Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

---

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend status |
| GET | `/health` | Health check |
| POST | `/api/extract` | Extract bill details |
| POST | `/api/audit` | Run predefined audit rules |
| POST | `/api/letter` | Generate a clarification letter |

Interactive API documentation:

http://127.0.0.1:8000/docs

---

## 8. Audit Approach

BillSaathi uses eight predefined checks to identify entries that may require clarification.

The checks cover:

1. Quantity and unit-rate calculation differences.
2. Differences between item totals and the stated subtotal.
3. Total or balance calculation differences.
4. Repeated entries with identical details.
5. Entries with matching dates and amounts.
6. Similar descriptions with different entries.
7. Dates outside the admission period.
8. Room or bed charge duration requiring verification.

A flagged entry is not automatically an incorrect charge. Patients should verify the details with the hospital.

---

## 9. Privacy and Data Handling

- BillSaathi is designed to process uploaded bills for extraction and auditing.
- Uploaded bill files are processed in memory by the application and are not intentionally retained as application files.
- Bill details should not be included in application logs.
- Bill extraction sends the uploaded file to Google's Gemini service. Its handling is subject to Google's applicable terms and policies.
- Use synthetic or sample bills when demonstrating the project. Avoid uploading real patient bills for demonstrations.

---

## 10. Limitations

- AI extraction may occasionally misread bill information.
- Extracted details should always be reviewed and corrected before auditing.
- The predefined checks identify potential discrepancies, not confirmed billing errors.
- A clarification letter is a request for explanation, not an accusation.
- Live extraction requires a valid Gemini API key.
- Results from synthetic or sample bills should not be treated as clinical, legal or financial verification.

---

## 11. Testing

The project includes pytest as a testing dependency.

Run available backend tests from the main project folder:

```bash
python -m pytest
```

---

## 12. Team and Project

**Project:** BillSaathi – Hospital Bill Checking Assistant

**Hackathon:** Quantumard National Hackathon (QNH 2027)

Built to help patients and families understand hospital bills and ask clearer questions about charges that may need review.

---

**BillSaathi — Understand your bill. Review with confidence.**