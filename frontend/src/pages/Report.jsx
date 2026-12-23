import { useLang } from "../services/i18n";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

const money = (value) =>
  `Rs. ${Number(value ?? 0).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;

function Report({ bill, report, reportIsStale, onAuditComplete }) {
  const { t, lang } = useLang();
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

  const describe = (flag) => {
    const ids =
      flag.check === "C2" || flag.check === "C3"
        ? []
        : flag.item_ids || [];

    const names = [
      ...new Set(
        ids
          .map((id) =>
            bill?.items?.find((item) => item.id === id)?.description
          )
          .filter(Boolean)
      ),
    ];

    return `${names.length ? names.join(", ") + ": " : ""}${t(
      flag.check
    )}. ${t("Potential discrepancy, please verify.")}`;
  };

  const translateLine = (line) => {
    const [label, ...rest] = line.split(" = ");

    if (rest.length) {
      return `${t(label)} = ${rest.join(" = ")}`;
    }

    return lang === "en" ? line : "";
  };

  const runAudit = async () => {
    if (!bill) {
      setError(t("No bill available. Please upload again."));
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/audit", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ bill, lang }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok || !Array.isArray(data.flags)) {
        throw new Error(
          data?.error?.message_key || "errors.audit_failed"
        );
      }

      onAuditComplete(data);
    } catch (err) {
      setError(err.message || "errors.audit_failed");
    } finally {
      setLoading(false);
    }
  };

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
      ...(report.flags || []).map(describe),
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

      <button type="button" onClick={runAudit} disabled={loading}>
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

          {report.flags.map((flag) => (
            <section className="summary" key={flag.id}>
              <p>{describe(flag)}</p>

              <p>
                {t("Amount to review")}: {money(flag.review_amount)}
              </p>

              {(flag.calculation || []).map((line, index) => (
                <p key={`${flag.id}-${index}`}>
                  {translateLine(line)}
                </p>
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