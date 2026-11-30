# Setting up

## Install or refresh the editor

```bash
bash <this skill's folder>/install-editor.sh ~/video-editor            # first time
bash <this skill's folder>/install-editor.sh ~/video-editor --update   # after the skill is updated
```

That copies the scripts, styles (with the tastes and presets), fonts, sound effects and the face
detector into `~/video-editor`, plus a `brand.md` to fill in and empty `projects/` and `music/`
folders. `--update` replaces scripts, styles and assets and keeps `brand.md`, `music/` and `projects/`.

On Base44 the work folder may not survive between chats. Check for `~/video-editor/scripts/reel_cut.py`
at the start of every job and reinstall if it's gone. Finished drafts the creator wants to keep go
to their Google Drive, not the work folder.

## Check the tools

Run each check. Install what's missing yourself.

| Need | Check | Install |
|---|---|---|
| ffmpeg + ffprobe | `ffmpeg -version` | usually present on Base44; `apt-get install -y ffmpeg` or `brew install ffmpeg` |
| Python with Pillow, numpy, librosa | `python3 -c "import PIL, numpy, librosa"` | `pip install pillow numpy librosa` |
| OpenCV 4 (face detection) | `python3 -c "import cv2; print(cv2.__version__)"` | `pip install "opencv-python-headless<5"`; OpenCV 5 also works with the bundled face model |
| A transcriber | `python3 -c "import faster_whisper"` | `pip install faster-whisper` (on an Apple Silicon Mac, `pip install mlx-whisper` is faster). If Hugging Face is unreachable, `pip install sherpa-onnx soundfile`: the editor falls back to Parakeet, downloaded from GitHub |

The first transcription downloads the speech model (large-v3-turbo, about 1.6 GB) and can take a few
minutes. On a slow machine set `REEL_WHISPER_MODEL=medium.en`.

Optional, for better voice clean-up: DeepFilterNet. It needs PyTorch, which the deepfilternet package does not
pull in on its own (without it the import works and the first run dies). About 1 GB in all, so skip it on Base44
unless the room is noisy; the built-in denoiser is the default.
```bash
python3 -m venv ~/.local/share/tib-denoise
~/.local/share/tib-denoise/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
~/.local/share/tib-denoise/bin/pip install deepfilternet
~/.local/share/tib-denoise/bin/python -c "import torch, df; print('ok')"
```

## Brand

Fill in `~/video-editor/brand.md`: the highlight colour, name and handle (from the creator's saved
brand when there is one), and the mishear list. A brand font can replace `assets/fonts/display.otf`.

## Music

`~/video-editor/music/<Mood>/` holds the creator's licensed songs, one folder per mood (any folder
name becomes a mood). It starts empty, and that's fine: drafts ship without a song and the creator
adds one inside Instagram or TikTok. See `sound.md`.

## Machine notes

1. iPhone HDR footage: on a Mac it uses Apple's own tone-mapping; elsewhere a built-in conversion
   that can look slightly flatter. Mention it if the footage is HDR and the creator says it looks pale.
2. Renders are CPU heavy. Run long jobs in the background and check progress, rather than waiting on
   one command.
3. Downloads go in their own new folder. Never run anything that came inside a download.
