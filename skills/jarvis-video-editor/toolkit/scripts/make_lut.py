#!/usr/bin/env python3
"""Build the colour LUTs every clip goes through (writes assets/luts/*.cube).

Usage: python3 scripts/make_lut.py [--preview raw/clip.mov at_s out.jpg]

Two LUTs, both with the same house look on top:
  hlg-<look>.cube  iPhone HDR (HLG, Rec.2020, 10-bit) → normal Rec.709 video. Without it the HDR
                   signal is shown as if it were SDR: flat, grey and washed out (Blake's hotel-room
                   take, 2026-10-21: 'the lighting is terrible'). This ffmpeg has no zscale, so the
                   conversion is done here, in numpy: HLG inverse OETF → OOTF (γ1.2) → scale so
                   diffuse white sits at 1.0 → soft highlight roll-off → Rec.2020→709 primaries.
  sdr-<look>.cube  normal footage: the look only.

The look (LOOK below): highlights held back so a window doesn't blow out, slightly lifted blacks,
a gentle S-curve, skin pulled a touch less red, -8% saturation — real-looking, not a filter.
"""
import sys
from pathlib import Path

import warnings

import numpy as np

warnings.filterwarnings("ignore", category=RuntimeWarning)  # macOS Accelerate matmul false alarms

ROOT = Path(__file__).resolve().parent.parent
N = 33
LOOK = {"name": "clean", "exposure": 0.8, "lift": 0.01, "contrast": 0.32, "warm": -0.01, "sat": 1.0, "white": 0.92}  # 2026-10-21: v2 look read flat/pale on Blake's screen; deeper blacks, full saturation

M2020_709 = np.array([[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]])


def hlg_to_linear709(rgb):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    e = np.where(rgb <= 0.5, rgb ** 2 / 3, (np.exp((rgb - c) / a) + b) / 12)
    ys = np.clip(e @ np.array([0.2627, 0.6780, 0.0593]), 1e-6, None)[..., None]
    disp = e * ys ** 0.2  # OOTF, system gamma 1.2 (1000-nit reference)
    lin = disp / 0.21     # HLG 75% (diffuse white, ~203 nits) → 1.0
    k = 0.8               # soft shoulder: everything above k rolls off towards 1 instead of clipping
    lin = np.where(lin < k, lin, k + (1 - k) * (1 - np.exp(-(lin - k) / (1 - k))))
    return np.clip(lin @ M2020_709.T, 0, 1)


def srgb_to_linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


# Lifestyle looks for talking heads (J-35, 2026-10-21), all on the same HLG conversion. Extra keys:
# tint (+ magenta / - green), fade (black floor), split (cool shadows / warm highlights), skin
# (pull skin hues towards ~25° orange and calm their saturation).
LOOKS = {
    "clean": LOOK,
    "warm-film": {"name": "warm-film", "exposure": 0.82, "lift": 0.05, "contrast": 0.22, "warm": 0.05, "sat": 0.9, "white": 0.95, "split": 0.03, "skin": 0.5},
    "bright-airy": {"name": "bright-airy", "exposure": 0.95, "lift": 0.04, "contrast": 0.14, "warm": 0.015, "sat": 0.88, "white": 0.97, "tint": 0.01, "skin": 0.4},
    "teal-orange": {"name": "teal-orange", "exposure": 0.8, "lift": 0.02, "contrast": 0.3, "warm": 0.0, "sat": 1.0, "white": 0.93, "split": 0.07, "skin": 0.6},
    "moody-rich": {"name": "moody-rich", "exposure": 0.72, "lift": 0.015, "contrast": 0.38, "warm": 0.02, "sat": 0.95, "white": 0.9, "split": 0.04, "skin": 0.5},
}


def look(lin, L=LOOK):
    lin = np.clip(lin * L["exposure"], 0, None)
    lin = lin * np.array([1 + L["warm"], 1.0 - L.get("tint", 0), 1 - L["warm"]])
    v = np.clip(lin, 0, 1) ** (1 / 2.4) * L["white"] / 0.92  # display encode (BT.1886 inverse)
    v = v + L["contrast"] * (v - 0.5) * (1 - np.abs(2 * v - 1)) * 0.5 * 4 * (v * (1 - v))  # S-curve, flat at the ends
    v = L["lift"] + (1 - L["lift"]) * np.clip(v, 0, 1)
    luma = (v @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    v = luma + (v - luma) * L["sat"]
    sp = L.get("split", 0)
    if sp:  # cool shadows, warm highlights
        v = v + sp * np.concatenate([(luma - 0.5) * 2 * 0.6, (luma - 0.5) * 0.1, -(luma - 0.5) * 2 * 0.6], -1) * 0.5
    sk = L.get("skin", 0)
    if sk:  # skin hues (between red and yellow, low-mid sat) nudged to one even orange
        r, g, b = v[..., 0:1], v[..., 1:2], v[..., 2:3]
        w = np.clip((r - b) * 3, 0, 1) * np.clip((g - b) / np.maximum(r - b, 1e-4), 0, 1) * np.clip(1 - (r - b) * 1.5, 0, 1)
        target = luma + np.array([0.16, 0.03, -0.12])  # ~25° orange at modest saturation
        v = v + sk * 0.35 * w * (target - v) * np.array([1.0, 1.0, 1.0])
    return np.clip(v, 0, 1)


def write_cube(path, fn):
    g = np.linspace(0, 1, N)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")  # .cube order: red changes fastest
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = fn(rgb)
    lines = [f"TITLE \"{path.stem}\"", f"LUT_3D_SIZE {N}"] + [f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in out]
    path.write_text("\n".join(lines) + "\n")


def main():
    d = ROOT / "assets" / "luts"
    d.mkdir(parents=True, exist_ok=True)
    for name, L in LOOKS.items():
        write_cube(d / f"hlg-{name}.cube", lambda x, L=L: look(hlg_to_linear709(x), L))
        write_cube(d / f"sdr-{name}.cube", lambda x, L=L: look(srgb_to_linear(x), L))
    print("wrote", ", ".join(p.name for p in sorted(d.glob("*.cube"))))


if __name__ == "__main__":
    main()
