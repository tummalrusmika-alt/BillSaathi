import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { generateSpeech } from "../services/billService";

const money = (value) =>
  `Rs. ${Number(value ?? 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}`;

function Report({ bill, report, reportIsStale, onAuditComplete, language = "en" }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const audio = useRef(null);
  const navigate = useNavigate();

  useEffect(() => () => audio.current?.pause(), []);

  const runAudit = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await fetch("/api/audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bill, lang: language }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !Array.isArray(data.flags)) {
        throw new Error(data.error?.message_key || "The audit could not be completed.");
      }
      onAuditComplete(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const listen = async () => {
    setError("");
    if (language !== "en") return setError("Voice explanations are not available in this language.");
    try {
      audio.current?.pause();
      const blob = await generateSpeech(
        "Your hospital bill has been reviewed. Please verify the potential discrepancies before taking any action.",
        language);
      audio.current = new Audio(URL.createObjectURL(blob));
      await audio.current.play();
    } catch (err) {
      setError(err.message || "Voice is unavailable right now.");
    }
  };

  const summary = report?.summary || {};

  return (
    <main className="page">
      <h1>Bill Analysis Report</h1>
      <p>Review potential discrepancies. Every flagged entry should be verified.</p>

      {reportIsStale && <p role="alert">The bill was edited. Update the report.</p>}
      <button onClick={runAudit} disabled={loading}>
        {loading ? "Checking your bill..." : report ? "Update Report" : "Run Bill Check"}
      </button>
      {error && <p role="alert">{error}</p>}

      {report && !reportIsStale && (
        <>
          <section className="summary">
            <h3>Calculation differences</h3>
            <p>{money(summary.calc_total)}</p>
            <h3>Entries to review</h3>
            <p>{money(summary.clarify_total)}</p>
            <small>Upper bounds, not money you will definitely recover.</small>
          </section>
          <p>Flags found: {report.flags.length}</p>
          {report.flags.map((flag) => (
            <section className="summary" key={flag.id}>
              <p>{flag.message}</p>
              <p>Amount to review: {money(flag.review_amount)}</p>
              {[].concat(flag.calculation || []).map((line) => <p key={line}>{line}</p>)}
            </section>
          ))}
          <p>BillSaathi does not decide whether a charge is wrong or what you owe.
            Some flagged items may be legitimate.</p>
          <button onClick={listen}>Listen</button>{" "}
          <button onClick={() => audio.current?.pause()}>Stop voice</button>{" "}
          <button onClick={() => navigate("/letter")}>Prepare Clarification Letter</button>
        </>
      )}
    </main>
  );
}

export default Report;