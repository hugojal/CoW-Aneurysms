"""Minimal NIfTI-1 reader (numpy only, no nibabel): returns the volume in (i, j, k) order and the voxel-to-world affine
(sform if set, else qform, else pixdim scaling)."""
import struct, numpy as np

DT = {2: np.uint8, 4: np.int16, 8: np.int32, 16: np.float32, 64: np.float64, 256: np.int8, 512: np.uint16, 768: np.uint32}


def read(path):
    raw = open(path, "rb").read()
    e = "<" if struct.unpack("<i", raw[:4])[0] == 348 else ">"
    dim = struct.unpack(e + "8h", raw[40:56]); dtype = struct.unpack(e + "h", raw[70:72])[0]
    pix = struct.unpack(e + "8f", raw[76:108]); off = int(struct.unpack(e + "f", raw[108:112])[0])
    slope, inter = struct.unpack(e + "2f", raw[112:120])
    qc, sc = struct.unpack(e + "2h", raw[252:256])
    shape = dim[1:1 + dim[0]]
    d = np.frombuffer(raw, dtype=np.dtype(DT[dtype]).newbyteorder(e), count=int(np.prod(shape)), offset=off)
    d = d.reshape(shape, order="F").astype(np.float32)
    if slope not in (0.0, 1.0) or inter: d = d * (slope or 1.0) + inter
    A = np.eye(4)
    if sc > 0:
        A[:3] = np.array(struct.unpack(e + "12f", raw[280:328])).reshape(3, 4)
    elif qc > 0:
        b, c, dq = struct.unpack(e + "3f", raw[256:268]); qx, qy, qz = struct.unpack(e + "3f", raw[268:280])
        a = np.sqrt(max(0.0, 1 - b * b - c * c - dq * dq)); qfac = -1.0 if pix[0] < 0 else 1.0
        R = np.array([[a*a+b*b-c*c-dq*dq, 2*(b*c-a*dq), 2*(b*dq+a*c)], [2*(b*c+a*dq), a*a+c*c-b*b-dq*dq, 2*(c*dq-a*b)],
                      [2*(b*dq-a*c), 2*(c*dq+a*b), a*a+dq*dq-b*b-c*c]])
        A[:3, :3] = R * np.array([pix[1], pix[2], pix[3] * qfac]); A[:3, 3] = (qx, qy, qz)
    else:
        A[:3, :3] = np.diag(pix[1:4])
    return d, A, dict(qform_code=qc, sform_code=sc, pixdim=pix[1:4])
