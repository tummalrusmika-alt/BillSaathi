
import { useState } from "react";
import { useNavigate } from "react-router-dom";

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
      data?.detail ||
      "Could not read the bill. Please try again."
    );
  }

  if (!data.bill || !Array.isArray(data.bill.items)) {
    throw new Error("The extraction response is incomplete.");
  }

  return data;
}

function Upload({ onExtracted }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleUpload = async () => {
    if (!file) {
      setError("Please select your hospital bill first.");
      return;
    }

    setError("");
    setLoading(true);

    try {
      const data = await postExtract(file);
      onExtracted(data);
      navigate("/review");
    } catch (err) {
      setError(err.message || "Upload failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="page">
      <h1>Welcome to BillSaathi</h1>
      <p>Understand your hospital bill with confidence.</p>

      <section className="upload-box">
        <h3>Upload Hospital Bill</h3>

        <input
          type="file"
          accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
          disabled={loading}
          onChange={(event) => {
            setFile(event.target.files?.[0] || null);
            setError("");
          }}
        />

        <p>Supported formats: PDF, JPG and PNG.</p>
        <p>Maximum size: 10 MB. Maximum pages: 10.</p>

        <button onClick={handleUpload} disabled={loading || !file}>
          {loading ? "Reading your bill..." : "Upload Bill"}
        </button>

        {file && <p>Selected file: {file.name}</p>}

        {error && (
          <p role="alert" style={{ color: "#b45309" }}>
            {error}
          </p>
        )}

        <p>
          Your bill is sent to Google's Gemini service for extraction.
          Please review the extracted details before continuing.
        </p>
      </section>
    </main>
  );
}

export default Upload;
