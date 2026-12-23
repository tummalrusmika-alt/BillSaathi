
import { useState } from "react";
import { useNavigate } from "react-router-dom";

function money(value) {
  const amount = Number(value ?? 0);
  return `Rs. ${amount.toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function Report({
  bill,
  report,
  reportIsStale,
  onAuditComplete,
  billEditVersion,
}) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const runAudit = async () => {
    if (!bill) {
      setError("No bill is available. Please upload a bill first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bill, lang: "en" }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          data?.error?.message_key ||
          data?.detail ||
          "The audit could not be completed."
        );
      }

      if (!data.bill_hash || !Array.isArray(data.flags)) {
        throw new Error("The audit response is incomplete.");
      }

      onAuditComplete(data);
    } catch (err) {
      setError(err.message || "Audit failed.");
    } finally {
      setLoading(false);
    }
  };

  if (!bill) {
    return (
      <main className="page">
        <h1>Bill Analysis Report</h1>
        <p>No bill is available. Please upload your bill first.</p>
        <button onClick={() => navigate("/")}>Upload Bill</button>
      </main>
    );
  }

  const flags = report?.flags || [];
  const summary = report?.summary || {};

  return (
    <main className="page">
      <h1>Bill Analysis Report</h1>
      <p>
        Review potential discrepancies found by the eight fixed checks.
        Every flagged entry should be verified.
      </p>

      {reportIsStale && (
        <section role="alert">
          <h3>Report out of date</h3>
          <p>
            The bill was edited after the last audit. The previous results
            are not current. Update the report before using its results.
          </p>
        </section>
      )}

      <button onClick={runAudit} disabled={loading}>
        {loading
          ? "Checking your bill..."
          : report
            ? "Update Report"
            : "Run Bill Check"}
      </button>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {error}
        </p>
      )}

      {report && !reportIsStale && (
        <>
          <section className="summary">
            <h3>Calculation differences</h3>
            <p>{money(summary.calc_total)}</p>
            <p>
              Amounts that do not add up as printed. Some may overlap.
            </p>
            <small>
              This is an upper bound, not money you will definitely recover.
            </small>

            <h3>Entries to review</h3>
            <p>{money(summary.clarify_total)}</p>
            <p>
              Entries that may need clarification. Some may be legitimate.
            </p>
            <small>
              This is an upper bound, not money you will definitely recover.
            </small>
          </section>

          <p>
            Items checked: {summary.items_checked ?? bill.items.length}
          </p>
          <p>Flags found: {summary.flag_count ?? flags.length}</p>
          <p>Rules version: {report.rules_version || "Not provided"}</p>

          <h3>Potential discrepancies</h3>

          {flags.length === 0 ? (
            <p>
              No potential discrepancies were found by these checks.
              This does not guarantee that the bill is correct.
            </p>
          ) : (
            flags.map((flag) => (
              <article
                key={flag.id}
                style={{
                  border: "1px solid #ddd",
                  borderRadius: "8px",
                  padding: "14px",
                  marginBottom: "12px",
                }}
              >
                <h4>
                  {flag.id} — {flag.check}
                </h4>

                <p>{flag.message}</p>

                <p>
                  Type: {flag.kind === "calc" ? "Calculation" : "Clarification"}
                </p>

                <p>
                  Amount to review: {money(flag.review_amount)}
                </p>

                {flag.calculation?.length > 0 && (
                  <ul>
                    {flag.calculation.map((line, index) => (
                      <li key={index}>{line}</li>
                    ))}
                  </ul>
                )}

                {flag.related_flag_ids?.length > 0 && (
                  <p>
                    Related checks: {flag.related_flag_ids.join(", ")}
                  </p>
                )}
              </article>
            ))
          )}

          <section>
            <h3>Important limitations</h3>
            <p>
              BillSaathi checks a bill you have confirmed against 8 fixed
              rules and shows potential discrepancies for you to verify.
              It does not decide whether a charge is wrong, whether a
              hospital acted intentionally, or what you owe. Some flagged
              items may be legitimate. It does not replace advice from a
              billing professional, your insurer or a doctor. Our test
              results are on synthetic bills only.
            </p>
          </section>

          <button onClick={() => navigate("/letter")}>
            Prepare Clarification Letter
          </button>
        </>
      )}

      <p>Bill edit version: {billEditVersion}</p>
    </main>
  );
}

export default Report;
