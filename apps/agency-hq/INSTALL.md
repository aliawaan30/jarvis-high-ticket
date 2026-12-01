# Agency HQ v4.1.0 (Jarvis HUD + CRM + cinematic voice): install

Agency HQ is the student's command centre: the Jarvis HUD home, the CRM (Pipeline, Leads, lead page, Campaigns, Clients, Results, Settings) and the cinematic voice mode (Talk to Jarvis). Jarvis 2.0 writes into it; the voice mode reads from it.

v4 is built for Base44's new app format (TanStack Start, the default for every app created since 19 Oct 2026). New apps do not deploy base44/functions, so the 20 HQ endpoints now run inside the app as server routes at /api/hq/<name>.

## What is in source/

- 19 data tables (base44/entities): Vault (connection keys, backend only), Account, AgencySettings, ActivityLog, CallControl, CallReceipt, Campaign, Client, Deal, Lead, Memory, Mission, Profile, SessionLog, TalkTurn, Task, Touch, User, WeekNumbers.
- src/agency-hq/: the whole app (HUD, CRM pages, voice stage, Settings, Connections) and its server code (server/functions, server/shared, server/registry.server.ts).
- src/routes/index.jsx and src/routes/$.jsx: show Agency HQ on every page. It renders in the browser only, with its own router.
- src/routes/api/hq/$name.js: the 20 endpoints, POST /api/hq/<name>: afterCall, callMe, callMeRetell, callStatus, connections, getContext, jarvisVoice, logActivity, logSession, nativeCallHook, remember, retellDiscover, retellWebhook, sendCheck, talkReply, talkSend, talkStart, upsertLead, upsertProfile, upsertTask.
- 1 workflow (base44/workflows): "Jarvis after-call execution bridge", POST /api/hq/afterCall every five minutes (runs as the app admin), a safety net behind the Retell webhook.
- Packages to add: react-router-dom ^6.28.0, retell-client-js-sdk 3.0.3.

## Who calls the endpoints

- The HQ pages, with the signed in owner's session.
- Jarvis, at the published address plus /api/hq/<name>, with the header x-hud-key. Jarvis no longer uses the backend-function tool for Agency HQ.
- Retell: tools at /api/hq/upsertTask, /api/hq/remember, /api/hq/getContext (x-hud-key header) and the webhook at /api/hq/retellWebhook (no login, it checks Retell's signature).
- The HUD saves its own published address on the Profile (hud_url) the first time the owner opens it outside the editor, so after-call work knows where to call.

## Install (new app)

1. Create an empty app in the Base44 build box.
2. In its builder chat, attach this zip and send the prompt below in the same message. The builder copies the package in three batches. If it stops between batches, reply continue.
3. Check the builder's report: 19 tables, build passing, the workflow active, and none of the four test calls returning 404.
4. Publish, then Publish again. Open the published app and sign in.
5. Settings, Connections: paste the Jarvis access token, press Get it for Jarvis on the HUD key and send it to Jarvis, and (Retell add-on) paste the Retell key and press Set up my voice.
6. Settings: your Jarvis agent ID, your name, Voice provider.
7. Your Jarvis agent keeps Cross-app data access on All apps (Agent settings, General).

An existing v3 app on the old format keeps working on v3. Do not install v4 into it.

### The prompt to paste with the zip

```text
Install the attached Agency HQ v4.1.0 package into this app. It is built for this app's format (TanStack Start) and only adds files. It is large, so do it in batches over as many turns as you need, folder by folder, and copy each file's content exactly as it is in the zip.
Batch 1: base44/entities (19 tables; if User.jsonc matches your User table, leave it), base44/workflows, src/agency-hq/server and src/routes/api/hq/$name.js.
Batch 2: everything else in src/agency-hq (lib, api, hooks, components, pages and the files at its top).
Batch 3: every file in src/routes from the package (index.jsx replaces the placeholder page; $.jsx, login.jsx, register.jsx, forgot-password.jsx, reset-password.jsx, mfa.jsx), then add react-router-dom ^6.28.0 and retell-client-js-sdk 3.0.3 to package.json and install them.
The package uses this app's own components/ui, lib/utils, lib/AuthContext and components/auth files: keep them as they are.
Do not change any other file of this app and never rewrite or simplify package code. After each batch, say which batch is done and continue with the next one without waiting for me.
At the end, run the build and fix only genuine build errors, register the workflow to POST /api/hq/afterCall every 5 minutes, and report every table, the build result, the workflow status, and the status code of an empty POST to /api/hq/connections, /api/hq/sendCheck, /api/hq/retellWebhook and /api/hq/jarvisVoice (none may be 404). Do not publish.
```

## Keys

Settings, Connections: every key has a ? with what it is and where to get it, and is saved in the app's locked Vault table. The HUD key is created automatically. Base44 Secrets with the names below still work and take priority over the Vault.

| Secret | Needed for | How to get it |
|---|---|---|
| JARVIS_NATIVE_TOKEN | Talk (Base44 mode), after-call handover to Jarvis | Jarvis agent: Agent settings, Developer, Create access token, One app or Superagent, the entry with the Agent badge, Full access |
| HUD_KEY | Jarvis and Retell calling the HQ endpoints | Created by the app. Settings, Connections, HUD key, Get it for Jarvis |
| RETELL_API_KEY | Retell voice, Call me, the after-call webhook check | Retell dashboard, API Keys |
| FISH_API_KEY | Optional: the Jarvis voice in Base44 mode | fish.audio, API Keys |
