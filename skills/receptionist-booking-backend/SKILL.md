---
name: receptionist-booking-backend
description: Builds the booking backend for an AI receptionist inside a Base44 app, in the current Base44 app format (server routes, not backend functions). Creates the Booking table and one server route with three endpoints: booking (check availability and create bookings), router (tells Retell which agent answers) and webhook (call events). Every request is checked against Retell's signature, and a slot can only be booked once. Run this BEFORE the Retell agent is created, so the tool URLs already exist when the tools are attached.
---

Version: 2026-12-30.1

# Receptionist Booking Backend

## What this skill is for

An AI receptionist needs somewhere to put a booking before it can take one. This
skill builds that place. You build it first, every time, because the voice agent's
tools need real working URLs the moment they are attached. Building the agent first
and the backend second is the single most common way this build breaks.

You build two things inside the client's Base44 app:

1. The **Booking** table, where every booking lands.
2. One **server route**, `src/routes/api/receptionist/$action.js`, with three
   endpoints:
   - `{APP_URL}/api/receptionist/booking`: the one endpoint the voice agent's tools call.
   - `{APP_URL}/api/receptionist/router`: Retell calls it when a call arrives, to learn which agent answers.
   - `{APP_URL}/api/receptionist/webhook`: Retell posts call events here after each call.

## Base44 app format: read this first

Base44 apps created since 19 October 2026 use a new format (TanStack Start). They
do not deploy `base44/functions` and have no `Deno.serve` functions. Server code
lives in server routes under `src/routes`, and secrets come from `base44:runtime`.
Never build this backend as backend functions on a new app: they will not deploy,
and every tool call will fail. The code in this skill is already in the new format.

If the app is an older one that still has `base44/functions` and no `src/routes`
folder, stop and tell the member in one line: "This app uses Base44's old format.
Create a fresh app for the receptionist and we'll build there."

## Who does what

You (Jarvis) cannot create apps, and you should not hand-write files into the app
yourself. The member creates an empty app. You give its builder (the app's own AI
chat) one message with the exact files below, filled in, and you check the result.
Give the member that message in its own block so they can copy it.

## Parameters you need before you start

Ask the member for these and never assume them. Everything in this skill that looks
like `{THIS}` is filled in from the answers.

- `{APP_NAME}` the Base44 app you are building inside.
- `{APP_URL}` the app's published base URL, for example `https://your-app.base44.app`.
  Read it off the published app itself. Never reuse a URL from an example.
- `{CLIENT_TIMEZONE}` the IANA timezone of the client's business, for example
  `Australia/Brisbane`. The client's timezone, not yours, not the server's.
- `{OPEN_DAYS}` the days bookings can be made, for example Monday to Friday.
- `{OPEN_TIME}` and `{CLOSE_TIME}` the first and last bookable start times, 24 hour.
- `{SLOT_MINUTES}` how long one booking slot is.
- `{JOBS_PER_SLOT}` how many jobs the business can take at the same time. Default 1.
- `{SERVICE_LIST}` the services the business books.

Secrets live in the app's secrets, never in chat, a page, a prompt or the code:

- `RETELL_API_KEY`: the client's Retell API key. Retell signs every request with
  the key marked with the webhook badge in Retell, Settings, API Keys. Use that key.
- `RECEPTIONIST_AGENT_ID`: the Retell agent id. It does not exist yet. Add it after
  `receptionist-agent-builder` has created the agent.

The member adds secrets in the app: Dashboard, Secrets (or the builder's "Set secrets"
form). Tell them exactly where to click. Never ask them to paste a key to you for the app.

If you do not have one of these, ask one short question and wait. Do not invent a
default.

## Rule zero: the server decides

- The agent talks.
- The knowledge base knows.
- **The server decides.**

Every date, every validation, every "is that slot free", every write to the
database happens in the booking endpoint, in code, on the server. The language model
never resolves a date, never checks a calendar, never decides whether a booking is
valid. If you find yourself putting that logic in a prompt, stop and put it here.

## Part 1: the Booking table

`base44/entities/Booking.jsonc`:

```json
{
  "name": "Booking",
  "type": "object",
  "properties": {
    "name": { "type": "string", "description": "Caller's full name" },
    "phone": { "type": "string", "description": "Caller's phone number" },
    "address": { "type": "string", "description": "Where the job is" },
    "date": { "type": "string", "description": "Booking date, YYYY-MM-DD, client timezone" },
    "time": { "type": "string", "description": "Booking time, HH:MM, 24 hour" },
    "service": { "type": "string" },
    "status": { "type": "string", "enum": ["pending", "confirmed", "completed", "cancelled"], "default": "confirmed" },
    "notes": { "type": "string" },
    "call_id": { "type": "string", "description": "The Retell call this booking came from" }
  },
  "required": ["name", "date", "time", "status"]
}
```

Lock the table: only the app owner (admin) may read, create, update and delete
bookings. The server route writes with the service role, so it keeps working, and
nobody who signs up to the app can see the client's customers.

Read the field list back to the member before you move on. Add `urgency` (routine,
urgent, emergency) only if they ask.

## Part 2: the server route

`src/routes/api/receptionist/$action.js`. Fill in the CONFIG block from the answers.
Change nothing else unless a build error forces it, and then change the least you can.

```javascript
import { createFileRoute } from "@tanstack/react-router";

// ===== CONFIG: filled in from the member's answers =====
const CONFIG = {
  timezone: "{CLIENT_TIMEZONE}",                 // e.g. "Australia/Brisbane"
  openDays: [1, 2, 3, 4, 5],                     // {OPEN_DAYS}: 0 Sunday ... 6 Saturday
  openTime: "{OPEN_TIME}",                       // e.g. "08:00", first start time
  closeTime: "{CLOSE_TIME}",                     // e.g. "16:00", last start time
  slotMinutes: 60,                               // {SLOT_MINUTES}
  jobsPerSlot: 1,                                // {JOBS_PER_SLOT}
  defaultService: "{most common service}",
  wrapNote: "{one line the agent mentions while wrapping up}",
  businessName: "{BUSINESS_NAME}",
};
// ========================================================

const json = (body) => new Response(JSON.stringify(body), {
  status: 200, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
});
const deny = () => new Response(JSON.stringify({ error: "invalid signature" }), {
  status: 401, headers: { "Content-Type": "application/json" },
});

// Retell signature: header "v=<ms timestamp>,d=<hex>", HMAC-SHA256(api key, raw body + timestamp), 5 minute window.
async function verifyRetell(rawBody, header, apiKey) {
  if (!apiKey || typeof header !== "string") return false;
  const m = header.match(/v=(\d+),d=([a-f0-9]+)/i);
  if (!m) return false;
  const ts = Number(m[1]);
  if (!Number.isFinite(ts) || Math.abs(Date.now() - ts) > 5 * 60 * 1000) return false;
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(apiKey), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(rawBody + m[1])));
  const expected = Array.from(sig).map((b) => b.toString(16).padStart(2, "0")).join("");
  const got = m[2].toLowerCase();
  if (expected.length !== got.length) return false;
  let diff = 0;
  for (let i = 0; i < got.length; i++) diff |= expected.charCodeAt(i) ^ got.charCodeAt(i);
  return diff === 0;
}

// ----- dates and times, always in the client's timezone -----
const todayLocal = () => new Date().toLocaleDateString("en-CA", { timeZone: CONFIG.timezone });
const addDays = (iso, n) => new Date(new Date(iso + "T12:00:00Z").getTime() + n * 86400000).toISOString().slice(0, 10);
const weekday = (iso) => new Date(iso + "T12:00:00Z").getUTCDay();
const nowLocalHHMM = () => new Date().toLocaleTimeString("en-GB", { timeZone: CONFIG.timezone, hour: "2-digit", minute: "2-digit", hour12: false });

function normaliseDate(raw) {
  if (!raw) return "";
  const s = String(raw).trim().toLowerCase();
  const today = todayLocal();
  if (["today", "now", "tonight"].includes(s)) return today;
  if (["tomorrow", "next day", "tmr"].includes(s)) return addDays(today, 1);
  const days = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];
  const wd = days.indexOf(s.replace(/^next /, ""));
  if (wd >= 0) { const diff = ((wd - weekday(today)) + 7) % 7 || 7; return addDays(today, diff); }
  if (/^\d{4}-\d{2}-\d{2}/.test(s)) return s.slice(0, 10);
  return "";
}

function normaliseTime(raw) {
  if (!raw) return "";
  const s = String(raw).trim().toLowerCase();
  if (s === "midday" || s === "noon") return "12:00";
  const m = s.match(/^(\d{1,2})(?::(\d{2}))?\s*(am|pm)?/);
  if (!m) return "";
  let h = parseInt(m[1], 10);
  const mins = m[2] || "00";
  if (m[3] === "pm" && h < 12) h += 12;
  if (m[3] === "am" && h === 12) h = 0;
  if (h > 23 || Number(mins) > 59) return "";
  return String(h).padStart(2, "0") + ":" + mins;
}

const spoken = (t) => {
  const [h, mm] = t.split(":").map(Number);
  const hr = h % 12 === 0 ? 12 : h % 12;
  return hr + (mm ? ":" + String(mm).padStart(2, "0") : "") + (h < 12 ? "am" : "pm");
};

function slotsFor(date) {
  if (!CONFIG.openDays.includes(weekday(date))) return [];
  const toMin = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
  const out = [];
  for (let t = toMin(CONFIG.openTime); t <= toMin(CONFIG.closeTime); t += CONFIG.slotMinutes) {
    out.push(String(Math.floor(t / 60)).padStart(2, "0") + ":" + String(t % 60).padStart(2, "0"));
  }
  // No slots that have already passed today.
  return date === todayLocal() ? out.filter((t) => t > nowLocalHHMM()) : out;
}

const DATE_HELP = "Ask the caller which day, then pass the literal word 'today' or 'tomorrow', "
  + "a weekday name, or a YYYY-MM-DD date. Never guess dates yourself.";

async function freeSlots(Booking, date) {
  const rows = await Booking.filter({ date });
  const count = {};
  for (const b of rows || []) if (b.status === "pending" || b.status === "confirmed") count[b.time] = (count[b.time] || 0) + 1;
  return slotsFor(date).filter((t) => (count[t] || 0) < CONFIG.jobsPerSlot);
}

// Next free times from a date onward (up to 14 days), for when a day or slot is full.
async function nextFree(Booking, fromDate, max = 2) {
  const out = [];
  for (let i = 0; i < 14 && out.length < max; i++) {
    const d = addDays(fromDate, i);
    for (const t of await freeSlots(Booking, d)) { out.push({ date: d, time: t }); if (out.length >= max) break; }
  }
  return out;
}

async function handleBooking(body, Booking) {
  const tool = body.name || body.tool_name || "";
  const args = body.args || body.parameters || {};
  const callId = (body.call && body.call.call_id) || "";

  if (tool === "check_availability") {
    const date = normaliseDate(args.date || args.booking_date);
    if (!date) return json({ success: false, message: "Date missing or not understood. " + DATE_HELP });
    if (date < todayLocal()) return json({ success: false, message: "That date has already gone. Ask for another day." });
    const free = await freeSlots(Booking, date);
    if (free.length === 0) {
      const alt = await nextFree(Booking, addDays(date, 1));
      return json({ success: true, date, available_slots: [],
        message: alt.length ? `No times left on ${date}. Offer ${alt.map((a) => a.date + " at " + spoken(a.time)).join(" or ")}.`
                            : `No times in the next two weeks. Take a message and say someone will call back.` });
    }
    return json({ success: true, date, available_slots: free, available_slots_spoken: free.map(spoken),
      message: `Open on ${date}: ${free.slice(0, 3).map(spoken).join(", ")}. Offer two or three, not the whole list.` });
  }

  if (tool === "create_booking") {
    const name = String(args.name || "").trim();
    const phone = String(args.phone || (body.call && body.call.from_number) || "").trim();
    const address = String(args.address || "").trim();
    const date = normaliseDate(args.date || args.booking_date);
    const time = normaliseTime(args.time || args.booking_time);
    const missing = [!name && "name", !address && "address", !date && "date", !time && "time"].filter(Boolean);
    if (missing.length) return json({ success: false, message: `Booking blocked. Missing or unclear: ${missing.join(", ")}. ${!date ? DATE_HELP : ""} Get these from the caller, then try once more.` });
    if (date < todayLocal()) return json({ success: false, message: "That date has already gone. Ask for another day." });
    if (!slotsFor(date).includes(time)) {
      const alt = await nextFree(Booking, date);
      return json({ success: false, message: `${spoken(time)} on ${date} is not a bookable time. Offer ${alt.map((a) => a.date + " at " + spoken(a.time)).join(" or ") || "to take a message"}.` });
    }

    // Same caller repeating themselves, or the agent retrying: return the booking that exists.
    const same = (await Booking.filter({ date, time })) || [];
    const mine = same.find((b) => b.status === "confirmed" && (b.name || "").toLowerCase() === name.toLowerCase()
      && (!phone || !b.phone || b.phone === phone));
    if (mine) return json({ success: true, booking_id: mine.id, date, time,
      message: `Already booked: ${name} on ${date} at ${spoken(time)}. Read it back once and wrap up.` });

    // The slot must still be free.
    const taken = same.filter((b) => b.status === "pending" || b.status === "confirmed").length;
    if (taken >= CONFIG.jobsPerSlot) {
      const alt = await nextFree(Booking, date);
      return json({ success: false, slot_taken: true,
        message: `${spoken(time)} on ${date} was just taken. Offer ${alt.map((a) => a.date + " at " + spoken(a.time)).join(" or ") || "to take a message"}.` });
    }

    const created = await Booking.create({ name, phone, address, date, time, status: "confirmed",
      service: String(args.service || CONFIG.defaultService), notes: String(args.notes || ""), call_id: callId });

    // Two callers at the same moment: the later booking gives way.
    const after = ((await Booking.filter({ date, time })) || []).filter((b) => b.status === "confirmed");
    if (after.length > CONFIG.jobsPerSlot) {
      const order = after.sort((a, b) => String(a.created_date || a.id).localeCompare(String(b.created_date || b.id)));
      if (order.findIndex((b) => b.id === created.id) >= CONFIG.jobsPerSlot) {
        await Booking.update(created.id, { status: "cancelled", notes: "Slot taken by another caller at the same moment" });
        const alt = await nextFree(Booking, date);
        return json({ success: false, slot_taken: true,
          message: `${spoken(time)} on ${date} was just taken. Offer ${alt.map((a) => a.date + " at " + spoken(a.time)).join(" or ") || "to take a message"}.` });
      }
    }
    return json({ success: true, booking_id: created.id, date, time,
      message: `Booked: ${name} on ${date} at ${spoken(time)}, ${address}. Read it back once, ${CONFIG.wrapNote}, then wrap up.` });
  }

  return json({ success: false, message: "Unknown tool: " + tool });
}

function handleRouter(body, agentId) {
  // Retell inbound webhook. Answer with the agent and per-call variables (strings only).
  const inbound = body.call_inbound || {};
  const today = todayLocal();
  return json({ call_inbound: {
    ...(agentId ? { override_agent_id: agentId } : {}),
    dynamic_variables: {
      business_name: CONFIG.businessName,
      today: today,
      today_weekday: new Date(today + "T12:00:00Z").toLocaleDateString("en-US", { weekday: "long", timeZone: "UTC" }),
      caller_number: String(inbound.from_number || ""),
    },
  } });
}

async function handleWebhook(body, CallLog) {
  const event = body.event || body.event_type || "";
  const call = body.call || {};
  console.log("receptionist webhook:", event, call.call_id || "");
  if (CallLog && event === "call_analyzed") {
    try {
      const a = call.call_analysis || {};
      const row = { call_id: call.call_id || "", from_number: call.from_number || "",
        duration_seconds: Math.round(((call.end_timestamp || 0) - (call.start_timestamp || 0)) / 1000) || 0,
        disconnection_reason: call.disconnection_reason || "", summary: a.call_summary || "" };
      const existing = (await CallLog.filter({ call_id: row.call_id })) || [];
      if (existing.length) await CallLog.update(existing[0].id, row); else await CallLog.create(row);
    } catch (e) { console.log("CallLog write failed:", String(e)); }
  }
  return json({ received: true });
}

async function handle({ request, params }) {
  const action = params.action;
  if (!["booking", "router", "webhook"].includes(action)) return new Response("Not found", { status: 404 });
  if (request.method !== "POST") return json({ ok: true, endpoint: action });   // GET = health check only
  const { secrets } = await import("base44:runtime");
  const { createClientFromRequest } = await import("@base44/sdk");
  const raw = await request.text();
  if (!(await verifyRetell(raw, request.headers.get("x-retell-signature"), secrets.get("RETELL_API_KEY")))) return deny();
  let body = {};
  try { body = JSON.parse(raw || "{}"); } catch { body = {}; }
  try {
    const base44 = createClientFromRequest(request);
    const entities = base44.asServiceRole.entities;
    if (action === "booking") return await handleBooking(body, entities.Booking);
    if (action === "router") return handleRouter(body, secrets.get("RECEPTIONIST_AGENT_ID"));
    return await handleWebhook(body, entities.CallLog);
  } catch (e) {
    console.log("receptionist error:", action, String(e));
    // Always 200 with an instruction, or the voice agent stalls mid-call.
    return json({ success: false, message: "Booking system temporarily unavailable. Do not retry more than once. Say someone will call back to confirm." });
  }
}

export const Route = createFileRoute("/api/receptionist/$action")({
  server: { handlers: { GET: handle, POST: handle } },
});
```

What each part earns:

1. **Signature check first.** Anyone who finds the URL could otherwise write bookings
   into the client's database or flood their calendar. Requests without a valid
   Retell signature get 401 and are never read.
2. **The slot must be free.** A time is bookable only if it is one of the day's slots
   and fewer than `jobsPerSlot` live bookings hold it. If two callers book the same
   time at the same moment, the later one gives way and is offered the next time.
3. **The message field steers the agent.** Every response carries a `message` that is
   an instruction to the voice agent, not a data dump: "Booked: ... Read it back once,
   then wrap up." or "No times left. Offer Thursday at 9am."
4. **Always HTTP 200 to Retell** (except the 401 for unsigned requests). A non-200
   makes the voice agent stall mid-call.
5. **Dates come from the server.** The agent passes the caller's words ("tomorrow",
   "Thursday"). The server turns them into a real date in the client's timezone.

## Part 3: what the router and webhook do

- **router** runs when a call arrives on the number, before the agent speaks. It
  returns the agent id from `RECEPTIONIST_AGENT_ID` and four variables the agent can
  use: `business_name`, `today`, `today_weekday`, `caller_number`. Keep it fast: if
  it errors, the call fails.
- **webhook** receives `call_started`, `call_ended` and `call_analyzed`. In this
  version it logs them. If the member wants call reporting, add a CallLog table
  (`call_id`, `from_number`, `duration_seconds`, `disconnection_reason`, `summary`)
  and the webhook writes one row per analysed call. Build CallLog only when asked.

## The builder message

Give the member this message for the app's builder chat, with the two files filled in:

```
Add these two files to this app exactly as written. This app uses the TanStack Start
format: put the route under src/routes, do not create base44/functions.
1. base44/entities/Booking.jsonc
[the Booking table from Part 1]
2. src/routes/api/receptionist/$action.js
[the server route from Part 2, CONFIG filled in]
Set the Booking table's access rules to admin only for read, create, update and delete.
Do not change any other file. Run the build and fix only genuine build errors without
removing the signature check or the slot check. Then add the secret RETELL_API_KEY
(I will enter the value myself) and tell me when the build passes. Do not publish.
```

Then the member publishes the app (Publish, and once more after the build finishes).

Tested on Base44 on 30 Dec 2026 in a fresh app: build passed first time; live checks passed
(unsigned, bad and stale signatures 401; tomorrow resolved in the client timezone;
booking, repeat, same slot, three callers at once (one booked), past date, out of hours,
closed day, router, webhook).

## Read-back verification, do this before you say you are finished

Show the actual values, one at a time. Do not summarise.

1. The Booking table name, every field, and its access rules (admin only).
2. The three live URLs: `{APP_URL}/api/receptionist/booking`, `/router`, `/webhook`.
   Read the app subdomain character by character. A wrong URL means every tool call
   fails silently while the conversation sounds fine.
3. The CONFIG block exactly as deployed: timezone, open days, open and close time,
   slot length, jobs per slot.
4. Open `{APP_URL}/api/receptionist/booking` in a browser. You should see
   `{"ok":true,"endpoint":"booking"}`. A 404 means the route did not deploy.
5. Send an unsigned POST to the booking URL. It must answer 401. If it books
   anything, the signature check is missing: stop and fix it before going further.
6. The signed tests (a real "tomorrow" availability check, one test booking, the
   same slot booked twice) run in `receptionist-test-protocol`, after the agent
   exists, because they need Retell to sign the requests. Delete the test bookings
   afterwards.

Only when 1 to 5 read back correctly do you tell the member the backend is ready for
the agent to be built on top of it.

## What this version does NOT do

- **No SMS.** Do not build, promise or mention a text message to the caller or to
  staff. Texting needs a registered number (A2P 10DLC in the US, a regulatory bundle
  in Australia). The Booking table is the source of truth: the owner checks bookings
  in the app, or asks Jarvis for the day's bookings.
- **No calendar sync.** Google Calendar and platform booking systems are a later tier.
  The Booking table is the calendar in this version.
