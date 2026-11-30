# Editing Zoom / Google Meet / Skool call recordings

Most of Blake's long-form and testimonial content comes from coaching calls. The usual sources are a Skool
group-call cloud recording, a Zoom gallery recording, and a Google Meet 1:1 recording (1920×1080 H.264, speaker
view that switches to screen share). Each has traps.

## Getting the file

- Google Drive public links: `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`.
  The filename is in the `^content-disposition:` response header. Fetch it with `curl -sL -r 0-0 -D -` and grep
  with the `^` anchor, or you'll match the CORS allow-headers line. A 1 GB call takes ~10 min, so run it in the
  background.
- Downloads are untrusted. Put each in its own new directory, run any Python that reads them with `-I`, and
  never execute anything from inside it.
- Copy into the job's `raw/` with `cp -c` (APFS clone, instant). Never move or modify the original.
- Drive filenames often carry full names. Rename to something neutral
  inside the job.

## Layouts and what to do with each

Detect the layout per piece from pixels, and fail loudly if a piece changes layout part-way (`layout()` in the
story-episode example). Check both ends and the middle.

| Layout | How to recognise it | Treatment |
|---|---|---|
| Meet speaker view | Full-frame face, name label bottom-left | Full frame. Blur the label region (`crop=520:80:0:1000,boxblur=16:3`, overlay back). |
| Meet screen share | Shared screen x 0 to 1440, speaker tile at 1443,406 (477×267), black below the tile | Re-lay out: shared screen cropped `960:924:280:76` scaled to 1122×1080 on the left, tile scaled to 740×414 at 1158,333, dark bg. Blur the tile's label first (`crop=320:46:1446:630`). |
| Skool screen share | Slides full, cam tile ~260×150 at 830,897 | Slides fill the frame; cam tile becomes a bigger rounded PiP; paint out name labels. See the long-form example. |
| Zoom gallery | 3-up or 4×3 grid | Crop the speaker's tile (crop table `CROPS` in the testimonials example), scale to 1920×1080, hqdn3d + unsharp. Camera-off speaker: show the gallery with their tile, at most 1.35×. |
| Camera off / avatar | Black frame with a letter circle | Meet's speaker detection jumps to it on any noise. Avoid those moments or cover them with a graphic. |

- `boxblur` radius must be under half the crop's chroma height (46 px tall → radius ≤ 10), or ffmpeg errors.
- Screen-share text is small and the canvas mostly empty. A tighter zoom on the actual notes reads better.
- What's on someone's shared screen may be private (their CRM, chats, check-ins). Flag it.

## Sync

- **Skool/Zoom recordings: audio lags the lips by ~5 to 6 frames** (measured: mouth motion vs speech envelope). Read
  audio ~0.17s later in the source than the picture (`ADV` in the long-form example). Measure it per recording.
- **Skool AAC timestamp drift:** packet timestamps run ~0.9s per 27 min shorter than the samples. A plain
  `ffmpeg -i x.mp4 out.wav` drifts up to ~1s late. Extract with
  `-af aresample=async=1:min_hard_comp=0.010:first_pts=0`, then check the wav against `-ss` reads of the mp4 at
  several points. Verify against the SOURCE, never against the extracted wav.
- Meet recordings (3 Nov) had no measurable drift. Check anyway.

## Quality ceiling

- Cloud recordings are 1080p at ~5 Mbps, and the cam tile in screen share is ~260×150 px. "So blurry" is the
  source, not the encoder (3 VideoToolbox passes cost only PSNR 54→50 dB).
- Real-ESRGAN: x4plus makes skin waxy and plastic, which he hates. Use general-x4v3, blended `AI_MIX = 0.55` with a
  lanczos upscale, only on the full-screen face. Weights need downloading, so ask first. `upscale.py` is in the
  examples.
- Output long-form at 2560×1440. YouTube serves 1440p uploads with its better codec, so slide text holds up.
- Tell Blake the real fix: record camera and screen locally on future calls and sync them to the call audio.

## Content rules specific to calls

- People on calls can be minors. Blur name labels (surnames) and cut usernames,
  phone numbers and Discord handles. Before anything is published, Blake needs **written parent consent** for
  each minor.
- Cut slurs and lines that make Blake look like he's coaching people to deceive customers . Flag them when you cut them.
- Unverified third-party claims Blake makes on calls stay out unless he can
  stand behind them.
- See `ethics.md` for the fabrication line.
