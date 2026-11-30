"""DeepFilterNet on one file, run with the tib-denoise venv's python (reel_assemble.clean_voice).

Usage: <venv>/bin/python scripts/denoise_voice.py in.wav out.wav <atten_lim_db>

Calls the library directly rather than the deepFilter CLI: the CLI's loader spawns
torch_shm_manager, which a sandboxed render can't start (2026-10-21)."""
import sys

from df.enhance import enhance, init_df, load_audio, save_audio

src, dst, lim = sys.argv[1], sys.argv[2], float(sys.argv[3])
model, state, _ = init_df(log_level="ERROR")
audio, _ = load_audio(src, sr=state.sr())
save_audio(dst, enhance(model, state, audio, atten_lim_db=lim), state.sr())
