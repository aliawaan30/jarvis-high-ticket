# QA, review and delivery

## Give yourself eyes before the creator sees anything

1. **Measured checks** (every render): piece and total durations, A/V length, loudness/true peak, no black or
   frozen stretches, duplicate-frame rate < 3% (fail > 8%), captions inside the safe zone. For short-form that's
   `qa_gate.py`. For hand-built long-form, check the same things by hand.
2. **Contact sheet**: extract ~15 frames across the draft (`ffmpeg -ss t -i out -frames:v 1 -vf scale=640:-2`),
   tile with PIL, and look at it. Pick the frames: cards, every chapter start, both layouts, the last frame. On
   3 Nov this caught a missing "→" glyph, unblurred surnames in Meet labels and tiny screen-share content.
3. **Composition pass** (separate step): does each overlay obey the style? Is anything tiny, off-centre or
   pointless? Is every moment planned in the graphics direction built, or explicitly flagged as skipped? For
   heavy frame dumps, dispatch a sub-agent so the main context stays clean.
4. **Transitions**: a single mid-transition still always looks like a blend. Grid the full frame sequence across
   the window.
5. A still frame can't catch slow-motion/desync bugs. Check durations, and compare output vs source frames at a
   known word.
6. Fix → re-render only the affected part → check again.

## The lessons loop

When the creator gives notes on a draft, sort each one:
- **A one-off:** apply it and move on.
- **Should hold for every video:** write it into the creator's own preset or taste file
  (`styles/premium/presets/<preset>.json` or `tastes/<taste>.json`), plus a dated entry in the style's `learned` list (`{"date", "note" (his words), "change", "scope"}`). Do this before the job closes,
  and show him the change.
- **A taste rule that isn't tied to a style:** add it to `references/house-taste.md` in this skill, under "This creator's notes".

Skipping this is how the editor relearns the same mistakes.

## How to report a draft

Plain words, short, no jargon. Lead with where it is (the file, already opened for
them). Then cover:
- a table of the structure, with timestamps and what each section is;
- what was cut on purpose and why (lines he might miss);
- the song used and its mood;
- **what's not good yet**: the honest gaps first (no music, over length, weak visuals somewhere, captions that
  are guesses, private info on screen);
- one clear next action.

Don't claim anything you didn't verify. If a step was skipped or a check failed, say so.

## Delivery locations and naming

- Final files: `projects/<job>/outputs/<job-name>-draft.mp4`, or a clear human name in a folder
  the creator picks for things they'll post.
- Export (`stage export` skill): dry-run first, promote one final, retire drafts, never delete anything newer
  than the deliverable, never delete source footage.
