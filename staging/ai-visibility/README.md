# AI Visibility (staging)

Update 2 Dec 2026: the full skill is live as Module 8. It moved to skills/jarvis-ai-visibility, ships in the visibility pack, and lessons 00 to 12 are hub Training (course/studio/data/lessons/m8-*.json). Still staged here: the lite skill, Skool text, test kit, samples and the markdown lesson sources.

Staged on 2 December 2026. Nothing in this folder ships: it sits outside the paths Netlify watches (hub, skills, apps, scripts, course/studio/data, docs/jarvis-2), and the skills are not in hub/content/packs.json.

## Contents
1. jarvis-ai-visibility-lite: free course skill (Snapshot and Coach, lessons 1 to 3). Version 2026-12-03.1.
2. jarvis-ai-visibility: high ticket skill (Snapshot, Full audit, Foundation Sprint, Monthly Care, Sell, Coach, premium report). Version 2026-12-03.1.
3. ai-visibility-training: lessons 1 to 10, rules sheet, graduation checklist, recording guide.
4. test-kit: Base44 test plan and results sheet.
5. samples: premium Snapshot and monthly report examples (made-up client).

## To go live (later, on purpose)
1. Free: move jarvis-ai-visibility-lite into skills/, add it to the free pack in hub/content/packs.json, add the lessons 1 to 3 to the free course.
2. High ticket: move jarvis-ai-visibility into skills/, add it to a pack in hub/content/packs.json (websites pack or a new AI Visibility module), add lessons 4 to 10 and a hub page.
3. Commit and push. That push will build and deploy on Netlify.

Tested on Base44 (2 Dec): install, website checker, Snapshot, Base44 AI visibility test. Still to test: Jarvis editing a client site, scheduled Monthly Care, premium report artifact, coach and guardrails.
