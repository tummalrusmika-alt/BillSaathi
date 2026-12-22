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