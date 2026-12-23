
import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Upload from "./pages/Upload";
import Review from "./pages/Review";
import Report from "./pages/Report";
import Letter from "./pages/Letter";
import Navbar from "./components/Navbar";
import "./App.css";

function AppContent() {
  // Keep bill data in React memory only.
  // Do not use localStorage or sessionStorage.
  const [bill, setBill] = useState(null);
  const [warnings, setWarnings] = useState([]);
  const [report, setReport] = useState(null);
  const [billEditVersion, setBillEditVersion] = useState(0);
  const [auditedEditVersion, setAuditedEditVersion] = useState(null);

  const updateBill = (updatedBill) => {
    setBill(updatedBill);
    setBillEditVersion((version) => version + 1);
  };

  const saveExtractedBill = (data) => {
    setBill(data.bill);
    setWarnings(data.warnings || []);
    setReport(null);
    setBillEditVersion(0);
    setAuditedEditVersion(null);
  };

  const saveAuditReport = (data) => {
    setReport(data);
    setAuditedEditVersion(billEditVersion);
  };

  const reportIsStale =
    report !== null && auditedEditVersion !== billEditVersion;

  const clearBill = () => {
    setBill(null);
    setWarnings([]);
    setReport(null);
    setBillEditVersion(0);
    setAuditedEditVersion(null);
  };

  return (
    <>
      <Navbar />

      <Routes>
        <Route
          path="/"
          element={
            <Upload
              onExtracted={saveExtractedBill}
            />
          }
        />

        <Route
          path="/review"
          element={
            bill ? (
              <Review
                bill={bill}
                warnings={warnings}
                onBillChange={updateBill}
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
                report={report}
                reportIsStale={reportIsStale}
                onAuditComplete={saveAuditReport}
                onBillChange={updateBill}
                billEditVersion={billEditVersion}
              />
            ) : (
              <Navigate to="/" replace />
            )
          }
        />

        <Route
          path="/letter"
          element={
            bill && report && !reportIsStale ? (
              <Letter
                bill={bill}
                report={report}
              />
            ) : (
              <Navigate to="/report" replace />
            )
          }
        />

        <Route
          path="/new-bill"
          element={
            <NewBillRedirect onClear={clearBill} />
          }
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}

function NewBillRedirect({ onClear }) {
  useEffect(() => {
    onClear();
  }, [onClear]);

  return <Navigate to="/" replace />;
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
        <h1 className="splash-title">BillSaathi</h1>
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
