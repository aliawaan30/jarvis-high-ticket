# premium: simple, natural, nothing that looks like a presentation

Blake, 10 Nov 2026: "a simple yet premium editing skill, that also uses sound effects, transitions and pop ups
in a natural way, not like these presentation-style banners that actually lower the taste." Banners up top for
steps were "how you know Claude edited a video". Punch-in zooms "are perfect for these reels and actually improve
the look".

## The look

- **The picture is the edit.** He fills the frame. The framing changes every 2.5 to 5s through a **hard punch-in**
  (1.0 to 1.12, a cut, or an eased push) or a jump cut. The tight shot lands on numbers, money and hero lines. Never
  two tight shots in a row. The hook opens wide.
- **Captions:** one style. Helvetica Neue Bold 64px, white with a 4px dark stroke, sentence case, 1 to 3 words. They
  hard-swap with no bounce, sit just under his chin, and stay inside Instagram's UI-safe box (x 65 to 929,
  y 270 to 1400). The green #32d09f is for hero words only (numbers, "no-brainer").
- **Pop-ins (`shot`):** only a REAL screenshot or screen recording of the thing he's naming at that moment. It
  sits above his head, scales 0.94→1 with a fade, and is up 1.5 to 3.5s with a soft whoosh or pop. No label, no frame
  text. At most about one per 10s.
- **Animation is allowed, and wanted, when it feels like camera or editor craft:** eased push-ins and slow drift
  (the clean-reel motion, already built in reel_cut), a punch-in that eases the last few frames, pop-ins that
  scale/slide in with a whoosh, a quick zoom or whip transition between sections, a hero word that lands with a
  small scale or colour hit inside the caption. Motion serves the footage; it never becomes a slide.
- **Banned (the "Claude edited this" look):** banners up top, step headers ("STEP 1"), lower thirds, pills, stat
  cards, checklists, CTA cards, notebook cards, full-screen kinetic text cards, and any text that restates what he's
  saying. qa_gate fails them by kind. The test: would a good human editor on a top creator's reel do it? Then it's in.

## Sound

- A song from `music_pick.py`, a different one every video, 14 dB under the voice, drop on the hook cut.
- A riser cresting on the hook→body cut.
- A soft click or whoosh on about every second punch-in, 6 to 8 dB quieter than clean-reel, max 4 cues in any 10s.
- It should be felt, not noticed.

## Order of work

1. `storyboard.py` (script or picks), read `outputs/storyboard.html`, fix any read-through FAIL.
2. reel_cut → (pil_graphics if there are shots) → reel_captions → reel_assemble → qa_gate.
3. `ig_sheet.py`. Look at the sheet before showing Blake.

## Reference

Dep3rtCOKhV (measured J-289, 31 Oct): a scene change every ~3.4s, longest head run 7.5s, 159 wpm, small 1 to 2 word
white captions centre-chest. We copy the pace, not its full-screen type cards. It was filmed off a monitor, so the
zoom size and SFX could not be measured. 1.12 and the SFX levels are our defaults.


## v2 · 11 Nov 2026 · captions that move, sound on what you can see

Why: Blake on an earlier reel, "super super mid, not really what im looking for at all". The research that day
found the tell: our captions were one small still line. Every rated short-form editor builds them word by word.

- **Captions:** Avenir Next Heavy 90px, sentence case, white with a 6px dark stroke and a soft shadow (readable
  on a white shirt), 1-3 words. Each word lands on its own spoken start and springs 70% -> 110% -> 100% in 0.2s,
  fading in over two frames. One green keyword a phrase at most: numbers and money first, then the job's
  `captions.hero` words. Keep the hero list short: when over 40% of captions carry green the gate fails.
  A lone little word joins its neighbour instead of flashing alone.
- **Camera:** a slow eased drift on every shot (nothing frozen), hard wide/tight cuts as the rhythm, split only
  on a comma, full stop, breath or joining word, and at most 3 big punch-ins that land on the reel's strongest
  words. Choose them: `"punch": <source seconds>` on the cut.
- **Sound:** `sound_plan.py`. The riser crests on the hook->body frame with a soft hit under it; a short whoosh
  on each big punch-in; a click on a punch cut; a pop/ping when a keyword lands. Nothing on a bare moment.
  Budget 4 per 10s, 1.2s apart, no sound over 35%, a palette no other job has.
- **Colour:** this version renders through Apple's tone-mapping for iPhone HDR (the motion path). v1 drafts
  (up to IMG_1407 draft 15) skipped it and came out pale: that was a bug, not the look.
- **Honesty in captions:** fix mishears against a second transcriber; if two transcribers disagree on a mumbled
  word, drop it from the caption (IMG_1407: "you ... to a dental company") and never write what he "meant"
  ("$500 upfront" stays "upfront", because that is what he said).
- **Not built yet:** B-roll cutaways, person cut-outs (text behind the speaker), per-job reference-reel copying.

## Visuals (v3, 2026-11-11)

Blake on draft 26: "actually looks good... i would definitely include some more visuals to make it even more
engaging", with a set of simple animated Meta ads as the reference. A few visuals a video, each one showing the line he is
saying, with his numbers only. They go in `edit.json` "graphics" and are drawn by `scripts/pil_graphics.py`:

| kind | what it is | params | on screen |
|---|---|---|---|
| `bignum` | one big green number above his head, optional small white tag | `text`, `tag`, `count` | 0.8-1.8s |
| `versus` | small white number, a line, big green number counting up, over the blurred, dimmed speaker | `a{num,label}`, `b{num,label}`, `b_t` (or `b_src`) | 1.8-3.6s |
| `calls` | missed calls stacking while a red badge counts to n, over the blurred speaker | `n`, `label` | 1.5-2.6s |
| `shot` | a real screenshot he mentions | `image` | 1.5-3.5s |

Rules: 5-8 lines a video earn one, never more than 7 a minute, his face covered at most a quarter of the video.
Start the visual on the word (`at` = the word's start), put `b_t` on the second number, and add a beat sound for
it. `bignum` and `versus` hide the captions under them (same words twice reads as clutter); `calls` keeps them.
A drawn visual (`calls`) illustrates a line; it is never passed off as a real screenshot or as proof. If a
visual touches his eyes or mouth the gate fails it: move it, shorten it or cut it. Run order adds
`pil_graphics.py` before `reel_captions.py`. Still banned: banners, step headers, pills, text-only cards.
