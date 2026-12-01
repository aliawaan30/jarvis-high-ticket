# Release notes

## v4.1.0 (1 Dec 2026)
Built for Base44's new app format (TanStack Start), the default for every app created since 19 Oct 2026. v3.16.1 cannot be installed on those apps: the builder refuses it and new apps do not deploy base44/functions.
1. Add only: the app lives in src/agency-hq with its own router, mounted by src/routes/index.jsx and src/routes/$.jsx, browser only. It reuses the app's own components/ui, lib/utils, lib/AuthContext and auth pages.
2. The 20 backend functions run unchanged as server routes at /api/hq/<name> (src/routes/api/hq/$name.js and src/agency-hq/server).
3. Jarvis and Retell call /api/hq/<name> with the x-hud-key header. The workflow runs as the app admin; afterCall accepts the admin or the HUD key.
4. Profile.hud_url: the HUD saves its published address so after-call work knows where to call.
5. hud colours ship as plain CSS (agency-hq.css), so tailwind.config.js stays untouched. Fonts load from runtime link tags.
6. Only the files the app imports ship (89 files, about 150 KB). Installs in three batches.

Older apps on v3 (created before November 2026) keep working at /functions/<name>.
