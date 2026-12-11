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


def nxt():
    a = Art()
    w, h, d = 72, 112, 30
    a.block(0, 0, w, h, d, r=6)
    a.line(8, 7, 8, 105)                    # the grey side rails
    a.line(64, 7, 64, 105)
    a.rect(14, 12, 44, 34, 3)               # screen in its frame
    a.rect(18, 16, 36, 25, 1)
    a.rect(13, 53, 46, 25, 12)              # the grey pad with the buttons
    a.rect(29, 57, 14, 13, 2)               # orange enter button
    a.poly([(26, 58.5), (26, 68.5), (17.5, 63.5)])  # left and right arrows
    a.poly([(46, 58.5), (46, 68.5), (54.5, 63.5)])
    a.rect(30, 82, 12, 8, 1.5)              # dark grey cancel button
    top_slots(a, 0, 0, d, [11, 25, 39], 10)  # motor ports A–C on the top end
    top_slots(a, 0, 0, d, [55], 6)          # USB
    for v in (40, 46, 52, 58, 64):          # speaker grille on the side
        a.poly([a.side(0, 0, w, 8, v), a.side(0, 0, w, 22, v)], close=False)
    return a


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


def technichub():
    a = Art()
    d = 60
    low = (0, 30, 84, 22, d, 2)             # dark battery box
    a.block_back(*low)
    a.block(4, 4, 76, 28, d - 4, r=7, z=2)  # light top half
    a.block_front(*low)
    for x in (-8, 83):                      # the ears with their pin holes
        a.block(x, 33, 9, 15, 8, r=2)
        a.circle(x + 4.5, 40.5, 2.4)
    topq(a, 6, 2, d - 4, 34, 5, 44, 13)     # the small square button on the lid
    topq(a, 6, 2, d - 4, 62, 44, 68, 50)    # light
    a.rect(26, 14, 13, 8, 1.5)              # ports on this side
    a.rect(45, 14, 13, 8, 1.5)
    for x in (12, 72):
        a.circle(x, 41, 2.4)
    return a


def technicmove():
    a = Art()
    d = 36
    main = (22, 24, 96, 30, d, 3)           # dark body with rows of pin holes
    stub = (0, 32, 26, 26, 30, 3)           # the lower front part with a drive output
    a.block_back(*main)
    a.block_back(*stub)
    a.block(28, 4, 84, 22, d - 8, r=4, z=4)  # the light battery box on top
    a.block_front(*main)
    a.block_front(*stub)
    axle(a, 13, 45, 7)                      # drive outputs
    axle(a, 106, 41, 6)
    for i in range(6):
        a.circle(44 + i * 9, 32, 2.4)
    a.rect(70, 42, 9, 4, 1.5)               # USB
    topq(a, 32, 2, d - 8, 54, 8, 62, 14)    # button on the battery box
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


def duplo():
    a = Art()
    d = 36
    a.block(0, 60, 100, 13, d, r=3)         # black base
    for cx in (16, 36, 66, 86):             # small wheels
        a.circle(cx, 75, 5.5, fill=True)
    body = [(56, 18, 42, 44, d, 3), (2, 30, 58, 32, d, 10)]  # cab, boiler
    for p in body:
        a.block_back(*p)
    a.block(16, 17, 14, 15, d * 0.4, r=3, z=d * 0.3)  # short chimney with its rim
    a.block(13, 12, 20, 6, d * 0.5, r=2, z=d * 0.25)
    a.block(38, 24, 10, 8, d * 0.3, r=3, z=d * 0.35)  # dome
    for p in body:
        a.block_front(*p)
    a.rect(63, 26, 28, 22, 3)               # the open cab window
    a.circle(9, 46, 4)                      # headlight
    roof = [(48, 15), (104, 3), (104, 10), (48, 22)]  # the yellow roof, rising to the back, with studs
    a.extrude(roof, d)
    for u in (10, 26, 42):
        for t in (9, 24):
            cx, cy = 48 + u + t * K, 15 - u * 12 / 56 - t * K
            a.ellipse(cx, cy - 1.4, 3, 1.4)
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

KITS = {'nxt': nxt, 'ev3': ev3, 'spike': spike, 'technichub': technichub, 'technicmove': technicmove,
        'wedo2': wedo2, 'duplo': duplo, 'mirobot': mirobot, 'sphero': sphero, 'robotis': robotis, 'buwizz': buwizz, 'clementoni': clementoni}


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
