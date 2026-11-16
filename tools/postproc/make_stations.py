"""Cross-section stations along every vessel segment of a model (input of sample_sections.py).

Usage (project venv): python tools/postproc/make_stations.py <MODEL> <out.json> [--n 18]
Uses the segments of cow_map.py (skeleton paths between fixed landmarks, ring frame, mm). Each segment gets --n
stations at equal arc-length steps (centre of each step): the centre point on the smoothed centreline, the unit
tangent, the local radius (skeleton radius, median-filtered) and the in-plane reference direction e1 (towards the
ring centre, the same reference as the wall maps of cow_map.py) with e2 = t x e1. Segments shorter than 1 mm
(an AComm where the A1s almost meet) get no stations.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cow_map  # noqa: E402


def stations(model, n=18):
    pts, rad, segs = cow_map.segments(model)
    out = []
    for name, run in segs.items():
        X = gaussian_filter1d(pts[run], 2.0, axis=0, mode="nearest")
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
        L = float(s[-1])
        if L < 1.0: continue
        tg = np.gradient(X, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-12
        R = median_filter(rad[run], size=max(3, len(run) // 8) | 1, mode="nearest")
        for i in range(n):
            f = (i + 0.5) / n; q = f * L
            p = np.array([np.interp(q, s, X[:, k]) for k in range(3)])
            t = np.array([np.interp(q, s, tg[:, k]) for k in range(3)]); t /= np.linalg.norm(t)
            r = float(np.interp(q, s, R))
            ref = -p - (-p @ t) * t
            if np.linalg.norm(ref) < 1e-6: ref = np.array([0.0, 0.0, 1.0]) - t[2] * t
            e1 = ref / np.linalg.norm(ref); e2 = np.cross(t, e1)
            out.append(dict(seg=name, i=i, s_frac=round(f, 4), s_mm=round(float(q), 2), seg_length_mm=round(L, 1),
                            point_mm=[round(float(c), 3) for c in p], tangent=[round(float(c), 5) for c in t],
                            radius_mm=round(r, 3), e1=[round(float(c), 5) for c in e1], e2=[round(float(c), 5) for c in e2]))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("model"); ap.add_argument("out"); ap.add_argument("--n", type=int, default=18)
    a = ap.parse_args()
    st = stations(a.model, a.n)
    json.dump(dict(model=a.model, n_per_segment=a.n, stations=st), open(a.out, "w"))
    print(a.model, len(st), "stations in", len({s["seg"] for s in st}), "segments ->", a.out)
