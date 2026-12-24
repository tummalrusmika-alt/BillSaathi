const OFFLINE = "errors.service_unavailable";

export async function api(path, options) {
  let response;

  try {
    response = await fetch(path, options);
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