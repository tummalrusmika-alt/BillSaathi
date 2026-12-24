import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Upload from "./pages/Upload";
import Review from "./pages/Review";
import Report from "./pages/Report";
import Letter from "./pages/Letter";

import Navbar from "./components/Navbar";
import LanguageToggle from "./components/LanguageToggle";
import { useLang, setLang } from "./services/i18n";
import { postJson } from "./services/api";

import "./App.css";

function AppContent() {
  // Keep bill information in memory only.
  const [bill, setBill] = useState(null);
  const [warnings, setWarnings] = useState([]);
  const [report, setReport] = useState(null);

  // True only after the patient presses Confirm; any later edit resets it.
  const [confirmed, setConfirmed] = useState(false);

  // Track bill edits so an old report cannot be used.
  const [editVersion, setEditVersion] = useState(0);
  const [auditedVersion, setAuditedVersion] = useState(null);

  // Per-flag patient choices: "checked against my bill" and "include in letter".
  const [choices, setChoices] = useState({});

  const { lang: language, ui } = useLang();

  const updateBill = (nextBill) => {
    setBill(nextBill);
    setConfirmed(false);
    setEditVersion((version) => version + 1);
  };

  const confirmBill = (nextBill) => {
    updateBill(nextBill);
    setConfirmed(true);
  };

  const saveExtracted = (data) => {
    setBill(data.bill);
    setWarnings(Array.isArray(data.warnings) ? data.warnings : []);
    setReport(null);
    setConfirmed(false);
    setEditVersion(0);
    setAuditedVersion(null);
    setChoices({});
  };

  const saveReport = (data) => {
    if (data.bill_hash !== report?.bill_hash) setChoices({});
    setReport(data);
    setAuditedVersion(editVersion);
  };

  const stale = report !== null && auditedVersion !== editVersion;

  // The report in the selected language, switched instantly.
  const shownReport = report && {
    ...report,
    flags: report.flags.map((flag) => ({ ...flag, ...flag.i18n?.[language] })),
  };

  // Translate the report whenever the language changes, on any page.
  useEffect(() => {
    if (!report || stale || report.lang === language) return;
    // Newer replies already carry every language, so no request is needed.
    if (report.flags.every((flag) => flag.i18n)) return;

    let cancelled = false;

    postJson("/api/audit", { bill, lang: language })
      .then((data) => {
        if (!cancelled) setReport(data);
      })
      .catch(() => {});

    // Ignore a slow reply if the language changed again meanwhile.
    return () => {
      cancelled = true;
    };
  }, [language, report, stale, bill]);

  return (
    <>
      <Navbar />

      <div className="language-selector">
        <LanguageToggle
          language={language}
          setLanguage={setLang}
        />
      </div>

      <Routes>
        <Route
          path="/"
          element={<Upload onExtracted={saveExtracted} />}
        />

        <Route
          path="/review"
          element={
            bill ? (
              <Review
                bill={bill}
                warnings={warnings}
                onBillChange={updateBill}
              onConfirm={confirmBill}
              />
            ) : (
              <Navigate to="/" replace />
            )
          }
        />

        <Route
          path="/report"
          element={
            bill ? (
              <Report
                bill={bill}
                report={shownReport}
                reportIsStale={stale}
                confirmed={confirmed}
                onAuditComplete={saveReport}
                choices={choices}
                onChoicesChange={setChoices}
              />
            ) : (
              <Navigate to="/" replace />
            )
          }
        />

        <Route
          path="/letter"
          element={
            bill && report && !stale ? (
              <Letter bill={bill} report={shownReport} choices={choices} />
            ) : (
              <Navigate to="/report" replace />
            )
          }
        />

        <Route
          path="*"
          element={<Navigate to="/" replace />}
        />
      </Routes>

      <footer className="page limitations">
        <p>{ui.limitations}</p>
        <p>{ui.privacy}</p>
      </footer>
    </>
  );
}

function App() {
  const [showSplash, setShowSplash] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setShowSplash(false);
    }, 2200);

    return () => clearTimeout(timer);
  }, []);

  if (showSplash) {
    return (
      <div className="splash-screen">
        <img
          className="splash-logo"
          src="/logo.svg"
          alt="BillSaathi logo"
        />
      </div>
    );
  }

  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  );
}

export default App;