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
        self.tones = {}   # id(face) -> 'light': painted with a tint of the stroke colour under the lines
        self.tone = None  # the tone of faces added now (set it around the light parts)
        self.alias = {}   # id(face) -> the outline to tint in its place (None: tinted with another piece)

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
        if self.tone:
            self.tones[id(pts)] = self.tone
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

    def prism(self, outline, z0, z1, parts, smooth=False):
        """A solid whose top is the polygon outline (x, y); parts: convex pieces covering it, for hiding.
        smooth: the outline is a rounded (convex) one: its sides show only where they turn away from you."""
        n = len(outline)
        cx, cy = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
        facing, sides = [], []
        for i in range(n):
            (xa, ya), (xb, yb) = outline[i], outline[(i + 1) % n]
            sides.append([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)])
            self.face(sides[-1], edges=not smooth)
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            nx, ny = yb - ya, xa - xb
            if nx * (mx - cx) + ny * (my - cy) < 0:
                nx, ny = -nx, -ny
            facing.append(self.depth((mx + nx, my + ny, z0)) > self.depth((mx, my, z0)))
        if smooth:
            for i in range(n):
                if facing[i] != facing[i - 1]:
                    x, y = outline[i]
                    self.edges.append(((x, y, z0), (x, y, z1)))
            self._smooth_tint(sides, facing)
        for z in (z0, z1):
            self.loop([(x, y, z) for x, y in outline])
            self._parts(parts, [(x, y, z) for x, y in outline], lambda p: [(x, y, z) for x, y in p])

    def cyl(self, axis, c, r, a0, a1, n=32, caps=(True, True)):
        """A solid cylinder along axis from a0 to a1, its centre c = the other two coordinates (in x, y, z
        order): both end circles and the two side lines where the round surface turns away from you."""
        def pt(a, i):
            u, w = c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)
            return {'x': (a, u, w), 'y': (u, a, w), 'z': (u, w, a)}[axis]
        ends = [[pt(a, i) for i in range(n)] for a in (a0, a1)]
        for e, cap in zip(ends, caps):
            self.face(e, edges=cap)
        facing = []
        for i in range(n):
            q = [ends[0][i], ends[0][(i + 1) % n], ends[1][(i + 1) % n], ends[1][i]]
            self.face(q, edges=False)
            mid = [(q[0][k] + q[1][k]) / 2 for k in range(3)]
            ctr = {'x': (mid[0], c[0], c[1]), 'y': (c[0], mid[1], c[1]), 'z': (c[0], c[1], mid[2])}[axis]
            facing.append(self.depth(mid) - self.depth(ctr) > 0)
        for i in range(n):
            if facing[i] != facing[i - 1]:
                self.edges.append((ends[0][i], ends[1][i]))
        self._smooth_tint(self.faces[-n:], facing)

    def _smooth_tint(self, sides, facing):
        """A round surface made of strips is tinted as one piece (strips would leave hairlines): the strips
        that face you, joined, in the place of the first of them; the others are not tinted."""
        if not self.tone:
            return
        n = len(sides)
        start = next((i for i in range(n) if facing[i] and not facing[i - 1]), None)
        if start is None:
            return
        run = []
        i = start
        while facing[i % n] and len(run) < n:
            run.append(sides[i % n]); i += 1
        whole = [q[0] for q in run] + [run[-1][1], run[-1][2]] + [q[3] for q in reversed(run)]
        for f in sides:
            self.alias[id(f)] = None
        self.alias[id(run[0])] = whole

    def slab(self, axis, outline, a0, a1, parts, smooth=()):
        """Like prism, pushed along x or y: outline (u, v) = (y, z) for axis x, (x, z) for axis y;
        parts: convex pieces covering it, for hiding. smooth: indices of outline corners on a rounded part:
        the edge along them shows only where the surface turns away from you."""
        m = (lambda a, u, v: (a, u, v)) if axis == 'x' else (lambda a, u, v: (u, a, v))
        n = len(outline)
        cu, cv = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
        facing = []
        for i in range(n):
            (ua, va), (ub, vb) = outline[i], outline[(i + 1) % n]
            q = [m(a0, ua, va), m(a0, ub, vb), m(a1, ub, vb), m(a1, ua, va)]
            self.face(q, edges=False)
            mu, mv = (ua + ub) / 2, (va + vb) / 2
            nu, nv = vb - va, ua - ub
            if nu * (mu - cu) + nv * (mv - cv) < 0:
                nu, nv = -nu, -nv
            facing.append(self.depth(m(a0, mu + nu, mv + nv)) > self.depth(m(a0, mu, mv)))
        for i in range(n):
            u, v = outline[i]
            if i not in smooth or facing[i] != facing[i - 1]:
                self.edges.append((m(a0, u, v), m(a1, u, v)))
        for a in (a0, a1):
            self.loop([m(a, u, v) for u, v in outline])
            self._parts(parts, [m(a, u, v) for u, v in outline], lambda p: [m(a, u, v) for u, v in p])

    def _parts(self, parts, whole, lift):
        """Convex pieces of one flat face: they hide things; its tint is painted once, as the whole outline
        (separate tints would leave hairlines between the pieces)."""
        for k, part in enumerate(parts):
            f = lift(part)
            self.face(f, edges=False)
            if self.tone:
                self.alias[id(f)] = whole if k == 0 else None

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
        if self.tones:   # tints first, far faces before near ones; the lines below are exact anyway
            for f in self._painter():
                g = self.alias.get(id(f), f)
                if g is not None:
                    art.tint([self.P(p) for p in g], self.tones.get(id(f)))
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

    def _painter(self):
        """The faces in drawing order, far first: two faces that overlap on the page are compared by
        their depth at the middle of the overlap (both are convex, so the overlap is too)."""
        F = []
        for f in self.faces:
            q = [self.P(p) for p in f]
            area = sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q))) / 2
            if abs(area) < 1e-9:
                continue                     # seen edge on: covers nothing
            if area < 0:
                q = q[::-1]
            F.append((f, q))
        def depth_at(f, x, y):
            p0, p1, p2 = f[0], f[1], f[-1]
            u = [p1[k] - p0[k] for k in range(3)]; v = [p2[k] - p0[k] for k in range(3)]
            (ox, oy), (ux, uy), (vx, vy) = self.P(p0), self.P(u), self.P(v)
            ux, uy, vx, vy = ux - self.P((0, 0, 0))[0], uy - self.P((0, 0, 0))[1], vx - self.P((0, 0, 0))[0], vy - self.P((0, 0, 0))[1]
            det = ux * vy - uy * vx
            if abs(det) < 1e-12:
                return self.depth(p0)
            a = ((x - ox) * vy - (y - oy) * vx) / det
            b = (ux * (y - oy) - uy * (x - ox)) / det
            return self.depth(p0) + a * (self.depth(u) - self.depth((0, 0, 0))) + b * (self.depth(v) - self.depth((0, 0, 0)))
        n = len(F)
        behind = [set() for _ in range(n)]   # behind[i]: faces to draw before face i
        for i in range(n):
            for j in range(i + 1, n):
                c = _clip(F[i][1], F[j][1])
                if len(c) < 3:
                    continue
                ar = sum(c[k][0] * c[k - 1][1] - c[k - 1][0] * c[k][1] for k in range(len(c))) / 2
                if abs(ar) < 1e-6:
                    continue
                x = sum(p[0] for p in c) / len(c); y = sum(p[1] for p in c) / len(c)
                di, dj = depth_at(F[i][0], x, y), depth_at(F[j][0], x, y)
                if abs(di - dj) < 1e-9:
                    continue
                (behind[i] if dj < di else behind[j]).add(j if dj < di else i)
        order, state = [], [0] * n
        def visit(i):
            if state[i]:
                return
            state[i] = 1
            for j in behind[i]:
                if not state[j]:
                    visit(j)
            state[i] = 2
            order.append(F[i][0])
        for i in sorted(range(n), key=lambda i: sum(self.depth(p) for p in F[i][0]) / len(F[i][0])):
            visit(i)
        return order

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


def _clip(subject, clip):
    """Sutherland-Hodgman: the part of convex polygon subject inside convex polygon clip (both counter-clockwise
    in page coordinates as computed by the shoelace sign above)."""
    out = subject
    m = len(clip)
    for i in range(m):
        a, b = clip[i - 1], clip[i]
        inside = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
        src, out = out, []
        if not src:
            break
        for k in range(len(src)):
            p, q = src[k - 1], src[k]
            if inside(q):
                if not inside(p):
                    out.append(_cross(p, q, a, b))
                out.append(q)
            elif inside(p):
                out.append(_cross(p, q, a, b))
    return out


def _cross(p, q, a, b):
    dx, dy = q[0] - p[0], q[1] - p[1]
    ex, ey = b[0] - a[0], b[1] - a[1]
    den = dx * ey - dy * ex
    if abs(den) < 1e-12:
        return q
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
    return (p[0] + t * dx, p[1] + t * dy)
