---
module: 1
slug: jarvis
title: Jarvis 2.0 and your HUD
short: Upgrade Jarvis and set up your command centre.
time: About 45 minutes
outcome: Jarvis 2.0 is running your agency with you, your goal is set, and your HUD shows everything on one screen.
gate: A Jarvis on Base44, on the Builder plan or higher.
packs: core, hud
missions: 1 to 3
---

This is the foundation. Do it in one sitting, ideally on your onboarding call. After the upgrade, Jarvis leads every step with you.

Three stages: upgrade Jarvis (10 minutes), build your HUD (25 minutes), then connect them (10 minutes).

# Upgrade Jarvis

## Open your Jarvis {1 min}

Jarvis is your Base44 personal agent. If you already have Jarvis from the free course, use that one. It keeps what it knows about you.

1. In Base44, click Personal Agent in the left menu.

2. Pick your Jarvis from the agent list at the top left. No Jarvis yet? Do the New to Jarvis page first (under Start here).

> see: Your Jarvis chat is open.
> fix: Can't find it? Personal Agent is in the left menu on the Base44 home page. Ask in your Discord channel if you're stuck.

## Upgrade to Jarvis 2.0 {5 min}

One file and one message. From here, Jarvis guides you through every step.

[[pack:core]]

1. Download the Jarvis 2.0 file above. Don't unzip it.

2. In the Jarvis chat, click + and attach the file.

3. Paste the message below in the same message and send.

```prompt Send to Jarvis, with the file attached
Hey Jarvis, upgrade me to Jarvis 2.0. Everything you need is in the attached file. Follow its install steps in order, keep what you already know about me, and walk me through anything I need to do.
```

> see: Jarvis replies that it's upgrading you and will walk you through everything.
> fix: If the file sends on its own before your message, just send the message next. Jarvis picks it up.

## Answer Jarvis's questions {2 min}

Jarvis asks only what it needs: your monthly target, sales calls a week, when you want your check-ins, how many leads a day, and your city.

1. Answer all the questions in one reply.

2. If Jarvis asks you to switch on a setting, open Agent Settings, Security, and switch on Update data. Then tell Jarvis it's on.

> see: Jarvis says "You're on Jarvis 2.0", with your goal, your check-ins and the plan ahead.
> fix: Not sure on a target? Pick a number you'd be proud of in 90 days. You can change it later.

## Save your update link {1 min}

When we improve a skill, Jarvis can check this link and update itself. Your link is personal. Don't share it.

[[updatelink]]

```prompt Send to Jarvis
Save this as my Jarvis 2.0 update link: {{update_link}}
```

> see: Jarvis confirms it saved your update link.
> fix: No link showing above? Refresh this page. Still nothing, press "I'm stuck".

# Build your HUD

## Ask Jarvis to start your HUD {1 min}

Your HUD (Agency HQ) is where you see your whole agency: what needs you, your pipeline, leads, campaigns and results.

Nothing to attach here. Jarvis already has the HQ skill: it came inside the Jarvis 2.0 file. The HUD app file comes two steps later, and it goes to the Base44 builder, not to Jarvis.

```prompt Send to Jarvis
Let's set up my Agency HQ. Use the jarvis-hq skill and guide me one step at a time: tell me exactly what to click, what to send, and what I should see.
```

> see: Jarvis starts with how to create your app.
> fix: If Jarvis asks you to reply "go", reply go.

## Create your app {2 min}

Base44 doesn't have a blank app button, so you ask its builder for an empty app.

1. In Base44, go to the main page where you build new apps.

2. Paste the message below into the build box and send it.

3. Wait for it to finish. Leave the app open.

```prompt Send to the Base44 build box
Create an empty app named Agency HQ. Only a single blank placeholder page. Do not add features, entities or designs yet. I will install a package next.
```

> see: A new app named Agency HQ with one blank page.
> fix: If the builder adds anything else, that's fine. The package replaces it.

## Install your HUD {20 min}

This puts the full HUD into your new app. The builder copies it in three batches. Leave it running until it reports back. Base44 shows a few safety screens on the way. They're normal.

[[pack:hud]]

1. Download the Agency HQ file above. Don't unzip it.

2. In your Agency HQ app's builder chat, click + and attach the file.

3. Paste the install message below in the same message and send.

4. Press Approve on each card Base44 shows (installing packages, copying files, adding screens, testing functions).

5. If the builder stops between batches or asks to continue, reply continue. If it says the package doesn't fit or offers a "classic app", reply: This package is built for this app's format. Install it as written, in batches.

6. A "Set secrets" form appears: press Skip. You add these in your HUD in a minute.

7. When it finishes, screenshot its report and send it to Jarvis.

```prompt Send to the Agency HQ builder, with the file attached
Install the attached Agency HQ v4.1.0 package into this app. It is built for this app's format (TanStack Start) and only adds files. It is large, so do it in batches over as many turns as you need, folder by folder, and copy each file's content exactly as it is in the zip.
Batch 1: base44/entities (19 tables; if User.jsonc matches your User table, leave it), base44/workflows, src/agency-hq/server and src/routes/api/hq/$name.js.
Batch 2: everything else in src/agency-hq (lib, api, hooks, components, pages and the files at its top).
Batch 3: every file in src/routes from the package (index.jsx replaces the placeholder page; $.jsx, login.jsx, register.jsx, forgot-password.jsx, reset-password.jsx, mfa.jsx), then add react-router-dom ^6.28.0 and retell-client-js-sdk 3.0.3 to package.json and install them.
The package uses this app's own components/ui, lib/utils, lib/AuthContext and components/auth files: keep them as they are.
Do not change any other file of this app and never rewrite or simplify package code. After each batch, say which batch is done and continue with the next one without waiting for me.
At the end, run the build and fix only genuine build errors, register the workflow to POST /api/hq/afterCall every 5 minutes, and report every table, the build result, the workflow status, and the status code of an empty POST to /api/hq/connections, /api/hq/sendCheck, /api/hq/retellWebhook and /api/hq/jarvisVoice (none may be 404). Do not publish.
```

> see: The report shows 19 tables, the build passing, the workflow active and no 404 on the four test calls, and Jarvis says it looks right.
> fix: If something is missing, Jarvis gives you the exact message to send the builder.

## Publish your HUD {2 min}

Publishing makes your HUD live.

1. Click Publish. When it finishes, click Publish once more, so the server code and the pages go live together.

2. Open your published app and log in.

> see: Your HUD opens: the ring, your missions and Talk to Jarvis.
> fix: If you only see an error, tell Jarvis. It gives you a one line fix for the builder.

# Connect and go

## Connect Jarvis and your HUD {5 min}

Everything connects in one screen: your HUD, Settings, Connections. Every line has a ? that explains it.

1. In Jarvis: Agent Settings, Developer, Create access token. Choose One app or Superagent, pick the one with the Agent badge, and choose Full access. Copy it.

2. In your HUD: Settings, Connections, Jarvis access. Paste it and press Save straight away.

3. On the HUD key line, press Get it for Jarvis, then Copy. Paste it into your Jarvis chat and send.

4. Still in HUD Settings, add your Jarvis agent ID (the 24 characters after /agents/ in Jarvis, Agent Settings, Developer) and your first name. For voice, choose Browser voice.

5. In Jarvis: Agent Settings, General. Check Cross-app data access is set to All apps.

6. Back in Connections, press Test Jarvis connection. Then send the message below.

```prompt Send to Jarvis
Done. Check that my Agency HQ is fully connected, and tell me when everything is ready.
```

> see: Test Jarvis connection says "Jarvis is connected", and Jarvis says your HQ is ready.
> fix: The test tells you exactly what's wrong (the token or the agent ID). Fix that one thing and test again.

## Talk to Jarvis {2 min}

Your first conversation with Jarvis, from your own HUD.

1. Press Talk to Jarvis on your HUD, or tap the triangle in the middle.

2. Or type in the Message Jarvis box under the pipeline.

```prompt Say or type
What's next?
```

> see: Jarvis answers, out loud or under the box.
> fix: Voice not working? Typing in Message Jarvis works the same.

## Put Jarvis and your HUD on your phone {3 min} optional

Both open from your home screen like apps, with no app store needed.

1. **iPhone, in Safari:** open your published HUD. Tap Share (the square with the arrow), then Add to Home Screen, then Add. Then open base44.com, sign in, open Personal Agent and pick Jarvis, and add that page the same way.

2. **Android, in Chrome:** open each one, tap the three dots menu, then Add to home screen (or Install app), then Add.

3. Open each new icon and sign in once. It remembers you after that.

Prefer a store app? Base44 has its own app on the [App Store](https://apps.apple.com/app/base44-build-with-ai/id6757432427) and [Google Play](https://play.google.com/store/apps/details?id=com.base44.android).

[[image:hud-phone.webp|Your HUD on a phone]]

> see: Two icons on your home screen, Agency HQ and Jarvis, each opening straight in.
> fix: No Add to Home Screen option? On iPhone it only shows in Safari, not in Chrome. Asked to sign in every time? Sign in from inside the icon, not in the browser.

## Get your check-ins on WhatsApp or Telegram {1 min} optional

Every working day Jarvis checks in twice: a morning plan and an afternoon progress check.

1. In Jarvis, open Channels.

2. Click Connect next to WhatsApp or Telegram.

3. Scan the code with your phone and send the activation code.

> see: A message from Jarvis arrives on your phone.
> fix: Prefer not to? Skip this. Check-ins still arrive in your Jarvis chat.

## See what you've built {1 min} optional

This is your HUD once leads, emails and calls start moving: today's mission, who needs you, your pipeline and Talk to Jarvis.

[[image:hud-desktop.webp|Your HUD on a computer]]

> see: Yours fills up like this as you work through Modules 2 to 4.
> fix: Yours looks empty? That's normal until your first leads arrive in Module 4.

## Jarvis's live voice (Retell add-on) {5 min} optional

A fast, natural voice for Talk to Jarvis, and Jarvis can phone you. Retell is a separate account that charges by the minute, so check their pricing first.

1. Sign up at [dashboard.retellai.com](https://dashboard.retellai.com/?ref=blake9a) and add a card.

2. In Retell: Settings, API Keys. Copy your key.

3. HUD, Settings, Connections, Live voice: paste it, press Save, then Test key.

4. Press Set up my voice and wait for Done.

5. HUD Settings, Voice: choose Retell voice. Publish your app again.

> see: Jarvis greets you in its voice when you press Talk.
> fix: If you see a warning, keep Browser voice and send Jarvis a screenshot.
