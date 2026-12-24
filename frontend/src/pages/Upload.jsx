import { useLang } from "../services/i18n";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api";

const MAX_SIZE = 10 * 1024 * 1024;

const ALLOWED_TYPES = [
  "application/pdf",
  "image/jpeg",
  "image/png",
];

const EMPTY_BILL = {
  hospital: null,
  bill_no: null,
  admission_date: null,
  discharge_date: null,
  items: [],
  subtotal: null,
  discount: null,
  tax: null,
  grand_total: null,
  advance: null,
  balance: null,
};

function Upload({ onExtracted }) {
  const { t } = useLang();
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const validateFile = (selectedFile) => {
    if (!selectedFile) return "Please select your hospital bill first.";

    const extension = selectedFile.name.split(".").pop()?.toLowerCase();

    if (
      !ALLOWED_TYPES.includes(selectedFile.type) ||
      !["pdf", "jpg", "jpeg", "png"].includes(extension)
    ) {
      return "errors.unsupported_file_type";
    }

    if (selectedFile.size > MAX_SIZE) return "errors.file_too_large";
    if (selectedFile.size === 0) return "The selected file is empty.";

    return "";
  };

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0] || null;
    setFile(selectedFile);
    setError(selectedFile ? validateFile(selectedFile) : "");
  };

  const open = (data) => {
    onExtracted(data);
    navigate("/review");
  };

  const run = async (task) => {
    setError("");
    setLoading(true);

    try {
      open(await task());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = () =>
    run(() => {
      const form = new FormData();
      form.append("file", file);
      return api("/api/extract", { method: "POST", body: form });
    });

  const openSample = (name) =>
  run(async () => {
    const response = await fetch(`/samples/${name}.json`);

    if (!response.ok) {
      throw new Error("Could not load the sample bill. Please try again.");
    }

    return {
      bill: await response.json(),
      warnings: [],
    };
  });

  return (
    <main className="page">
      <h1>{t("Welcome to BillSaathi")}</h1>

      <p>{t("Understand your hospital bill with confidence.")}</p>

      <section className="upload-box">
        <h3>{t("Upload Hospital Bill")}</h3>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "16px", alignItems: "stretch" }}>
          <div style={{ flex: "2 1 300px", minWidth: 0, display: "grid" }}>
            <input
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
              disabled={loading}
              onChange={handleFileChange}
            />
          </div>

          <aside
            style={{
              flex: "1 1 200px",
              background: "#fff7e6",
              borderLeft: "5px solid #f0a000",
              borderRadius: "10px",
              padding: "12px 14px",
            }}
          >
            <strong>{t("Did you know?")}</strong>
            <p style={{ margin: "6px 0" }}>
              {t("Only 28% said their hospital bill listed every charge.")}
            </p>
            <small>
              <a
                href="https://www.outlookmoney.com/news/hospital-bills-still-lack-itemised-charges-83-per-cent-want-standard-made-mandatory"
                target="_blank"
                rel="noreferrer"
              >
                LocalCircles survey, 2026
              </a>
            </small>
          </aside>
        </div>

        <p>{t("Supported formats: PDF, JPG and PNG.")}</p>
        <p>{t("Maximum size: 10 MB. Maximum pages: 10.")}</p>

        {file && (
          <p>
            {t("Selected file")}: {file.name}
          </p>
        )}

        <button
          type="button"
          onClick={handleUpload}
          disabled={loading || !file || Boolean(error)}
        >
          {t(loading ? "Reading your bill..." : "Upload Bill")}
        </button>

        <div style={{ marginTop: "24px" }}>
          <h3>{t("Want to try BillSaathi first?")}</h3>
          <p>{t("Use a fictional sample hospital bill to explore the features.")}</p>

          <p>{t("Sample bills use saved values, so they work without the AI service.")}</p>

          {[
            ["clean-demo", "Try Clean Sample"],
            ["discrepancy-demo", "Try Discrepancy Sample"],
          ].map(([name, label]) => (
            <p key={name}>
              <button type="button" disabled={loading} onClick={() => openSample(name)}>
                {t(loading ? "Please wait..." : label)}
              </button>{" "}
              <a href={`/samples/${name}.pdf`} target="_blank" rel="noreferrer">
                {t("View PDF")}
              </a>
            </p>
          ))}

          <button
            type="button"
            disabled={loading}
            onClick={() => open({ bill: EMPTY_BILL, warnings: [] })}
          >
            {t("Enter the bill myself")}
          </button>
        </div>

        {error && (
          <p role="alert" style={{ color: "#b45309" }}>
            {t(error)}
          </p>
        )}

        <p>
          {t("Your bill is sent to Google's Gemini service for extraction. Please review the extracted details before continuing.")}
        </p>
      </section>
    </main>
  );
}

export default Upload;