"""Build Agency HQ v4.1.0 for Base44's new app format (TanStack Start).

Input:  v3/agency-hq (unzipped v3.16.1 package)
Output: v4/agency-hq (add-only package) and agency-hq-v4.1.0.zip
"""
import os, re, shutil, json, sys

# Run from the repo root: python3 scripts/build_agency_hq_v4.py
# Reads course/downloads/jarvis-2/agency-hq-v3.16.1.zip, writes course/downloads/jarvis-2/agency-hq-v4.1.0.zip.
# Comment stripping needs esbuild on PATH (npm i -g esbuild); without it the zip is larger but equivalent.
import tempfile, zipfile as _zf
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = tempfile.mkdtemp(prefix='hq4-')
with _zf.ZipFile(os.path.join(REPO, 'course', 'downloads', 'jarvis-2', 'agency-hq-v3.16.1.zip')) as _z:
    _z.extractall(os.path.join(ROOT, 'v3'))
SRC = os.path.join(ROOT, 'v3', 'agency-hq')
OUT = os.path.join(ROOT, 'v4', 'agency-hq')
S = os.path.join(SRC, 'source')
O = os.path.join(OUT, 'source')

if os.path.exists(os.path.join(ROOT, 'v4')):
    shutil.rmtree(os.path.join(ROOT, 'v4'))
os.makedirs(O)

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(t)

def must_sub(pattern, repl, text, path, count=1, flags=0):
    new, n = re.subn(pattern, repl, text, count=count, flags=flags)
    if n == 0:
        sys.exit(f'PATCH FAILED in {path}: {pattern[:80]}')
    return new

# ---------------------------------------------------------------- entities
for f in sorted(os.listdir(os.path.join(S, 'base44', 'entities'))):
    t = rd(os.path.join(S, 'base44', 'entities', f))
    # Base44 rejects comment lines in table files: strip // comments outside strings.
    t = '\n'.join(l for l in t.split('\n') if not l.strip().startswith('//'))
    if f == 'Profile.jsonc':
        t = must_sub(r'("hud_app_id": \{\s*"type": "string"\s*\},)',
                     r'\1\n    "hud_url": {\n      "type": "string"\n    },', t, f)
    wr(os.path.join(O, 'base44', 'entities', f), t)

# ---------------------------------------------------------------- workflow
wf = json.loads(rd(os.path.join(S, 'base44', 'workflows', 'Jarvis after-call execution bridge.jsonc')))
wf['description'] = ('Process completed owner calls. Every five minutes, POST to the server route /api/hq/afterCall. '
                     'Workflow steps run as the app admin who created them. The route fetches completed owner-call '
                     'transcripts and dispatches safe authorized wrap-up work.')
step = wf['definition']['do'][0]['probe_auth']
step['call'] = 'invoke_server_route'
step['with'] = {'method': 'POST', 'path': '/api/hq/afterCall', 'body': {}}
wr(os.path.join(O, 'base44', 'workflows', 'Jarvis after-call execution bridge.jsonc'), json.dumps(wf, indent=2) + '\n')

# ---------------------------------------------------------------- server code
HQ = os.path.join(O, 'src', 'agency-hq')

def fix_server_imports(t):
    t = re.sub(r"from '(npm:)?@base44/sdk(@[\d.]+)?'", "from '@base44/sdk'", t)
    t = re.sub(r'from "(npm:)?@base44/sdk(@[\d.]+)?"', 'from "@base44/sdk"', t)
    t = t.replace("from '../../shared/", "from '../shared/")
    t = t.replace('from "../../shared/', 'from "../shared/')
    return t

HUD_RULE_TS = '''
// Agency HQ v4 runs on Base44's new app format: it has no backend functions, so
// Jarvis reaches the HQ endpoints over HTTP with the HUD key.
export function hudEndpointRule(hudUrl) {
  const base = typeof hudUrl === 'string' && /^https:\\/\\//.test(hudUrl) ? hudUrl.replace(/\\/$/, '') : '';
  const where = base ? base : 'your Agency HQ published address (saved in your memory as "Agency HQ URL")';
  return 'AGENCY HQ ENDPOINTS: Agency HQ has no backend functions, so never use the backend-function tool for it. ' +
    'To call getContext, upsertTask, remember, logSession, logActivity, upsertLead or callMeRetell, send an HTTP POST with a JSON body to ' +
    where + '/api/hq/<name> (for example ' + where + '/api/hq/getContext) with the header x-hud-key set to your HUD key ' +
    '(the secret whose name contains HUD_KEY) and Content-Type application/json. Read the JSON reply to confirm each save.';
}
'''

shared_dir = os.path.join(S, 'base44', 'shared')
for f in sorted(os.listdir(shared_dir)):
    t = fix_server_imports(rd(os.path.join(shared_dir, f)))
    p = os.path.join(HQ, 'server', 'shared', f)
    if f == 'hud.ts':
        t += HUD_RULE_TS
    if f == 'after-call-bridge.ts':
        t = must_sub(r"export function buildTranscriptPrompt\(\{ receiptId, callTail, callStatus, hudAppId \}\)",
                     "export function buildTranscriptPrompt({ receiptId, callTail, callStatus, hudAppId, hudUrl })", t, f)
        t = must_sub(r"'Use the authenticated HUD backend functions for app ' \+ hudAppId \+ ': call getContext, then save the owner task with upsertTask before executing it\.',",
                     "hudEndpointRule(hudUrl),\n  'For Agency HQ app ' + hudAppId + ': call getContext, then save the owner task with upsertTask before executing it.',", t, f)
        t = must_sub(r"'HUD PAYLOAD CONTRACT: Call the backend-function tool with app_id, function_name, and payload as an object\. ",
                     "'HUD PAYLOAD CONTRACT: Send the payload as the JSON body of the HTTP POST described above. ", t, f)
        t = must_sub(r"call the callMeRetell backend function with", "call the callMeRetell endpoint with", t, f)
        t = must_sub(r"return \{ ok: true, superagentId: superagentId\.trim\(\), hudAppId: hudAppId\.trim\(\), baseUrl: hudBaseUrl\(superagentId\.trim\(\)\) \};",
                     "return { ok: true, superagentId: superagentId.trim(), hudAppId: hudAppId.trim(), hudUrl: typeof profile?.hud_url === 'string' ? profile.hud_url.trim() : '', baseUrl: hudBaseUrl(superagentId.trim()) };", t, f)
        t = must_sub(r"hudAppId: hud\.hudAppId \}\)", "hudAppId: hud.hudAppId, hudUrl: hud.hudUrl })", t, f)
        t = must_sub(r"(\n \*/\n)", r"\1\nimport { hudEndpointRule } from './hud.ts';\n", t, f)
    wr(p, t)

fn_dir = os.path.join(S, 'base44', 'functions')
names = sorted(os.listdir(fn_dir))
for n in names:
    t = fix_server_imports(rd(os.path.join(fn_dir, n, 'entry.ts')))
    if n == 'connections':
        t = must_sub(r"const fn = \(name\) => origin \+ '/functions/' \+ name;", "const fn = (name) => origin + '/api/hq/' + name;", t, n)
    if n == 'upsertProfile':
        t = must_sub(r"'hud_app_id', 'owner_name'\]", "'hud_app_id', 'owner_name', 'hud_url']", t, n)
    if n == 'afterCall':
        # Accept the scheduled workflow (x-hud-key) as well as a signed in admin.
        t = must_sub(r"  let user;\n  try \{ user=await b\.auth\.me\(\); \} catch \{ return Response\.json\(\{error:'unauthorized'\},\{status:401\}\); \}\n  if\(user\?\.role!=='admin'\) return Response\.json\(\{error:'forbidden'\},\{status:403\}\);",
                     "  const provided=req.headers.get('x-hud-key');\n  const expected=provided?await getKey('HUD_KEY',b):null;\n  if(!(expected&&provided===expected)){\n    let user;\n    try { user=await b.auth.me(); } catch { return Response.json({error:'unauthorized'},{status:401}); }\n    if(user?.role!=='admin') return Response.json({error:'forbidden'},{status:403});\n  }", t, n)
    if n == 'callMe':
        t = must_sub(r"function buildPrompt\(firstName, hudAppId\) \{", "function buildPrompt(firstName, hudAppId, hudUrl) {", t, n)
        t = must_sub(r"'using the native authenticated backend-function tool: getContext for HUD app ' \+\n\s*hudAppId \+ ' with empty payload\. Its verified admin-session access is supported\. ' \+",
                     "'by calling getContext for Agency HQ app ' + hudAppId + ' with an empty JSON body, as follows. ' + hudEndpointRule(hudUrl) + ' ' +", t, n)
        t = must_sub(r"const prompt = buildPrompt\(firstName, hudAppId\);",
                     "const prompt = buildPrompt(firstName, hudAppId, typeof profile?.hud_url === 'string' ? profile.hud_url.trim() : '');", t, n)
        t = must_sub(r"(import [^\n]*\n)", r"\1import { hudEndpointRule } from '../shared/hud.ts';\n", t, n)
    if n == 'retellWebhook':
        t = must_sub(r"async function dispatchBackground\(\{ receipts, logs, pat, callId, transcript, callStatus, callAnalysis, receiptId, baseUrl \}\) \{",
                     "async function dispatchBackground({ receipts, logs, pat, callId, transcript, callStatus, callAnalysis, receiptId, baseUrl, hudUrl }) {", t, n)
        t = must_sub(r"call the callMeRetell backend function with", "call the callMeRetell endpoint with", t, n)
        t = must_sub(r"(    'Never invent missing words; latest correction wins; no outreach to real people\.';)",
                     r"    hudEndpointRule(hudUrl) + ' ' +\n\1", t, n)
        t = must_sub(r"callAnalysis, receiptId: receipt\.id, baseUrl \}\)",
                     "callAnalysis, receiptId: receipt.id, baseUrl, hudUrl: typeof profile?.hud_url === 'string' ? profile.hud_url.trim() : '' })", t, n)
        t = must_sub(r"(import [^\n]*\n)", r"\1import { hudEndpointRule } from '../shared/hud.ts';\n", t, n)
    wr(os.path.join(HQ, 'server', 'functions', n + '.ts'), t)

reg = ['// Agency HQ endpoints, served by src/routes/api/hq/$name.js at /api/hq/<name>.',
       '// Server only. Each handler takes the incoming Request and returns a Response.']
for n in names:
    reg.append(f"import {n} from './functions/{n}.ts';")
reg.append('')
reg.append('const HANDLERS = { ' + ', '.join(names) + ' };')
reg.append('')
reg.append('export function getHandler(name) {')
reg.append("  return Object.prototype.hasOwnProperty.call(HANDLERS, name) ? HANDLERS[name] : null;")
reg.append('}')
reg.append('')
reg.append('export const HANDLER_NAMES = Object.keys(HANDLERS);')
wr(os.path.join(HQ, 'server', 'registry.server.ts'), '\n'.join(reg) + '\n')

# ---------------------------------------------------------------- frontend
SKIP_TOP = {'main.jsx', 'index.css'}
src_dir = os.path.join(S, 'src')

HUD_COLORS = {'bg': '#051838', 'panel': '#071A3A', 'border': '#14356B', 'text': '#EAF4FF', 'text2': '#7FB2E8',
              'faint': '#3E6AA8', 'accent': '#52B5FF', 'green': '#3DDC84', 'amber': '#E8B45A', 'red': '#E5533D'}

def fix_front(t, rel):
    # @/x -> @/agency-hq/x, except the app's own client, which we wrap.
    t = re.sub(r"(['\"])@/", r"\1@/agency-hq/", t)
    # hud-* theme colours become literal values (no tailwind.config change needed).
    def col(m):
        return f"{m.group(1)}-[{HUD_COLORS[m.group(2)]}]"
    return t

for dirpath, dirs, files in os.walk(src_dir):
    for f in files:
        full = os.path.join(dirpath, f)
        rel = os.path.relpath(full, src_dir)
        if rel in SKIP_TOP:
            continue
        t = rd(full)
        t = fix_front(t, rel)
        if rel.endswith('.css'):
            # Font @imports break the whole lazy chunk when the font host is blocked;
            # fonts load from runtime link tags in AgencyHQApp.jsx instead.
            t = re.sub(r"@import url\(['\"]?https://fonts\.googleapis\.com[^)]*\);?\n?", '', t)
        if rel == 'App.jsx':
            rel = 'AgencyHQApp.jsx'
        if rel == os.path.join('api', 'base44Client.js'):
            t = ("// Agency HQ uses the app's own Base44 client. On the new app format there are no\n"
                 "// backend functions, so functions.invoke goes to the HQ server routes instead.\n"
                 "import { base44 as appClient } from '@/api/base44Client';\n"
                 "import { invoke } from '@/agency-hq/api/hqFunctions';\n\n"
                 "const functions = { invoke };\n\n"
                 "export const base44 = new Proxy(appClient, {\n"
                 "  get(target, prop, receiver) {\n"
                 "    if (prop === 'functions') return functions;\n"
                 "    return Reflect.get(target, prop, receiver);\n"
                 "  },\n"
                 "});\n")
        wr(os.path.join(HQ, rel), t)

# hud-* colour utilities: v3 defined them in tailwind.config.js. v4 ships them as plain CSS
# in agency-hq.css, generated from the classes the package actually uses.
used = set()
for dirpath, dirs, files in os.walk(HQ):
    if 'server' in dirpath: continue
    for f in files:
        if f.endswith(('.jsx', '.js', '.css')):
            for m in re.finditer(r"(?<![\w-])((?:[a-z-]+:)*)(bg|text|border)-hud-(bg|panel|border|text2|text|faint|accent|green|amber|red)(?:/(\d+))?(?![\w-])", rd(os.path.join(dirpath, f))):
                used.add(m.groups())
PROP = {'bg': 'background-color', 'text': 'color', 'border': 'border-color'}
PSEUDO = {'hover:': ':hover', 'focus-visible:': ':focus-visible', 'disabled:': ':disabled', 'focus:': ':focus'}
def rgb(h, a):
    h = h.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f'rgb({r} {g} {b} / {a})'
rules = []
for variants, kind, name, op in sorted(used, key=lambda x: (x[0], x[1], x[2], x[3] or '')):
    cls = f"{variants}{kind}-hud-{name}" + (f"/{op}" if op else '')
    sel = '.' + re.sub(r'([:/])', r'\\\1', cls)
    if variants == 'placeholder:':
        sel += '::placeholder'
    elif variants:
        if variants not in PSEUDO: sys.exit('unknown variant ' + variants)
        sel += PSEUDO[variants]
    val = HUD_COLORS[name] if not op else rgb(HUD_COLORS[name], int(op) / 100)
    rules.append(f"{sel} {{ {PROP[kind]}: {val}; }}")
HUD_CSS = "\n/* hud-* colours (v3 had them in tailwind.config.js) */\n" + "\n".join(rules) + "\n"

wr(os.path.join(HQ, 'api', 'hqFunctions.js'), '''// Calls an Agency HQ server route (/api/hq/<name>) with the visitor's Base44 session.
// Returns { data, status } like the SDK's functions.invoke, and throws an error with
// .status and .response = { status, data } on a non 2xx answer.
import { getAccessToken } from '@base44/sdk';

export async function invoke(name, payload) {
  const token = typeof window === 'undefined' ? null : getAccessToken();
  const res = await fetch('/api/hq/' + encodeURIComponent(name), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) },
    body: JSON.stringify(payload ?? {}),
  });
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = text; }
  if (!res.ok) {
    const message = (data && (data.error || data.message)) || ('Request failed with status code ' + res.status);
    const err = new Error(typeof message === 'string' ? message : 'Request failed');
    err.status = res.status;
    err.data = data;
    err.response = { status: res.status, data };
    throw err;
  }
  return { data, status: res.status };
}
''')

# Styles: the package's own CSS minus the Tailwind directives and the font @import.
css = rd(os.path.join(src_dir, 'index.css'))
css = re.sub(r"@import url\([^)]*\);\n", '', css)
for d in ('@tailwind base;', '@tailwind components;', '@tailwind utilities;'):
    css = css.replace(d, '')
# Drop the @apply block (the app's own index.css already has it).
css = re.sub(r"@layer base \{\s*\*\s*\{\s*@apply[^}]*\}\s*body\s*\{\s*@apply[^}]*\}\s*\}", '', css)
# Unwrap the theme variables from @layer base: Tailwind only allows @layer next to @tailwind.
out, depth, skip = [], 0, []
i = 0
while i < len(css):
    if css.startswith('@layer base {', i):
        skip.append(depth); depth += 1; i += len('@layer base {'); continue
    ch = css[i]
    if ch == '{': depth += 1
    elif ch == '}':
        depth -= 1
        if skip and skip[-1] == depth:
            skip.pop(); i += 1; continue
    out.append(ch); i += 1
css = ''.join(out)
if '@layer' in css or '@apply' in css or '@tailwind' in css: sys.exit('css still has tailwind directives')
wr(os.path.join(HQ, 'agency-hq.css'), css + HUD_CSS)

# Mount: client only, lazy, SSR safe.
wr(os.path.join(HQ, 'Mount.jsx'), '''// Renders Agency HQ in the browser only. The server sends a dark splash; the app
// (React Router inside) loads after hydration, so nothing touches window on the server.
import { lazy, Suspense, useEffect, useState } from 'react';

const AgencyHQApp = lazy(() => import('./AgencyHQApp.jsx'));

function Splash() {
  return <div style={{ position: 'fixed', inset: 0, background: '#051838' }} />;
}

export default function AgencyHQMount() {
  const [ready, setReady] = useState(false);
  useEffect(() => { setReady(true); }, []);
  if (!ready) return <Splash />;
  return (
    <Suspense fallback={<Splash />}>
      <AgencyHQApp />
    </Suspense>
  );
}
''')

app = rd(os.path.join(HQ, 'AgencyHQApp.jsx'))
app = must_sub(r"(import \{ Toaster \}[^\n]*\n)", r"\1import './agency-hq.css'\nimport HudUrlSync from './HudUrlSync'\n", app, 'AgencyHQApp')
app = must_sub(r"(          <ScrollToTop />\n)", r"\1          <HudUrlSync />\n", app, 'AgencyHQApp')
wr(os.path.join(HQ, 'AgencyHQApp.jsx'), app)

wr(os.path.join(HQ, 'HudUrlSync.jsx'), '''// Saves this app's published address on the Profile (hud_url), so Jarvis's after-call
// and call-me work knows where the HQ endpoints are. Skips the editor preview (an iframe).
import { useEffect } from 'react';
import { useAuth } from '@/agency-hq/lib/AuthContext';
import { invoke } from '@/agency-hq/api/hqFunctions';

let done = false;

export default function HudUrlSync() {
  const { isAuthenticated, user } = useAuth();
  useEffect(() => {
    if (done || !isAuthenticated || user?.role !== 'admin') return;
    if (window.self !== window.top || window.location.protocol !== 'https:') return;
    done = true;
    invoke('upsertProfile', { hud_url: window.location.origin }).catch(() => { done = false; });
  }, [isAuthenticated, user]);
  return null;
}
''')

# Google fonts: runtime link tag instead of a CSS @import.
app = rd(os.path.join(HQ, 'AgencyHQApp.jsx'))
app = must_sub(r"(import HudUrlSync from './HudUrlSync'\n)",
               r"""\1
if (typeof document !== 'undefined' && !document.getElementById('agency-hq-fonts')) {
  [
    'https://fonts.googleapis.com/css2?family=Geist:wght@100..900&family=Geist+Mono:wght@100..900&display=swap',
    'https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap',
  ].forEach((href, i) => {
    const link = document.createElement('link');
    link.id = i ? 'agency-hq-fonts-' + i : 'agency-hq-fonts';
    link.rel = 'stylesheet';
    link.href = href;
    document.head.appendChild(link);
  });
}
""", app, 'AgencyHQApp')
wr(os.path.join(HQ, 'AgencyHQApp.jsx'), app)

# ---------------------------------------------------------------- routes
wr(os.path.join(O, 'src', 'routes', 'index.jsx'), '''import { createFileRoute } from "@tanstack/react-router";
import AgencyHQMount from "@/agency-hq/Mount";

export const Route = createFileRoute("/")({
  head: () => ({ meta: [{ title: "Agency HQ" }] }),
  component: AgencyHQMount,
});
''')
wr(os.path.join(O, 'src', 'routes', '$.jsx'), '''import { createFileRoute } from "@tanstack/react-router";
import AgencyHQMount from "@/agency-hq/Mount";

// Every other page (pipeline, leads, settings, login...) is handled by Agency HQ's own router.
export const Route = createFileRoute("/$")({
  head: () => ({ meta: [{ title: "Agency HQ" }] }),
  component: AgencyHQMount,
});
''')
wr(os.path.join(O, 'src', 'routes', 'api', 'hq', '$name.js'), '''import { createFileRoute } from "@tanstack/react-router";

// Agency HQ endpoints: POST /api/hq/<name>. Jarvis and Retell call them with the
// x-hud-key header; the HQ pages call them with the signed in owner's session.
// retellWebhook is public and checks Retell's signature itself.
async function handle({ request, params }) {
  const { getHandler } = await import("@/agency-hq/server/registry.server");
  const fn = getHandler(params.name);
  if (!fn) return Response.json({ error: "not_found", name: params.name }, { status: 404 });
  return fn(request);
}

export const Route = createFileRoute("/api/hq/$name")({
  server: {
    handlers: { GET: handle, POST: handle, OPTIONS: handle },
  },
});
''')

print('built', OUT)
print('functions', len(names), names)

# ---------------------------------------------------------------- lean (v4.1)
# Reuse what every new Base44 app already ships: its sign in (AuthContext, login pages,
# query client), its shadcn UI components and cn(). Drop the old /classic page.
AUTH = """// Agency HQ uses the app's own sign in: src/lib/AuthContext.jsx, mounted in __root.jsx.
import { useAuth as useAppAuth } from '@/lib/AuthContext';

export const AuthProvider = ({ children }) => children;

export function useAuth() {
  const a = useAppAuth();
  return { ...a, authChecked: !a.isLoadingAuth, isLoadingPublicSettings: false, appPublicSettings: null, checkUserAuth: a.refresh };
}
"""
wr(os.path.join(HQ, 'lib', 'AuthContext.jsx'), AUTH)

APP = """import { useEffect } from 'react'
import { BrowserRouter as Router, Route, Routes, Link } from 'react-router-dom'
import { Toaster } from '@/components/ui/toaster'
import './agency-hq.css'
import HudUrlSync from './HudUrlSync'
import ScrollToTop from './components/ScrollToTop'
import UserNotRegisteredError from '@/agency-hq/components/UserNotRegisteredError'
import { useAuth } from '@/agency-hq/lib/AuthContext'
import Hud from '@/agency-hq/pages/hq/Hud'
import Pipeline from '@/agency-hq/pages/hq/Pipeline'
import Leads from '@/agency-hq/pages/hq/Leads'
import LeadDetail from '@/agency-hq/pages/hq/LeadDetail'
import Campaigns, { CampaignDetail } from '@/agency-hq/pages/hq/Campaigns'
import Clients from '@/agency-hq/pages/hq/Clients'
import Results from '@/agency-hq/pages/hq/Results'
import Settings from '@/agency-hq/pages/Settings'

if (typeof document !== 'undefined' && !document.getElementById('agency-hq-fonts')) {
  [
    'https://fonts.googleapis.com/css2?family=Geist:wght@100..900&family=Geist+Mono:wght@100..900&display=swap',
    'https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap',
  ].forEach((href, i) => {
    const link = document.createElement('link')
    link.id = i ? 'agency-hq-fonts-' + i : 'agency-hq-fonts'
    link.rel = 'stylesheet'
    link.href = href
    document.head.appendChild(link)
  })
}

const Spinner = () => (
  <div className="fixed inset-0 flex items-center justify-center" style={{ background: '#051838' }}>
    <div className="w-8 h-8 border-4 border-slate-700 border-t-sky-300 rounded-full animate-spin"></div>
  </div>
)

function SignIn() {
  const { navigateToLogin } = useAuth()
  useEffect(() => { navigateToLogin() }, [])
  return <Spinner />
}

function NotFound() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-3" style={{ background: '#051838', color: '#EAF4FF' }}>
      <p>Page not found.</p>
      <Link to="/" style={{ color: '#52B5FF' }}>Back to your HUD</Link>
    </div>
  )
}

function AuthenticatedApp() {
  const { isLoadingAuth, isAuthenticated, authError } = useAuth()
  if (isLoadingAuth) return <Spinner />
  if (authError?.type === 'user_not_registered') return <UserNotRegisteredError />
  if (!isAuthenticated) return <SignIn />
  return (
    <Routes>
      <Route path="/" element={<Hud />} />
      <Route path="/pipeline" element={<Pipeline />} />
      <Route path="/leads" element={<Leads />} />
      <Route path="/leads/:id" element={<LeadDetail />} />
      <Route path="/campaigns" element={<Campaigns />} />
      <Route path="/campaigns/:id" element={<CampaignDetail />} />
      <Route path="/clients" element={<Clients />} />
      <Route path="/results" element={<Results />} />
      <Route path="/settings" element={<Settings />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}

export default function App() {
  return (
    <Router>
      <ScrollToTop />
      <HudUrlSync />
      <AuthenticatedApp />
      <Toaster />
    </Router>
  )
}
"""
wr(os.path.join(HQ, 'AgencyHQApp.jsx'), APP)

# Point UI components and cn() at the app's own copies.
for dirpath, dirs, files in os.walk(HQ):
    if os.sep + 'server' in dirpath: continue
    for f in files:
        if not f.endswith(('.jsx', '.js')): continue
        fp = os.path.join(dirpath, f); s = rd(fp)
        s2 = s.replace("@/agency-hq/components/ui/", "@/components/ui/").replace("@/agency-hq/lib/utils", "@/lib/utils")
        if s2 != s: wr(fp, s2)

# The app's own sign in pages, at the paths its login redirect uses.
for route, comp in (('login', 'LoginPage'), ('register', 'RegisterPage'), ('forgot-password', 'ForgotPasswordPage'),
                    ('reset-password', 'ResetPasswordPage'), ('mfa', 'MfaPage')):
    wr(os.path.join(O, 'src', 'routes', route + '.jsx'),
       f'import {{ createFileRoute }} from "@tanstack/react-router";\nimport {{ {comp} }} from "@/components/auth/{comp}";\n\n'
       f'export const Route = createFileRoute("/{route}")({{ ssr: false, component: {comp} }});\n')

# ---------------------------------------------------------------- slim
# Ship only files the app actually imports: the builder retypes every file, so
# unused template leftovers (46 of 53 shadcn components, old widgets) cost students time.
import subprocess
_r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slim_agency_hq.py'), HQ, '--delete'], capture_output=True, text=True)
print(_r.stdout.splitlines()[0] if _r.stdout else _r.stderr)
if _r.returncode: sys.exit('slim failed: ' + _r.stderr)

# ---------------------------------------------------------------- strip comments
# Fewer characters for the builder to retype. Needs esbuild (npx); skipped if missing.
import shutil as _sh
_esb = _sh.which('esbuild') or os.path.join(ROOT, 'node_modules', '.bin', 'esbuild')
if not os.path.exists(_esb):
    _esb = None
if _esb:
    n = 0
    for dirpath, dirs, files in os.walk(O):
        for f in files:
            if f.endswith(('.jsx', '.js', '.ts')) and f != 'routeTree.gen.ts':
                fp = os.path.join(dirpath, f)
                r = subprocess.run([_esb, fp, '--loader:.js=jsx', '--loader:.jsx=jsx', '--jsx=preserve', '--legal-comments=none', '--log-level=error', '--outfile=' + fp + '.tmp'], capture_output=True, text=True)
                if r.returncode: sys.exit('esbuild failed on ' + fp + ': ' + r.stderr)
                os.replace(fp + '.tmp', fp); n += 1
    print('comments stripped from', n, 'files')
else:
    print('esbuild not found: comments kept')

# ---------------------------------------------------------------- docs
PROMPT = """Install the attached Agency HQ v4.1.0 package into this app. It is built for this app's format (TanStack Start) and only adds files. It is large, so do it in batches over as many turns as you need, folder by folder, and copy each file's content exactly as it is in the zip.
Batch 1: base44/entities (19 tables; if User.jsonc matches your User table, leave it), base44/workflows, src/agency-hq/server and src/routes/api/hq/$name.js.
Batch 2: everything else in src/agency-hq (lib, api, hooks, components, pages and the files at its top).
Batch 3: every file in src/routes from the package (index.jsx replaces the placeholder page; $.jsx, login.jsx, register.jsx, forgot-password.jsx, reset-password.jsx, mfa.jsx), then add react-router-dom ^6.28.0 and retell-client-js-sdk 3.0.3 to package.json and install them.
The package uses this app's own components/ui, lib/utils, lib/AuthContext and components/auth files: keep them as they are.
Do not change any other file of this app and never rewrite or simplify package code. After each batch, say which batch is done and continue with the next one without waiting for me.
At the end, run the build and fix only genuine build errors, register the workflow to POST /api/hq/afterCall every 5 minutes, and report every table, the build result, the workflow status, and the status code of an empty POST to /api/hq/connections, /api/hq/sendCheck, /api/hq/retellWebhook and /api/hq/jarvisVoice (none may be 404). Do not publish."""

INSTALL = f"""# Agency HQ v4.1.0 (Jarvis HUD + CRM + cinematic voice): install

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
{PROMPT}
```

## Keys

Settings, Connections: every key has a ? with what it is and where to get it, and is saved in the app's locked Vault table. The HUD key is created automatically. Base44 Secrets with the names below still work and take priority over the Vault.

| Secret | Needed for | How to get it |
|---|---|---|
| JARVIS_NATIVE_TOKEN | Talk (Base44 mode), after-call handover to Jarvis | Jarvis agent: Agent settings, Developer, Create access token, One app or Superagent, the entry with the Agent badge, Full access |
| HUD_KEY | Jarvis and Retell calling the HQ endpoints | Created by the app. Settings, Connections, HUD key, Get it for Jarvis |
| RETELL_API_KEY | Retell voice, Call me, the after-call webhook check | Retell dashboard, API Keys |
| FISH_API_KEY | Optional: the Jarvis voice in Base44 mode | fish.audio, API Keys |
"""
wr(os.path.join(OUT, 'INSTALL.md'), INSTALL)
wr(os.path.join(OUT, 'install-prompt.txt'), PROMPT + '\n')

rs = rd(os.path.join(SRC, 'retell-setup.md')).replace('/functions/', '/api/hq/').replace('function addresses are its published address plus /api/hq/<name>', 'endpoint addresses are its published address plus /api/hq/<name>')
wr(os.path.join(OUT, 'retell-setup.md'), rs)
wr(os.path.join(OUT, 'TALK-MODE-NOTES.md'), rd(os.path.join(SRC, 'TALK-MODE-NOTES.md')))
notes = """# Release notes

## v4.1.0 (30 Nov 2026)
Built for Base44's new app format (TanStack Start). v3.16.1 could not be installed on any app created since 19 Oct 2026: the builder refused it, and new apps do not deploy base44/functions.
1. Add only: the app lives in src/agency-hq with its own router, mounted by src/routes/index.jsx and src/routes/$.jsx, browser only. No core file of the app is replaced.
2. The 20 backend functions run unchanged as server routes at /api/hq/<name> (src/routes/api/hq/$name.js and src/agency-hq/server). The pages call them through the same functions.invoke code as before.
3. Jarvis and Retell call /api/hq/<name> with the x-hud-key header. The workflow runs as the app admin; afterCall accepts the admin or the HUD key.
4. Profile.hud_url: the HUD saves its published address, and the after-call and call-me prompts tell Jarvis to call the HQ endpoints over HTTP instead of the backend-function tool.
5. hud-* colours ship as plain CSS (agency-hq.css), so tailwind.config.js stays untouched. Geist fonts load at runtime.
6. Previews folder removed from the zip (5 MB smaller).\n\n## v4.1.0 (1 Dec 2026)\nOnly the files the app imports: 54 unused files removed (46 shadcn components, OAuthConsent, old HudRing, StatTiles, ActivityLogView and TalkPanelV2, two hooks, utils). Five install batches instead of six. Space Grotesk and JetBrains Mono load from a runtime link tag instead of a CSS @import, so a blocked font host no longer stops the HUD loading.

"""
wr(os.path.join(OUT, 'RELEASE-NOTES.md'), notes + rd(os.path.join(SRC, 'RELEASE-NOTES.md')).split('\n', 1)[1])

import zipfile
zp = os.path.join(REPO, 'course', 'downloads', 'jarvis-2', 'agency-hq-v4.1.0.zip')
if os.path.exists(zp): os.remove(zp)
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirs, files in os.walk(OUT):
        for f in sorted(files):
            full = os.path.join(dirpath, f)
            z.write(full, os.path.relpath(full, os.path.dirname(OUT)))
print('zip', zp, os.path.getsize(zp))
