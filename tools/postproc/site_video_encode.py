"""Tile the pv_site_video.py frames (2 x 2: H1, H2 / R, A) and encode one MP4 per site, plus a still of the middle frame.

Usage: python tools/postproc/site_video_encode.py [tag]   (needs imageio + imageio-ffmpeg on sys.path: set PYLIB=<folder> if not installed)
Writes results/comparison/flow/video/site_flow_<d1|d2>_<tag>.mp4 and ..._still.png.
"""
import os, sys, glob
from pathlib import Path
if os.environ.get("PYLIB"): sys.path.append(os.environ["PYLIB"])
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as imageio

REPO = Path(__file__).resolve().parents[2]; V = REPO / "results/comparison/flow/video"
tag = sys.argv[1] if len(sys.argv) > 1 else "20261118"; LOOPS = 3
TITLE = {"d1": "D1 site: left ICA (healthy: at the ICA end; D1: at the aneurysm neck)", "d2": "D2 site: right MCA split (healthy: at the split; D2: at the aneurysm neck)"}
MODELS = {"d1": ["H1", "H2", "D1_R", "D1_A"], "d2": ["H1", "H2", "D2_R", "D2_A"]}
try: font = ImageFont.truetype("times.ttf", 34)
except OSError: font = ImageFont.load_default()
for site, ms in MODELS.items():
    n = min(len(glob.glob(str(V / f"frames/{site}/{m}/f_*.png"))) for m in ms)
    if not n: continue
    w = imageio.get_writer(str(V / f"site_flow_{site}_{tag}.mp4"), fps=20, codec="libx264", quality=8, macro_block_size=8)
    for i in [j for _ in range(LOOPS) for j in range(n)]:   # the frames cover one release period, so they loop seamlessly
        g = Image.new("RGB", (1600, 1660), "white"); ImageDraw.Draw(g).text((800, 30), TITLE[site], fill="black", font=font, anchor="mm")
        for k, m in enumerate(ms):
            g.paste(Image.open(V / f"frames/{site}/{m}/f_{i:03d}.png").convert("RGB"), ((k % 2) * 800, 60 + (k // 2) * 800))
        w.append_data(np.asarray(g))
        if i == n // 2: g.save(V / f"site_flow_{site}_{tag}_still.png")
    w.close(); print("wrote", site, n, "frames")
