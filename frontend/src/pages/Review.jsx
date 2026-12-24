import { useLang } from "../services/i18n";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { readCheck } from "../services/readCheck";

const categories = [
  "Room",
  "Pharmacy",
  "Lab",
  "Procedure",
  "Consultation",
  "Consumables",
  "Other",
];

const moneyFields = [
  "subtotal",
  "discount",
  "tax",
  "grand_total",
  "advance",
  "balance",
];

const inputStyle = {
  width: "100%",
  minWidth: "85px",
  padding: "9px",
  border: "1px solid #ccc",
  borderRadius: "5px",
  boxSizing: "border-box",
};

function Review({ bill, warnings = [], onBillChange, onConfirm }) {
  const { t } = useLang();
  const [error, setError] = useState("");
  const navigate = useNavigate();

  if (!bill) {
    return (
      <main className="page">
        {t("No bill available. Please upload again.")}
      </main>
    );
  }

  const hints = readCheck(bill);

  const updateField = (field, value) => {
    onBillChange({ ...bill, [field]: value });
  };

  const updateItem = (index, field, value) => {
    const updatedItems = bill.items.map((item, i) =>
      i === index ? { ...item, [field]: value } : item
    );

    onBillChange({ ...bill, items: updatedItems });
  };

  const addItem = () => {
    const newItem = {
      id: `manual-${Date.now()}`,
      category: null,
      description: "",
      date: null,
      qty: null,
      unit_rate: null,
      amount: null,
      confidence: 1,
    };

    onBillChange({
      ...bill,
      items: [...bill.items, newItem],
    });
  };

  const removeItem = (index) => {
    const updatedItems = bill.items.filter((_, i) => i !== index);
    onBillChange({ ...bill, items: updatedItems });
  };

  const handleConfirm = () => {
    if (!Array.isArray(bill.items) || bill.items.length === 0) {
      setError(t("Please add at least one bill item."));
      return;
    }

    if (bill.items.some((item) => !item.description?.trim())) {
      setError(t("Please enter a description for every bill item."));
      return;
    }

    const hasInvalidNumber = bill.items.some((item) =>
      ["qty", "unit_rate", "amount"].some((field) => {
        const value = item[field];
        return value !== null && value !== "" &&
          (!Number.isFinite(Number(value)) || Number(value) < 0);
      })
    );

    if (hasInvalidNumber) {
      setError(t("Please check the bill values."));
      return;
    }

    if (bill.items.every((item) => item.amount === null || item.amount === "")) {
      setError(t("Please enter at least one amount."));
      return;
    }

    const clean = {
      ...bill,
      items: bill.items.map((item) => ({
        ...item,
        qty: item.qty === "" || item.qty == null ? null : Number(item.qty),
        unit_rate:
          item.unit_rate === "" || item.unit_rate == null
            ? null
            : Number(item.unit_rate).toFixed(2),
        amount:
          item.amount === "" || item.amount == null
            ? null
            : Number(item.amount).toFixed(2),
      })),
    };

    moneyFields.forEach((field) => {
      const value = bill[field];

      clean[field] =
        value === "" || value == null
          ? null
          : Number.isFinite(Number(value))
            ? Number(value).toFixed(2)
            : null;
    });

    setError("");
    onConfirm(clean);
    navigate("/report");
  };

  return (
    <main className="page review">
      <h1>{t("Review Your Bill")}</h1>

      <p>{t("Check the extracted details carefully and correct anything incorrect before running the audit.")}</p>

      {warnings.length > 0 && (
        <section>
          <h3>{t("Extraction warnings")}</h3>
          <p>{t("Some values could not be read. Check them against your bill.")}</p>
          <ul>
            {warnings.map((warning, index) => (
              <li key={`${warning.code}-${index}`}>
                {[
                  bill.items.find((item) => item.id === warning.item_id)?.description,
                  warning.field && t(warning.field),
                ]
                  .filter(Boolean)
                  .filter((value, i, all) => all.indexOf(value) === i)
                  .join(": ")}
              </li>
            ))}
          </ul>
        </section>
      )}

      {hints.count > 0 && (
        <p role="status" style={noticeStyle}>
          {t("The highlighted values do not add up. Compare them with your paper bill. Change a value only if your bill shows something different.")}
        </p>
      )}

      <section>
        <h3>{t("Bill details")}</h3>

        <label>{t("Hospital")}</label>
        <input
          style={inputStyle}
          value={bill.hospital || ""}
          onChange={(e) =>
            updateField("hospital", e.target.value || null)
          }
        />

        <label>{t("Bill number")}</label>
        <input
          style={inputStyle}
          value={bill.bill_no || ""}
          onChange={(e) =>
            updateField("bill_no", e.target.value || null)
          }
        />

        <label>{t("Admission date")}</label>
        <input
          style={inputStyle}
          type="date"
          value={bill.admission_date || ""}
          onChange={(e) =>
            updateField("admission_date", e.target.value || null)
          }
        />

        <label>{t("Discharge date")}</label>
        <input
          style={inputStyle}
          type="date"
          value={bill.discharge_date || ""}
          onChange={(e) =>
            updateField("discharge_date", e.target.value || null)
          }
        />
      </section>

      <section>
        <h3>{t("Bill items")}</h3>

        <div style={{ overflowX: "auto", width: "100%" }}>
          <table
            style={{
              width: "100%",
              minWidth: "900px",
              borderCollapse: "collapse",
              fontSize: "14px",
            }}
          >
            <thead>
              <tr style={{ background: "#f3f4f6" }}>
                {[
                  "S.No.",
                  "Description",
                  "Category",
                  "Date",
                  "Qty",
                  "Rate (Rs.)",
                  "Amount (Rs.)",
                  "Confidence",
                  "Action",
                ].map((heading) => (
                  <th key={heading} style={cellStyle}>
                    {t(heading)}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {bill.items.map((item, index) => (
                <tr
                  key={item.id || index}
                  style={
                    !item.id.startsWith("manual-") && item.confidence <= 0.6
                      ? { background: "#fff7e6" }
                      : undefined
                  }
                >
                  <td style={cellStyle}>{index + 1}</td>

                  <td style={cellStyle}>
                    <input
                      style={{ ...inputStyle, minWidth: "160px" }}
                      value={item.description || ""}
                      onChange={(e) =>
                        updateItem(index, "description", e.target.value)
                      }
                    />
                  </td>

                  <td style={cellStyle}>
                    <select
                      style={inputStyle}
                      value={item.category || ""}
                      onChange={(e) =>
                        updateItem(
                          index,
                          "category",
                          e.target.value || null
                        )
                      }
                    >
                      <option value="">{t("Unknown")}</option>
                      {categories.map((category) => (
                        <option key={category} value={category}>
                          {t(category)}
                        </option>
                      ))}
                    </select>
                  </td>

                  <td style={cellStyle}>
                    <input
                      style={inputStyle}
                      type="date"
                      value={item.date || ""}
                      onChange={(e) =>
                        updateItem(index, "date", e.target.value || null)
                      }
                    />
                  </td>

                  <td style={cellStyle}>
                    <input
                      style={{ ...inputStyle, minWidth: "65px", ...(hints.items[item.id] && hintStyle) }}
                      aria-invalid={Boolean(hints.items[item.id])}
                      type="number"
                      min="0"
                      step="any"
                      value={item.qty ?? ""}
                      onChange={(e) =>
                        updateItem(
                          index,
                          "qty",
                          e.target.value === "" ? null : e.target.value
                        )
                      }
                    />
                  </td>

                  <td style={cellStyle}>
                    <input
                      style={{ ...inputStyle, ...(hints.items[item.id] && hintStyle) }}
                      aria-invalid={Boolean(hints.items[item.id])}
                      type="number"
                      min="0"
                      step="0.01"
                      value={item.unit_rate ?? ""}
                      onChange={(e) =>
                        updateItem(
                          index,
                          "unit_rate",
                          e.target.value === "" ? null : e.target.value
                        )
                      }
                    />
                  </td>

                  <td style={cellStyle}>
                    <input
                      style={{ ...inputStyle, ...(hints.items[item.id] && hintStyle) }}
                      aria-invalid={Boolean(hints.items[item.id])}
                      type="number"
                      min="0"
                      step="0.01"
                      value={item.amount ?? ""}
                      onChange={(e) =>
                        updateItem(
                          index,
                          "amount",
                          e.target.value === "" ? null : e.target.value
                        )
                      }
                    />
                  </td>

                  <td style={cellStyle}>
                    {item.id.startsWith("manual-")
                      ? t("Typed by you")
                      : `${Math.round(item.confidence * 100)}%`}

                    {!item.id.startsWith("manual-") &&
                      item.confidence <= 0.6 && (
                        <span
                          style={{
                            color: "#b45309",
                            display: "block",
                          }}
                        >
                          {t("Check this")}
                        </span>
                      )}
                  </td>

                  <td style={cellStyle}>
                    <button
                      type="button"
                      onClick={() => removeItem(index)}
                    >
                      {t("Remove")}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <button
          type="button"
          onClick={addItem}
          style={{ marginTop: "15px" }}
        >
          {t("+ Add Item")}
        </button>
      </section>

      <section>
        <h3>{t("Bill totals")}</h3>

        {moneyFields.map((field) => (
          <div key={field} style={{ marginBottom: "12px" }}>
            <label style={{ textTransform: "capitalize" }}>
              {t(field)}
            </label>

            <input
              style={{ ...inputStyle, ...(hints.totals.has(field) && hintStyle) }}
              aria-invalid={hints.totals.has(field)}
              type="number"
              min="0"
              step="0.01"
              value={bill[field] ?? ""}
              onChange={(e) =>
                updateField(
                  field,
                  e.target.value === "" ? null : e.target.value
                )
              }
            />
          </div>
        ))}
      </section>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {t(error)}
        </p>
      )}

      <button type="button" onClick={handleConfirm}>
        {t("Confirm Bill and Check")}
      </button>
    </main>
  );
}

const hintStyle = { border: "2px solid #b45309", background: "#fff7e6" };

const noticeStyle = {
  borderLeft: "5px solid #b45309",
  background: "#fff7e6",
  color: "#1f2937",
  padding: "12px 14px",
};

const cellStyle = {
  padding: "8px",
  border: "1px solid #ddd",
  verticalAlign: "middle",
  textAlign: "left",
  whiteSpace: "nowrap",
};

export default Review;