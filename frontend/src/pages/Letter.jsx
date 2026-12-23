
import { useLang } from "../services/i18n";
import { useEffect, useMemo, useState } from "react";

function Letter({ bill, report }) {
  const { t, lang } = useLang();

  const [patient, setPatient] = useState("");
  const [selectedFlags, setSelectedFlags] = useState([]);
  const [letter, setLetter] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const flags = report?.flags || [];

  useEffect(() => {
    setSelectedFlags(flags.map((flag) => flag.id));
    setLetter(null);
    setError("");
  }, [report?.bill_hash]);

  useEffect(() => {
    setLetter(null);
    setError("");
  }, [lang]);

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
    setLetter(null);
  };

  const parseMoney = (value) => {
    if (value === null || value === undefined) return null;

    const number = Number(
      String(value).replace(/,/g, "").replace(/[^\d.-]/g, "")
    );

    return Number.isFinite(number) ? number : null;
  };

  const formatMoney = (value) =>
    new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);

  const buildDetailedEnglishLetter = () => {
    const itemLookup = new Map(
      (bill?.items || []).map((item) => [item.id, item])
    );

    const entries = selectedFlagObjects.map((flag, index) => {
      const items = (flag.item_ids || [])
        .map((id) => itemLookup.get(id))
        .filter(Boolean);

      const lines = [
        `${index + 1}. ${flag.check || "Bill entry"}`,
        `   Item: ${
          items.map((item) => item.description).join(", ") ||
          "Not specified"
        }`,
        `   Explanation: ${
          flag.message || "Please verify this entry."
        }`,
      ];

      if (flag.check === "C1" && items.length > 0) {
        items.forEach((item) => {
          const quantity = parseMoney(item.qty);
          const rate = parseMoney(item.unit_rate);
          const printed = parseMoney(item.amount);

          if (
            quantity !== null &&
            rate !== null &&
            printed !== null
          ) {
            const calculated = quantity * rate;
            const difference = Math.abs(printed - calculated);

            lines.push(
              `   Quantity: ${quantity}`,
              `   Unit rate: ${formatMoney(rate)}`,
              `   Calculated amount: ${formatMoney(calculated)}`,
              `   Printed amount: ${formatMoney(printed)}`,
              `   Difference: ${formatMoney(difference)}`
            );
          }
        });
      }

      const calculation = flag.calculation || [];

      if (calculation.length > 0) {
        lines.push("   Audit calculation details:");

        calculation.forEach((detail) => {
          lines.push(`   - ${detail}`);
        });
      }

      const reviewAmount =
        flag.review_amount_display || flag.review_amount;

      if (reviewAmount !== null && reviewAmount !== undefined) {
        lines.push(`   Amount to review: Rs. ${reviewAmount}`);
      }

      return lines.join("\n");
    });

    return `To
The Hospital Billing Department

Subject: Request for clarification regarding hospital bill

Dear Hospital Team,

I am requesting clarification regarding the following entries in my hospital bill.

Patient name: ${patient.trim()}
Hospital: ${bill?.hospital || "Not provided"}
Bill number: ${bill?.bill_no || "Not provided"}

Entries selected for clarification:

${entries.join("\n\n")}

Please review these entries and provide an explanation of the corresponding calculations and charges.

I understand that these are potential discrepancies identified by automated checks and that they may be legitimate. I request you to verify the entries and clarify the details.

Thank you for your time and assistance.

Sincerely,
${patient.trim()}`;
  };

  const generateLetter = async () => {
    if (!patient.trim()) {
      setError("Please enter the patient's name.");
      return;
    }

    if (!bill || !report?.bill_hash) {
      setError("Please run the audit again.");
      return;
    }

    if (selectedFlagObjects.length === 0) {
      setError("Please select at least one item to ask about.");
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
        cache: "no-store",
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
        throw new Error("Please run the audit again.");
      }

      if (!response.ok) {
        throw new Error(
          data?.error?.message_key ||
            data?.detail ||
            "Could not generate the letter."
        );
      }

      const generatedText =
        lang === "en"
          ? buildDetailedEnglishLetter()
          : data.local;

      if (!generatedText) {
        throw new Error(
          "The selected language letter was not returned by the backend."
        );
      }

      setLetter({
        text: generatedText,
        lang,
        billHash: report.bill_hash,
      });
    } catch (err) {
      setError(err.message || "Could not generate the letter.");
    } finally {
      setLoading(false);
    }
  };

  const languageNames = {
    en: "English",
    te: "తెలుగు",
    hi: "हिन्दी",
  };

  return (
    <main className="page">
      <h1>{t("Request for Bill Clarification")}</h1>

      <p>
        {t(
          "Select the entries you want the hospital to explain. These are potential discrepancies and should be verified."
        )}
      </p>

      <label className="patient-name-label">
        {t("Patient name")}
      </label>

      <input
        type="text"
        value={patient}
        onChange={(e) => setPatient(e.target.value)}
        style={{
          color: "#000",
          WebkitTextFillColor: "#000",
          backgroundColor: "#fff",
          caretColor: "#000",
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

            {(flag.item_ids || [])
              .map((id) =>
                bill?.items?.find((item) => item.id === id)?.description
              )
              .filter(Boolean)
              .join(", ")}
          </label>
        ))
      )}

      <button
        type="button"
        onClick={generateLetter}
        disabled={loading || flags.length === 0}
      >
        {t(loading ? "Generating letter..." : "Generate Letter")}
      </button>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {t(error)}
        </p>
      )}

      {letter &&
        letter.lang === lang &&
        letter.billHash === report?.bill_hash && (
          <section>
            <h3>
              {t("Letter Preview")} ({languageNames[letter.lang]})
            </h3>

            <pre
              style={{
                whiteSpace: "pre-wrap",
                fontFamily: "inherit",
                lineHeight: 1.7,
                overflowWrap: "anywhere",
              }}
            >
              {letter.text}
            </pre>

            <button
              type="button"
              onClick={() => window.print()}
            >
              {t("Save as PDF")}
            </button>
          </section>
        )}
    </main>
  );
}

export default Letter;
