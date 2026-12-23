
import { useLang } from "../services/i18n";
import { useMemo, useState } from "react";

function Letter({ bill, report }) {
  const { t, lang } = useLang();
  const [patient, setPatient] = useState("");
  const [selectedFlags, setSelectedFlags] = useState(
    () => (report?.flags || []).map((flag) => flag.id)
  );

  const [letter, setLetter] = useState(null);
  const generatedLanguage = letter?.lang;
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const flags = report?.flags || [];

  const selectedFlagObjects = useMemo(
    () => flags.filter((flag) => selectedFlags.includes(flag.id)),
    [flags, selectedFlags]
  );

  const toggleFlag = (id) => {
    setSelectedFlags((current) =>
      current.includes(id)
        ? current.filter((item) => item !== id)
        : [...current, id]
    );
  };

  const generateLetter = async () => {
    if (!patient.trim()) {
      setError(t("Please enter the patient's name."));
      return;
    }

    if (!selectedFlags.length) {
      setError(t("Please select at least one item to ask about."));
      return;
    }

    if (!report?.bill_hash) {
      setError("The audit hash is missing. Please run the audit again.");
      return;
    }

    setLoading(true);
    setError("");
    setLetter(null);

    try {
      const response = await fetch("/api/letter", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          bill,
          bill_hash: report.bill_hash,
          flags: selectedFlagObjects,
          lang,
          patient: {
            name: patient.trim(),
          },
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (response.status === 409) {
        throw new Error(
          "The bill has changed since the audit. Please run the audit again."
        );
      }

      if (!response.ok) {
        throw new Error(
          data?.error?.message_key ||
          data?.detail ||
          t("Could not generate the letter.")
        );
      }

      let generatedText = "";

      if (lang === "en") {
        generatedText = data.en || "";
      } else {
        generatedText = data.local || "";
      }

      if (!generatedText) {
        throw new Error(
          `The ${lang === "te" ? "Telugu" : lang === "hi" ? "Hindi" : "English"} letter was not returned by the backend.`
        );
      }

      setLetter({ text: generatedText, lang });

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const languageNames = {
    en: "English",
    te: "Telugu",
    hi: "Hindi",
  };

  return (
    <main className="page">
      <h1>{t("Request for Bill Clarification")}</h1>

      <p>
        {t(
          "Select the entries you want the hospital to explain. These are potential discrepancies and should be verified."
        )}
      </p>

      {/* Patient name label - white */}
      <label
        style={{
          color: "#ffffff",
          WebkitTextFillColor: "#ffffff",
        }}
      >
        {t("Patient name")}
      </label>

      {/* Patient name input - black text on white background */}
      <input
        type="text"
        value={patient}
        onChange={(e) => setPatient(e.target.value)}
        style={{
          color: "#000000",
          WebkitTextFillColor: "#000000",
          backgroundColor: "#ffffff",
          caretColor: "#000000",
        }}
      />

      <h3>{t("Items to include")}</h3>

      {flags.length === 0 ? (
        <p>{t("No audit flags are available.")}</p>
      ) : (
        flags.map((flag) => (
          <label
            key={flag.id}
            style={{
              display: "block",
              marginBottom: "12px",
              padding: "10px",
              border: "1px solid #ddd",
              borderRadius: "8px",
            }}
          >
            <input
              type="checkbox"
              checked={selectedFlags.includes(flag.id)}
              onChange={() => toggleFlag(flag.id)}
            />

            {" "}
            {t(flag.check)}:{" "}
            {flag.item_ids
              .slice(0, 3)
              .map(
                (id) =>
                  bill.items.find((i) => i.id === id)?.description
              )
              .join(", ")}
          </label>
        ))
      )}

      <button
        type="button"
        onClick={generateLetter}
        disabled={loading}
      >
        {t(loading ? "Generating letter..." : "Generate Letter")}
      </button>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {t(error)}
        </p>
      )}

      {letter && generatedLanguage === lang && (
        <section>
          <h3>
            {t("Letter Preview")} ({languageNames[generatedLanguage]})
          </h3>

          <pre
            style={{
              whiteSpace: "pre-wrap",
              fontFamily: "inherit",
              lineHeight: 1.6,
            }}
          >
            {letter.text}
          </pre>

          <button type="button" onClick={() => window.print()}>
            {t("Save as PDF")}
          </button>
        </section>
      )}
    </main>
  );
}

export default Letter;
