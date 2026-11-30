#!/usr/bin/env python3
"""Stage 1 — word-timed transcript of a raw clip, written as transcript/<stem>.json (WhisperX layout).

Usage: python3 scripts/reel_transcribe.py <job> raw/<clip>

Whisper large-v3-turbo via mlx-whisper on the Mac. WhisperX 'small' was the old default and it
broke the 2026-10-21 test: it misheard 'tradie' / 'attacking' / 'brought', and its aligner pinned
'have been excluded' onto the speaker's retake of the line before, so the cut kept a half sentence and
the retake ('On a project of this scale, a 25 gap...') went out in the edit. Off the Mac (no mlx)
it uses faster-whisper large-v3-turbo on the CPU (REEL_WHISPER_MODEL overrides, e.g. medium.en on a slow box).
"""
import json
import re
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from reel_common import job_dir, quiet_frames

MODEL = "mlx-community/whisper-large-v3-turbo"


def stretches(clip, gap_s=0.6, pad_s=0.25, max_s=28.0):
    """Spans of speech separated by at least gap_s of measured silence, padded, each under max_s."""
    quiet, _ = quiet_frames(clip)
    n, out, i = len(quiet), [], 0
    while i < n:
        while i < n and quiet[i]:
            i += 1
        if i >= n:
            break
        start, j, run = i, i, 0
        while j < n:
            run = run + 1 if quiet[j] else 0
            if run * 0.02 >= gap_s or (j - start) * 0.02 >= max_s:
                break
            j += 1
        end = j - run + 1
        out.append((max(0.0, start * 0.02 - pad_s), min(n * 0.02, end * 0.02 + pad_s)))
        i = j + 1
    return [(a, b) for a, b in out if b - a > 0.4]


PARAKEET = "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
PARAKEET_URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{PARAKEET}.tar.bz2"


def parakeet_engine():
    """NVIDIA Parakeet TDT 0.6B (English) through sherpa-onnx: accurate, word timings, and the model comes
    from GitHub, so it works where Hugging Face is blocked. ~480 MB, downloaded once to ~/.cache."""
    try:
        import sherpa_onnx
        import soundfile as sf
    except ImportError:
        sys.exit("no transcriber: pip install faster-whisper, or pip install sherpa-onnx soundfile")
    home = Path(os.path.expanduser("~/.cache/reel-asr"))
    d = home / PARAKEET
    if not (d / "tokens.txt").exists():
        home.mkdir(parents=True, exist_ok=True)
        print("downloading the Parakeet model once (~480 MB)")
        subprocess.run(["curl", "-sfL", "-o", str(home / "m.tar.bz2"), PARAKEET_URL], check=True)
        subprocess.run(["tar", "xjf", str(home / "m.tar.bz2"), "-C", str(home)], check=True)
        (home / "m.tar.bz2").unlink()
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=str(d / "encoder.int8.onnx"), decoder=str(d / "decoder.int8.onnx"), joiner=str(d / "joiner.int8.onnx"),
        tokens=str(d / "tokens.txt"), model_type="nemo_transducer", num_threads=os.cpu_count() or 2)

    def run_pk(wav):
        a, sr = sf.read(str(wav), dtype="float32")
        st = rec.create_stream()
        st.accept_waveform(sr, a)
        rec.decode_stream(st)
        r = st.result
        words = []
        for tok, ts, du in zip(r.tokens, r.timestamps, list(r.durations) or [0.08] * len(r.tokens)):
            if tok.startswith(" ") or not words:
                words.append({"word": tok.strip(), "start": ts, "end": ts + max(du, 0.04), "probability": 0.95})
            else:
                words[-1]["word"] += tok
                words[-1]["end"] = ts + max(du, 0.04)
        return [{"text": r.text, "words": words}] if words else []
    return f"parakeet-tdt-0.6b-v2/{PARAKEET}", run_pk


def join_number_tokens(ws):
    """Whisper splits money and big numbers: '$70' ',000' or '5' ',000.'. Join them back into one word, so
    captions and on-screen numbers show what was said ($70,000, not $70)."""
    out = []
    for w in ws:
        if out and re.match(r"^[,.]\d", w["word"]) and re.search(r"\d$", out[-1]["word"]):
            out[-1] = dict(out[-1], word=out[-1]["word"] + w["word"], end=w["end"])
        else:
            out.append(w)
    return out


def load_engine():
    """The best transcriber this machine has: mlx-whisper on an Apple Silicon Mac, faster-whisper
    everywhere else (Base44, Linux, Windows; CPU, int8). Both give word timings and probabilities."""
    try:
        import mlx_whisper

        def run_mlx(wav):
            r = mlx_whisper.transcribe(str(wav), path_or_hf_repo=MODEL, word_timestamps=True, language="en",
                                       condition_on_previous_text=False)
            return [{"text": s["text"], "words": [{"word": w["word"], "start": w["start"], "end": w["end"],
                                                   "probability": w.get("probability", 1.0)} for w in s.get("words", [])]}
                    for s in r["segments"]]
        return MODEL, run_mlx
    except ImportError:
        pass
    try:
        from faster_whisper import WhisperModel
        name = os.environ.get("REEL_WHISPER_MODEL", "large-v3-turbo")
        model = WhisperModel(name, device="cpu", compute_type="int8")
    except Exception as e:  # not installed, or Hugging Face unreachable for the model download
        print(f"faster-whisper unavailable ({type(e).__name__}); using Parakeet (sherpa-onnx, model from GitHub)")
        return parakeet_engine()

    def run_fw(wav):
        segs, _ = model.transcribe(str(wav), language="en", word_timestamps=True, condition_on_previous_text=False,
                                   vad_filter=False, beam_size=5)
        return [{"text": s.text, "words": [{"word": w.word, "start": w.start, "end": w.end, "probability": w.probability}
                                           for w in (s.words or [])]} for s in segs]
    return f"faster-whisper/{name}", run_fw


def main():
    job, src = job_dir(sys.argv[1]), sys.argv[2]
    clip = job / src
    out = job / "transcript" / f"{clip.stem}.json"
    out.parent.mkdir(exist_ok=True)
    model_name, engine = load_engine()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-ac", "1", "-ar", "16000", str(wav)], check=True)
        # One pass per spoken stretch (split on measured silence), not one pass over the clip: in a
        # single pass Whisper heard the speaker's two takes of the same line as one and dropped the
        # second, timing the rest of the sentence onto the wrong take.
        segs = []
        for a, b in stretches(clip):
            part = Path(tmp) / "p.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", str(wav), str(part)], check=True)
            for s in engine(part):
                ws = [{"word": w["word"].strip(), "start": round(a + w["start"], 3), "end": round(a + w["end"], 3),
                       "score": round(w.get("probability", 1.0), 3)} for w in s["words"] if w["word"].strip()]
                ws = join_number_tokens(ws)
                # stretches are padded, so neighbours overlap: a word already heard at the end of the last
                # stretch comes back at the start of this one ('hang up. to hang up')
                last = segs[-1]["words"][-1]["end"] if segs else -1
                ws = [w for w in ws if w["start"] >= last - 0.05]
                # Whisper's stock hallucination on room noise ('Thank you.') comes back unsure and short
                if ws and not (len(ws) <= 3 and sum(w["score"] for w in ws) / len(ws) < 0.6):
                    segs.append({"start": ws[0]["start"], "end": ws[-1]["end"], "text": s["text"].strip(), "words": ws})
    words = [w for s in segs for w in s["words"]]
    out.write_text(json.dumps({"segments": segs, "word_segments": words, "language": "en", "model": model_name}, indent=1))
    print(f"{len(words)} words → {out.relative_to(job)}")
    low = [w for w in words if w["score"] < 0.5]
    if low:  # the words most likely misheard — check these before captioning
        print("  unsure:", ", ".join(f"{w['word']}@{w['start']:.1f}" for w in low))


if __name__ == "__main__":
    main()
