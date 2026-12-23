
import { useLang } from "../services/i18n";
import { useState } from "react";
import { useNavigate } from "react-router-dom";

const MAX_SIZE = 10 * 1024 * 1024;

const ALLOWED_TYPES = [
  "application/pdf",
  "image/jpeg",
  "image/png",
];

async function postExtract(file) {
  const form = new FormData();
  form.append("file", file);

  const response = await fetch("/api/extract", {
    method: "POST",
    body: form,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data?.error?.message_key ||
      (typeof data?.detail === "string"
        ? data.detail
        : "Could not read the bill. Please try again.")
    );
  }

  if (!data.bill || !Array.isArray(data.bill.items)) {
    throw new Error("The extraction response is incomplete.");
  }

  return data;
}

function Upload({ onExtracted }) {
  const { t } = useLang();
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const validateFile = (selectedFile) => {
   if (!selectedFile) return "Please select your hospital bill first.";
console.log("Selected file:", selectedFile.name, selectedFile.type, selectedFile.size);

    const extension = selectedFile.name.split(".").pop()?.toLowerCase();
    const validExtension = ["pdf", "jpg", "jpeg", "png"].includes(extension);

    if (
      !ALLOWED_TYPES.includes(selectedFile.type) ||
      !validExtension
    ) {
      return "errors.unsupported_file_type";
    }

    if (selectedFile.size > MAX_SIZE) {
      return "errors.file_too_large";
    }

    if (selectedFile.size === 0) {
      return "The selected file is empty.";
    }

    return "";
  };

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0] || null;
    setFile(selectedFile);
    setError(selectedFile ? validateFile(selectedFile) : "");
  };

  const handleUpload = async (selectedFile = file) => {
    const validationError = validateFile(selectedFile);

    if (validationError) {
      setError(validationError);
      return;
    }

    setError("");
    setLoading(true);

    try {
      const data = await postExtract(selectedFile);
      onExtracted(data);
      navigate("/review");
    } catch (err) {
      setError(err.message || "Upload failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleSampleUpload = async (samplePath, sampleName) => {
    setError("");
    setLoading(true);

    try {
      const response = await fetch(samplePath);

      if (!response.ok) {
        throw new Error("Could not load the sample PDF. Please try again.");
      }

      const blob = await response.blob();

      const sampleFile = new File(
        [blob],
        sampleName,
        { type: "application/pdf" }
      );

      const validationError = validateFile(sampleFile);

      if (validationError) {
        throw new Error(validationError);
      }

      setFile(sampleFile);

      const data = await postExtract(sampleFile);

      onExtracted(data);
      navigate("/review");
    } catch (err) {
      setError(err.message || "Sample upload failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="page">
      <h1>{t("Welcome to BillSaathi")}</h1>

      <p>{t("Understand your hospital bill with confidence.")}</p>

      <section className="upload-box">
        <h3>{t("Upload Hospital Bill")}</h3>

        <input
          type="file"
          accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
          disabled={loading}
          onChange={handleFileChange}
        />

        <p>{t("Supported formats: PDF, JPG and PNG.")}</p>
        <p>{t("Maximum size: 10 MB. Maximum pages: 10.")}</p>

        {file && (
          <p>
            {t("Selected file")}: {file.name}
          </p>
        )}

        <button
          type="button"
          onClick={() => handleUpload()}
          disabled={loading || !file || Boolean(error)}
        >
          {t(loading ? "Reading your bill..." : "Upload Bill")}
        </button>

        <div style={{ marginTop: "24px" }}>
          <h3>{t("Want to try BillSaathi first?")}</h3>
          <p>{t("Use a fictional sample hospital bill to explore the features.")}</p>

          <button
            type="button"
            disabled={loading}
            onClick={() =>
              handleSampleUpload(
                "/samples/clean-demo.pdf",
                "clean-demo.pdf"
              )
            }
          >
            {loading ? "Please wait..." : "Try Clean Sample"}
          </button>

          <button
            type="button"
            disabled={loading}
            onClick={() =>
              handleSampleUpload(
                "/samples/discrepancy-demo.pdf",
                "discrepancy-demo.pdf"
              )
            }
            style={{ marginLeft: "10px" }}
          >
            {loading ? "Please wait..." : "Try Discrepancy Sample"}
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
