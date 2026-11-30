# Changelog

## 2026-11-27.2 (fixes from the Base44 test report)

- Joins are planned the way the gate measures them, before rendering: air = the quiet left at the end of the
  outgoing piece + the quiet at the start of the incoming one, on the gate's own silence line. Both edges grow
  into the real pause until each join has the gate's minimum + 0.04 s; shorter natural pauses play uncut. A join
  that still can't pass stops the job before any render. The 27.1 fix measured on a stricter line and only grew
  the outgoing side, so the gate still saw 0.02 to 0.08 s. Checked on Ali's intro: 5 joins at 0.00 to 0.06 s
  before, all 10 remaining joins pass after, measured by the gate's method on the cut audio.
- Overlapping cuts (an in-point before the previous out-point) are fixed when tiny and refused otherwise.
- Money and big numbers split by Whisper ('$70' ',000') are joined at transcription, in the shared word loader
  and in auto visuals; a figure whose digits don't match what was said is never shown ($70 instead of $70,000).
- Blake taste with an empty music library: the music check warns (with what to do) instead of failing every draft.
- --script works relative to the job folder; a missing graphics layer names the step to run; the speech track is
  labelled stereo before mixing (ffmpeg 'Cannot select channel layout' on some builds).
- Setup: DeepFilterNet needs PyTorch installed first (instructions fixed). Ads work without the HQ skill: ask for
  the hooks, CTA and colour in one message and give the ad copy in chat.

## 2026-11-27.1 (first real-footage run: Ali's 4K webcam intro)

- Joins: before cutting, every join is checked against the measured audio. A cut that lands in the hiss at the end of a word keeps the word; a cut that catches the start of the next (removed) word backs out of it; a piece that starts after its first sound starts at the quiet before it; sentences said with no pause play as one run; and every real join keeps at least about 0.16 s of pause. This is the bug Jarvis looped on in the 25 Nov Base44 test.
- Headroom: footage with the head at the top edge slides down up to 7% (the shot's top rows extend above it), and push-ins are capped so the top of the head stays in frame.
- Auto numbers get a unit label ("7 YEARS", "70,000 PER MONTH") and sit at chest height, where the captions are, never over the face. Fixed "per month" read as percent.
- Energetic allows 8 push-ins (5 ran out on a 66 s video).
- Transcription falls back to Parakeet (sherpa-onnx, model from GitHub) when faster-whisper or its model server is unavailable. It transcribed the intro with one mishear.
- Landscape sources decode a band around the face only. Filming rules now say why vertical phone footage matters: 4K landscape webcam footage took about 10 minutes to cut on one CPU.

## 2026-11-26.5

- scripts/auto_visuals.py: numbers count up and strong words pop as they're spoken, placed from the transcript (digits or spoken numbers, "ten thousand dollars" becomes $10,000), clear of the hook title, end card and other visuals. Energetic: numbers and words, one per 5 s at most. Standard: numbers, one per 8 s. Calm and blake: none.
- Transitions in reel_assemble.py: a whip into the body on the hook cut (slide plus horizontal smear) for standard and energetic, a short shake at each new beat for energetic.

## 2026-11-26.4 (local QA run)

- Energetic preset pushes in on any content word (standard on strong words), so long lines never sit still; fixed a pacing fail on 2 of 3 test ads.
- Captions sized to Instagram's safe box at full pop, so a 4-word caption can't run under the button column.
- The animated list drifts slowly so the frame never freezes between items.
- Hook title sound changed to a bass hit so one sound can't dominate an ad; energetic allows 5 sound effects in 10 s.

## 2026-11-26.3

- Animation layer for ads (benchmark taste): `hooktitle` (kinetic hook words at the top from 0.00s), `cta` (end card with the ask and an arrow to the button), `steps` (animated list over the dimmed speaker). Numbers and money colour themselves.
- scripts/ad_layers.py adds the hook title and end card to a cut job; scripts/feed_45.py makes the 4:5 Facebook Feed copy.
- Gate: the hook title counts as the hook; the hook title and end card don't count as mid-video visuals.
- SKILL.md ad flow: 3 hooks from one recording, ad layers, feed copy, primary text that works in its first 40 characters.

## 2026-11-26.1

- Room tone: a faint bed (-62 dBFS) under every mix, so pauses and joins never drop to dead silence.
- New gate check "no dead silence" fails any drop to digital silence over 50 ms.
- Drafts sized by length: peak bitrate set so any video lands under 22 MB.
- SKILL.md: stop rule (3 fix rounds, never edit the skill mid-job), ads default to energetic, ad script step, filming rules for headroom and light.

## 2026-11-25.1 (Ali, from Blake's 2026-11-16 editor)

Runs on Base44 and Linux, not only a Mac:
- Free-licence fonts shipped (Inter, Gelasio); captions, visuals and both check sheets no longer crash off a Mac.
- Transcription and the re-listen check use faster-whisper off a Mac.
- Final export at constant quality with a 5 Mbps cap (was a fixed 14 Mbps, ~100 MB a minute).
- Voice clean-up falls back to ffmpeg's denoiser when DeepFilterNet isn't installed.
- Installer fixed; `--update` refreshes scripts, styles and assets and keeps brand, music and projects.

Legal:
- Removed the 243-song catalogue of commercial songs and the code that downloaded it. Only licensed songs
  the creator adds. No song: the draft ships without one and says so.

Two tastes, three presets (references/benchmark.md):
- `taste`: blake (default until the side by side test) or benchmark (29 proven reels and ads).
- benchmark `preset`: calm, standard, energetic. Pace, punch-ins, sound effects and music follow the preset,
  and the QA gate checks against it.

Removed: 4 old styles, HyperFrames, Claude Code stage skills, Higgsfield, 9 LUTs, 5 old scripts (13 MB to 6 MB).

Not built yet: hook title, split screen, CTA end card, green screen; the ad skill's intake, 3 hooks and ad copy.
