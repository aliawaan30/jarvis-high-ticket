# Captions and visuals

## Captions (short-form)

- **Verbatim.** Never rewrite or punch up what was said. Fix mishears only (brand mishear list for single
  words, `captions.fix` in edit.json for phrases).
- Word by word: `scripts/reel_captions.py`. Each word springs in on its spoken start, 1 to 3 words a
  caption, one fixed size (split long phrases, never shrink them), a dark stroke so it reads on a white shirt.
  Calm uses a softer spring.
- **One keyword at most per caption,** in the highlight colour (blake: green; benchmark: the brand accent),
  on fewer than 40% of captions. Pick the words that carry the point: numbers, money, the payoff word.
- Position: on the chest, under the chin, the same line on every shot, inside Instagram's UI-safe box.
- Font: `assets/fonts/display.otf` (Inter Display ExtraBold) everywhere except a Mac with Avenir Next, which
  the blake taste uses. A brand font can replace display.otf.
- Check every draft's captions with `scripts/pop_sheet.py`: each word arrives small, overshoots, settles,
  and never touches the mouth or the red zones.

## Captions (long-form and 16:9 call edits)

Simple one line at the bottom, white with a black stroke, phrase chunks of up to 40 characters, breaking on
sentence ends and pauses over 0.3s. Merge Whisper's split tokens ("3 .4k" to "3.4k", "30 %"). Drop "um/uh"
from captions only, not the audio. Never caption a file that's already captioned.

## When a line earns a visual

The default is no. It earns one when it's a number or money, a named tool, product or dashboard the speaker
shows or mentions, a before and after, or the ask. Connective and emotional lines stay on the face.
Real screenshots beat any recreation, and in the benchmark 17 of 29 winners used real screenshots, UI cards
or diagrams. None used stock footage well.

Kinds (`scripts/pil_graphics.py`, run before `reel_captions.py`):

| Kind | What it is |
|---|---|
| `shot` | a real screenshot or screen recording popping in over the upper frame for 1.5 to 3.5s |
| `bignum` | one big number in the highlight colour above the head as it's said, 0.8 to 1.8s |
| `versus` | small number then big number over the dimmed, blurred speaker, 2 to 3.5s |
| `calls` | missed calls stacking with a counting badge, 1.5 to 2.6s |
| `hooktitle` | benchmark taste: the hook in big kinetic words at the top, from 0.00s for 2 to 3s; words land one by one, numbers in the accent. Use `scripts/ad_layers.py` |
| `cta` | benchmark taste: the end card over the last spoken line, 2 to 3.5s: the ask in big words, a small line under it, an arrow bobbing down to the ad's button. Use `scripts/ad_layers.py` |
| `steps` | benchmark taste: an animated list over the dimmed speaker, items ticking in as they're said (params: title, items [{text, t}]), 2 to 5s, max 4 items of 5 words |

`bignum` also takes a short word ("FREE", "24/7"), not only a number. `scripts/auto_visuals.py` places
them from the transcript (numbers written or spoken, a short list of strong words), at most one per
`auto_visuals.every_s` of the preset.

Transitions (benchmark taste, set per preset in `motion.transitions`, rendered by reel_assemble.py): a whip
into the body on the hook cut (fast slide and a horizontal smear) and, on energetic, a short shake where each
new beat starts. Blake taste and calm: hard cuts only.

Rules:

1. Every visual starts on its word (`at_src` from the transcript).
2. Never the same kind twice in a row. About one visual per 8 to 10 seconds at most.
3. Look at a frame of every visual. One that covers the eyes or mouth, repeats the caption, or looks like a
   template is cut, not kept.
4. Banned, because they make an edit look AI-made: banners, step headers, pills, stat cards, full-screen
   text cards, text that restates the speech.
5. Not built yet, so never promise them: split screen, green screen, tool logos, text behind the head.
   Say so if asked and offer the closest thing that is built.
6. Blake taste bans `hooktitle`, `cta` and `steps` (his rule: no titles or cards). Use them with the
   benchmark taste only.
