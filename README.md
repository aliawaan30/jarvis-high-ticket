# Jarvis 2.0 high ticket

Everything that ships to high ticket students, and the course source behind it.

| Path | What |
| --- | --- |
| hub/ | The onboarding hub at onboarding.theaiagencybuilder.com (Netlify, base directory hub). See hub/README.md. |
| skills/ | Every Jarvis 2.0 skill. hub/content/packs.json decides which zip each one ships in. See skills/README.md. |
| apps/agency-hq/ | The Agency HQ app (the HUD), v4.1.0, as plain files. The build zips it. INSTALL.md and install-prompt.txt explain the install. |
| course/studio/ | Blake's lesson source and editor. The hub shows these lessons as Training (hub/content/training.json). |
| docs/jarvis-2/ | INSTALL.md, shipped inside the core pack. |
| docs/decisions/ | Decisions with their reasons. |
| scripts/build_hub.py | Builds every pack and the hub. Run locally: python3 scripts/build_hub.py |

Shipping a change: edit, bump the skill's Version line (or the HUD version in packs.json), update the pack note, push to main. Netlify rebuilds and uploads changed packs.

Old research, test runs, reviews, references and the v3 HUD source were moved out of main on 1 Dec 2026. They are kept in the tag archive-2026-12-01 (git checkout archive-2026-12-01).
