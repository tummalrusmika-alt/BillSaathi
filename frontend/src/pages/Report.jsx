import { useLang } from "../services/i18n";
import FlagQuestions from "../components/FlagQuestions";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { postJson } from "../services/api";

const money = (value) =>
  `Rs. ${Number(value ?? 0).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;

function Report({
  bill,
  report,
  reportIsStale,
  confirmed,
  onAuditComplete,
  choices,
  onChoicesChange,
}) {
  const { t, lang, ui } = useLang();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    return () => {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, [lang]);

  const runAudit = async () => {
    if (!confirmed) return;

    setLoading(true);
    setError("");

    try {
      onAuditComplete(await postJson("/api/audit", { bill, lang }));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const choice = (id) => choices[id] || { checked: false, include: true };

  const setChoice = (id, key, value) =>
    onChoicesChange({ ...choices, [id]: { ...choice(id), [key]: value } });

  const numberOf = (id) => report.flags.findIndex((flag) => flag.id === id) + 1;

  const listen = () => {
    setError("");

    if (!("speechSynthesis" in window)) {
      setError("Voice playback is not supported in this browser.");
      return;
    }

    const voices = window.speechSynthesis.getVoices();
    const voice = voices.find((item) =>
      item.lang.toLowerCase().startsWith(lang)
    );

    if (!voice && lang !== "en") {
      setError("This device has no voice for this language.");
      return;
    }

    const text = [
      `${t("Calculation differences")}: ${money(
        report.summary?.calc_total
      )}.`,
      `${t("Entries to review")}: ${money(
        report.summary?.clarify_total
      )}.`,
      ...report.flags.map((flag) => flag.message),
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
      {report?.insurance_review_items?.length > 0 && (
  <section className="summary">
    <h2>{t("Insurance coverage to verify")}</h2>

    <p>
      {t(
        "These items may need insurance coverage verification. They are not confirmed exclusions or recoverable amounts."
      )}
    </p>

    {report.insurance_review_items.map((item) => (
      <article key={item.item_id}>
        <h3>{item.description}</h3>

        <p>
          {t("Amount")}: {money(item.amount)}
        </p>

        <p>{t(item.message)}</p>

        <small>
          {t(
            "Verify this item against your actual policy wording and with your insurer."
          )}
        </small>
      </article>
    ))}
  </section>
)}
      <p>
        {t(
          "Review potential discrepancies. Every flagged entry should be verified."
        )}
      </p>

      {reportIsStale && (
        <p role="alert">
          {t("The bill was edited. Update the report.")}
        </p>
      )}

      {!confirmed && (
        <p role="alert">
          {t("Review and confirm your bill before running the check.")}{" "}
          <button type="button" onClick={() => navigate("/review")}>
            {t("Review Your Bill")}
          </button>
        </p>
      )}

      <button type="button" onClick={runAudit} disabled={loading || !confirmed}>
        {t(
          loading
            ? "Checking your bill..."
            : report
              ? "Update Report"
              : "Run Bill Check"
        )}
      </button>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {t(error)}
        </p>
      )}

      {report && !reportIsStale && (
        <>
          <section className="summary">
            <p>{ui.patient_confirmation}</p>

            <h3>{t("Calculation differences")}</h3>
            <p>{money(summary.calc_total)}</p>

            <h3>{t("Entries to review")}</h3>
            <p>{money(summary.clarify_total)}</p>

            <small>
              {t("Upper bounds, not money you will definitely recover.")}
            </small>
          </section>

          <p>
            {t("Flags found")}: {report.flags.length}
          </p>

          {report.flags.length === 0 && <p>{ui.no_flags}</p>}

          {report.flags.map((flag, index) => (
            <section className="summary" key={flag.id}>
              <p>
                <strong>
                  {index + 1}.{" "}
                  {flag.kind === "calc" ? ui.calculation_difference : ui.worth_reviewing}
                </strong>
              </p>

              <p>{flag.message}</p>

              {flag.calculation.map((line) => (
                <p key={line}>{line}</p>
              ))}

              <p>
                {t("Amount to review")}: {money(flag.review_amount)}
              </p>

              {flag.related_flag_ids.length > 0 && (
                <p>
                  {t("Linked with")}: #{flag.related_flag_ids.map(numberOf).join(", #")}
                </p>
              )}

              <FlagQuestions flag={flag} lang={lang} />

              {[
                ["checked", ui.checked_against_bill],
                ["include", ui.include_in_letter],
              ].map(([key, label]) => (
                <label key={key} style={{ display: "block" }}>
                  <input
                    type="checkbox"
                    checked={choice(flag.id)[key]}
                    onChange={(e) => setChoice(flag.id, key, e.target.checked)}
                  />{" "}
                  {label}
                </label>
              ))}
            </section>
          ))}

          <p>
            {t(
              "BillSaathi does not decide whether a charge is wrong or what you owe. Some flagged items may be legitimate."
            )}
          </p>

          <button type="button" onClick={listen}>
            {t("Listen")}
          </button>{" "}

          <button
            type="button"
            onClick={() => {
              if ("speechSynthesis" in window) {
                window.speechSynthesis.cancel();
              }
            }}
          >
            {t("Stop voice")}
          </button>{" "}

          <button
            type="button"
            disabled={!report.flags.some((flag) => choice(flag.id).include)}
            onClick={() => navigate("/letter")}
          >
            {t("Prepare Clarification Letter")}
          </button>
        </>
      )}
    </main>
  );
}

export default Report;