import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Upload from "./pages/Upload";
import Review from "./pages/Review";
import Report from "./pages/Report";
import Letter from "./pages/Letter";
import Navbar from "./components/Navbar";
import LanguageToggle from "./components/LanguageToggle";
import { useLang, setLang } from "./services/i18n";
import "./App.css";

function AppContent() {
  // Bill data stays in React memory only.
  const [bill, setBill] = useState(null);
  const [warnings, setWarnings] = useState([]);
  const [report, setReport] = useState(null);
  const [editVersion, setEditVersion] = useState(0);
  const [auditedVersion, setAuditedVersion] = useState(null);
  const { lang: language } = useLang();

  const updateBill = (next) => { setBill(next); setEditVersion((v) => v + 1); };
  const saveExtracted = (data) => {
    setBill(data.bill);
    setWarnings(data.warnings || []);
    setReport(null);
    setEditVersion(0);
    setAuditedVersion(null);
  };
  const saveReport = (data) => { setReport(data); setAuditedVersion(editVersion); };
  const stale = report !== null && auditedVersion !== editVersion;

  return (
    <>
      <Navbar />
      <div className="language-selector">
        <LanguageToggle language={language} setLanguage={setLang} />
      </div>
      <Routes>
        <Route path="/" element={<Upload onExtracted={saveExtracted} />} />
        <Route path="/review" element={bill
          ? <Review bill={bill} warnings={warnings} onBillChange={updateBill} />
          : <Navigate to="/" replace />} />
        <Route path="/report" element={bill
          ? <Report bill={bill} report={report} reportIsStale={stale}
              onAuditComplete={saveReport} language={language} />
          : <Navigate to="/" replace />} />
        <Route path="/letter" element={bill && report && !stale
          ? <Letter bill={bill} report={report} />
          : <Navigate to="/report" replace />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}

function App() {
  const [showSplash, setShowSplash] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => setShowSplash(false), 2200);
    return () => clearTimeout(timer);
  }, []);

  if (showSplash) {
    return (
      <div className="splash-screen">
        <img className="splash-logo" src="/logo.svg" alt="BillSaathi logo" />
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