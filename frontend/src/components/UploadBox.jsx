import { useLang } from "../services/i18n";
import { useState } from "react";

const MAX_SIZE = 10 * 1024 * 1024;

const ALLOWED_TYPES = [
  "application/pdf",
  "image/jpeg",
  "image/png",
];

function UploadBox({ onFileSelect, disabled = false }) {
  const { t } = useLang();
  const [error, setError] = useState("");

  const handleChange = (event) => {
    const file = event.target.files?.[0] || null;

    setError("");

    if (!file) {
      onFileSelect?.(null);
      return;
    }

    const extension = file.name.split(".").pop()?.toLowerCase();
    const validExtension = ["pdf", "jpg", "jpeg", "png"].includes(extension);

    if (!ALLOWED_TYPES.includes(file.type) || !validExtension) {
      setError("errors.unsupported_file_type");
      onFileSelect?.(null);
      event.target.value = "";
      return;
    }

    if (file.size > MAX_SIZE) {
      setError("errors.file_too_large");
      onFileSelect?.(null);
      event.target.value = "";
      return;
    }

    if (file.size === 0) {
      setError("The selected file is empty.");
      onFileSelect?.(null);
      event.target.value = "";
      return;
    }

    onFileSelect?.(file);
  };

  return (
    <div className="upload-box">
      <h2>{t("Upload Hospital Bill")}</h2>

      <p>{t("Select your hospital bill in PDF or image format.")}</p>

      <input
        type="file"
        accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
        disabled={disabled}
        onChange={handleChange}
      />

      <p>{t("Supported formats: PDF, JPG and PNG.")}</p>
      <p>{t("Maximum size: 10 MB. Maximum pages: 10.")}</p>

      {error && (
        <p role="alert" style={{ color: "#b45309" }}>
          {t(error)}
        </p>
      )}
    </div>
  );
}

export default UploadBox;