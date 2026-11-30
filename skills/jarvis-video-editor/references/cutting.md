# Cutting: transcription, cut points, sync

Claude can't watch or hear video. Every editing decision comes from a word-timed transcript, measured audio
and extracted frames. Everything below follows from that.

## Transcribe

| Job | Tool | Notes |
|---|---|---|
| Scan a long call (30 to 90 min) to find the good bits | `whisper-cli` (whisper.cpp) with `ggml-small.en.bin`, `-oj -otxt` | 78 min in ~2 min on an M-series Mac. Segment times only; good enough to pick sections. |
| Word timings for the sections you'll use | openai-whisper `medium.en`, `word_timestamps=True`, on each picked range padded ±3s | Best punctuation and numbers on call audio. `transcribe.py` in `examples/story-episode-from-1on1-call/`. |
| Short-form talking heads (phone footage) | mlx-whisper `large-v3-turbo` per speech stretch (`toolkit/scripts/reel_transcribe.py`) | Split on measured silence, one pass per stretch. One pass over a whole clip merged two takes of the same line. |
| YouTube references | `yt-dlp --skip-download --write-auto-sub --sub-lang en --convert-subs srt` | Seconds, good enough for analysis. Whisper only if there are no captions. |

- Machine limits: Blake's Mac has 8GB RAM and runs deep in swap. WhisperX large-v3 OOM-kills on files over
  ~2 min. Extract 16 kHz mono wav first, chunk ~80s, drop to medium if needed. Check `sysctl vm.swapusage`.
- On 3 Nov, large-v3-turbo and medium.en both misheard the same words on a Meet call. Turbo also dropped
  punctuation and heard "five to ten pound month". medium.en won for call audio.
- **Transcripts mishear.** Fix caption text by word start time (timings untouched) and say which lines are
  guesses. Never present a guessed word as what was said. Brand mishear list: `brand.md` in the editor (e.g.
  "Javas/Java"→Jarvis, "Base 44"→Base44, "retail"→Retell).
- Only auto-apply single-word, whole-word swaps; changing word count breaks downstream timestamps.
- Transcribe once, save to `transcript/`, never re-run in the pipeline.

## Pick the pieces

- Read the transcript and write the edit as a list of `(source, in, out, note)` with the kept line in the note,
  so the edit can be read without watching it. Story order can differ from call order.
- Whole thoughts. Fewer, longer pieces. Start on the first word of a sentence and end on its last word.
- Last take wins when a line was said twice.
- Short-form kills: fillers, stutters, false starts, preamble before the hook, silences over ~0.35s
  (the premium style's `cut_gap_s`; calm keeps a little more air). Testimonial/VSL pace keeps
  more air (~0.4s). Long-form: trim dead pauses over ~1.5s.
- Preserve cadence: don't strip every "like".
- Never build on already-edited footage. Sample frames across the whole file first; burned-in captions,
  branding or pillarbox bars mean it isn't raw. Ask before building.

## Snap cut edges to silence (the house algorithm)

Implemented as `snap()` in `examples/*/build.py`. For a rough `(a, b)`:

1. The first word starting after `a − 0.05` and the last word starting before `b` define the span.
2. The search window is bounded by the neighbouring words' **midpoints**. In run-on speech the dip between words
   is the only gap, so the window can include half a neighbour but never the whole word.
   Window: `[max(prev_mid, first.start − 0.35), min(next_mid, last.end + 0.6)]`.
3. Decode that audio (16 kHz mono), compute RMS over a 30 ms window with a 10 ms hop.
   "Quiet" = under `max(min·2+1, p95 · 0.08)` (8% of speech level).
4. Start = the **latest** 80 ms quiet stretch before the first word (+10 ms). End = the **earliest** 80 ms quiet
   stretch after the last word (+70 ms pad toward the silence). Shorter dips are inside words ("sch-ool").
   With no quiet stretch, use the RMS minimum.
5. **Round to whole frames**: `b = a + round((b − a)·fps)/fps`, so picture and sound pieces are identical lengths.
6. Where Whisper's timing is too far off for snap (e.g. it hung "bro" on the next word), pin the edge by hand
   from the RMS and record why (`PINNED` in the testimonials build).

After snapping, check the captions: a word whose start is past the snapped end can still slip into the
caption track, so drop it there (`CAPTION_TEXT[start] = ""`).

## Render pieces without breaking sync

- Picture and audio are rendered **separately** and muxed at the end. Never encode audio in the same ffmpeg
  process as a heavy filter graph. On this Mac that produced periodic broadband glitches under CPU load.
- Picture piece: `-ss a -t (b−a) -i src` + `fps=30,…` + libx264 CRF 14 to 16, `-an`. Verify each piece's duration
  is within 0.1s of `b − a`.
- **Cache keys contain both ends** (`v-{a:.3f}-{b:.3f}`). A start-only key reused a stale piece of another
  length and drifted the picture off the sound.
- Write renders to `.part.mp4` and rename on success, so a failed render never leaves a file the cache trusts.
- Audio piece: plain trim, highpass 70 Hz, 15 ms fades in/out. Join pieces with the concat demuxer, then
  loudnorm **once** on the joined track. Per-piece loudnorm makes level jumps between fragments (the 2 Nov
  complaint). Exception: different speakers on different mics may be levelled per piece.
- Final mux: `-c:v copy -c:a aac`. Never `-c:a copy` through a concat; that clicks at seams.
- `fps=30` must come **before** `zoompan` (or any per-frame filter) on VFR phone footage. Otherwise the output
  runs ~2× long, then gets truncated into slow motion. Always check the output duration without a `-t` cap.
- Stream copy (`-c copy`) on arbitrary cut points desyncs. Re-encode the pieces.

## Prove it

- Duration of every piece and of the final vs the planned total (fail > 0.15s).
- Sync: compare an output frame with the source frame at the same moment, plus a control 0.5s off.
- For call recordings, check sync against the **source file**, not the extracted wav (see `call-recordings.md`).
- Spectrogram any suspect audio: `ffmpeg -i x -filter_complex showspectrumpic=s=800x400 -update 1 out.png`.
- Loudness: `ffmpeg -i out.mp4 -vn -af ebur128=framelog=quiet -f null -` (long-form/call edits land ~-14 LUFS).
