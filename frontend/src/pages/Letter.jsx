import { useEffect, useState } from "react";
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

  useEffect(() => {
    // A letter in the previous language must not stay on screen.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setLetter(null);
  }, [lang]);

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
        patient: { name: patient.trim() },
      });

      // English copy for the hospital, plus the patient's own language.
      setLetter([...(data.local ? [[lang, data.local]] : []), ["en", data.en]]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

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

      {letter && (
        <>
          <section className="letter-print">
            {letter.map(([code, text]) => (
              <article key={code} lang={code}>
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
            ))}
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