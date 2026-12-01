import { getAccessToken } from "@base44/sdk";
export async function invoke(name, payload) {
  const token = typeof window === "undefined" ? null : getAccessToken();
  const res = await fetch("/api/hq/" + encodeURIComponent(name), {
    method: "POST",
    headers: { "Content-Type": "application/json", ...token ? { Authorization: "Bearer " + token } : {} },
    body: JSON.stringify(payload ?? {})
  });
  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }
  if (!res.ok) {
    const message = data && (data.error || data.message) || "Request failed with status code " + res.status;
    const err = new Error(typeof message === "string" ? message : "Request failed");
    err.status = res.status;
    err.data = data;
    err.response = { status: res.status, data };
    throw err;
  }
  return { data, status: res.status };
}
