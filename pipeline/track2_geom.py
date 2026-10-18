"""Light geometry helpers for Track-2 — numpy + scipy only.

Pure-math subset duplicated from track2_repair.py (plus the GLB vertex
reader) so tools that only need pose math do not drag that driver's
heavy transitive imports (v2d.run_v2d/Stella, ingest/ffmpeg, arms,
torch). If the math changes, change both copies — single-source
consolidation deferred; track2_repair keeps its inline copies for
stability mid-campaign. No Stella imports, no challenge-data reads.
"""
from __future__ import annotations

import json
import struct

import numpy as np
from scipy.spatial.transform import Rotation

# ---------------- quat helpers (xyzw) ----------------------------------------


def qmul(a, b):
    ax, ay, az, aw = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    bx, by, bz, bw = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw,
                     aw * bw - ax * bx - ay * by - az * bz], -1)


def qconj(q):
    return q * np.array([-1., -1., -1., 1.])


def qang(a, b):
    a = a / np.linalg.norm(a, axis=-1, keepdims=True)
    b = b / np.linalg.norm(b, axis=-1, keepdims=True)
    dot = np.clip(np.abs(np.sum(a * b, -1)), 0, 1)
    return 2 * np.arctan2(np.sqrt(np.maximum(0, 1 - dot * dot)), dot)


def signfix(q):
    q = q.copy()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] *= -1
    return q


def align_quats(q_src, Rm):
    """Rotate quat track by rotation matrix (left-compose: q' = R * q)."""
    Rs = Rotation.from_matrix(
        np.tile(Rm[None], (len(q_src), 1, 1)))
    qs = Rotation.from_quat(q_src)
    return (Rs * qs).as_quat()


# ---------------- registration -----------------------------------------------

def umeyama(src, dst):
    """Rigid alignment (R,t) mapping src onto dst. No scale — scale in a
    repair prior would be a different claim."""
    mu_s, mu_d = src.mean(0), dst.mean(0)
    H = (src - mu_s).T @ (dst - mu_d)
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1., 1., d])
    R = Vt.T @ D @ U.T
    return R, mu_d - R @ mu_s


def umeyama_sim(src, dst, with_scale=True):
    """Similarity alignment (s,R,t): dst ~= s*R@src + t.

    Umeyama 1991; scale only when with_scale — recon methods that output
    non-metric geometry need it, metric recon does not. Returns
    (s, R, t); with_scale=False reduces to the rigid umeyama."""
    src = np.asarray(src, float)
    dst = np.asarray(dst, float)
    mu_s, mu_d = src.mean(0), dst.mean(0)
    X, Y = src - mu_s, dst - mu_d
    H = X.T @ Y
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1., 1., d])
    R = Vt.T @ D @ U.T
    s = float(np.sum(D.diagonal() * S) /
              np.trace(X.T @ X)) if with_scale else 1.0
    t = mu_d - s * (R @ mu_s)
    return s, R, t


def apply_similarity(p, q, s, R, t):
    """Apply (s,R,t) to a pose stream: p' = s*R@p + t, q' = R*q
    (renormalised; scale does not touch orientation)."""
    p = np.asarray(p, float)
    q = np.asarray(q, float)
    p2 = s * (p @ R.T) + t
    q2 = align_quats(q, R)
    return p2, q2


# ---------------- shipped-asset readers --------------------------------------

def glb_vertices(path, max_v=4096, seed=0):
    """GLB -> world-frame vertex cloud (numpy/struct only, no trimesh)."""
    d = open(path, 'rb').read()
    jlen = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + jlen])
    off = 20 + jlen
    buf = d[off + 8:off + 8 + struct.unpack('<I', d[off:off + 4])[0]]

    def acc(ai):
        a = j['accessors'][ai]
        bv = j['bufferViews'][a['bufferView']]
        st = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        n = a['count']
        stride = bv.get('byteStride') or 12
        if stride == 12:
            return np.frombuffer(buf, np.float32, n * 3, st).reshape(n, 3)
        return np.stack([np.frombuffer(buf, np.float32, 3, st + i * stride)
                         for i in range(n)])

    def trs(nd):
        if 'matrix' in nd:
            return np.array(nd['matrix'], float).reshape(4, 4).T
        T = np.eye(4)
        x, y, z, w = nd.get('rotation', [0, 0, 0, 1])
        Rm = np.array(
            [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w),
              2 * (x * z + y * w)],
             [2 * (x * y + z * w), 1 - 2 * (x * x + z * z),
              2 * (y * z - x * w)],
             [2 * (x * z - y * w), 2 * (y * z + x * w),
              1 - 2 * (x * x + y * y)]])
        T[:3, :3] = Rm @ np.diag(nd.get('scale', [1, 1, 1]))
        T[:3, 3] = nd.get('translation', [0, 0, 0])
        return T

    nodes = j.get('nodes', [])
    par = {}
    for i, nd in enumerate(nodes):
        for c in nd.get('children', []):
            par[c] = i
    memo = {}

    def world(i):
        if i not in memo:
            m = trs(nodes[i])
            memo[i] = (world(par[i]) @ m) if i in par else m
        return memo[i]

    vs = []
    for i, nd in enumerate(nodes):
        if 'mesh' in nd:
            W = world(i)
            for pr in j['meshes'][nd['mesh']]['primitives']:
                if 'POSITION' in pr.get('attributes', {}):
                    v = acc(pr['attributes']['POSITION'])
                    vs.append(v @ W[:3, :3].T + W[:3, 3])
    V = np.concatenate(vs).astype(np.float64)
    if max_v and len(V) > max_v:
        V = V[np.random.RandomState(seed).choice(len(V), max_v, False)]
    return V
