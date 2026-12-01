import { createClientFromRequest } from "@base44/sdk";
import { waitUntil } from "base44:runtime";
import { runAfterCallPoll } from "../shared/after-call-bridge.ts";
import { getKey } from "../shared/keys.ts";
function text(body, status = 200) {
  return new Response(typeof body === "string" ? body : JSON.stringify(body), {
    status,
    headers: { "Cache-Control": "no-store", "Content-Type": typeof body === "string" ? "text/plain; charset=utf-8" : "application/json" }
  });
}
export default async function(req) {
  if (req.method !== "POST") return text("method_not_allowed", 405);
  let raw;
  try {
    raw = await req.text();
  } catch {
    return text("bad_request", 400);
  }
  if (new TextEncoder().encode(raw).length > 1e5) return text("body_too_large", 413);
  const url = new URL(req.url);
  let early = null;
  try {
    early = createClientFromRequest(req);
  } catch {
  }
  const expected = await getKey("HUD_KEY", early);
  const provided = url.searchParams.get("key") || req.headers.get("x-hud-key");
  if (!expected || !provided || provided !== expected) return text("unauthorized", 401);
  try {
    JSON.parse(raw);
  } catch {
    return text("invalid_json", 400);
  }
  if (!raw.includes("[Outbound call] ended")) return text("ok: no call-end marker", 200);
  let base44;
  try {
    base44 = createClientFromRequest(req);
  } catch {
    return text("sdk_unavailable", 503);
  }
  const pat = await getKey("JARVIS_NATIVE_TOKEN", base44);
  if (!pat) return text("native_token_not_configured", 503);
  waitUntil((async () => {
    try {
      const result = await runAfterCallPoll({
        store: { control: base44.asServiceRole.entities.CallControl, receipt: base44.asServiceRole.entities.CallReceipt, profile: base44.asServiceRole.entities.Profile },
        pat
      });
      if (result.processed || !["ok", "poll_lock_busy", "not_configured"].includes(result.reason)) {
        await base44.asServiceRole.entities.ActivityLog.create({
          type: "note",
          task_title: "Jarvis after-call bridge",
          message: "After-call bridge (nativeCallHook): " + JSON.stringify(result)
        }).catch(() => {
        });
      }
    } catch {
      await base44.asServiceRole.entities.ActivityLog.create({
        type: "note",
        task_title: "Jarvis after-call bridge",
        message: "After-call bridge (nativeCallHook) failed; check receipt status before retrying."
      }).catch(() => {
      });
    }
  })());
  return text("accepted: poll queued", 202);
}
