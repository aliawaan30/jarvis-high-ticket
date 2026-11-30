# Formats playbook: which recipe for which job

Find the closest recipe, copy its example build script into a new job folder, and change the edit list. Don't
write an editor from scratch. Job folders: `<editor>/projects/<kebab-case-what-it's-about>/` with `raw/`,
`transcript/`, `build/`, `outputs/` (no dates, no -final/-v2 in the folder name).

## 1. Short-form reel or video ad from talking-head phone footage

The default. Follow the workflow in SKILL.md: transcribe, storyboard, cut, visuals, captions, music
(if licensed), sound plan, assemble, QA gate, check sheets, rubric loop. One `projects/<job>/edit.json`
drives everything, with `style` `premium` plus the job's `taste` and `preset` (see `benchmark.md`).

Picking beats for long-form to short (your job, not the script's): one story spine (hook, stakes,
turn, payoff, close), whole thoughts only, the hook is the payoff line pulled to the front, cut every
restart and "like I said". If a beat must stop before its full stop, set `"clause_end": true` and say why.

Visuals are real screenshots or screen recordings the speaker mentions (`shot`), a big number as they
say it (`bignum`), a small vs big comparison (`versus`) and a missed-calls stack (`calls`), rendered by
`scripts/pil_graphics.py`. No banners, step headers, pills, stat cards or text that restates the speech.

Format: 1080x1920 at 30fps. Everything on screen stays inside Instagram's UI-safe box
(x 65 to 929, y 270 to 1400).

**Video ads:** same pipeline, benchmark taste, energetic preset, under 60 seconds, ending on the spoken
call to action, with the hook title and end card from `scripts/ad_layers.py` and a 4:5 feed copy from
`scripts/feed_45.py`. The full ad flow is in SKILL.md, "Ads (Module 5)". Split screen isn't built yet.

## 2. Student testimonial clips from a group coaching call (Zoom/Skool)

- Crop the speaker's tile, use AI upscale blended if the weights are present, and add one caption track of phrase
  captions (Helvetica Neue Bold 54px for 16:9, 64px for 9:16, white with a black stroke, bottom).
- Every output is a list of `(source, in, out, crop)`. Edges are snapped, with `PINNED` overrides and per-piece
  levelling (different mics).
- Short versions keep **whole sentences only**.

## 3. Long-form YouTube from a coaching-call recording

- **Cold open:** a ~30s "trickle" montage of the best lines from across the call, every gap over 100 ms cut to
  60 ms, a graphic per claim, a riser cresting on the title, then a flash + impact into the lesson.
- **Screen share:** slides fill the frame, the cam tile becomes a bigger rounded PiP, name labels painted out.
- **Speaker view:** the meeting border is cropped off. Existing jump cuts get an alternating punch-in so they
  read as intentional.
- **Joins:** a short dissolve on screen-share joins; on camera joins, a hard cut + punch.
- Simple one-line captions and chapter cards.
- Output 2560×1440.
- Skool A/V offset and AAC drift handled (see `call-recordings.md`). `--preview SECONDS` renders only the start,
  so preview the first 40s.

## 4. Story episode from a 1:1 call

1. Scan the whole call with whisper.cpp; pick sections; transcribe only those with medium.en word timings.
2. Story shape:
   - cold open (the stake + the best line + the promise);
   - title card;
   - 4 to 5 chapters with a label pill: where he's at → what's not working → reality check → the new plan → the bet;
   - end card setting up the next episode.
3. Layout-aware pieces: blur the Meet labels and re-lay out screen share. Phrase captions with caption-text fixes
   by word start; chapter pills via a second alpha overlay track; title/end cards from a blurred still.
4. Title card glyph trap: Helvetica Neue Bold has **no "→"**. Use words ("ZERO TO TEN K").
5. Honest framing: show the money as the target, with the maths, never as earned (see `ethics.md`).

## 5. Analysing a reference reel the creator sends

- Use yt-dlp captions plus frame extraction at 4 fps (and 10 fps on boundaries).
- Measure, don't guess:
  - share of runtime in cards;
  - switches per minute;
  - head/card run lengths;
  - card luma;
  - transition frames;
  - caption size, timing and lead.
- Say plainly what can't be measured (e.g. a phone filming a monitor).
- Distil the mechanic into a style spec; never copy the creator's assets.
- If you run parallel transcription agents, give each its own directory and filenames. They overwrote and killed
  each other's whisper jobs once.
