import { createClientFromRequest } from "@base44/sdk";
import { waitUntil } from "base44:runtime";
import { runAfterCallPoll } from "../shared/after-call-bridge.ts";
import { getKey } from "../shared/keys.ts";
export default async function(req) {
  if (req.method !== "POST") return Response.json({ error: "method_not_allowed" }, { status: 405 });
  const b = createClientFromRequest(req);
  const provided = req.headers.get("x-hud-key");
  const expected = provided ? await getKey("HUD_KEY", b) : null;
  if (!(expected && provided === expected)) {
    let user;
    try {
      user = await b.auth.me();
    } catch {
      return Response.json({ error: "unauthorized" }, { status: 401 });
    }
    if (user?.role !== "admin") return Response.json({ error: "forbidden" }, { status: 403 });
  }
  const pat = await getKey("JARVIS_NATIVE_TOKEN", b);
  if (!pat) return Response.json({ error: "native_token_not_configured" }, { status: 503 });
  const profile = (await b.asServiceRole.entities.Profile.list("-updated_date", 1))[0] || null;
  const agentId = profile?.superagent_id || "";
  if (typeof agentId !== "string" || !agentId.trim()) return Response.json({ error: "Add your Jarvis agent ID in Settings first." }, { status: 400 });
  const run = async () => {
    try {
      const result = await runAfterCallPoll({ store: { control: b.asServiceRole.entities.CallControl, receipt: b.asServiceRole.entities.CallReceipt, logs: b.asServiceRole.entities.ActivityLog, profile: b.asServiceRole.entities.Profile }, pat });
      if (result.processed || !["ok", "poll_lock_busy", "not_configured"].includes(result.reason)) {
        await b.asServiceRole.entities.ActivityLog.create({ type: "note", task_title: "Jarvis after-call bridge", message: "After-call bridge: " + JSON.stringify(result) });
      }
    } catch {
      await b.asServiceRole.entities.ActivityLog.create({ type: "note", task_title: "Jarvis after-call bridge", message: "After-call bridge failed; check receipt status before retrying." }).catch(() => {
      });
    }
  };
  waitUntil(new Promise((resolve) => setTimeout(() => resolve(run()), 0)));
  return Response.json({ ok: true, queued: true }, { status: 202, headers: { "Cache-Control": "no-store" } });
}
