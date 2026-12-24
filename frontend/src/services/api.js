
const OFFLINE = "errors.service_unavailable";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(
  /\/+$/,
  ""
);

export async function api(path, options) {
  let response;

  const endpoint = `${API_BASE_URL}${path.startsWith("/") ? path : `/${path}`}`;

  try {
    response = await fetch(endpoint, options);
  } catch {
    throw new Error(OFFLINE);
  }

  const data = await response.json().catch(() => null);

  if (!response.ok || !data) {
    throw new Error(data?.error?.message_key || OFFLINE);
  }

  return data;
}

export function postJson(path, body) {
  return api(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    cache: "no-store",
    body: JSON.stringify(body),
  });
}
