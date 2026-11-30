# Sound: voice, music, SFX

## Voice

- Denoise every voice: DeepFilterNet (venv at `~/.local/share/tib-denoise`, `scripts/denoise_voice.py`). Cap
  attenuation at **12 dB**; at 30 dB it ate quiet trailing words ("voice changer"). Then a rumble cut (highpass
  ~70 Hz), a presence lift and gentle compression.
- Targets: short-form speech -14 LUFS with the bus limited to -1.5 dBTP,
  long-form/call edits loudnorm I=-14 TP=-1.5 LRA=9 on the joined track.
- Level once on the joined track for a single speaker. Different mics/speakers: level per piece first.

## Music

- **Which videos get a song** follows the look: blake requires one on every short-form video;
  benchmark recommends one for standard and energetic, and calm is fine without. Long-form: under the
  cold open or hook only.
- **Only licensed songs.** `~/video-editor/music/<Mood>/` holds songs the creator has a licence for:
  their own, a paid library (Epidemic Sound, Artlist, Musicbed), or a royalty-free track whose licence
  allows use in ads. Never a commercial song pulled from YouTube, TikTok or an "edit audio" folder: Meta
  rejects or mutes ads with them, Instagram mutes or blocks reels, and it's a copyright problem that
  lands on the creator and their client.
- **Empty library is normal.** Ship the draft without a song (sound effects stay) and tell the creator
  to add a song from Instagram's or TikTok's own music library when posting. That's licensed by the
  platform for organic posts. For paid ads, say plainly that they need a licensed track or no music.
- **Moods** are just folder names. Suggested: Uplifting, Energetic, Calm, Dark, Emotional, Fun.
  Pick from what the video is about: a win or result (Uplifting), a fast how-to (Energetic), calm
  teaching or a podcast (Calm), a warning or mistake (Dark), a personal story (Emotional).
- **Pick:** `python3 scripts/music_pick.py <job> --mood "<mood>"` (after `reel_cut.py`, so it knows the
  length), or `--track <file>` for an exact licensed file. `--list` shows moods; `--swap` picks another.
  It copies the song into the job, sets `music` in `edit.json` and logs it so no two videos share a song.
- **Fit:** `python3 scripts/music_fit.py <job> projects/<job>/audio/<song>` starts the song so a real drop
  lands on the hook to body cut. Never move speech cuts to suit the music; move the song.
- **Level:** set by the style from measured loudness (`music_under_speech_db`: 14 dB under the voice,
  18 for calm), with a 2s fade out. If the voice is hard to hear, add 3 for the job
  (`"music": {"file": ..., "db": ...}`) or use an instrumental. If the creator can't hear the music on
  their phone, take 3 off.

## SFX

- Real samples only, from `toolkit/assets/sfx/` (Pixabay licence, see CREDITS.md and manifest.json). Never a
  synthesised tone. If there's no sample for a moment, skip it.
- **Measure a sample's envelope before trusting its description.** `riser.mp3` peaks at 3.0s then goes silent
  (the manifest once said 10s). `riser-build.mp3` is the last 3s of riser.mp3, faded in. Place risers by **peak**
  (`{"peak_at": t}`). The peak lands on the cut frame, with an impact on the same frame.
- How much sound design follows the look: blake and energetic are full (hook turn, punch-ins, punch cuts,
  keyword landings); standard is light (hook turn and big punch-ins only); calm is off. `sound_plan.py`
  reads this from the preset.
- Full-density guide: ≥1 cue per cut and per graphic entrance, 30 to 60/min in the hook, ≥20/min in the body.
  Counters get a click run while climbing and an impact on the landing value. A tap on every on-screen click,
  and a chime to close.
- Levels relative to the voice (peak 50 ms RMS of the hit vs the voice's active RMS): pops/whooshes -8 to -12 dB, notifications -8 to -14, impacts -5 to -7, riser -1, final hit 0.
  **Nothing quieter than -14 dB vs voice.** At -28 to -34 they were inaudible.
- Rotate pools; never the same sample within ~3s.

## Process rules

- Music and SFX are pure audio passes: copy the video stream.
- Write the audio plan (placements, filter graph) to disk (`graphics-build/audio-plan.json`) so a re-render
  re-applies it instead of re-deciding.
