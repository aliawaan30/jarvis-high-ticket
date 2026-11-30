# Short-form rubric (reels and video ads) · load before showing any short-form draft

Built from Blake's notes on reels he called "super super mid" (captions that don't move, sounds on nothing,
punch-ins mid-phrase) and from the 29-video benchmark (`references/benchmark.md`). Score every draft against
this before the creator sees it. Lines marked "by preset" follow the job's taste and preset. It grows: every note the
creator gives on a short-form draft becomes a reject line or an anchor here.

## Acceptance test (all must be true, or it isn't shown)

`qa_gate.py <job> --transcribe` prints `GATE: PASS`, every rubric line below scores 4 or 5, nothing on the
reject list is present, and you have looked at the storyboard page, the IG sheet and the pop sheet yourself.

## Reject list (each one is checkable: fix it, don't argue it)

| # | Reject | How to check |
|---|---|---|
| R1 | A caption that appears whole and sits still | gate `captions pop word by word`; pop sheet row shows the word small → over → settled |
| R2 | More than 3 words in a caption (4 only where a little word was joined), or two green words in one | gate `caption length`, `one keyword a caption` |
| R3 | Green on more than 40% of captions (nothing stands out) | gate `one keyword a caption` |
| R4 | A caption over eyes or mouth, or touching Instagram's red zones | gate `faces`, `instagram safe box`; IG sheet |
| R5 | A caption word he didn't say, or a said word swapped for what he "meant" | gate `joins read as sentences`; read the `--show-diff` lines |
| R6 | A clipped first or last word at a cut | gate `no clipped words at cuts` (WARN names the word: re-listen to that second) |
| R7 | A punch-in that lands mid-phrase | storyboard page: every split sits on a comma, full stop, breath or joining word |
| R8 | More big punch-ins than the preset allows (blake and standard 3, energetic 5, calm 0), or a zoom on a cut | gate `emphasis budget` |
| R9 | A sound effect on nothing visible, or any sound design on a calm edit | gate `sfx on visible events`, `sound effects` |
| R10 | One sound carrying the edit, or the same set of sounds as another job | gate `sfx rotated` |
| R11 | Banner, step header, pill, stat/CTA/note card, full-screen text card, text restating speech | gate `no presentation graphics` |
| R12 | A song that isn't licensed, a song another video already used, or (blake taste) no song | gate `music bed`, `music not reused`; never fix with an unlicensed song: ship without and say so |
| R13 | A head held longer than the preset allows (blake 7.5s, energetic 6s, standard 12s, calm no limit) | gate `head never sits still`, `pacing` |
| R14 | A sentence cut short to hit a length, or a retake/flub left in | storyboard read-through gate; read "Reads as" top to bottom |
| R15 | The pale un-toned iPhone HDR look | compare a frame with the phone's camera roll look (Apple tone-map path) |
| R16 | Dark card, waveform or name plate standing in for a face | a camera-off speaker needs real picture or doesn't lead a reel |

## Rubric (score 1 / 3 / 5 from what is on screen and in the numbers)

| Criterion | 1 | 3 | 5 |
|---|---|---|---|
| Story order | reads as the raw take, restarts left in | in order, one soft join or a beat that leans on something cut | hook is the payoff line, every beat follows, read-through gate PASS with no FAIL-turned-WARN you can't defend |
| Cuts | a clipped word or a mid-sentence end | whole thoughts, one tight join | every edge on measured silence, `breath at joins` PASS, re-listen ≥ 95% |
| Captions | static phrase line, small | per-word but orphans ("a", "to") flash alone or a word is wrong | 1 to 3 words, each lands on its spoken start with the spring, one green keyword on the words that matter, all readable on the shirt |
| Placement | over the face or in a red zone | clear but hugging the bottom line | under the chin with air above and below, same line on every shot |
| Camera (by preset) | static where the preset wants movement, or a zoom on every cut | movement present but off the clause ends | blake, standard, energetic: slow drift, wide/tight on clause ends, big punch-ins on the strongest lines. calm: one steady, well-framed shot with a gentle drift |
| Sound (by preset) | muddy voice, or cues on nothing | clean voice, cues on events but one sound dominates | voice −14 LUFS, peak ≤ −1 dBTP, clean and even. Full or light presets: cues only on visible events, rotated, riser cresting on the hook cut. A licensed song (if any) under the voice with its drop on the hook cut |
| Honesty | an invented word, number or claim | captions tidy his grammar | only what he said, mishears fixed against a second transcriber, unclear words left out and flagged |

## Self-review loop (max 3 rounds)

1. Build, run the gate with `--transcribe --show-diff`, make the IG sheet and the pop sheet, read all three.
2. Score the rubric. Take the lowest line. Fix that one thing in `edit.json` or the style (never by loosening the gate).
3. Re-render only what changed, re-score. Stop when every line is ≥ 4, or after 3 rounds: then show it with the
   weak line named in the report.

The creator should need at most 2 rounds of notes on a draft. If a third is needed, the miss goes into this file as a new
reject line and into the style's `learned` list, and the skill gets fixed, not just the video.

## Example

`examples/premium-reel/` (blake taste) is a draft Blake approved ("actually looks good"): its `edit.json`, the gate result and
both check sheets. The style it replaced was rejected for static captions and a pale grade.
