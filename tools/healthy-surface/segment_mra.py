"""Segment the arteries of a time-of-flight MRA (NIfTI) into a closed surface, for the healthy models.

Steps: crop a box around the Circle of Willis (voxel indices) -> intensity normalisation (background = median of the
box, white = 99.95th percentile) -> gamma correction -> resample to an isotropic grid (cubic) -> Gaussian smoothing ->
threshold -> keep the largest connected piece, fill internal cavities -> marching cubes -> Taubin smoothing -> world mm
(the NIfTI sform).

A gamma > 1 darkens the mid grey (background tissue, partial-volume halo) relative to the bright lumen before the
smoothing, so the smoothed boundary is sharper; for a plain threshold without smoothing it would change nothing.

    python segment_mra.py <in.nii> <out.stl> --box i0 i1 j0 j1 k0 k1 [--gamma 1.5] [--thr 0.3] [--iso 0.25]
                          [--sigma 0.2] [--taubin 20] [--png preview.png]
--thr is on the normalised, gamma-corrected scale (0 background, 1 brightest lumen).
"""
import argparse, json, sys, os, numpy as np, trimesh
from scipy import ndimage as ndi
from skimage import measure
sys.path.insert(0, os.path.dirname(__file__)); import nifti_io


def segment(d, A, box, gamma=1.5, thr=0.3, iso=0.25, sigma=0.2, taubin=20):
    i0, i1, j0, j1, k0, k1 = box
    roi = d[i0:i1, j0:j1, k0:k1]
    bg, wh = float(np.median(roi)), float(np.percentile(roi, 99.95))
    n = np.clip((roi - bg) / (wh - bg), 0, 1) ** gamma
    vox = np.sqrt((A[:3, :3] ** 2).sum(0))                       # voxel size along i, j, k
    z = vox / iso
    u = ndi.zoom(n, z, order=3)
    if sigma > 0: u = ndi.gaussian_filter(u, sigma / iso)
    m = u > thr
    lab, k = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
    m = ndi.binary_fill_holes(lab == sz.argmax())
    V, F, _, _ = measure.marching_cubes(np.pad(m, 1).astype(np.float32), 0.5)
    V = (V - 1) / z + np.array([i0, j0, k0])                      # back to source voxel indices
    V = V @ A[:3, :3].T + A[:3, 3]                                # world mm
    M = trimesh.Trimesh(V, F[:, ::-1], process=True)
    if np.linalg.det(A[:3, :3]) < 0: M.invert()
    if taubin: trimesh.smoothing.filter_taubin(M, lamb=0.5, nu=0.53, iterations=taubin)
    M.fix_normals()
    info = dict(background=bg, white=wh, gamma=gamma, thr=thr, thr_raw=bg + (wh - bg) * thr ** (1 / gamma), iso=iso,
                sigma=sigma, taubin=taubin, box=list(box), voxels=int(m.sum()), components_at_threshold=int(k),
                faces=len(M.faces), watertight=bool(M.is_watertight), volume_mL=float(M.volume / 1000))
    return M, info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("nii"); ap.add_argument("out")
    ap.add_argument("--box", type=int, nargs=6, required=True)
    ap.add_argument("--gamma", type=float, default=1.5); ap.add_argument("--thr", type=float, default=0.3)
    ap.add_argument("--iso", type=float, default=0.25); ap.add_argument("--sigma", type=float, default=0.2)
    ap.add_argument("--taubin", type=int, default=20); ap.add_argument("--png")
    a = ap.parse_args()
    d, A, _ = nifti_io.read(a.nii)
    M, info = segment(d, A, a.box, a.gamma, a.thr, a.iso, a.sigma, a.taubin)
    M.export(a.out); json.dump(info, open(os.path.splitext(a.out)[0] + "_info.json", "w"), indent=1)
    print(json.dumps(info))
    if a.png:
        import pyvista as pv
        pv.OFF_SCREEN = True
        pl = pv.Plotter(shape=(1, 3), window_size=(1800, 600))
        for c, v in enumerate(("xy", "xz", "yz")):
            pl.subplot(0, c); pl.add_mesh(pv.wrap(M), color="w", smooth_shading=True); getattr(pl, "view_" + v)()
            pl.add_text(v, font_size=10); pl.show_bounds(font_size=8, location="outer")
        pl.screenshot(a.png)
