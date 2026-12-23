
import { useMemo, useState } from "react";

function Letter({ bill, report }) {
  const [patient, setPatient] = useState("");
  const [selectedFlags, setSelectedFlags] = useState(
    () => (report?.flags || []).map((flag) => flag.id)
  );
  const [language, setLanguage] = useState("en");
  const [letter, setLetter] = useState(null);
  const [generatedLanguage, setGeneratedLanguage] = useState(null);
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
      setError("Please enter the patient's name.");
      return;
    }

    if (!selectedFlags.length) {
      setError("Please select at least one item to ask about.");
      return;
    }

    if (!report?.bill_hash) {
      setError("The audit hash is missing. Please run the audit again.");
      return;
    }

    setLoading(true);
    setError("");
    setLetter(null);
    setGeneratedLanguage(null);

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
          lang: language,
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
          "Could not generate the letter."
        );
      }

      let generatedText = "";

      if (language === "en") {
        generatedText = data.en || "";
      } else {
        generatedText = data.local || "";
      }

      if (!generatedText) {
        throw new Error(
          `The ${language === "te" ? "Telugu" : language === "hi" ? "Hindi" : "English"} letter was not returned by the backend.`
        );
      }

      setLetter(generatedText);
      setGeneratedLanguage(language);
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
      <h1>Request for Bill Clarification</h1>

      <p>
        Select the entries you want the hospital to explain.
        These are potential discrepancies and should be verified.
      </p>

      <label>Patient name</label>
      <input
        type="text"
        value={patient}
        onChange={(e) => setPatient(e.target.value)}
        placeholder="Enter patient name"
      />

      <label>Letter language</label>
      <select
        value={language}
        onChange={(e) => {
          setLanguage(e.target.value);
          setLetter(null);
          setGeneratedLanguage(null);
          setError("");
        }}
      >
        <option value="en">English</option>
        <option value="te">Telugu</option>
        <option value="hi">Hindi</option>
      </select>

      <h3>Items to include</h3>

      {flags.length === 0 ? (
        <p>No audit flags are available.</p>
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
            {flag.id} — {flag.check}
            {" "}
            {flag.message?.en || flag.message?.text || flag.message || ""}
          </label>
        ))
      )}

      <button
        type="button"
        onClick={generateLetter}
        disabled={loading}
      >
        {loading ? "Generating letter..." : "Generate Letter"}
      </button>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {error}
        </p>
      )}

      {letter && (
        <section>
          <h3>
            Letter Preview ({languageNames[generatedLanguage]})
          </h3>

          <pre
            style={{
              whiteSpace: "pre-wrap",
              fontFamily: "inherit",
              lineHeight: 1.6,
            }}
          >
            {letter}
          </pre>

          <button type="button" onClick={() => window.print()}>
            Save as PDF
          </button>
        </section>
      )}
    </main>
  );
}

export default Letter;
