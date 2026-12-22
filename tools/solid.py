"""Hidden-line drawings of simple solids, for kitart.py.

A Scene holds faces (convex polygons in 3D, they hide what is behind them) and edges (3D segments
to draw). render() projects them in parallel with three axis vectors, fills a depth buffer with the
faces and keeps the parts of each edge that nothing covers. Stdlib only."""
import math


class Scene:
    def __init__(self, EX, EY, EZ):
        self.E = (EX, EY, EZ)
        # the direction towards the viewer: what the projection flattens, signed so that +z points to it
        (ax, ay), (bx, by), (cx, cy) = EX, EY, EZ
        v = (bx * cy - by * cx, ay * cx - ax * cy, ax * by - ay * bx)
        self.v = v if v[2] > 0 else tuple(-c for c in v)
        self.faces, self.edges = [], []

    @classmethod
    def camera(cls, proj, depth):
        """a scene seen through any projection proj(p) -> (x, y), nearer points with bigger depth(p)"""
        s = cls((1, 0), (0, 1), (0, 0))
        s.P, s.depth = proj, depth
        return s

    def P(self, p):
        (ax, ay), (bx, by), (cx, cy) = self.E
        return (p[0] * ax + p[1] * bx + p[2] * cx, p[0] * ay + p[1] * by + p[2] * cy)

    def depth(self, p):
        return p[0] * self.v[0] + p[1] * self.v[1] + p[2] * self.v[2]

    # ---- building
    def face(self, pts, edges=True):
        self.faces.append(pts)
        if edges:
            self.loop(pts)

    def loop(self, pts, closed=True):
        n = len(pts)
        for i in range(n if closed else n - 1):
            self.edges.append((pts[i], pts[(i + 1) % n]))

    def box(self, x0, x1, y0, y1, z0, z1):
        c = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        for q in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)):
            self.face([c[i] for i in q])

    def prism(self, outline, z0, z1, parts):
        """A solid whose top is the polygon outline (x, y); parts: convex pieces covering it, for hiding."""
        n = len(outline)
        for i in range(n):
            (xa, ya), (xb, yb) = outline[i], outline[(i + 1) % n]
            self.face([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)])
        for z in (z0, z1):
            self.loop([(x, y, z) for x, y in outline])
            for part in parts:
                self.faces.append([(x, y, z) for x, y in part])

    def circle(self, axis, c, r, n=32, scale=(1, 1)):
        """A circle lying on a face (a hole, a mark): only drawn, it hides nothing."""
        pts = []
        for i in range(n):
            u, v = r * scale[0] * math.cos(2 * math.pi * i / n), r * scale[1] * math.sin(2 * math.pi * i / n)
            x, y, z = c
            pts.append({'x': (x, y + u, z + v), 'y': (x + u, y, z + v), 'z': (x + u, y + v, z)}[axis])
        self.loop(pts)

    def rect(self, axis, c, a0, a1, b0, b1):
        """A rectangle lying on a face (plane axis = c), drawn only."""
        q = {'x': lambda a, b: (c, a, b), 'y': lambda a, b: (a, c, b), 'z': lambda a, b: (a, b, c)}[axis]
        self.loop([q(a0, b0), q(a1, b0), q(a1, b1), q(a0, b1)])

    # ---- drawing
    def render(self, art, res=420):
        pts2 = [self.P(p) for f in self.faces for p in f]
        x0, y0 = min(p[0] for p in pts2), min(p[1] for p in pts2)
        x1, y1 = max(p[0] for p in pts2), max(p[1] for p in pts2)
        s = res / max(x1 - x0, y1 - y0)
        W, H = int((x1 - x0) * s) + 3, int((y1 - y0) * s) + 3
        zb = [[-1e18] * W for _ in range(H)]
        pix = lambda p: ((self.P(p)[0] - x0) * s + 1, (self.P(p)[1] - y0) * s + 1)
        for f in self.faces:
            q = [pix(p) + (self.depth(p),) for p in f]
            for i in range(1, len(q) - 1):
                self._tri(zb, q[0], q[i], q[i + 1], W, H)
        eps = 0.01 * (max(self.depth(p) for f in self.faces for p in f) - min(self.depth(p) for f in self.faces for p in f))
        for a, b in self.edges:
            pa, pb = pix(a), pix(b)
            n = max(2, int(math.hypot(pb[0] - pa[0], pb[1] - pa[1]) / 0.7))
            run = []
            for i in range(n + 1):
                t = i / n
                p3 = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
                px, py = pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t
                d = self.depth(p3)
                seen = True
                for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = int(px) + ox, int(py) + oy
                    if 0 <= X < W and 0 <= Y < H and zb[Y][X] <= d + eps:
                        break
                else:
                    seen = False
                if seen:
                    run.append(self.P(p3))
                elif run:
                    if len(run) > 1: art.poly([run[0], run[-1]], close=False)
                    run = []
            if len(run) > 1:
                art.poly([run[0], run[-1]], close=False)
        return art

    @staticmethod
    def _tri(zb, a, b, c, W, H):
        ymin, ymax = max(0, int(min(a[1], b[1], c[1]))), min(H - 1, int(max(a[1], b[1], c[1])) + 1)
        xmin, xmax = max(0, int(min(a[0], b[0], c[0]))), min(W - 1, int(max(a[0], b[0], c[0])) + 1)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9:
            return
        for Y in range(ymin, ymax + 1):
            for X in range(xmin, xmax + 1):
                px, py = X + 0.5, Y + 0.5
                l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den
                l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
                l3 = 1 - l1 - l2
                if l1 >= -0.01 and l2 >= -0.01 and l3 >= -0.01:
                    d = l1 * a[2] + l2 * b[2] + l3 * c[2]
                    if d > zb[Y][X]:
                        zb[Y][X] = d
