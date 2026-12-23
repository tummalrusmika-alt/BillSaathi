import { apiRequest } from "./api";

export function getConfig() {
  return apiRequest("/config");
}

export function getLanguages() {
  return apiRequest("/languages");
}

export function extractBill(file) {
  const formData = new FormData();
  formData.append("file", file);

  return apiRequest("/extract", {
    method: "POST",
    body: formData,
  });
}

export function auditBill(bill, lang = "en") {
  return apiRequest("/audit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ bill, lang }),
  });
}

export function generateLetter(data) {
  return apiRequest("/letter", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
} 

export async function generateSpeech(text, lang = "en") {
  const API_URL =
    import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

  const response = await fetch(`${API_URL}/tts`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text, lang }),
  });

  if (!response.ok) {
    let message = "Voice is not available right now.";

    try {
      const error = await response.json();
      message =
        error?.detail?.error?.message_key || message;
    } catch {
      // Keep the fallback message.
    }

    throw new Error(message);
  }

  return response.blob();
}
