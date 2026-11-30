# House taste: what makes an edit look premium

These are Blake Stephens' notes on his own edits, by topic. They are the starting taste for every creator: he
judges edits **on his phone**, fast, against top creators' reels, and calls out anything that looks fake, cheap
or "AI". Quotes are his words. Dates are 2026. Newer notes override older ones.

The creator you're editing for comes first. Their notes go at the bottom under "This creator's notes" and win
over anything above.

## His #1 note: how to cut (2 Nov)

> "a lot of the cuts actually cut off me speaking and don't go together that well… that's your biggest problem
> right now, understanding how to cut properly."

- Snap every cut edge to **measured silence**, never straight onto Whisper word times (word ends run early,
  up to ~0.25s). Algorithm in `cutting.md`.
- Build from **fewer, longer, complete thoughts**. Cut inside pauses, not mid-phrase.
- **Never cut a sentence short to hit a length.** He would rather it run long than lose "buying a website".
- "the clip doesn't match the sound": a sync bug from stale cached pieces. Key caches on both ends; round to
  whole frames; prove sync (see `cutting.md`).
- Resolved conflict: the older `rough-cut` stage skill says "don't auto-snap cuts to silence". That is
  superseded by the 2 Nov note. Snap, but bounded by the neighbouring words so the snap never drags a cut into
  filler.

## Short-form look

- **10 Nov 2026, liked:** a clear one-idea teaching stretch from a call "sounds really fucking good". → when cutting calls, the clear one-idea teaching stretches are the keepers; give them room, don't trim them for pace.
- **10 Nov 2026, clarified:** "you can still use animations and stuff, just tried to steer you away from the ones that make it feel like Claude edited it." → motion that reads as editor craft (eased push-ins, animated pop-ins, whip/zoom transitions, hero-word hits) is in; banners, step headers, pills and cards stay out.
- **10 Nov 2026, overrides the card/banner notes below:** "a simple yet premium editing skill… sound effects,
  transitions and pop ups in a natural way, not like these presentation style banners that actually lower the
  taste". The banners up top for steps are "how you know Claude edited a video". Punch-in zooms "are perfect for
  these reels and actually improve the look". He also wants the edit storyboarded and put in script order so it
  flows, and mistakes cut properly. → style `premium` + `storyboard.py`. No banners, pills, step headers, stat
  cards or text restating speech. Hard punch-ins, real screenshots only, captions in the right spot.
- **Picture always fills the frame.** No sliding the picture up and filling the gap ("what is the blue shit at
  the bottom?", 7 Oct). No branded surround/pillarbox unless asked.
- **Captions on the chest, under the chin, centred** ("easier to follow, leaves the top for graphics", 7 to 8 Oct).
  Never above the head by default.
- Don't over-zoom to clear captions: "it's too squished now bro" (lift zoom capped ×1.2, punch-ins +4% then).
- Wants "little zooms" / "micro cuts where it zooms in and out… keeps people engaged". Push-ins on emphasis words
  roughly every 3.5s while talking, never on a cut.
- **Timing is what makes it look clean**: "it's more about the timing of things, when they pop up, animations,
  staying on the screen too long" (20 Oct). Every in/out comes from measured reference timing, keyed to the word.
- Cards must be short. An 18s card with 3 lines over a talking head was "boring". Card ≤ 4.5s, something new
  every 2.2s inside it.
- Keep captions running under above-the-head pop-ups ("the pop-up supports, it isn't the text", 21 Oct).
- Above-the-head pop-ups too often = "overkill". About one per 10s, for numbers/money/% and at most one other
  phrase. Never two back to back.
- "only animation is the paper thing, same thing every time" → rotate entrances (slam/count/type/blur/rise),
  never the same kind twice in a row.
- Loved a calm test draft (22 Oct): restraint, plain cuts, simple captions, few graphics, quiet bed.
  That's close to the benchmark's calm preset.
- On reel Dep3rtCOKhV (2 Nov): "this editing style is so much better than ours". That means full-bleed type
  takeovers of his own sentence (~47% of runtime), a scene switch every 3 to 7.5s, bright/saturated cards rather
  than near-black, and fast colour-panel wipes. Spec: `toolkit/styles/editorial/style.md` (`type` kind NOT BUILT).
- He likes reference-driven work: he sends IG reels and says "make it like this". Measure the reference frame by
  frame (switches per minute, longest head shot, caption timing) rather than eyeballing.

## Hooks

- Open **mid-action on the most dramatic line**. No preamble, no "ahhh". Fillers inside the hook are always cut.
- Every claim in the hook visualised (motion graphic synced to the word), music under it, a **riser whose peak
  lands on the exact hook→body cut frame**, with a hit and a music drop on that frame. A talking-head-only hook
  with a late riser got "1/10" (22 Oct). He asked for research → plan → execute before editing.
- Long-form hook shape (22 Oct): a ~30s montage of the most outrageous/valuable lines from across the whole video,
  "trickle trickle trickle", each with its own graphic, ending on a promise line, then riser → title. A single
  scene as the hook felt "less in your face". Reference: his IG ad instagram.com/p/DevjaLqsgYS (result first,
  real dashboard proof, full-screen diagram cutaways, one-word captions).
- **No pauses inside the hook**: cut every 100ms+ gap to ~60ms ("this is where we want it faster paced").
- Hook copy is Blake's. Never auto-write a hook into a final; a draft may carry a flagged placeholder.

## Sound

- "there's no music and barely any sound effects" (23 Oct) → a music bed on every short-form video; a draft with
  no music doesn't go to him. `music_pick.py` always has a song; see `sound.md`.
- "still no fucking music" → the song must be heard on a phone speaker. 17 dB under the voice was inaudible;
  see `sound.md` for the current level.
- "why do you keep using the same background song?" → never reuse a track across jobs.
- "same sound effect every time" → rotate SFX pools; never the same sample twice within ~3s.
- "sound is terrible, needs to remove background noise and make myself louder" → DeepFilterNet denoise (capped
  at 12 dB attenuation: at 30 dB it "cuts out a bit, sounds like a voice changer"), speech -14 LUFS.
- "sound doesn't match my mouth" → Zoom/Skool A/V offset and AAC timestamp drift. See `call-recordings.md`.

## Picture quality and grade

- iPhone HDR: use Apple's own tone-mapping (avconvert PresetHighestQuality). **No LUT look.** Our LUTs were
  "pale… looks like shit… not like on my phone" (22 Oct).
- Call recordings are low-res. He hates fake/waxy faces: Real-ESRGAN only blended (~55% AI) on the full-screen
  face, general-x4v3 model, never x4plus alone. The real fix is recording camera + screen locally.

## Volume and pace of delivery

- Don't flood him: "fuck me i dont need 36 bro" (16 Oct). With no number given, make a small, strong set and offer more.
- He doesn't want to stop for notes after every pass. Run the whole pipeline and the self-review, then show him.
- He wants a real draft to react to, then iterates by notes.

## Newest verdicts (10 to 11 Nov)

- Hated: a reel cut from a camera-off call as dark cards with a waveform and a name plate: "super super mid".
  A camera-off speaker needs real picture or doesn't lead a reel.
- Hated: a call reel that "doesn't flow that well from clip to clip". → a reel cut from a call must read as one
  story a stranger can follow: paper edit first, every clip answers the question the last one raised, then read
  the joined transcript cold before building.
- Liked: word-pop captions, slow drift, 3 punch-ins: "definitely looks much better, actually looks good".
- Liked: a few simple animated visuals that show the line being said (big number, this-versus-that, a call
  log): "new videos look pretty good".

## This creator's notes

(Add the creator's own notes here, dated, in their words, with what you changed. These win.)
