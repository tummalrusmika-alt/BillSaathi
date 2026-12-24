import { useState } from "react";
import { useLang } from "../services/i18n";
import { postJson } from "../services/api";

const languageNames = { en: "English", te: "తెలుగు", hi: "हिन्दी" };

function Letter({ bill, report, choices }) {
  const { t, lang } = useLang();
  const [patient, setPatient] = useState("");
  const [letter, setLetter] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const included = report.flags.filter(
    (flag) => choices[flag.id]?.include !== false
  );

  const checkedFlagIds = included
    .filter((flag) => choices[flag.id]?.checked === true)
    .map((flag) => flag.id);

  const generateLetter = async () => {
    if (!patient.trim()) {
      setError("Please enter the patient's name.");
      return;
    }

    if (included.length === 0) {
      setError("Please select at least one item to ask about.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const data = await postJson("/api/letter", {
        bill,
        lang,
        bill_hash: report.bill_hash,
        flag_ids: included.map((flag) => flag.id),
        checked_flag_ids: checkedFlagIds,
        patient: { name: patient.trim() },
      });

      setLetter({
        lang,
        entries: [
          ...(data.local ? [[lang, data.local]] : []),
          ["en", data.en],
        ],
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const visibleLetter = letter?.lang === lang ? letter.entries : null;

  return (
    <main className="page">
      <h1>{t("Request for Bill Clarification")}</h1>

      <p>
        {t(
          "Select the entries you want the hospital to explain. These are potential discrepancies and should be verified."
        )}
      </p>

      <label className="patient-name-label">{t("Patient name")}</label>

      <input
        type="text"
        value={patient}
        onChange={(e) => {
          setPatient(e.target.value);
          setLetter(null);
        }}
      />

      <h3>{t("Items to include")}</h3>

      <ul>
        {included.map((flag) => (
          <li key={flag.id}>{flag.message}</li>
        ))}
      </ul>

      <button type="button" onClick={generateLetter} disabled={loading}>
        {t(loading ? "Generating letter..." : "Generate Letter")}
      </button>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {t(error)}
        </p>
      )}

      {visibleLetter && (
        <>
          <section className="letter-print">
            {visibleLetter.map(([code, text], index) => {
              const article = (
                <article lang={code}>
                  <h3>
                    {t("Letter Preview")} ({languageNames[code]})
                  </h3>
                  <pre
                    style={{
                      whiteSpace: "pre-wrap",
                      fontFamily: "inherit",
                      lineHeight: 1.7,
                      overflowWrap: "anywhere",
                    }}
                  >
                    {text}
                  </pre>
                </article>
              );

              // The selected language shows first; the English copy opens on request.
              return index === 0 ? (
                <div key={code}>{article}</div>
              ) : (
                <details key={code}>
                  <summary>{t("English copy for the hospital")}</summary>
                  {article}
                </details>
              );
            })}
          </section>

          <button type="button" onClick={() => window.print()}>
            {t("Save as PDF")}
          </button>
        </>
      )}
    </main>
  );
}

export default Letter;