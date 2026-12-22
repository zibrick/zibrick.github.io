"""Line drawings of each kit's main brick or hub for the cards on the home page.

Our own drawings, not LEGO's or anyone's artwork: each one is a box (or a ball, or a little
engine) seen slightly from above and to the right, outlined with thin lines, with the details
that make it recognisable without reading: the NXT's orange button with its arrows, the EV3's
button cross, the SPIKE hub's 5×5 light matrix, the DUPLO engine, the Sphero ball.

    kitart.svg('nxt') → an inline <svg> (stroke = the accent colour, faces filled with the card colour)

The front of every shape is drawn true to size; depth goes up and to the right (K per unit).
"""
import math

K = 0.5           # oblique projection: one unit of depth moves the point (K, -K)
FILL = '#0d0d13'  # the card colour: a face hides the lines behind it


from solid import Scene


class Art:
    def __init__(self):
        self.out = []
        self.box = [math.inf, math.inf, -math.inf, -math.inf]

    def _see(self, pts):
        for x, y in pts:
            b = self.box
            b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)

    # ---- flat shapes on the front plane (or anywhere, given in final coordinates)
    def poly(self, pts, fill=False, close=True, dash=False, stroke=True):
        self._see(pts)
        tag = 'polygon' if close else 'polyline'
        attrs = f' fill="{FILL}"' if fill else ' fill="none"'
        if not stroke:
            attrs += ' stroke="none"'
        if dash:
            attrs += ' stroke-dasharray="2 2"'
        self.out.append(f'<{tag} points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"{attrs}/>')

    def line(self, x1, y1, x2, y2):
        self.poly([(x1, y1), (x2, y2)], close=False)

    def rrect_pts(self, x, y, w, h, r=0, ox=0, oy=0):
        if not r:
            return [(x + ox, y + oy), (x + w + ox, y + oy), (x + w + ox, y + h + oy), (x + ox, y + h + oy)]
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for i in range(7):
                a = math.radians(a0 + i * 15)
                pts.append((cx + r * math.cos(a) + ox, cy + r * math.sin(a) + oy))
        return pts

    def rect(self, x, y, w, h, r=0, fill=False):
        self.poly(self.rrect_pts(x, y, w, h, r), fill=fill)

    def circle(self, cx, cy, r, fill=False):
        self._see([(cx - r, cy - r), (cx + r, cy + r)])
        self.out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{FILL if fill else "none"}"/>')

    def ellipse(self, cx, cy, rx, ry):
        self._see([(cx - rx, cy - ry), (cx + rx, cy + ry)])
        self.out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none"/>')

    # ---- solids
    def block(self, x, y, w, h, d, r=0, z=0):
        """A box (rounded at the front corners if r): back outline, the edges that join it, the front.
        z moves its front back into the depth (a chimney standing in the middle of the boiler)."""
        self.block_back(x, y, w, h, d, r, z)
        self.block_front(x, y, w, h, d, r, z)

    def block_back(self, x, y, w, h, d, r=0, z=0):
        x, y = x + z * K, y - z * K
        ox, oy = d * K, -d * K
        self.poly(self.rrect_pts(x, y, w, h, r, ox, oy), fill=True)
        if r:
            c = r * (1 - math.cos(math.pi / 4))
            joins = [(x + c, y + c), (x + w - c, y + h - c)]  # where the outline turns at 45°
        else:
            joins = [(x, y), (x + w, y), (x + w, y + h)]
        # the band between the back and the front outline, filled so it hides what is behind
        if r:
            (ax, ay), (bx, by) = joins
            self.poly([(ax, ay), (ax + ox, ay + oy), (bx + ox, by + oy), (bx, by)], fill=True, stroke=False)
        for px, py in joins:
            self.line(px, py, px + ox, py + oy)

    def block_front(self, x, y, w, h, d, r=0, z=0):
        x, y = x + z * K, y - z * K
        self.rect(x, y, w, h, r, fill=True)

    def extrude(self, pts, d):
        """Any flat outline pushed back by d: back outline, an edge from every corner, the front."""
        ox, oy = d * K, -d * K
        self.poly([(x + ox, y + oy) for x, y in pts], fill=True)
        for x, y in pts:
            self.line(x, y, x + ox, y + oy)
        self.poly(pts, fill=True)

    def top(self, x, y, d, u, t):
        """A point on the top face of a box whose front top-left corner is (x, y): u along, t into the depth."""
        return (x + u + t * K, y - t * K)

    def side(self, x, y, w, t, v):
        """A point on the right face of a box: t into the depth, v down from the top."""
        return (x + w + t * K, y + v - t * K)

    def svg(self, label=''):
        x0, y0, x1, y1 = self.box
        pad = 3
        vb = f'{x0 - pad:.1f} {y0 - pad:.1f} {x1 - x0 + 2 * pad:.1f} {y1 - y0 + 2 * pad:.1f}'
        return (f'<svg class="kit-art" viewBox="{vb}" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
                f'stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke">'
                + ''.join(self.out) + '</svg>')


def port_row(a, xs, y, w, h, r=1):
    for x in xs:
        a.rect(x, y, w, h, r)


def top_slots(a, x, y, d, us, w, depth=0.45):
    """Port openings on the top face: little parallelograms."""
    for u in us:
        t0, t1 = d * (0.5 - depth / 2), d * (0.5 + depth / 2)
        a.poly([a.top(x, y, d, u, t0), a.top(x, y, d, u + w, t0), a.top(x, y, d, u + w, t1), a.top(x, y, d, u, t1)])


# ---------------------------------------------------------------- the kits
# Drawn from product photos (2026-12-06): the parts that make each one recognisable.


def port_row(a, xs, y, w, h, r=1):
    for x in xs:
        a.rect(x, y, w, h, r)


def topq(a, x, y, d, u0, t0, u1, t1):
    """A rectangle lying on the top face of a box (front top-left corner at x, y)."""
    a.poly([a.top(x, y, d, u0, t0), a.top(x, y, d, u1, t0), a.top(x, y, d, u1, t1), a.top(x, y, d, u0, t1)])


def top_slots(a, x, y, d, us, w, depth=0.45):
    """Port openings on the top face: little parallelograms."""
    for u in us:
        topq(a, x, y, d, u, d * (0.5 - depth / 2), u + w, d * (0.5 + depth / 2))


def stud(a, x, y, d, u, t, r=3.4):
    """A LEGO stud on a top face: its top seen at an angle."""
    cx, cy = a.top(x, y, d, u, t)
    a.ellipse(cx, cy - 1.6, r, r * 0.5)
    a.line(cx - r, cy - 1.6, cx - r, cy)
    a.line(cx + r, cy - 1.6, cx + r, cy)
    a.out.append(f'<path d="M{cx - r:.1f} {cy:.1f} A{r:.1f} {r * 0.5:.1f} 0 0 0 {cx + r:.1f} {cy:.1f}" fill="none"/>')


def axle(a, cx, cy, r):
    """A motor output: a round socket with the cross of a Technic axle."""
    a.circle(cx, cy, r, fill=True)
    k = r * 0.55
    a.poly([(cx - k, cy - 1.2), (cx - 1.2, cy - 1.2), (cx - 1.2, cy - k), (cx + 1.2, cy - k), (cx + 1.2, cy - 1.2), (cx + k, cy - 1.2),
            (cx + k, cy + 1.2), (cx + 1.2, cy + 1.2), (cx + 1.2, cy + k), (cx - 1.2, cy + k), (cx - 1.2, cy + 1.2), (cx - k, cy + 1.2)])


def ev3():
    a = Art()
    w, h, d = 84, 108, 34
    a.block(0, 0, w, h, d, r=7)
    a.poly([(7, 6), (77, 6), (77, 44), (57, 48), (42, 55), (27, 48), (7, 44)])  # the grey frame narrowing to the buttons
    a.rect(17, 11, 50, 29, 1.5)             # screen
    a.rect(9, 51, 11, 7, 2)                 # back button
    a.rect(35, 56, 14, 12, 5)               # up, down, left, right around the centre button
    a.rect(35, 80, 14, 12, 5)
    a.rect(23, 67, 12, 14, 5)
    a.rect(49, 67, 12, 14, 5)
    a.rect(36, 68, 12, 12, 2)
    a.rect(67, 95, 9, 6, 1)                 # the logo tile
    a.line(9, 98, 22, 98)                   # the name
    top_slots(a, 0, 0, d, [10, 28, 46, 64], 10)  # motor ports A–D on the top end
    for v in (52, 58, 64, 70, 76):          # speaker
        a.poly([a.side(0, 0, w, 9, v), a.side(0, 0, w, 25, v)], close=False)
    return a


def spike():
    a = Art()
    w, h, d = 66, 96, 28
    a.block(0, 0, w, h, d, r=8)             # the yellow frame
    a.rect(5, 5, 56, 86, 6)                 # the white top plate
    a.rect(12, 11, 7, 7, 1)                 # light sensor window
    a.circle(53, 15, 3.4)                   # Bluetooth button
    for row in range(5):                    # the 5×5 light matrix
        for col in range(5):
            a.rect(16.5 + col * 7, 26 + row * 7, 5, 5, 0.8)
    a.rect(15, 73, 36, 14, 7)               # left, centre and right buttons in one capsule
    a.circle(33, 80, 8, fill=True)
    a.circle(33, 80, 5)
    for v in (14, 41, 68):                  # three ports on each long side
        a.poly([a.side(0, 0, w, 7, v), a.side(0, 0, w, 20, v), a.side(0, 0, w, 20, v + 13), a.side(0, 0, w, 7, v + 13)])
    return a


def wedo2():
    a = Art()
    d = 46
    low = (0, 28, 80, 18, d, 2)             # grey battery box
    a.block_back(*low)
    a.block(0, 2, 80, 28, d, r=6)           # the white top with studs
    a.block_front(*low)
    for t in (10, 23, 36):
        for u in (14, 30, 46, 62):
            stud(a, 0, 2, d, u, t)
    a.rect(9, 9, 10, 8, 2)                  # the button
    a.block(42, 29, 32, 14, 6, r=2)         # beam with three pin holes
    for x in (50, 58, 66):
        a.circle(x - 1, 36, 3)
    for v in (8, 18):                       # two ports on the end
        a.poly([a.side(0, 2, 80, 12, v), a.side(0, 2, 80, 30, v), a.side(0, 2, 80, 30, v + 7), a.side(0, 2, 80, 12, v + 7)])
    return a


def mirobot():
    a = Art()
    w, h, d = 72, 44, 64
    a.block(0, 0, w, h, d, r=7)
    # white top, orange bottom: the line between them dips into a tab with the power button
    a.poly([(0, 20), (24, 20), (26, 22), (26, 34), (28, 36), (44, 36), (46, 34), (46, 22), (48, 20), (72, 20)], close=False)
    a.poly([a.side(0, 0, w, 0, 20), a.side(0, 0, w, d, 20)], close=False)
    a.circle(36, 28.5, 4.5)
    a.circle(36, 28.5, 2)
    a.circle(36, 14, 1)                     # microphone
    topq(a, 0, 0, d, 32, 44, 40, 52)        # the logo
    for row in range(3):                    # speaker holes
        for col in range(6):
            cx, cy = a.top(0, 0, d, 26 + col * 4, 24 + row * 6)
            a.circle(cx, cy, 0.7)
    for u, t in ((6, 6), (66, 6), (6, 58), (66, 58)):  # the orange corner marks
        p, q = a.top(0, 0, d, u - 2, t), a.top(0, 0, d, u + 2, t)
        a.line(*p, *q)
    return a


def sphero():
    a = Art()
    r = 44
    a.circle(0, 0, r, fill=True)            # the ball, see-through: the 8×8 light matrix inside
    a.out.append(f'<path d="M{-r} 0 A{r} {r * 0.3:.1f} 0 0 0 {r} 0" fill="none"/>')  # the front half of the equator
    a.rect(-18, -20, 36, 36, 3, fill=True)
    for row in range(8):
        for col in range(8):
            a.rect(-15 + col * 3.9, -17 + row * 3.9, 2.2, 2.2, 0.4)
    a.out.append(f'<path d="M{-r * 0.8:.1f} {-r * 0.35:.1f} A{r} {r} 0 0 1 {-r * 0.35:.1f} {-r * 0.8:.1f}" fill="none"/>')  # a highlight
    return a


def robotis():
    a = Art()
    w, h, d = 84, 34, 66
    a.block(0, 0, w, h, d, r=3)
    # the U-shaped dip in the top between two raised sides
    topq(a, 0, 0, d, 22, 14, 62, d)
    p0, p1 = a.top(0, 0, d, 22, 14), a.top(0, 0, d, 62, 14)
    a.line(p0[0], p0[1] + 6, p1[0], p1[1] + 6)
    cx, cy = a.top(0, 0, d, 42, 40)
    a.ellipse(cx, cy + 4, 5, 2.5)           # button
    for u in (7, 15, 69, 77):               # pin holes on the raised sides
        for t in (12, 26, 40, 54):
            hx, hy = a.top(0, 0, d, u, t)
            a.ellipse(hx, hy, 2.4, 1.2)
    for i in range(9):                      # holes along the front
        a.circle(8 + i * 8.5, 9, 2.4)
    a.circle(34, 23, 5)                     # the two round windows
    a.circle(50, 23, 5)
    return a


def buwizz():
    """BuWizz 3.0 Pro (as in its product photos): a tall dark brick standing up, the studded face to the
    front: four Powered Up ports in the corners, two columns of studs, USB-C with the button in the
    middle, the logo marks between, a coloured side panel."""
    a = Art()
    w, h, d = 46, 112, 22
    a.block(0, 0, w, h, d, r=3)
    xs = (7.5, 17.8, 28.2, 38.5)
    for y in (4, 96):                        # the Powered Up ports, two at each end
        for x in (3, 25):
            a.rect(x, y, 18, 12, 1.5)
            a.rect(x + 3, y + 3, 12, 6, 1)
    def studs(y, cols):
        for c in cols:
            a.circle(xs[c], y, 3.8)
            a.circle(xs[c], y, 2.2)
    for y in (24, 35, 79, 90):               # studs along both edges
        studs(y, (0, 3))
    for y in (46, 68):                       # full rows of four
        studs(y, (0, 1, 2, 3))
    studs(57, (0,))
    a.rect(13, 54, 18, 6, 3)                 # USB-C
    a.circle(38.5, 57, 2.4)                  # the button
    for y in (35, 79):                       # logo marks between the studs
        a.line(15, y - 2, 31, y - 2)
        a.line(23, y - 2, 23, y + 3)
        a.line(17, y + 3, 29, y + 3)
    for v in (6, h - 6):                     # the side panel
        a.line(*a.side(0, 0, w, 3, v), *a.side(0, 0, w, d - 3, v))
    return a



def clementoni():
    # the RoboMaker START control unit from above (by photos): a tall white box with notched
    # corners and pin holes down both sides, the IR sensor's two eyes at the front, and the
    # button panel: a column of 3 round keys (E, ST, S) and the motor keys around the power button
    a = Art()
    w, h = 58, 88
    x0, y0 = -w / 2, -h / 2
    n = 5
    a.out.append('<path d="M{0} {1} H{2} L{3} {4} V{5} L{2} {6} H{0} L{7} {5} V{4} Z"/>'.format(
        x0 + n, y0, -x0 - n, -x0, y0 + n, -y0 - n, -y0, x0))
    for side in (x0 + 4.5, -x0 - 4.5):      # pin holes along the sides
        for k in range(7):
            a.circle(side, y0 + 14 + k * 10.5, 1.8)
    a.circle(-5, y0 + 12, 3.4)              # the IR sensor: emitter and receiver
    a.circle(5, y0 + 12, 3.4)
    a.out.append(f'<path d="M-6 {y0 + 3} A6 4 0 0 0 6 {y0 + 3}" fill="none"/>')  # the mark at the front edge
    a.rect(-19, -8, 38, 30, 2, fill=True)   # the button panel
    a.rect(-17, -6, 10, 26, 1.5)            # E / ST / S
    for k in range(3):
        a.circle(-12, -1 + k * 8, 2.6)
    a.circle(6.5, -1, 3)                    # power
    for cx in (1.5, 11.5):                  # motor 1 / motor 2: forward, backward
        for cy in (8, 16):
            a.rect(cx - 3, cy - 2.6, 6, 5.2, 1)
    return a


def side_circle(a, x, y, w, t, v, r, fill=True):
    """A round thing lying on the right face of a box: an outline through side() points."""
    pts = [a.side(x, y, w, t + r * math.cos(i * math.pi / 12), v + r * math.sin(i * math.pi / 12)) for i in range(24)]
    a.poly(pts, fill=fill)
    return a.side(x, y, w, t, v)


def hull(pts):
    """Convex hull (monotone chain), for the silhouette of a disc with thickness."""
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def end_disc(a, x, y, t, v, r, dx, holes=True):
    """A round output on an end face (the plane x = const, depth t, down v from y), standing out by dx:
    the rim seen in the oblique view, then its outer face with an axle hole and two pin holes."""
    def ring(rr, off=0, tt=t, vv=v):
        return [(x + off + (tt + rr * math.cos(i * math.pi / 18)) * K, y + vv + rr * math.sin(i * math.pi / 18) - (tt + rr * math.cos(i * math.pi / 18)) * K)
                for i in range(36)]
    a.poly(hull(ring(r) + ring(r, dx)), fill=True)
    a.poly(ring(r, dx), fill=True)
    if holes:
        a.poly(ring(r * 0.78, dx))
        for vv, rr in ((v, 2.6), (v - r * 0.5, 1.8), (v + r * 0.5, 1.8)):
            a.poly(ring(rr, dx, t, vv))
        cx, cy = x + dx + t * K, y + v - t * K
        a.line(cx - 1.4, cy, cx + 1.4, cy)
        a.line(cx, cy - 1.4, cx, cy + 1.4)


def coral():
    """LEGO Education Science Double Motor, drawn from two product photos (2026-12-22), seen from the
    corner of its USB end like in the shop photo. Units are studs. The body is white on a teal base and
    has two halves: the half with the outputs is 6 x 6 studs, the USB half 4 x 4, so there is a one-stud
    step on both long sides. The outputs are teal discs on both long sides of the wide half, each with
    an axle hole between two pin holes. A 1 x 4 beam with pin holes fills the step on the near side,
    low down; the USB-C socket with a light window above it sits on the end of the narrow half."""
    a = Art()
    EX, EY, EZ = (4.6, 3.4), (6.6, -2.7), 6.4        # one stud along, one stud deeper, one stud up

    def P(x, y, z):
        return (x * EX[0] + y * EY[0], x * EX[1] + y * EY[1] - z * EZ)

    def face(pts, fill=True):
        a.poly([P(*p) for p in pts], fill=fill)

    def box(x0, x1, y0, y1, z0, z1):
        """The three faces that can be seen: the near side, the end, the top."""
        face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
        face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])
        face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])

    N = 36
    def ring_y(cx, cz, r, y):      # a circle standing on a long side (plane y = const)
        return [P(cx + r * math.cos(i * 2 * math.pi / N), y, cz + r * math.sin(i * 2 * math.pi / N)) for i in range(N)]

    def ring_z(cx, cy, r, z):      # a circle lying flat (plane z = const)
        return [P(cx + r * math.cos(i * 2 * math.pi / N), cy + r * math.sin(i * 2 * math.pi / N), z) for i in range(N)]

    def stud(x, y, z, r=0.28, h=0.16):
        a.poly(hull(ring_z(x, y, r, z) + ring_z(x, y, r, z + h)), fill=True)
        a.poly(ring_z(x, y, r, z + h), fill=True)

    def rr_end(x, y0, y1, z0, z1, r, fill=True):
        """A rounded rectangle on the end face (plane x = const)."""
        pts = []
        for cy, cz, a0 in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)):
            for i in range(7):
                t = math.radians(a0 + i * 15)
                pts.append(P(x, cy + r * math.cos(t), cz + r * math.sin(t)))
        a.poly(pts, fill=fill)

    TEAL, TOP = 0.85, 2.45            # the teal base, the white top
    CX, CZ, R, T = 1.8, 1.22, 1.22, 0.6   # the outputs: centre, radius, how far they stand out

    # the far output, mostly hidden behind the body
    a.poly(hull(ring_y(CX, CZ, R, 6) + ring_y(CX, CZ, R, 6 + T)), fill=True)
    # the wide half with the outputs (x 0..6, y 0..6), then the narrow USB half (x 6..10, y 1..5)
    box(0.15, 6, 0.15, 5.85, 0, TEAL)
    box(0, 6, 0, 6, TEAL, TOP)
    box(6, 9.85, 1.15, 4.85, 0, TEAL)
    box(6, 10, 1, 5, TEAL, TOP)
    # USB-C under a light window, on the end of the narrow half
    rr_end(10.02, 2.25, 3.75, 0.35, 1.7, 0.2)
    rr_end(10.02, 2.4, 3.6, 1.05, 1.55, 0.12)
    rr_end(10.02, 2.6, 3.4, 0.55, 0.85, 0.15)
    # studs: 6 x 6 on the wide half, 4 x 4 on the narrow one, far ones first
    spots = [(i + 0.5, j + 0.5) for i in range(6) for j in range(6)] + [(i + 6.5, j + 1.5) for i in range(4) for j in range(4)]
    for x, y in sorted(spots, key=lambda p: p[0] - p[1]):
        stud(x, y, TOP)
    # the 1 x 4 beam in the step on the near side: 4 studs on top, 3 pin holes between them
    box(6, 10, 0, 1, TEAL, TEAL + 1.2)
    for i in range(3):
        a.poly(ring_y(7 + i, TEAL + 0.6, 0.26, 0))
    for i in range(4):
        stud(6.5 + i, 0.5, TEAL + 1.2, r=0.28)
    # the near output: the rim, the face, an axle hole between two pin holes
    a.poly(hull(ring_y(CX, CZ, R, 0) + ring_y(CX, CZ, R, -T)), fill=True)
    a.poly(ring_y(CX, CZ, R, -T), fill=True)
    a.poly(ring_y(CX, CZ, 0.36, -T))
    for p, q in (((CX - 0.22, CZ), (CX + 0.22, CZ)), ((CX, CZ - 0.22), (CX, CZ + 0.22))):
        a.line(*P(p[0], -T, p[1]), *P(q[0], -T, q[1]))
    for dx, dz in ((0.25, 0.72), (-0.25, -0.72)):
        a.poly(ring_y(CX + dx, CZ + dz, 0.27, -T))
    return a


def microbit():
    """BBC micro:bit (by photos): the board with a 5×5 light grid, buttons A and B, the logo on top
    and the edge connector with five big rings at the bottom."""
    a = Art()
    w, h = 84, 66
    a.block(0, 0, w, h, 3, r=5)
    for i in range(5):
        for j in range(5):
            a.rect(30 + i * 6, 16 + j * 6, 3, 3, 0.5)
    for x in (12, w - 12):                   # buttons A and B
        a.rect(x - 5, 29, 10, 10, 1.5)
        a.circle(x, 34, 3)
    a.ellipse(w / 2, 8, 5, 3)                # the logo
    for i, x in enumerate((10, 26, 42, 58, 74)):  # the edge connector
        a.circle(x, h - 8, 4.5 if i in (0, 1, 2, 3, 4) else 3)
        a.circle(x, h - 8, 2)
    for x in range(14, w - 10, 4):
        if all(abs(x - c) > 6 for c in (10, 26, 42, 58, 74)):
            a.line(x, h - 4, x, h - 1)
    return a

class Iso:
    """A parallel view from above one corner, for drawings made to match a product photo taken that way.
    x runs down to the right, y up to the right (away from you), z up; the faces you see are the near
    side (y = y0), the right end (x = x1) and the top. Units are studs."""

    def __init__(self, a, ex=(4.6, 3.4), ey=(6.6, -2.7), ez=6.4):
        self.a, self.ex, self.ey, self.ez = a, ex, ey, ez

    def P(self, x, y, z):
        return (x * self.ex[0] + y * self.ey[0], x * self.ex[1] + y * self.ey[1] - z * self.ez)

    def face(self, pts, fill=True):
        self.a.poly([self.P(*p) for p in pts], fill=fill)

    def box(self, x0, x1, y0, y1, z0, z1):
        self.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
        self.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])
        self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])

    def on_x(self, x, y0, y1, z0, z1, fill=False):     # a rectangle on a right end
        self.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], fill)

    def on_y(self, y, x0, x1, z0, z1, fill=False):     # on a near side
        self.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], fill)

    def on_z(self, z, x0, x1, y0, y1, fill=False):     # on a top
        self.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], fill)

    def ring(self, plane, c, r, n=32):
        """A circle in the plane x, y or z = c[0] (the other two coordinates c[1], c[2])."""
        out = []
        for i in range(n):
            u, v = r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n)
            k, p, q = c
            out.append(self.P(*{'x': (k, p + u, q + v), 'y': (p + u, k, q + v), 'z': (p + u, q + v, k)}[plane]))
        return out

    def hole(self, plane, c, r):
        self.a.poly(self.ring(plane, c, r))

    def cyl(self, x, y, z0, z1, r):
        """A standing cylinder: a stud, a post."""
        self.a.poly(hull(self.ring('z', (z0, x, y), r) + self.ring('z', (z1, x, y), r)), fill=True)
        self.a.poly(self.ring('z', (z1, x, y), r), fill=True)


def technichub(EX=(57.89, 20.41), EY=(44.74, -29.89), EZ=(5.63, -60.52)):
    """LEGO Technic Hub 88012 from a product photo (2026-12-22): a parallel view fitted to the hub's
    corners in the photo, hidden lines removed (solid.py). x runs along the hub (0..1, ports A/B at
    x=1, C/D at x=0), y across, z up. The hub is mirrored across the middle, through the button."""
    W, HB, T = 1.0, 0.236, 0.673
    s = Scene(EX, EY, EZ)
    Y = lambda f: f * W
    s.box(0, 1, 0, W, 0, HB)                                   # base
    for f0, f1 in ((0.2, 0.36), (0.64, 0.8)):                  # clips on both long sides
        s.rect('y', 0, f0, f1, 0, 0.07); s.rect('y', W, 1 - f1, 1 - f0, 0, 0.07)
    for x in (0, 1):                                           # clips on both ends
        s.rect('x', x, Y(0.45), Y(0.55), 0.03, HB - 0.05)
    # lid: a U seen from above, mirrored across the middle (through the button): at each end a recess
    # on the button side for two ports, behind a low ledge, and a full-height shoulder beside it
    out = [(0.2, 0.0), (0.8, 0.0), (0.8, 0.62), (0.99, 0.62), (0.99, 1.0), (0.01, 1.0), (0.01, 0.62), (0.2, 0.62)]
    parts = [[(0.2, 0.0), (0.8, 0.0), (0.8, 1.0), (0.2, 1.0)],
             [(0.01, 0.62), (0.2, 0.62), (0.2, 1.0), (0.01, 1.0)],
             [(0.8, 0.62), (0.99, 0.62), (0.99, 1.0), (0.8, 1.0)]]
    sc = lambda poly: [(x, Y(y)) for x, y in poly]
    s.prism(sc(out), HB, T, [sc(p) for p in parts])
    for x0, x1, wall in ((0.8, 1.0, 0.8), (0.0, 0.2, 0.2)):
        s.box(x0, x1, Y(0.0), Y(0.62), HB, HB + 0.12)          # the step under the ports, over the lug
        for g in (0.2, 0.4):                                   # two ports in the wall
            s.rect('x', wall, Y(g), Y(g + 0.12), HB + 0.18, HB + 0.31)
            s.rect('x', wall, Y(g + 0.025), Y(g + 0.095), HB + 0.22, HB + 0.27)
    s.rect('z', T, 0.45, 0.55, Y(0.12), Y(0.21))               # the button
    for x0, x1, hx in ((-0.12, 0.0, -0.12), (1.0, 1.12, 1.12)):     # four lugs on the ends, outside the body
        for f0, f1 in ((0.0, 0.26), (0.74, 1.0)):
            s.box(x0, x1, Y(f0), Y(f1), HB - 0.13, HB + 0.02)
            for f in (f0 + 0.07, f1 - 0.07):
                s.circle('z', ((x0 + x1) / 2, Y(f), HB + 0.02), 0.038)
            s.circle('x', (hx, Y((f0 + f1) / 2), HB - 0.055), 0.048)
    return s.render(Art())


def technicmove():
    """LEGO Technic Move Hub 88019 from a product photo (move-hub.site; proportions also checked on a
    Brickset photo of the other side; 2026-12-22): a parallel view fitted to the hub's corners in the
    photo, every part checked by laying the wireframe over it, hidden lines removed (solid.py).
    x along the hub from the motor C end, y from the near side, z up, in hub lengths. The hub is
    mirrored across its length (the far side is hidden)."""
    s = Scene((98.08, -14.56), (-41.38, -22.06), (-6.65, -100.79))
    L, W, H, ZB, HT = 1.0, 0.35, 0.416, 0.353, 0.498          # from the camera fit
    XC, XL, XR, YN, YF = 0.353, 0.308, 0.915, 0.071, 0.279

    def hole(axis, c, r):
        s.circle(axis, c, r)

    def slab_y(outline, y0, y1, sharp):
        for y in (y0, y1):
            s.face([(x, y, z) for x, z in outline])
        n = len(outline)
        for i in range(n):
            (xa, za), (xb, zb) = outline[i], outline[(i + 1) % n]
            s.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], edges=False)
        for i in sharp:
            x, z = outline[i]
            s.edges.append(((x, y0, z), (x, y1, z)))

    # the dark body, its bottom corner at the A end rounded
    RX, RZ, Z0 = 0.24, 0.16, 0.04
    arc = [(1 - RX + RX * math.cos(math.radians(a)), Z0 + RZ + RZ * math.sin(math.radians(a))) for a in range(-90, 1, 10)]
    out = [(XC, Z0), *arc, (1, H), (XC, H)]
    slab_y(out, 0, W, {0, len(arc), len(arc) + 1, len(arc) + 2})
    # motor C, light, at the bottom of the C end; output C in the middle of its end face, two holes each side
    s.box(0, XC, 0, W, 0.04, ZB)
    s.box(-0.04, 0, 0.01, W - 0.01, 0.05, 0.34)                # the output plate standing out of it
    hole('x', (-0.04, 0.22, 0.165), 0.022)                     # output C: an axle with four pin holes round it
    for dy, dz in ((0.05, 0), (-0.05, 0), (0, 0.05), (0, -0.05)):
        hole('x', (-0.04, 0.22 + dy, 0.165 + dz), 0.018)
    for z in (0.09, 0.26):                                     # and two holes beside it
        hole('x', (-0.04, 0.06, z), 0.026)
    # the lid between two dark posts (mirrored: one each side); its end face comes down to motor C
    for y0, y1 in ((-0.005, 0.045), (W - 0.045, W + 0.005)):
        s.box(0.31, 0.41, y0, y1, ZB - 0.02, H)
        for x in (0.33, 0.375):
            for y in (y0, y1):
                hole('y', (x, y, 0.34), 0.022)
    s.box(XL, XR, YN, YF, H, HT)
    s.box(XL, XC, YN, YF, ZB, H)
    s.rect('z', HT, 0.6, 0.67, 0.13, 0.22)                    # the mark on the lid
    # the near side (the far one is its mirror and hidden)
    for x in (0.604, 0.722, 0.83):                             # a row of holes under the top
        hole('y', (x, 0, 0.365), 0.024)
    for x in (0.663, 0.776):
        s.rect('y', 0, x - 0.015, x + 0.015, 0.35, 0.38)
    s.rect('y', 0, 0.40, 0.47, 0.19, 0.23)                     # USB-C
    s.box(0.61, 0.82, -0.05, 0, 0.14, 0.2)                    # a liftarm, holes upwards
    for x in (0.665, 0.715, 0.765):
        hole('z', (x, -0.025, 0.2), 0.016)
    for x in (0.865, 0.955):                                   # two pin lugs by output A
        s.box(x - 0.025, x + 0.025, -0.055, 0, 0.15, 0.22)
        hole('z', (x, -0.028, 0.22), 0.017)
    hole('y', (0.91, 0, 0.21), 0.012)                          # output A
    s.box(0.04, 0.41, -0.045, 0, 0.08, 0.18)                   # the liftarm along motor C, holes outwards
    for x in (0.09, 0.2, 0.31):
        hole('y', (x + 0.03, -0.045, 0.13), 0.027)
    for x in (0.16, 0.27):
        s.rect('y', -0.045, x - 0.018, x + 0.018, 0.1, 0.16)
    return s.render(Art())


def nxt():
    """LEGO MINDSTORMS NXT brick, from a product photo (2026-12-22): lying down, its four sensor ports
    in a dark bumper at the front, white on top with the screen, the orange button between two grey
    arrows and a dark grey one below, speaker slots and pin holes on the side; dark grey underneath."""
    a = Art(); s = Iso(a, ex=(5.6, 3.4), ey=(3.6, -3.0), ez=6.4)
    W, L, LOW, TOP = 9, 14, 2.4, 5.2
    s.box(0.3, W - 0.3, L - 0.2, L + 0.4, 1.0, TOP - 0.5)   # the back bumper
    s.box(0.8, W - 0.8, 0.3, L, 0, LOW)                     # the dark bottom
    s.box(1.0, 4.0, -0.2, 0.3, 0, 1.0)                      # feet under the front
    s.box(5.0, 8.0, -0.2, 0.3, 0, 1.0)
    # the white shell with rounded top edges
    s.face([(0, 0, LOW), (W, 0, LOW), (W, 0, TOP - 0.5), (W - 0.5, 0, TOP), (0.5, 0, TOP), (0, 0, TOP - 0.5)])
    s.face([(W, 0, LOW), (W, L, LOW), (W, L, TOP - 0.5), (W, 0, TOP - 0.5)])
    s.face([(W - 0.5, 0, TOP), (W - 0.5, L, TOP), (W, L, TOP - 0.5), (W, 0, TOP - 0.5)])
    s.on_z(TOP, 0.5, W - 0.5, 0, L, fill=True)
    s.box(-0.1, W + 0.1, -0.5, 0, 0.8, 3.6)                 # the front bumper with the ports
    for i in range(4):
        x = 0.55 + i * 2.05
        s.on_y(-0.5, x, x + 1.7, 1.2, 3.1)
        s.on_y(-0.5, x + 0.35, x + 1.35, 1.55, 2.75)
    s.on_z(TOP, 2.2, 6.8, 8.6, 12.6)                         # the screen
    s.on_z(TOP, 2.5, 6.5, 8.9, 12.3)
    s.on_z(TOP, 4.0, 5.0, 5.6, 6.6)                          # the orange button
    for x0, x1, xt in ((2.0, 3.4, 2.0), (5.6, 7.0, 7.0)):    # the arrows
        a.poly([s.P(xt, 6.1, TOP), s.P(x0 + x1 - xt, 5.5, TOP), s.P(x0 + x1 - xt, 6.7, TOP)])
    s.on_z(TOP, 3.9, 5.1, 4.2, 4.8)                          # the dark grey button
    for i in range(4):                                       # speaker slots
        a.line(*s.P(W - 0.5, 4.0 + i * 0.45, TOP), *s.P(W, 4.3 + i * 0.45, TOP - 0.5))
    for y in (5.2, 6.2, 7.2):                                # pin holes on the side
        s.hole('x', (W, y, 3.9), 0.28)
    for z in (2.9, 3.9):
        s.hole('x', (W, 2.2, z), 0.28)
    return a


def duplo():
    """LEGO DUPLO push & go engine (10874 steam train), from a product photo (2026-12-22), seen from the
    side: a black chassis on wheels, an open cab with a window and a yellow roof with studs at the back,
    the boiler with a dome and a chimney in front."""
    a = Art()
    d = 22
    for x in (12, 26, 44):                                 # wheels
        a.circle(x, 47, 4.2, fill=True)
    a.block(2, 40, 58, 5, d, r=1)                          # the chassis
    a.block(48, 6, 6, 8, 8, z=7)                           # the chimney, with its cap
    a.block(46, 3, 10, 3, 12, r=1, z=5)
    a.block(31, 9, 7, 6, 8, r=2.5, z=7)                    # the dome
    a.block(22, 13, 36, 27, d, r=5)                        # boiler and body
    a.block(2, 9, 22, 31, d, r=1)                          # the cab
    a.rect(6, 13, 13, 12, 1.5, fill=True)                  # its window
    a.line(6, 21, 19, 21)
    a.block(0, 5, 26, 4, d + 2, r=1.5)                     # the roof
    for u in range(4):
        for t in range(2):
            stud(a, 0, 5, d + 2, 4 + u * 6, 6 + t * 12, r=2.4)
    a.rect(29, 30, 18, 6, 1)                               # the plate with three stars
    for x in (33, 38, 43):
        a.circle(x, 33, 1.3)
    a.circle(52, 26, 1.4)
    return a


def sbrick():
    """SBrick Plus (by product photos): a white brick with a seam round the middle, its top in two
    steps, the back one higher, two Power Functions connectors on each step; a notch under the
    front, two round sensor sockets low on the side."""
    a = Art()
    w, h, d, step = 40, 30, 40, 8
    a.block(0, -step, w, step + 2, d / 2, z=d / 2)   # the higher back step
    a.block(0, 0, w, h, d / 2)                     # the front half
    a.poly([a.side(0, 0, w, d / 2, 0), a.side(0, 0, w, d, -step), a.side(0, 0, w, d, h - step),
            a.side(0, 0, w, d / 2, h)], fill=True)   # the side of the back half
    a.line(*a.side(0, 0, w, d / 2, 0), *a.side(0, 0, w, d / 2, h))
    def connectors(x, y, dd):
        for u0 in (3, 21):                   # a PF connector: a lip and 2×2 square studs
            topq(a, x, y, dd, u0, 2, u0 + 16, 5)
            for k in (0, 1):
                for j in (0, 1):
                    topq(a, x, y, dd, u0 + 3 + k * 7, 8 + j * 5, u0 + 6 + k * 7, 11 + j * 5)
    connectors(d / 2 * K, -d / 2 * K - step, d / 2)
    connectors(0, 0, d / 2)
    a.line(0, h / 2, w, h / 2)               # the seam
    a.line(*a.side(0, 0, w, 0, h / 2), *a.side(0, 0, w, d, h / 2 - step * 0))
    a.poly([(13, h), (13, h - 5), (27, h - 5), (27, h)], close=False)   # the notch
    for t in (24, 32):                       # the sensor sockets on the side
        cx, cy = side_circle(a, 0, 0, w, t, h - 8, 3.2, fill=False)
    return a


def cubes():
    """Circuit Cubes Bluetooth battery cube (by product photos): a blue cube on a clear base, studs
    on top, the three motor slots (A B C) at the front right, a tall metal connector post on the
    front left and the back right corners."""
    a = Art()
    w, h, d = 40, 32, 40
    a.block(0, 0, w, h, d, r=2)
    a.line(0, h - 7, w, h - 7)               # the clear base
    a.line(*a.side(0, 0, w, 0, h - 7), *a.side(0, 0, w, d, h - 7))
    def post(u, t):
        cx, cy = a.top(0, 0, d, u, t)
        a.rect(cx - 3, cy - 10, 6, 10, 0, fill=True)
        a.ellipse(cx, cy - 10, 3, 1.4)
    post(w - 5, d - 5)                       # back right, behind the studs
    for t in range(3):
        for u in range(3):
            if not (t == 0 and u > 0):
                stud(a, 0, 0, d, 8 + u * 12, 8 + t * 12, r=3.6)
    for k in range(3):                       # the motor slots A B C
        topq(a, 0, 0, d, 17 + k * 7, 3, 21 + k * 7, 15)
    for k in range(3):                       # their letters' marks on the front
        a.line(19 + k * 7, 5, 19 + k * 7, 9)
    post(5, 4)                               # front left
    return a


KITS = {'nxt': nxt, 'ev3': ev3, 'spike': spike, 'technichub': technichub, 'technicmove': technicmove,
        'wedo2': wedo2, 'duplo': duplo, 'mirobot': mirobot, 'sphero': sphero, 'robotis': robotis, 'buwizz': buwizz, 'clementoni': clementoni,
        'coral': coral, 'sbrick': sbrick, 'cubes': cubes, 'microbit': microbit}


def svg(kit):
    return KITS[kit]().svg()


if __name__ == '__main__':  # previews: python3 tools/kitart.py DIR → DIR/<kit>.svg
    import sys
    from pathlib import Path
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for k in KITS:
        s = svg(k).replace('stroke="currentColor"', 'stroke="#c6ff3d"').replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="320" ', 1)
        (out / f'{k}.svg').write_text(s)
