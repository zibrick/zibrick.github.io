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

    def tint(self, pts, tone):
        """A face painted under the lines: the card colour, or a light tint of the stroke colour."""
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.out.append(f'<polygon points="{pts}" fill="{FILL}" stroke="none"/>')
        if tone:
            o = {'light': '.3', 'mid': '.13'}[tone]
            self.out.append(f'<polygon points="{pts}" fill="currentColor" fill-opacity="{o}" stroke="none"/>')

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
    """LEGO MINDSTORMS EV3 brick from a product photo (2026-12-23), built as solids and seen like the
    photo, from above the end with the sensor ports, hidden lines removed (solid.py): lying down, grey,
    the white top with the screen at the far end and the button cross in the middle, both ends
    bevelled, ports 1-4 in the near end, USB, SD and pin holes on the side. Units: studs; x from the
    screen end to the port end, y across, z up."""
    s = Scene((5.2, 4.2), (7.0, -2.9), (0, -5.8))
    L, W, H, F = 11, 7, 5.0, 0.6                       # length, width, height, the feet underneath
    s.box(1.5, L - 1.9, 0.8, W - 0.8, 0, F)            # the feet
    s.tone = 'mid'
    side = [(0.9, F), (L - 1.3, F), (L, F + 1.3), (L, H), (0, H), (0, F + 0.9)]
    s.slab('y', side, 0, W, [side])                    # the grey body, bevelled underneath at both ends
    s.tone = 'light'
    s.box(0.3, L - 0.3, 0.7, W - 0.7, H, H + 0.06)     # the white top
    s.tone = None
    s.rect('z', H + 0.06, 1.2, 4.0, 1.4, W - 1.4)      # the screen
    s.loop([(4.4, 0.9, H + 0.06), (4.4, W - 0.9, H + 0.06)], closed=False)   # the frame's lower edge
    cx, cy, z = 6.6, W / 2, H + 0.06                   # the buttons: a lit outline, four around one
    s.loop([(cx + 1.9 * math.cos(math.radians(a)), cy + 1.9 * math.sin(math.radians(a)), z) for a in range(0, 360, 45)])
    s.rect('z', z, cx - 0.45, cx + 0.45, cy - 0.45, cy + 0.45)
    for dx, dy in ((1.15, 0), (-1.15, 0), (0, 1.15), (0, -1.15)):
        s.circle('z', (cx + dx, cy + dy, z), 0.5, n=24)
    s.rect('z', z, 4.8, 5.4, 0.9, 2.0)                 # the back button
    for y in (1.0, 2.7, 4.3, 5.95):                    # sensor ports 1-4 in the port end
        s.rect('x', L, y - 0.65, y + 0.65, 2.4, 4.2)
        s.rect('x', L, y - 0.4, y + 0.4, 2.8, 3.8)
    for x in (1.3, L - 2.4):                           # pin holes on the side, three high
        for zz in (2.2, 3.1, 4.0):
            s.circle('y', (x, 0, zz), 0.28, n=20)
    s.rect('y', 0, 2.8, 3.8, 3.3, 4.0)                 # USB
    s.rect('y', 0, 5.2, 6.4, 2.5, 2.65)                # SD card slot
    return s.render(Art())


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
    """LEGO WeDo 2.0 Smarthub from a product photo (2026-12-23), built as solids and seen from the port
    end like the photo, hidden lines removed (solid.py): a grey battery box under a white top with
    4 x 6 studs, only its top edge at the back end (away from the ports) rounded, the green button among the studs at the back, the two
    ports side by side in the white end, a 1 x 4 Technic brick with three holes right in the middle of
    the long side. Units: studs; x along the hub from the port end, y from the near side, z up."""
    s = Scene((11.5, -5.0), (-7.5, -4.6), (0, -10.5))
    L, W, ZW, H, R = 6, 4, 1.5, 3.6, 0.8               # length, width, top of the grey box, top, corner radius
    s.tone = 'mid'
    s.box(0, L, 0, W, 0, ZW)                           # grey battery box
    s.tone = 'light'
    arc = [(L - R + R * math.cos(math.radians(a)), H - R + R * math.sin(math.radians(a))) for a in range(0, 91, 15)]
    prof = [(0, ZW), (L, ZW)] + arc + [(0, H)]
    s.slab('y', prof, 0, W, [prof], smooth=set(range(2, 2 + len(arc))))   # the white top, rounded along its back top edge
    button = {(3.5, 2.5), (4.5, 2.5)}
    for x in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5):
        for y in (0.5, 1.5, 2.5, 3.5):
            if (x, y) not in button:
                s.cyl('z', (x, y), 0.3, H, H + 0.25, n=20)
    s.tone = 'mid'
    s.box(1, 5, -1, 0, ZW - 0.6, ZW + 0.6)             # the 1 x 4 Technic brick in the middle of the side, across the joint
    for x in (1.5, 2.5, 3.5, 4.5):
        s.cyl('z', (x, -0.5), 0.3, ZW + 0.6, ZW + 0.85, n=20)
    s.tone = None
    for x in (2, 3, 4):
        s.circle('y', (x, -1, ZW), 0.28, n=20)
    s.rect('z', H, 3.15, 4.85, 2.15, 2.85)             # the green button
    for y in (W / 2 - 0.65, W / 2 + 0.65):             # two ports side by side in the middle of the white end
        s.rect('x', 0, y - 0.5, y + 0.5, ZW + 0.75, ZW + 1.5)
        s.rect('x', 0, y - 0.32, y + 0.32, ZW + 0.92, ZW + 1.3)
    return s.render(Art())


def mirobot():
    """Xiaomi Mi Robot Builder controller from product photos (2026-12-23), built as solids and seen from
    the front right above, hidden lines removed (solid.py): a box with rounded corners, white on top,
    orange below; the white comes down in a tab at the front with the round power button; on top the
    logo, speaker holes and four orange corner marks. Units: 1 = 1 cm, roughly."""
    s = Scene((10, 2.5), (6, -4.5), (0, -10))
    W, D, H, Z, R = 7.2, 6.4, 4.4, 2.4, 0.7            # width, depth, height, where the white begins, corner radius
    rr = []
    for cx, cy, a0 in ((W - R, R, -90), (W - R, D - R, 0), (R, D - R, 90), (R, R, 180)):
        for i in range(7):
            t = math.radians(a0 + i * 15)
            rr.append((cx + R * math.cos(t), cy + R * math.sin(t)))
    s.tone = 'mid'
    s.prism(rr, 0, Z, [rr], smooth=True)              # orange below
    s.tone = 'light'
    s.prism(rr, Z, H, [rr], smooth=True)              # white on top
    tab = [(2.6, -0.01, Z), (4.6, -0.01, Z), (4.6, -0.01, 0.8), (2.6, -0.01, 0.8)]
    s.face(tab, edges=False)                          # the white tab coming down the front
    s.tone = None
    s.loop([(2.6, 0, Z), (2.6, 0, 0.8), (4.6, 0, 0.8), (4.6, 0, Z)], closed=False)
    s.circle('y', (3.6, 0, 1.55), 0.45)               # the power button
    s.circle('y', (3.6, 0, 1.55), 0.2, n=16)
    s.circle('y', (3.6, 0, 3.1), 0.08, n=12)          # microphone
    # the logo: a little figure with round ears
    s.circle('z', (3.6, 3.9, H), 0.55, n=24)
    for dx in (-0.45, 0.45):
        s.circle('z', (3.6 + dx, 4.45, H), 0.2, n=16)
    s.rect('z', H, 3.2, 4.0, 2.75, 3.3)
    for row in range(3):                              # speaker holes
        for col in range(6):
            s.circle('z', (2.6 + col * 0.4, 1.4 + row * 0.35, H), 0.07, n=10)
    for x, y, dx, dy in ((0.7, 0.7, 1, 1), (W - 0.7, 0.7, -1, 1), (0.7, D - 0.7, 1, -1), (W - 0.7, D - 0.7, -1, -1)):
        s.loop([(x, y, H), (x + 0.35 * dx, y + 0.35 * dy, H)], closed=False)   # orange corner marks
    return s.render(Art())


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
    """ROBOTIS DREAM II controller CM-150 from a product photo (2026-12-23), built as solids and seen
    from the front right above, hidden lines removed (solid.py): a dark box, symmetric left to right, with a U-shaped cut in the
    back, pin holes in rows on the top and the sides, two round infrared windows low on the front and
    a round button on each back corner. Dark plastic: no tint. Units: studs."""
    s = Scene((12, 2.5), (6.5, -4.5), (0, -12))
    X, Y, H = 7, 6, 3
    U0, U1, UY, UZ = 1.6, 5.4, 4.4, 1.95                # the U cut in the top: from, to, its front edge, its floor
    s.box(0, X, 0, Y, 0, UZ)
    out = [(0, 0), (X, 0), (X, Y), (U1, Y), (U1, UY), (U0, UY), (U0, Y), (0, Y)]
    parts = [[(0, 0), (X, 0), (X, UY), (0, UY)], [(0, UY), (U0, UY), (U0, Y), (0, Y)], [(U1, UY), (X, UY), (X, Y), (U1, Y)]]
    s.prism(out, UZ, H, parts)
    for i in range(7):                                  # a row of holes high on the front
        s.circle('y', (0.5 + i, 0, 2.48), 0.3, n=20)
    s.rect('y', 0, 1.3, 5.7, 0.25, 1.7)                 # the lower panel with the infrared windows
    for x in (X / 2 - 0.45, X / 2 + 0.45):
        s.circle('y', (x, 0, 1.0), 0.33, n=20)
    for i in range(6):                                  # a row of holes on the right side
        s.circle('x', (X, 0.5 + i, 1.2), 0.3, n=20)
    for y in (0.7, 1.6):                                # holes on the top, two rows along the front
        for i in range(7):
            s.circle('z', (0.5 + i * 1.0, y, H), 0.28, n=20)
    s.rect('z', H, 3.0, 4.0, 3.3, 3.7)                  # the label
    for x in (0.8, X - 0.8):                            # the buttons on the back corners
        s.circle('z', (x, Y - 0.8, H), 0.45, n=24)
    return s.render(Art())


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
    """Clementoni RoboMaker START control unit, from the kit's building instructions (pictures sent by
    the user, 2026-12-23), built as solids and seen standing like there, hidden lines removed
    (solid.py): a white unit with a flat front, thick at the bottom, its back curving forward to a thin
    top; on the front the dark button panel (E, ST, S in a column; POWER; M1 and M2 two each) in a
    white frame and the oval eye with two lenses above it; round axle connectors on the sides, three
    on top, slots on the right. x across, z up, y into the depth (the front at y = 0)."""
    s = Scene((9, 1.6), (5, -3.2), (0, -9))
    X, Z, D, ZS, DT = 7, 11, 4, 5.6, 1.0               # width, height, thickness below, where the back curves, top thickness
    arc = [(DT + (D - DT) * math.cos(math.radians(a)), ZS + (Z - ZS) * math.sin(math.radians(a))) for a in range(0, 91, 10)]
    prof = [(0, 0), (D, 0)] + arc + [(0, Z)]
    s.tone = 'light'
    s.slab('x', prof, 0, X, [prof], smooth=set(range(3, 2 + len(arc))))
    def boss(axis, x, y, z, sign, r=0.45):             # a round connector with an axle hole
        c = {'x': (y, z), 'y': (x, z), 'z': (x, y)}[axis]
        a0 = {'x': x, 'y': y, 'z': z}[axis]
        s.cyl(axis, c, r, a0, a0 + r * sign, n=20)
        e, k = a0 + r * sign, r * 0.55
        s.rect(axis, e, c[0] - 0.06, c[0] + 0.06, c[1] - k, c[1] + k)
        s.rect(axis, e, c[0] - k, c[0] + k, c[1] - 0.06, c[1] + 0.06)
    for x, sign in ((X, 1), (0, -1)):                 # the same on both sides, mirrored
        for z in (10.4, 9.5, 8.6, 1.3, 0.45):          # by the front edge: three at the very top, two at the bottom
            boss('x', x, 0.6, z, sign)
        for y in (1.5, 2.4):                           # and along the bottom
            boss('x', x, y, 0.45, sign)
    for x in (X / 2 - 0.65, X / 2, X / 2 + 0.65):    # three axle connectors in the middle of the top
        boss('z', x, 0.5, Z, 1, r=0.28)
    s.tone = None
    for z in (5.0, 3.85, 2.7):                         # slots on the right side
        s.rect('x', X, 0.3, 0.9, z - 0.35, z + 0.35)
    panel = [(1.3, -0.01, 2.6), (6.0, -0.01, 2.6), (6.0, -0.01, 7.3), (1.3, -0.01, 7.3)]
    s.face(panel)                                      # the dark button panel in a white frame
    s.rect('y', 0, 1.0, 6.3, 2.35, 7.55)
    s.loop([(2.9, 0, 2.6), (2.9, 0, 7.3)], closed=False)   # the edge of the yellow engine part
    def button(x, z):
        s.rect('y', 0, x - 0.3, x + 0.3, z - 0.3, z + 0.3)
        s.circle('y', (x, 0, z), 0.16, n=14)
    for z in (6.4, 5.5, 4.6):                          # E, ST, S
        button(2.1, z)
    button(3.8, 6.4)                                  # POWER
    for x in (3.8, 5.1):                              # M2 and M1
        for z in (4.7, 3.7):
            button(x, z)
    s.loop([(3.3 + 1.0 * math.cos(t * math.pi / 16), 0, 8.6 + 0.55 * math.sin(t * math.pi / 16)) for t in range(32)])
    for dx in (-0.45, 0.45):                             # the eye: two lenses in an oval
        s.circle('y', (3.3 + dx, 0, 8.6), 0.32, n=16)
    s.rect('y', 0, 2.6, 4.0, 10.2, 10.5)               # the green mark at the top
    return s.render(Art())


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
    # the edge connector along the bottom: five big pads with a hole (0, 1, 2, 3V, GND), narrow strips
    # between them, left to right: 1, big, 4, big, 5, big, 4, big, 2, big
    seq = ['s', 'B'] + ['s'] * 4 + ['B'] + ['s'] * 5 + ['B'] + ['s'] * 4 + ['B'] + ['s'] * 2 + ['B']
    BW, SW = 8, 1.5
    gap = (w - 6 - BW * seq.count('B') - SW * seq.count('s')) / (len(seq) - 1)
    x = 3
    for k in seq:
        if k == 'B':
            r = a.rrect_pts(x, h - 13, BW, 26, 3)
            a.poly([(x, h)] + r[21:28] + r[0:7] + [(x + BW, h)], close=False)   # rounded on top, open at the edge
            a.circle(x + BW / 2, h - 7, 2.3)
            x += BW + gap
        else:
            a.poly([(x, h), (x, h - 6), (x + SW, h - 6), (x + SW, h)], close=False)
            x += SW + gap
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
    s.tone = 'light'
    s.prism(sc(out), HB, T, [sc(p) for p in parts])
    s.tone = None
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
    """LEGO Technic Move Hub 88019 from product photos (move-hub.site and Brickset, both sides;
    2026-12-23): sizes counted in studs by the Technic holes on it, seen like the first photo, from
    the front left above, hidden lines removed (solid.py), the light grey parts tinted. x along the
    hub from the motor C end, y from the near side, z up, in studs."""
    k = 1 / 19                        # the same size on the page as the other drawings
    s = Scene((98.08 * k, -14.56 * k), (-41.38 * k, -22.06 * k), (-6.65 * k, -100.79 * k))
    L, XB, W = 19, 7, 6               # length, where the dark body starts, width
    BZ0, BZ1, MZ, LZ = 0, 5.6, 5.1, 7.8     # body bottom (level with motor C) and top, motor C top, lid top
    E = 0.6                           # the dark body is wider than motor C by this on each side
    LX0, LX1, LY = 5.4, 18.6, 0.25     # the lid: from, to, its inset from the sides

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

    def liftarm_y(x0, n, z, y, cross=()):     # a beam lying on a side, its holes facing out
        for i in range(n):
            x = x0 + 0.5 + i
            if i in cross:
                s.circle('y', (x, y, z), 0.3, n=16)
                s.rect('y', y, x - 0.1, x + 0.1, z - 0.24, z + 0.24); s.rect('y', y, x - 0.24, x + 0.24, z - 0.1, z + 0.1)
            else:
                s.circle('y', (x, y, z), 0.3)

    # the dark body, its bottom corner at the A end rounded
    R = 1.6
    arc = [(L - R + R * math.cos(math.radians(a)), BZ0 + R + R * math.sin(math.radians(a))) for a in range(-90, 1, 10)]
    slab_y([(XB, BZ0), *arc, (L, BZ1), (XB, BZ1)], -E, W + E, {0, len(arc), len(arc) + 1, len(arc) + 2})
    liftarm_y(11.3, 5, BZ1 - 0.55, -E, cross=(1, 3))           # holes in a row under the top
    s.rect('y', -E, 8.2, 8.9, 2.0, 2.3)                       # USB-C
    s.box(10.8, 13.8, -E - 0.9, -E, 1.15, 2.05)                     # a thick liftarm, holes upwards, as low as the beam on motor C
    for x in (11.3, 12.3, 13.3):
        s.circle('z', (x, -E - 0.45, 2.05), 0.28)
    for x in (16.1, 17.7):                                     # two pin lugs, output A between them
        s.box(x - 0.45, x + 0.45, -E - 0.9, -E, 1.15, 2.05)
        s.circle('z', (x, -E - 0.45, 2.05), 0.28)
    s.circle('y', (16.9, -E, 1.6), 0.22)
    # light grey: motor C, the lid over it all and the beam along motor C
    s.tone = 'light'
    s.box(0, XB, 0, W, 0, MZ)
    s.box(LX0, LX1, LY - E, W + E - LY, BZ1, LZ)
    s.box(LX0, XB, LY - E, W + E - LY, MZ, BZ1)
    s.box(2.2, 7.2, -E - 0.9, -E, 1.15, 2.05)
    s.tone = None
    liftarm_y(2.2, 5, 1.6, -E - 0.9, cross=(1, 3))
    s.rect('z', LZ, 9.6, 10.8, 2.3, 3.7)                      # the mark on the lid
    # output C in the middle of the end: an axle, four pin holes round it, four more at the corners
    yc, zc = W / 2, 2.3
    s.circle('x', (0, yc, zc), 0.3, n=16)
    for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1.8, 1.6), (-1.8, 1.6), (1.8, -1.6), (-1.8, -1.6)):
        s.circle('x', (0, yc + dy, zc + dz), 0.3)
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
    """LEGO DUPLO push & go engine (10874 steam train), from a product photo taken from the side
    (2026-12-23), built as solids and seen from the front right above, hidden lines removed (solid.py).
    Sizes from the photo, the roof's DUPLO studs giving the scale (1 unit = 2.4 mm; studs 6.7 apart).
    x from the back of the cab to the front, y across, z up. The yellow roof is tinted light, the red
    body faintly, the black chassis not at all."""
    s = Scene((1.0, 0.2), (0.62, -0.44), (0, -1.0))
    W = 18                                              # width of the body
    s.box(3, 58, 0.5, W - 0.5, 4.4, 6.5)                  # black chassis
    s.box(0.5, 3, 3.5, W - 3.5, 3.6, 5.4)                 # coupling at the back
    for x in (13, 45):                                  # four wheels, two a side, behind the chassis sides
        for y0, y1 in ((1.2, 2.8), (W - 2.8, W - 1.2)):
            s.cyl('y', (x, 4.4), 4.4, y0, y1, n=32)
    s.tone = 'mid'
    s.box(4, 30, 0, W, 6, 31.5)                         # the cab
    s.box(30, 52, 0, W, 6, 20.5)                        # the boiler's lower part
    s.box(52, 57, 0, W, 6, 15.5)                        # the step at the front
    s.cyl('x', (W / 2, 25.5), 6.5, 30, 55, caps=(False, True))                  # the boiler, as tall as the cab
    s.cyl('x', (W / 2, 18), 2.6, 55, 58.5)              # the buffer at the front
    s.cyl('z', (38.5, W / 2), 3.4, 31, 34)              # the dome
    s.cyl('z', (52, W / 2), 2.2, 31, 34.6)              # the chimney and its cap
    s.cyl('z', (52, W / 2), 3.5, 34.6, 36.4)
    s.tone = 'light'
    s.box(0, 33, -0.5, W + 0.5, 31.5, 37)               # the yellow roof
    for x in (8, 14.7, 21.4, 28.1):                     # 2 x 4 DUPLO studs
        for y in (W / 2 - 3.35, W / 2 + 3.35):
            s.cyl('z', (x, y), 2.3, 37, 39.5)
    s.tone = None
    s.rect('y', 0, 9.5, 23.5, 17, 30)                   # the open cab window
    s.rect('y', 0, 31.5, 47, 8.5, 14.5)                    # a painted frame with three stars
    for x in (34.5, 39.25, 44):                          # painted stars, five points each
        s.loop([(x + (2.2 if i % 2 == 0 else 0.9) * math.sin(math.pi * i / 5), 0,
                 11.3 + (2.2 if i % 2 == 0 else 0.9) * math.cos(math.pi * i / 5)) for i in range(10)])
    return s.render(Art())


def sbrick():
    """SBrick Plus from a product photo (2026-12-23), built as solids, seen from the front right like
    the photo, hidden lines removed (solid.py): a white 4 x 4 brick with a seam round it, its top in two
    steps (the back one higher), two Power Functions connectors on each step, a stepped channel under
    the front face, two round sockets low on the right side. Units: studs."""
    s = Scene((12.4, 3.2), (13.7, -3.9), (0, -13))
    X, Y, H1, H2, YS, ZS = 4, 4, 3.5, 4.2, 2.1, 2.1   # size, lower and higher step, where the step is, the seam
    s.tone = 'light'
    # the body with the channel under it, running front to back
    out = [(0, 0), (0.85, 0), (0.85, 0.4), (1.3, 0.4), (1.3, 0.75), (2.3, 0.75), (2.3, 0), (X, 0), (X, H1), (0, H1)]
    parts = [[(0, 0), (0.85, 0), (0.85, H1), (0, H1)], [(0.85, 0.4), (1.3, 0.4), (1.3, H1), (0.85, H1)],
             [(1.3, 0.75), (2.3, 0.75), (2.3, H1), (1.3, H1)], [(2.3, 0), (X, 0), (X, H1), (2.3, H1)]]
    s.slab('y', out, 0, Y, parts)
    s.box(0, X, YS, Y, H1, H2)                         # the higher back step
    def connectors(y0, z):
        for x0 in (0.25, 2.15):                        # a PF connector: a lip, then 2 x 2 square studs
            s.box(x0, x0 + 1.6, y0 + 0.2, y0 + 0.55, z, z + 0.18)
            for i in (0, 1):
                for j in (0, 1):
                    x, y = x0 + 0.2 + i * 0.75, y0 + 0.8 + j * 0.6
                    s.box(x, x + 0.55, y, y + 0.45, z, z + 0.14)
                    s.rect('z', z + 0.14, x + 0.18, x + 0.37, y + 0.13, y + 0.32)
    connectors(0, H1)
    connectors(YS, H2)
    s.tone = None
    s.loop([(0, 0, ZS), (X, 0, ZS), (X, Y, ZS)], closed=False)   # the seam
    for y in (1.15, 2.2):                              # the sockets on the right side
        s.circle('x', (X, y, 1.25), 0.4)
        s.circle('x', (X, y, 1.25), 0.3)
    return s.render(Art())


def cubes():
    """Circuit Cubes Bluetooth battery cube from product photos (2026-12-23), built as solids and seen
    from the front corner like the photo, hidden lines removed (solid.py): a blue 4 x 4 cube on a
    clear base, studs on top (one with a minus, one with a plus), three motor slots A B C along the
    right side, metal connector posts standing in notches at the front and the right corner. Units: studs."""
    s = Scene((9.5, 6.2), (14.0, -6.0), (0, -11))
    X = Y = 4
    N, B, ZL, H = 0.9, 0.5, 1.5, 2.9                  # corner notch, clear base, where the notches begin, top
    out = [(0, 0), (X - N, 0), (X - N, N), (X, N), (X, Y - N), (X - N, Y - N), (X - N, Y), (0, Y)]
    parts = [[(0, 0), (X - N, 0), (X - N, Y), (0, Y)], [(X - N, N), (X, N), (X, Y - N), (X - N, Y - N)]]
    s.prism(out, 0, B, parts)                         # the clear base
    s.tone = 'mid'
    s.box(0, X, 0, Y, B, ZL)                          # the blue body: whole below, round the posts
    s.prism(out, ZL, H, parts)                        # notched at the corners above
    marks = {(2.5, 0.5): '-', (2.5, 3.5): '+'}
    for x in (0.5, 1.5, 2.5):
        for y in (0.5, 1.5, 2.5, 3.5):
            s.cyl('z', (x, y), 0.36, H, H + 0.4, n=24)
            m = marks.get((x, y))
            if m:
                s.rect('z', H + 0.4, x - 0.2, x + 0.2, y - 0.05, y + 0.05)
                if m == '+':
                    s.rect('z', H + 0.4, x - 0.05, x + 0.05, y - 0.2, y + 0.2)
    s.tone = None
    for y0 in (1.0, 1.75, 2.5):                       # slots A, B, C
        s.rect('z', H, 3.25, 3.7, y0 + 0.08, y0 + 0.62)
    for x, y in ((X - N / 2, N / 2), (X - N / 2, Y - N / 2)):   # metal posts in the notches
        s.cyl('z', (x, y), 0.3, 0.15, H + 0.15)
        s.circle('z', (x, y, H + 0.15), 0.2, n=24)
    return s.render(Art())


KITS = {'nxt': nxt, 'ev3': ev3, 'spike': spike, 'technichub': technichub, 'technicmove': technicmove,
        'wedo2': wedo2, 'duplo': duplo, 'mirobot': mirobot, 'sphero': sphero, 'robotis': robotis, 'buwizz': buwizz,
        'clementoni': clementoni, 'coral': coral, 'sbrick': sbrick, 'cubes': cubes, 'microbit': microbit}


def svg(kit):
    return KITS[kit]().svg()


if __name__ == '__main__':  # previews: python3 tools/kitart.py DIR → DIR/<kit>.svg
    import sys
    from pathlib import Path
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for k in KITS:
        s = svg(k).replace('stroke="currentColor"', 'stroke="#c6ff3d"').replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="320" color="#c6ff3d" ', 1)
        (out / f'{k}.svg').write_text(s)
