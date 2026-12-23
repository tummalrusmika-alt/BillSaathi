const API_URL = import.meta.env.VITE_API_BASE_URL || "";

export async function apiRequest(endpoint, options = {}) {
  let response;

  try {
    response = await fetch(`${API_URL}${endpoint}`, options);
  } catch {
    throw new Error(
      "Unable to connect to the server. Please check that the backend is running."
    );
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const message =
      data?.error?.message_key ||
      (typeof data?.detail === "string" ? data.detail : null) ||
      data?.message ||
      "Something went wrong. Please try again.";

    throw new Error(message);
  }

  return data;
}