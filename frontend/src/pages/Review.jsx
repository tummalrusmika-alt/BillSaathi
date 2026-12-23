import { useLang } from "../services/i18n";
import { useState } from "react";
import { useNavigate } from "react-router-dom";

const categories = [
  "Room",
  "Pharmacy",
  "Lab",
  "Procedure",
  "Consultation",
  "Consumables",
  "Other",
];

const inputStyle = {
  width: "100%",
  minWidth: "85px",
  padding: "9px",
  border: "1px solid #ccc",
  borderRadius: "5px",
  boxSizing: "border-box",
};

function Review({ bill, warnings = [], onBillChange }) {
  const { t } = useLang();
  const [error, setError] = useState("");
  const navigate = useNavigate();

  if (!bill) {
    return <main className="page">{t("No bill available. Please upload again.")}</main>;
  }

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
      id: `i${bill.items.length + 1}`,
      category: null,
      description: "",
      date: null,
      qty: null,
      unit_rate: null,
      amount: null,
      confidence: 0,
    };

    onBillChange({
      ...bill,
      items: [...bill.items, newItem],
    });
  };

  const removeItem = (index) => {
    const updatedItems = bill.items
      .filter((_, i) => i !== index)
      .map((item, i) => ({ ...item, id: `i${i + 1}` }));

    onBillChange({ ...bill, items: updatedItems });
  };

  const moneyFields = ["subtotal", "discount", "tax", "grand_total", "advance", "balance"];

  const handleConfirm = () => {
    if (!bill.items.length) {
      setError(t("Please add at least one bill item."));
      return;
    }

    const invalidItem = bill.items.some(
      (item) => !item.description?.trim()
    );

    if (invalidItem) {
      setError(t("Please enter a description for every bill item."));
      return;
    }

    setError("");
    const two = (v) => (v === null || v === undefined || v === "" ? null : Number(v).toFixed(2));
    const clean = { ...bill, items: bill.items.map((i) => ({ ...i, unit_rate: two(i.unit_rate), amount: two(i.amount) })) };
    moneyFields.forEach((f) => { clean[f] = two(bill[f]); });
    onBillChange(clean);
    navigate("/report");
  };

  

  return (
    <main className="page">
      <h1>{t("Review Your Bill")}</h1>
      <p>
        {t("Check the extracted details carefully and correct anything incorrect before running the audit.")}
      </p>

      {warnings.length > 0 && (
        <section>
          <h3>{t("Extraction warnings")}</h3>
          <ul>
            {warnings.map((warning, index) => (
              <li key={`${warning.code}-${index}`}>
                {warning.code}
                {warning.field ? ` — ${warning.field}` : ""}
              </li>
            ))}
          </ul>
        </section>
      )}

      <section>
        <h3>{t("Bill details")}</h3>

        <label>{t("Hospital")}</label>
        <input
          style={inputStyle}
          value={bill.hospital || ""}
          onChange={(e) => updateField("hospital", e.target.value || null)}
        />

        <label>{t("Bill number")}</label>
        <input
          style={inputStyle}
          value={bill.bill_no || ""}
          onChange={(e) => updateField("bill_no", e.target.value || null)}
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
              minWidth: "1050px",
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
                  <th
                    key={t(heading)}
                    style={{
                      padding: "12px 8px",
                      border: "1px solid #ddd",
                      textAlign: "left",
                      whiteSpace: "nowrap",
                    }}
                  >
                    {heading}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {bill.items.map((item, index) => (
                <tr key={item.id || index}>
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
                        updateItem(index, "category", e.target.value || null)
                      }
                    >
                      <option value="">{t("Unknown")}</option>
                      {categories.map((category) => (
                        <option key={category} value={category}>
                          {t(category)} </option>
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
                      style={{ ...inputStyle, minWidth: "65px" }}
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
                      style={inputStyle}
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
                      style={inputStyle}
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
                    {typeof item.confidence === "number"
                      ? `${Math.round(item.confidence * 100)}%`
                      : "N/A"}
                    {typeof item.confidence === "number" &&
                      item.confidence <= 0.6 && (
                        <span style={{ color: "#b45309", display: "block" }}>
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
              style={inputStyle}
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

const cellStyle = {
  padding: "8px",
  border: "1px solid #ddd",
  verticalAlign: "middle",
};

export default Review;