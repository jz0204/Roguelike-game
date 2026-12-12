"""Geometry shared by the figure, monster, prop and cinematic rigs.
Coordinates are in metres, Z up, facing -Y. Sections run from foot to crown.
"""

from contextlib import contextmanager
from functools import lru_cache
from math import pi, tau, cos, sin, radians
import numpy as np

V = lambda *p: np.array(p, dtype=float)
X, Y, Z = np.eye(3)
O = V(0, 0, 0)
R = radians


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def axis(d, ref=Y):
    z = unit(d)
    if abs(ref @ z) > 0.995:
        ref = Z if abs(z[2]) < 0.99 else X
    x = unit(np.cross(ref, z))
    return np.stack((x, np.cross(z, x), z), axis=1)


def rx(a):
    c, s = cos(a), sin(a)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = cos(a), sin(a)
    return np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


def rz(a):
    c, s = cos(a), sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def xy(t):
    return V(sin(t), -cos(t), 0)


def arc(n):
    return np.arange(n) * tau / n


@lru_cache(maxsize=200)
def grid(rows, cols, loop, caps):
    wide = cols if loop else cols - 1
    faces = []
    for i in range(rows - 1):
        for j in range(wide):
            a = i * cols + j
            b = i * cols + (j + 1) % cols
            faces.append((a, b, b + cols, a + cols))
    if caps:
        faces.extend([tuple(range(cols - 1, -1, -1)), tuple(range(cols * (rows - 1), cols * rows))])
    return faces


class Mesh:
    def __init__(self):
        self.p, self.m = O, np.eye(3)
        self.vertices = []
        self.faces = []
        self.material = []
        self.smooth = []
        self.n = 0

    @contextmanager
    def at(self, p=O, turn=None, scale=1):
        op, om = self.p, self.m
        self.p = self.p + self.m @ p
        self.m = (self.m if turn is None else self.m @ turn) * scale
        yield
        self.p, self.m = op, om

    def patch(self, mat, points, loop=False, caps=False, smooth=True):
        ps = np.array(points)
        rows, cols = ps.shape[:2]
        self.vertices.append(ps.reshape((-1, 3)) @ self.m.T + self.p)
        ix = grid(rows, cols, loop, caps)
        off = self.n
        self.faces.extend([tuple(j + off for j in f) for f in ix])
        self.material.extend([mat] * len(ix))
        self.smooth.extend([smooth] * len(ix))
        self.n += rows * cols

    def spin(self, mat, sections, n=20, smooth=True):
        # entries are z, radius x, [radius y, centre y, centre x]
        z = np.array(
            [
                [
                    s[0],
                    s[1],
                    s[2] if len(s) > 2 else s[1],
                    s[3] if len(s) > 3 else 0,
                    s[4] if len(s) > 4 else 0,
                ]
                for s in sections
            ]
        )[:, None, :]
        d = arc(n)[None, :]
        a = np.stack(
            (
                z[:, :, 1] * np.sin(d) + z[:, :, 4],
                -z[:, :, 2] * np.cos(d) + z[:, :, 3],
                z[:, :, 0] + d * 0,
            ),
            axis=2,
        )
        self.patch(mat, a, True, True, smooth)

    def orb(self, mat, c, r, n=12):
        a = np.linspace(-1.55, 1.55, n // 2 + 1)[:, None]
        d = arc(n)[None, :]
        p = np.stack([np.cos(a) * np.sin(d), -np.cos(a) * np.cos(d), np.sin(a) + d * 0], axis=2)
        self.patch(mat, p * r + c, True, True)

    def segment(self, mat, a, b, r, s=None, n=10, smooth=True):
        a, b = np.asarray(a), np.asarray(b)
        with self.at(a, axis(b - a)):
            self.spin(mat, [(0, r), (np.linalg.norm(b - a), r if s is None else s)], n, smooth)

    def along(self, mat, a, b, profile, n=16, ref=Y):
        a, b = np.asarray(a), np.asarray(b)
        with self.at(a, axis(b - a, ref)):
            self.spin(mat, [(s[0] * np.linalg.norm(b - a), *s[1:]) for s in profile], n)

    def thread(self, mat, p, r=0.005, n=6, loop=False):
        ps = np.asarray(p)
        d = np.roll(ps, -1, axis=0) - np.roll(ps, 1, axis=0)
        if not loop:
            d[0] = ps[1] - ps[0]
            d[-1] = ps[-1] - ps[-2]
        d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        ref = np.eye(3)[np.argmin(np.max(np.abs(d), axis=0))]
        x = np.cross(ref, d)
        x = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
        y = np.cross(d, x)
        v = arc(n)[None, :, None]
        outline = x[:, None] * np.cos(v) + y[:, None] * np.sin(v)
        m = np.asarray(r).reshape((-1, 1, 1))
        pts = ps[:, None] + m * outline
        if loop:
            pts = np.concatenate([pts, pts[:1]])
        self.patch(mat, pts, True, not loop)

    def ring(self, mat, p, r, w=0.01, n=32, side=6, start=0, end=tau):
        t = np.linspace(start, end, n + 1)[:, None]
        f = arc(side)[None, :]
        rho = r + w * np.cos(f)
        self.patch(
            mat, np.stack([np.sin(t) * rho, -np.cos(t) * rho, -w * np.sin(f) + t * 0], axis=2) + p, True
        )

    def diamond(self, mat, p, r, z, n=6):
        with self.at(p):
            self.spin(mat, [(-z, 0.0001), (0, r), (z, 0.0001)], n, False)

    def deco(self, mat, p, r=0.1, points=4, inner=0.38, offset=0):
        with self.at(p):
            pts = [xy(t + offset) * r * (inner if i % 2 else 1) for i, t in enumerate(arc(points * 2))]
            self.patch(
                mat,
                [[q * 0.01 - Z * 0.01 for q in pts], pts, [q * 0.01 + Z * 0.025 for q in pts]],
                True,
                True,
                False,
            )

    def chain(self, mat, a, b, sag=0.12, step=0.03, r=0.005):
        a, b = np.asarray(a), np.asarray(b)
        count = int((np.linalg.norm(b - a) + sag) / step) + 1

        def pt(w):
            return a + (b - a) * w - Z * (4 * w * (1 - w) * sag)

        for j in range(count):
            p, q = pt(j / count), pt((j + 1) / count)
            with self.at((p + q) / 2, axis(q - p) @ rz(pi / 2 * (j % 2)) @ rx(pi / 2), (0.68, 1.0, 1.0)):
                self.ring(mat, O, step * 0.65, r, 10, 4)


def spire(m, p, h, mat="gold", n=6, r=0.13):
    with m.at(p, scale=h):
        m.spin(
            mat,
            [
                (0, r * 1.6),
                (0.09, r * 1.5),
                (0.11, r),
                (0.25, r),
                (0.28, 1.24 * r),
                (0.32, r),
                (0.81, r * 0.23),
                (0.83, r * 0.55),
                (0.87, r * 0.23),
                (1, 0.0001),
            ],
            n,
            False,
        )
        for a in arc(n):
            with m.at(xy(a) * r * 0.87, rz(a)):
                m.spin(mat, [(0, r * 0.42), (0.22, r * 0.27), (0.48, r * 0.01)], 4, False)


def seal(m, c, r, mat="gold", stone="azure", n=8):
    with m.at(c, scale=r):
        m.spin("black", [(0, 1), (0.16, 0.94)], 20, False)
        m.ring(mat, Z * 0.16, 0.96, 0.064, 28)
        m.ring(mat, Z * 0.18, 0.68, 0.035, 24)
        m.deco(mat, Z * 0.23, 1, n, 0.35)
        m.orb(stone, Z * 0.24, (0.29, 0.29, 0.12))
        for t in arc(n):
            m.orb(mat, xy(t) * 0.83 + Z * 0.22, 0.075, 6)


def bell(m, mat="brass", glow="amber", n=32, ornate=True):
    m.spin(
        mat,
        [
            (0.02, 0.51),
            (0.045, 0.54),
            (0.075, 0.54),
            (0.09, 0.48),
            (0.15, 0.422),
            (0.23, 0.37),
            (0.42, 0.316),
            (0.72, 0.293),
            (0.82, 0.26),
            (0.89, 0.18),
            (0.91, 0.11),
        ],
        n,
    )
    for h, r, w in [
        (0.063, 0.54, 0.011),
        (0.10, 0.479, 0.012),
        (0.16, 0.413, 0.008),
        (0.205, 0.39, 0.01),
        (0.68, 0.303, 0.012),
        (0.735, 0.294, 0.012),
        (0.77, 0.288, 0.008),
        (0.9, 0.156, 0.012),
    ]:
        m.ring("gold", Z * h, r, w, n)
    m.ring(glow, Z * 0.023, 0.51, 0.013, n)
    m.orb(glow, Z * 0.012, (0.42, 0.42, 0.04))
    m.orb("gold", -Z * 0.045, 0.113)
    m.diamond(mat, -Z * 0.09, 0.071, 0.147)
    m.spin(
        "gold",
        [
            (0.9, 0.105),
            (0.97, 0.12),
            (1.0, 0.055),
            (1.34, 0.045),
            (1.39, 0.112),
            (1.42, 0.095),
            (1.48, 0.02),
        ],
        12,
    )
    if ornate:
        for a in arc(12):
            with m.at(O, rz(a)):
                for s in [-1, 1]:
                    m.thread(
                        "gold",
                        [
                            (0.091 * s, -0.37, 0.208),
                            (0.078 * s, -0.32, 0.39),
                            (0.078 * s, -0.30, 0.545),
                            (0.06 * s, -0.30, 0.59),
                            (0, -0.31, 0.66),
                        ],
                        0.012,
                    )
                m.diamond(glow, (0, -0.33, 0.4), 0.028, 0.131, 4)
                m.orb("gold", (0, -0.321, 0.562), 0.022, 8)
                m.orb("gold", (0, -0.451, 0.132), 0.018, 8)


def aureole(m, c, r, w=0.012, mat="gold", count=16, fancy=False):
    with m.at(c, rx(pi / 2)):
        m.ring(mat, O, r, w, 72)
        m.ring("pale", O, r - w * 2, w * 0.28, 72)
        for j, t in enumerate(arc(count)):
            with m.at(xy(t) * r, rz(t)):
                size = w * (7 if j % 4 == 0 else 3.5)
                m.segment(mat, -Y * size, Y * size * 0.66, w * 0.84, w * 0.5, 5)
                if not j % 4:
                    m.deco(mat, Z * w * 0.6, size * 0.7, 4, 0.23)
                if fancy:
                    m.orb("pale", -Y * size, w * 0.8, 6)
                    m.diamond(mat, O, w * 1.5, w * 3, 6)
