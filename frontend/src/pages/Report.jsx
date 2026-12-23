import { useLang } from "../services/i18n";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";


const money = (value) =>
  `Rs. ${Number(value ?? 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}`;

function Report({ bill, report, reportIsStale, onAuditComplete }) {
  const { t, lang } = useLang();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  
  const navigate = useNavigate();

  useEffect(() => () => window.speechSynthesis.cancel(), [lang]);

  const describe = (flag) => {
    const ids = flag.check === "C2" || flag.check === "C3" ? [] : flag.item_ids;
    const names = [...new Set(ids.map((id) => bill.items.find((i) => i.id === id)?.description))].filter(Boolean);
    return `${names.length ? names.join(", ") + ": " : ""}${t(flag.check)}. ${t("Potential discrepancy, please verify.")}`;
  };
  const translateLine = (line) => {
    const [label, ...rest] = line.split(" = ");
    return rest.length ? `${t(label)} = ${rest.join(" = ")}` : lang === "en" ? line : "";
  };

  const runAudit = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await fetch("/api/audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bill, lang }),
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

  const listen = () => {
    setError("");
    const voices = window.speechSynthesis.getVoices();
    const voice = voices.find((v) => v.lang.toLowerCase().startsWith(lang));
    if (!voice && lang !== "en") return setError("This device has no voice for this language.");
    const text = [
      `${t("Calculation differences")}: ${money(report.summary.calc_total)}.`,
      `${t("Entries to review")}: ${money(report.summary.clarify_total)}.`,
      ...report.flags.map(describe),
    ].join(" ");
    window.speechSynthesis.cancel();
    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = { en: "en-IN", hi: "hi-IN", te: "te-IN" }[lang];
    if (voice) speech.voice = voice;
    window.speechSynthesis.speak(speech);
  };

  const summary = report?.summary || {};

  return (
    <main className="page">
      <h1>{t("Bill Analysis Report")}</h1>
      <p>{t("Review potential discrepancies. Every flagged entry should be verified.")}</p>

      {reportIsStale && <p role="alert">{t("The bill was edited. Update the report.")}</p>}
      <button onClick={runAudit} disabled={loading}>
        {t(loading ? "Checking your bill..." : report ? "Update Report" : "Run Bill Check")}
      </button>
      {error && <p role="alert">{t(error)}</p>}

      {report && !reportIsStale && (
        <>
          <section className="summary">
            <h3>{t("Calculation differences")}</h3>
            <p>{money(summary.calc_total)}</p>
            <h3>{t("Entries to review")}</h3>
            <p>{money(summary.clarify_total)}</p>
            <small>{t("Upper bounds, not money you will definitely recover.")}</small>
          </section>
          <p>{t("Flags found")}:  {report.flags.length}</p>
          {report.flags.map((flag) => (
            <section className="summary" key={flag.id}>
              <p>{describe(flag)}</p>
              <p>{t("Amount to review")}:  {money(flag.review_amount)}</p>
              {[].concat(flag.calculation || []).map((line) => <p key={line}>{translateLine(line)}</p>)}
            </section>
          ))}
          <p>{t("BillSaathi does not decide whether a charge is wrong or what you owe. Some flagged items may be legitimate.")}</p>
          <button onClick={listen}>{t("Listen")}</button>{" "}
          <button onClick={() => window.speechSynthesis.cancel()}>{t("Stop voice")}</button>{" "}
          <button onClick={() => navigate("/letter")}>{t("Prepare Clarification Letter")}</button>
        </>
      )}
    </main>
  );
}

export default Report;