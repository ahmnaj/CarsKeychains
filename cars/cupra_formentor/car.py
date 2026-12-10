"""Cupra Formentor front, body color white.

Traced from the owner's straight-on studio photo (reference/cupra_formentor_front.jpg, 1790x2240
px). Coordinates below are photo pixels: the silhouette comes from a scan of each row against the
grey wall and the floor, lines from the darkest pixel per row or column of each seam, outlines of
dark parts (lamps, grilles, vents) from contours of the smoothed brightness, details from zoomed
grids and brightness profiles. The car is symmetric about x=894.75 px and 1586.5 px wide at the
black wheel-arch cladding (102 to 1687.5 px), scaled to a 62.5 mm face, so a pixel is 0.039 mm.
The keychain runs from the hood (cut 26 px above the headlights' top corners, where the hood line
still runs up beside them) down to the bottom of the black lip under the bumper; mirrors, wheels,
the windscreen and the tyres that show beside the lower bumper are left off.

Painted parts are white (3.4), the cove round each fog lamp a step lower (3.2). Panel lines are
0.40 mm grooves: the hood shut line, which runs across above the grille and the headlights and
turns up beside each headlight into the hood-fender line, leaving through the top edge; and the
fender-bumper seam from each headlight's outer side down to the silhouette, where the arch
cladding (dark grey, 3.0) carries it on. Below the white bumper a dark grey skirt (3.0) wraps
under the corner pockets of the lower intake and rises as a wing to the tip of each blade; under
it all the black lip (2.6).

Black parts: the headlights (white LED light guide in its arrow shape, silver projector field with
a white lens, and the silver reflector pod: straight sides with rounded corners), the upper grille
(dark grey frame 3.0, mesh 2.8 of slanted bars and rows, cells filled low at 2.0 as on the owner's
last three cars), the side vents with their bar, the fog lamps (white lens in a black rim), and
the lower intake (dark grey band and blades, mesh 2.8, the middle cells see-through and the corner
cells filled, in rows that follow the frame, the black mount in the middle). Printed with a 0.2 mm
nozzle: nothing thinner than 0.3 mm.

Owner's review: the keyring tab at the body's height (3.4); the lenses white, not see-through;
and the Cupra logo modeled in copper (3.2, on this car only: the house rule is still no logos).
The logo is the fifth colour, printed on its own and glued into a pocket 0.15 mm larger all round.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 894.75, 1726.0        # symmetry axis and lowest point (bottom of the black lip) (px)
S = 62.5 / 1586.5               # mm per photo pixel (cladding 101.5 to 1688 px)
TOP = 1030.0                    # where the hood is cut off (px)
GROOVE_W = 0.40 / S             # panel-line grooves are 0.40 mm wide
MIN_W = 0.30 / S                # thinnest rib, rim, wall or gap that prints with a 0.2 nozzle
FIN_W = 0.60 / S                # free-standing bars between see-through openings
SLOT_W = 0.55 / S               # narrowest see-through opening
WEB = 0.40 / S                  # mesh webs
CAP_IN = 0.6                    # groove end caps reach this far (px) inside the silhouette


def mm(pts):
    return [[(x - CX) * S, (BOT - y) * S] for x, y in pts]


def flip(pts):
    """Mirror px points to the right side of the car (reversed to keep winding)."""
    return [(2 * CX - x, y) for x, y in reversed(pts)]


class Px(list):
    """A traced polygon still in photo pixels; spec() smooths it and converts it to mm."""


def sym(path):
    """Symmetric outline from its left half: a px path that starts and ends on x=CX."""
    right = flip(path)
    return Px(path + right[1:-1])


def pair(pts):
    return Px(pts), Px(flip(pts))


# --- smoothing ---------------------------------------------------------------
# The traced polygons have a point every few mm, which prints as visible facets. Each edge
# is replaced by a cubic curve that still passes through every traced point, so shapes and
# the silhouette stay where they were traced. A vertex stays a sharp corner when the outline
# turns more than CORNER_DEG there, or when two polygons that share it leave it in different
# directions; everywhere else all polygons sharing an edge get exactly the same curve.
CORNER_DEG = 50.0
SMOOTH_STEP = 6.0        # px between points on a curve (0.24 mm)


def _key(p):
    return (round(p[0], 2), round(p[1], 2))


def _unit(ax, ay):
    n = math.hypot(ax, ay) or 1.0
    return ax / n, ay / n


def vertex_tangents(polys, closed=True):
    """{vertex: tangent line direction} for every vertex that should be smooth."""
    seen = {}
    for poly in polys:
        n = len(poly)
        for i, v in enumerate(poly):
            if not closed and i in (0, n - 1):
                seen.setdefault(_key(v), set()).add(None)
                continue
            a, b = poly[i - 1], poly[(i + 1) % n]
            seen.setdefault(_key(v), set()).add((frozenset((_key(a), _key(b))), a, b))
    out = {}
    for k, uses in seen.items():
        if len({u[0] if u else None for u in uses}) != 1 or None in uses:
            continue                                   # polygons disagree here: keep the corner
        _, a, b = next(iter(uses))
        d1, d2 = _unit(k[0] - a[0], k[1] - a[1]), _unit(b[0] - k[0], b[1] - k[1])
        turn = math.degrees(math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1]))))
        if turn < CORNER_DEG:
            # direction of the chord between the neighbours (follows the longer edge, so long
            # straight runs stay straight), and the shorter edge length to limit the bulge
            out[k] = _unit(b[0] - a[0], b[1] - a[1]) + (
                min(math.hypot(k[0] - a[0], k[1] - a[1]), math.hypot(b[0] - k[0], b[1] - k[1])),)
    return out


def smooth_path(poly, tangents, closed=True):
    """Replace each edge by a cubic through its end points, using the shared vertex tangents."""
    out = []
    n = len(poly)
    for i in range(n if closed else n - 1):
        a, b = poly[i], poly[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        length = math.hypot(ex, ey)
        ta, tb = tangents.get(_key(a)), tangents.get(_key(b))
        out.append(a)
        if length < 1e-9 or (ta is None and tb is None):
            continue                                   # straight edge between two corners
        chord = (ex / length, ey / length)
        ends = []
        for tan in (ta, tb):
            if tan is None:
                ends.append((chord[0] * length, chord[1] * length))
                continue
            sign = -1.0 if tan[0] * ex + tan[1] * ey < 0 else 1.0
            mag = min(length, 1.5 * tan[2])
            ends.append((sign * tan[0] * mag, sign * tan[1] * mag))
        (m0x, m0y), (m1x, m1y) = ends
        steps = max(2, int(math.ceil(length / SMOOTH_STEP)))
        for j in range(1, steps):
            u = j / steps
            h00, h10 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u
            h01, h11 = -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
            out.append((h00 * a[0] + h10 * m0x + h01 * b[0] + h11 * m1x,
                        h00 * a[1] + h10 * m0y + h01 * b[1] + h11 * m1y))
    if not closed:
        out.append(poly[-1])
    return out


def smooth_line(line):
    """Smooth an open polyline (a panel line) on its own."""
    return smooth_path(line, vertex_tangents([line], closed=False), closed=False)


def finish(layers):
    """Smooth every traced (Px) polygon in the layers consistently and convert it to mm."""
    polys = {}
    for l in layers:
        for poly in [l["outline"]] + l["holes"]:
            if isinstance(poly, Px):
                polys[id(poly)] = poly
    tangents = vertex_tangents(list(polys.values()))
    done = {k: mm(smooth_path(poly, tangents)) for k, poly in polys.items()}
    for l in layers:
        l["outline"] = done.get(id(l["outline"]), l["outline"])
        l["holes"] = [done.get(id(h), h) for h in l["holes"]]
    return layers


def arc(cx, cy, r, a0, a1, n=12):
    """Points on a circle in photo coordinates (y down), angles in degrees."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def circ(cx, cy, r, n=48):
    return arc(cx, cy, r, 0, 360 * (n - 1) / n, n - 1)


def stroke(pts, w=GROOVE_W):
    """Polyline -> thin polygon of width w (px), ends square."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n * w / 2, dx / n * w / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return left + right[::-1]


def inside(p, poly):
    x, y, hit = p[0], p[1], False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def clip_half(poly, a, b, keep):
    """Keep the part of poly on the same side of line a-b as point keep."""
    side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    sk = side(keep)
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        sp, sq = side(p) * sk, side(q) * sk
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def groove(line, outline_px):
    """Groove along a px polyline: (floor polygon, [end caps]).

    Where the line runs off the silhouette the floor is trimmed flush with it; the piece of
    the stroke beyond is returned as a cap, to be emptied so no body-color crumb is left
    between the trimmed floor and the edge.
    """
    poly, caps = stroke(line), []
    for pts in (line, line[::-1]):
        end = pts[0]
        if inside(end, outline_px):
            continue
        k = next((i for i, q in enumerate(pts) if inside(q, outline_px)), None)
        if k is None:
            continue
        nxt = pts[min(k + 1, len(pts) - 1)]              # a point safely inside
        for a, b in zip(outline_px, outline_px[1:] + outline_px[:1]):
            d = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            e = lambda p: (end[0] - nxt[0]) * (p[1] - nxt[1]) - (end[1] - nxt[1]) * (p[0] - nxt[0])
            if d(end) * d(nxt) < 0 and e(a) * e(b) <= 0:
                # the cap reaches CAP_IN px inside the edge, so the body is cut clean there and
                # keeps no zero-thickness skin across the groove along the silhouette
                n = _unit(-(b[1] - a[1]), b[0] - a[0])
                if n[0] * (nxt[0] - a[0]) + n[1] * (nxt[1] - a[1]) < 0:
                    n = (-n[0], -n[1])
                a2, b2 = (a[0] + n[0] * CAP_IN, a[1] + n[1] * CAP_IN), (b[0] + n[0] * CAP_IN, b[1] + n[1] * CAP_IN)
                caps.append(clip_half(stroke(line), a2, b2, end))
                poly = clip_half(poly, a, b, nxt)
                break
    return poly, caps


def interp(pts, x):
    """Piecewise-linear y(x) through px points sorted by x (clamped at the ends)."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def fair(poly, corners, rounds=None, sigma=0.6, step=0.5):
    """A closed px outline traced from pixels, made smooth: between its corners each run of points
    is replaced by a smoothing spline (it may pass up to about sigma px from a point, so pixel
    noise and facets go), sampled every step px. The corners stay exactly in place: sharp, or
    rounded where `rounds` gives them a size (px along each side, a quadratic curve between)."""
    from scipy.interpolate import splev, splprep
    rounds = rounds or {}
    n = len(poly)
    idx = [i for i, p in enumerate(poly) if p in corners]
    out, keep = [], []
    for a, b in zip(idx, idx[1:] + [idx[0] + n]):
        seg = [poly[i % n] for i in range(a, b + 1)]
        keep.append((len(out), seg[0]))
        if len(seg) < 3:
            out += seg[:-1]
            continue
        xs, ys = zip(*seg)
        if len(seg) < 5:                             # a short end: a curve through its points
            tck, _ = splprep([xs, ys], s=0, k=len(seg) - 1)
        else:
            w = [1.0] * len(seg)
            w[0] = w[-1] = 100.0                     # pin the ends on the corners
            tck, _ = splprep([xs, ys], w=w, s=len(seg) * sigma ** 2, k=3)
        length = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(seg, seg[1:]))
        m = max(4, int(math.ceil(length / step)))
        fx, fy = splev([j / m for j in range(m + 1)], tck)
        out += [seg[0]] + list(zip(map(float, fx), map(float, fy)))[1:-1]
    for k, c in reversed(keep):                      # round the corners that have a size
        d = rounds.get(c)
        if not d:
            continue
        m = len(out)
        walk = lambda sgn: next(j for j in range(1, m) if math.hypot(out[(k + sgn * j) % m][0] - c[0],
                                                                    out[(k + sgn * j) % m][1] - c[1]) >= d)
        jb, jf = walk(-1), walk(1)
        a, b = out[(k - jb) % m], out[(k + jf) % m]
        curve = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0],
                  (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]) for t in [u / 12 for u in range(1, 12)]]
        span = {(k + j) % m for j in range(-jb + 1, jf)}
        lo = min(span)
        if max(span) - lo == len(span) - 1:          # the span does not wrap round the start
            out = out[:lo] + curve + out[max(span) + 1:]
        else:
            out = [q for i, q in enumerate(out) if i not in span] + curve
    return out


def both(pts):
    """A left-side px polygon and its mirror image, in mm, not smoothed (small hard-edged parts)."""
    return [mm(pts), mm(flip(pts))]


def box(x0, y0, x1, y1, r):
    """Rounded rectangle in photo px."""
    return [(x, y) for x, y in rounded_rect(x0, y0, x1, y1, r, n=6)]


def seg(pts, p, q):
    """The run of a point list from point p to point q (inclusive), in either direction."""
    i, j = pts.index(p), pts.index(q)
    return pts[i:j + 1] if i <= j else pts[j:i + 1][::-1]


def hull(pts):
    """Convex hull (monotone chain), used as the clip region for patterns."""
    pts = sorted(set((float(x), float(y)) for x, y in pts))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def clip_convex(subject, region):
    """Part of a polygon inside a convex region (Sutherland-Hodgman)."""
    c, out = centroid(region), list(subject)
    for a, b in zip(region, region[1:] + region[:1]):
        if len(out) < 3:
            return []
        out = clip_half(out, a, b, c)
    return out if len(out) >= 3 else []


def inset(region, d):
    """A convex region shrunk by d px on every side."""
    c, out = centroid(region), list(region)
    for a, b in zip(region, region[1:] + region[:1]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        n = math.hypot(ex, ey)
        if n < 1e-9:
            continue
        nx, ny = -ey / n, ex / n
        if nx * (c[0] - a[0]) + ny * (c[1] - a[1]) < 0:
            nx, ny = -nx, -ny
        out = clip_half(out, (a[0] + nx * d, a[1] + ny * d), (b[0] + nx * d, b[1] + ny * d), c)
    return out


def offset(poly, d):
    """Polygon moved d px inwards along its vertex normals (for smooth, mildly concave outlines)."""
    sa = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    out, n = [], len(poly)
    for i, (x, y) in enumerate(poly):
        (ax, ay), (bx, by) = poly[i - 1], poly[(i + 1) % n]
        normals = []
        for ex, ey in ((x - ax, y - ay), (bx - x, by - y)):
            m = math.hypot(ex, ey) or 1.0
            normals.append((-ey / m, ex / m) if sa > 0 else (ey / m, -ex / m))
        nx, ny = normals[0][0] + normals[1][0], normals[0][1] + normals[1][1]
        m = math.hypot(nx, ny) or 1.0
        nx, ny = nx / m, ny / m
        k = d / max(nx * normals[0][0] + ny * normals[0][1], 0.5)
        out.append((x + nx * k, y + ny * k))
    return out


def convex(poly):
    sa = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return all(((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) * sa >= -1e-9
               for a, b, c in zip(poly, poly[1:] + poly[:1], poly[2:] + poly[:2]))


def area(poly):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2


def perimeter(poly):
    return sum(math.dist(a, b) for a, b in zip(poly, poly[1:] + poly[:1]))


def clipped(shapes, region, min_w=MIN_W):
    """Clip each px polygon to the convex region; drop pieces too thin to print."""
    out, h = [], hull(region)
    for s in shapes:
        # a convex piece clips the (possibly concave) region; anything else uses its hull
        c = clip_convex(region, s) if convex(s) else clip_convex(s, h)
        if c and width(c) >= min_w - 0.01:
            out.append(c)
    return out


def width(poly):
    """Width of a piece: the short side of the rectangle with its area and perimeter."""
    h, a = perimeter(poly) / 2, area(poly)
    return (h - math.sqrt(max(h * h - 4 * a, 0))) / 2


def ellipse(cx, cy, a, b, n=72):
    return [(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def untangle(poly):
    """Cut out the small loops an inward offset makes where an outline narrows to a tip."""
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    pts = list(poly)
    changed = True
    while changed:
        changed = False
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            for j in range(i + 2, min(i + 12, n)):
                c, d = pts[j], pts[(j + 1) % n]
                if (j + 1) % n == i:
                    continue
                d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
                if d1 * d2 < 0 and d3 * d4 < 0:
                    t = d1 / (d1 - d2)
                    x = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                    pts = pts[:i + 1] + [x] + pts[j + 1:]
                    changed = True
                    break
            if changed:
                break
    return pts


def grow(poly, d):
    """A convex polygon grown by d on every side (edges moved out, corners re-intersected)."""
    c, lines = centroid(poly), []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        n = math.hypot(ex, ey)
        if n < 1e-6:
            continue
        nx, ny = -ey / n, ex / n
        if nx * (c[0] - a[0]) + ny * (c[1] - a[1]) > 0:
            nx, ny = -nx, -ny
        lines.append(((a[0] + nx * d, a[1] + ny * d), (ex, ey)))
    out = []
    for (p1, d1), (p2, d2) in zip(lines[-1:] + lines[:-1], lines):
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-9:
            out.append(p2)
            continue
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        out.append((p1[0] + t * d1[0], p1[1] + t * d1[1]))
    return out


def opened(pieces, w, keep=SLOT_W, speck=0.5):
    """Trim each convex piece to where it is at least w wide (shrink by w/2, grow back), so
    pointed tips end at a printable width; pieces with no room for a `keep` wide slot go."""
    out = []
    for q in pieces:
        k = inset(hull(q), keep / 2)
        if len(k) < 3 or area(k) < 0.5:
            continue
        c = inset(hull(q), w / 2)
        if len(c) < 3 or area(c) < 1.0:
            continue
        r = clip_convex(q, grow(c, w / 2))
        # bevel the corners: a pointed tip ends where it is w wide
        cc = centroid(c)
        for i, v in enumerate(c):
            a, b = c[i - 1], c[(i + 1) % len(c)]
            u = _unit(2 * v[0] - a[0] - b[0], 2 * v[1] - a[1] - b[1])
            if u[0] * (v[0] - cc[0]) + u[1] * (v[1] - cc[1]) < 0:
                u = (-u[0], -u[1])
            p0 = (v[0] + u[0] * w / 2, v[1] + u[1] * w / 2)
            r = clip_half(r, p0, (p0[0] - u[1], p0[1] + u[0]), cc) if len(r) >= 3 else r
        if len(r) >= 3 and area(r) * S * S >= speck:    # no specks (mm2)
            out.append(r)
    return out


def hexagon(cx, cy, a, t, h):
    """Flat honeycomb cell along its web centre lines: flat top and bottom a long, the pointed
    ends t further out, h tall."""
    return [(cx - a / 2 - t, cy), (cx - a / 2, cy - h / 2), (cx + a / 2, cy - h / 2), (cx + a / 2 + t, cy),
            (cx + a / 2, cy + h / 2), (cx - a / 2, cy + h / 2)]


def lattice(x0, y0, hx, h, a, box):
    """Openings of a honeycomb: columns hx apart (odd ones half a cell lower), cells h tall with
    flat edges a long, webs WEB wide. Only cells near the box (x0, y0, x1, y1) are made."""
    bx0, by0, bx1, by1 = box
    cells = []
    for c in range(-60, 61):
        cx = x0 + c * hx
        if not bx0 - 2 * hx <= cx <= bx1 + 2 * hx:
            continue
        for j in range(-60, 61):
            cy = y0 + j * h + (h / 2 if c % 2 else 0.0)
            if by0 - h <= cy <= by1 + h:
                cells.append(inset(hexagon(cx, cy, a, hx - a, h), WEB / 2))
    return cells


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-12)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def poly_dist(p, poly):
    """Distance from a point to a polygon (0 inside)."""
    if inside(p, poly):
        return 0.0
    return min(seg_dist(p, a, b) for a, b in zip(poly, poly[1:] + poly[:1]))


def sort_cells(cells, region, discs=()):
    """Clip cells to the region (the mesh, inset by MIN_W, so a strip of mesh at least 0.3 mm
    wide runs along the frame) and cut them straight where they come within MIN_W of a disc
    (badge rings, fog lamp). Whole cells and big enough cut ones are see-through, other cut
    ones closed pockets, specks dropped."""
    open_, shut = [], []
    for c in cells:
        q = list(c)
        for x, y, r in discs:
            if poly_dist((x, y), q) >= r + MIN_W:
                continue
            k = centroid(q)
            u = _unit(k[0] - x, k[1] - y)
            p0 = (x + u[0] * (r + MIN_W), y + u[1] * (r + MIN_W))
            q = clip_half(q, p0, (p0[0] - u[1], p0[1] + u[0]), (p0[0] + u[0], p0[1] + u[1]))
            if len(q) < 3:
                break
        if len(q) < 3 or any(poly_dist((x, y), q) < r + MIN_W - 0.05 for x, y, r in discs):
            continue
        for piece in clipped([q], region, MIN_W):
            if abs(area(piece) - area(c)) < 0.02 * area(c):
                open_.append(piece)
                continue
            t = opened([piece], MIN_W, MIN_W, speck=0.04)
            if not t:
                continue
            t = t[0]
            ys = [y for _, y in t]
            (open_ if area(t) > 0.5 * area(c) and max(ys) - min(ys) >= SLOT_W else shut).append(t)
    return open_, shut


def rounded_at(pts, radii, n=10):
    """Closed polygon with straight sides and each corner rounded by its own radius (px): a circle
    arc tangent to both sides."""
    out = []
    for i, v in enumerate(pts):
        a, b, r = pts[i - 1], pts[(i + 1) % len(pts)], radii[i]
        ua, ub = _unit(a[0] - v[0], a[1] - v[1]), _unit(b[0] - v[0], b[1] - v[1])
        half = math.acos(max(-1.0, min(1.0, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        t = r / math.tan(half)                       # tangent points this far from the corner
        p0, p1 = (v[0] + ua[0] * t, v[1] + ua[1] * t), (v[0] + ub[0] * t, v[1] + ub[1] * t)
        bis = _unit(ua[0] + ub[0], ua[1] + ub[1])
        c = (v[0] + bis[0] * r / math.sin(half), v[1] + bis[1] * r / math.sin(half))
        a0, a1 = math.atan2(p0[1] - c[1], p0[0] - c[0]), math.atan2(p1[1] - c[1], p1[0] - c[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c[0] + r * math.cos(a0 + da * k / n), c[1] + r * math.sin(a0 + da * k / n)) for k in range(n + 1)]
    return out


def rounded(pts, r, n=4):
    """Closed polygon with its corners rounded (quadratic curve r px either side of each corner)."""
    out = []
    for i, v in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        ua = _unit(a[0] - v[0], a[1] - v[1])
        ub = _unit(b[0] - v[0], b[1] - v[1])
        p0 = (v[0] + ua[0] * r, v[1] + ua[1] * r)
        p1 = (v[0] + ub[0] * r, v[1] + ub[1] * r)
        for k in range(n + 1):
            u = k / n
            out.append(((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * v[0] + u * u * p1[0],
                        (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * v[1] + u * u * p1[1]))
    return out





# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre: the black lip's bottom
# edge (it rises in front of the tyre), the corner of the dark grey skirt and the white bumper's
# side, the arch cladding (the outermost edge from y 1171 to 1400) and the fender up to the cut
SIL = [(CX, BOT), (700, 1726), (600, 1725.5), (540, 1724), (500, 1721.5), (470, 1717.5), (445, 1712),
       (425, 1706.5), (400, 1700), (370, 1693), (340, 1689), (300, 1685), (260, 1682), (240, 1678),
       (225, 1671.5), (212, 1667.5), (200, 1664), (187, 1660.5), (175, 1657), (162, 1651), (153, 1643.5),
       (147.5, 1634), (145, 1620), (143.5, 1605), (142, 1588), (140.5, 1580), (137.5, 1560), (134.5, 1540),
       (132.5, 1520), (130.5, 1500), (128.5, 1480), (126.5, 1460), (124.5, 1440), (123.5, 1420),
       (122.5, 1408), (121, 1400.5), (116, 1398.5), (110, 1394), (106, 1386), (104.5, 1370), (103.5, 1340),
       (102.5, 1310), (102, 1280), (102.5, 1255), (103.5, 1240), (105.5, 1220), (107, 1210), (109, 1200),
       (111, 1190), (114.5, 1180), (117, 1171), (119, 1160), (120.5, 1150), (122, 1140), (123.5, 1130),
       (125, 1120), (128, 1110), (134, 1100), (141, 1090), (150, 1080), (157, 1070), (166, 1060),
       (175, 1050), (182, 1040), (188, TOP), (CX, TOP)]

# hood shut line (darkest pixels): across above the grille, turning up beside the headlight into
# the hood-fender line, which leaves through the cut
HOOD = [(271, 996), (273, 1002), (277, 1008), (283, 1014), (290, 1020), (298, 1026), (307, 1032),
        (313, 1036), (323, 1042), (334, 1048), (344, 1054), (355, 1060), (367, 1066), (378, 1072),
        (390, 1077.8), (410, 1086.9), (430, 1094.2), (450, 1098), (470, 1100.1), (490, 1101.2),
        (510, 1101.5), (530, 1101.2), (560, 1100.9), (600, 1100.2), (650, 1099.7), (700, 1099.4),
        (800, 1099.3), (CX, 1099.2)]
# fender-bumper seam: from inside the headlight's outer side down to the silhouette, where the
# arch cladding starts (its edge carries the seam on down)
FSEAM = [(170, 1104), (164, 1110.5), (160, 1114), (157, 1119), (153, 1124), (148, 1129), (144, 1134),
         (140, 1139), (136, 1144), (132, 1149), (128, 1154), (124, 1159), (120, 1164), (117.5, 1169),
         (112, 1181)]

# headlight: outer edge of the lamp; its inner tip runs into the grille frame's top-left corner
HEADLIGHT = [(183, 1058.8), (191, 1056.5), (199, 1057.5), (207, 1059.8), (223, 1065.2), (239, 1071.2),
             (254.5, 1077), (270.5, 1083), (286, 1089.2), (302, 1095.5), (318, 1101.8), (333, 1108.2),
             (349, 1114.5), (365, 1120.7), (380.5, 1127), (396.5, 1133), (412, 1139.7), (427.5, 1146),
             (443, 1152.2), (459, 1158.8), (474, 1165.3), (489.5, 1172), (500, 1176.5), (507, 1180.5),
             (499, 1181.5), (491, 1182.2), (483, 1185.5), (475.7, 1189), (468.5, 1193), (461, 1196.5),
             (453, 1199.5), (445.5, 1204), (439, 1209.2), (432, 1213.5), (424.5, 1218), (417, 1221.7),
             (409, 1223.5), (393, 1221.8), (377, 1219.8), (361, 1217.5), (345, 1216.2), (329, 1214.5),
             (313, 1212.5), (297, 1210.5), (281, 1208.5), (265, 1206.5), (249, 1205.5), (233, 1205.5),
             (217, 1206.5), (201, 1207.5), (185, 1207.5), (176.5, 1206), (170, 1200.5), (166.2, 1193),
             (164.5, 1185), (163.5, 1169), (163.5, 1145), (163.5, 1129), (164.5, 1121), (165.5, 1105),
             (167.2, 1097), (168.5, 1089), (170.2, 1081), (173, 1072.7), (178, 1065.5)]
# LED light guide (bright pixels, column by column): a bar down the lamp's outer side with a long
# arm along the top to the inner tip and a short arm rising from the bottom (0.33 to 0.37 mm)
DRL = [(188, 1088.5), (418, 1159.5), (448, 1169.5), (418, 1167), (226, 1110.5), (194.5, 1102),
       (193, 1110), (191.5, 1130), (190.5, 1150), (190, 1170), (190, 1179), (306, 1146), (318, 1147.5),
       (306, 1153.5), (194, 1188.5), (184, 1189), (180.5, 1180), (180.5, 1162), (181.5, 1144),
       (182.5, 1132), (183.5, 1120), (184.5, 1108), (186, 1096)]
# projector field between the arms (silver, 0.3 mm in from the light guide) with its lens, and
# the row of LED reflectors under the long arm (silver)
PROJ = [(201.5, 1112.5), (296, 1140.3), (201.5, 1167)]
LENS = (226, 1140, 12)
# (the reflector is a pod with straight sides and rounded corners: its top right side runs parallel
# to the light guide's arm, 0.33 mm below it, its top left side rises to meet it)
REFL_CORNERS = [((292, 1172), 6), ((350, 1155.8), 22), ((421, 1176.3), 8), ((425.5, 1192), 7),
                ((405, 1201), 14), ((300, 1194.5), 7), ((290, 1185), 6)]

# upper grille: outer edge (contour of the dark area; the shut line round it is the frame's edge)
GRILLE = [(CX, 1164), (800, 1164.5), (716, 1164.5), (646, 1165.5), (604, 1166.8), (569, 1167.5),
          (541, 1169.5), (529, 1170.5), (521, 1172.2), (512.5, 1175), (504.5, 1179), (499.2, 1186),
          (493.8, 1192), (487.8, 1200), (483, 1207.3), (478, 1214.7), (473.5, 1222), (469.3, 1230),
          (466.2, 1238), (465.5, 1244), (466.8, 1250), (469, 1253.3), (474.5, 1260), (481, 1265.8),
          (487.3, 1271), (494, 1276.5), (500.5, 1282), (507.3, 1287), (514, 1292.5), (521, 1297.5),
          (528, 1302.8), (535, 1307.8), (542, 1312.5), (549, 1317.3), (558, 1323.2), (570, 1331.2),
          (582.7, 1339), (595, 1346.5), (607.7, 1354), (620.5, 1361), (633.5, 1368), (647, 1374.7),
          (660, 1381.3), (674, 1386.8), (688, 1391.2), (702, 1394.5), (716, 1396.5), (730, 1397.5),
          (758, 1398.5), (814, 1399.5), (850, 1400.5), (CX, 1400.5)]
# inner edge of the gunmetal frame: 15 px on top, 30 px down the steep upper side, 20 px along
# the lower side, 9 px along the bottom
GRILLE_IN = [(CX, 1179.5), (750, 1178.5), (650, 1180), (560, 1183), (540, 1184.5), (528, 1188),
             (522, 1195), (519, 1205), (516, 1215), (512.5, 1225), (508, 1235), (503, 1244), (500, 1250),
             (505, 1256), (514, 1262), (528, 1274), (543, 1286), (558, 1298), (574, 1310), (592, 1322),
             (611, 1334), (630, 1346), (648, 1358), (664, 1369), (679, 1378.5), (695, 1384.5), (720, 1388),
             (800, 1389.5), (CX, 1390)]
# mesh: bars slanting down towards the middle (x = X0 + i * PITCH + K * (y - Y0); they meet their
# mirror images in V's under the badge) and rows of ledges
UP_MESH = dict(x0=573.0, y0=1255.0, pitch=72.5, k=1.55, rows=[1171.5 + 33.5 * j for j in range(8)])
# the badge's black ground (the V-topped triangle round the logo); the mesh keeps clear of it
BADGE = [(CX, 1245), (815, 1220), (CX, 1352)]
# the logo (copper, the owner asked for it on this car only): left half from the top of the centre
# V round the outer tip, the hook, the notch under the top bar, the lower arm down to the bottom
# point, and back up the slit between the two arms and the inner triangle to its arched top
LOGO = [(CX, 1249), (823, 1222.6), (819.6, 1225.4), (840, 1257.2), (844, 1261.8), (847.5, 1262.6),
        (854, 1257.8), (850.2, 1246.8), (874, 1257), (872.4, 1261), (854, 1269.4), (851.6, 1275.8),
        (882.8, 1326), (CX - 4, 1337), (CX - 4, 1331), (876.3, 1284), (874.8, 1275), (880, 1271),
        (886, 1268.3), (CX, 1266.6)]
# the logo is printed on its own (a fifth colour) and glued in: the keychain gets a pocket in the
# logo's outer outline (notches, slit and inner triangle filled, so it drops in) grown by LOGO_GAP
LOGO_OUTER = LOGO[:LOGO.index((854, 1257.8)) + 1] + LOGO[LOGO.index((854, 1269.4)):LOGO.index((CX - 4, 1337)) + 1] + [(CX, 1337)]
LOGO_GAP = 0.16                 # mm clearance on every side (at least 0.15 after the build simplifies it)

# side vent and the bar across it
VENT = [(192, 1282), (199, 1293.8), (204.5, 1299), (209.5, 1304), (214.5, 1310), (219.5, 1315),
        (224, 1320.7), (228, 1326.5), (231.7, 1333), (234.5, 1340), (235.5, 1347), (235.5, 1354),
        (234.2, 1361), (232.5, 1368), (230.5, 1375), (228.5, 1382), (226.8, 1389), (224.8, 1396),
        (222.5, 1403), (220.5, 1410), (218.5, 1417), (216.5, 1424), (214.5, 1431), (212.5, 1438),
        (210.2, 1445), (208.2, 1452), (205.8, 1459), (203.5, 1466), (201.5, 1473), (199.2, 1480),
        (196.5, 1487), (194.2, 1494), (191.3, 1501), (187.2, 1508), (182, 1513.8), (175, 1515.4),
        (169.5, 1511), (165.7, 1505), (163, 1498.5), (161.5, 1491), (160.5, 1484), (160, 1470),
        (160.5, 1456), (160.5, 1428), (161.5, 1407), (162.5, 1386), (164.5, 1365), (167.5, 1344),
        (170.2, 1323), (172.5, 1309), (174.5, 1302), (178, 1295.3), (181.5, 1289), (187, 1284.3)]
VENT_BAR = [(150, 1394.5), (245, 1397.5), (245, 1406.5), (150, 1403.5)]

# fog lamp: the cove round it (a cup in the bumper), the lens with its black rim, see-through
COVE = (385, 1338.5, 57, 54)
LAMP = (384.5, 1335.5, 41.5, 35.5)
LAMP_EYE = (384.5, 1336, 31, 25.5)

# lower intake: outer edge (the shut line round its gunmetal band), from the middle round the
# left end down to the white bumper's lower seam
INTAKE = [(CX, 1458.5), (700, 1458.5), (600, 1458), (500, 1457.5), (460, 1457.8), (435, 1459.5),
          (411, 1462.8), (387, 1468.5), (363, 1475.8), (338.5, 1484), (315.5, 1493), (292.5, 1503),
          (269.7, 1514), (255, 1523.2), (249, 1529.3), (245.2, 1537), (243.5, 1545), (244.5, 1553),
          (246.5, 1561), (249.2, 1569), (252, 1576.5), (255.2, 1584), (258.3, 1592), (261.7, 1600),
          (265, 1607.5), (267, 1615.5)]
# inner edge of the band (at least 8 px)
BAND_IN = [(CX, 1480.5), (480, 1480.5), (440, 1482), (420, 1483.5), (400, 1486), (380, 1488.5),
           (360, 1492), (340, 1497), (320, 1502), (310, 1505.5), (296, 1512), (282, 1520), (272, 1530),
           (262, 1540), (258, 1550), (260, 1560), (262, 1570), (265.5, 1580), (269.5, 1590),
           (273.5, 1600), (277.5, 1610), (283.5, 1620), (290, 1628)]
# the blade over each corner pocket: its top edge to the tip, back along its lower edge (beyond
# x 497 it runs into the skirt's wing, which is drawn over it)
BLADE = [(279, 1544), (300, 1543), (340, 1547), (400, 1552), (460, 1555.5), (520, 1559), (560, 1559.5),
         (584, 1562), (587.5, 1565), (578, 1570), (560, 1588), (505, 1592), (497, 1578.5), (485, 1576.5),
         (460, 1572), (400, 1568), (340, 1562), (300, 1556), (285, 1551)]
BLADE_TOP = BLADE[:9]
BLADE_BOT = BLADE[12:] + BLADE[:1]
# mesh: bars x = X0 + i * PITCH + K * (y - Y0), rows of ledges; the bottom rail from 1640
LO_MESH = dict(x0=600.0, y0=1500.0, pitch=65.3, k=1.45, rows=[1461.0, 1507.0, 1553.0, 1599.0, 1645.0])
RAIL = 1640.0
MOUNT = (848, 1554, 2 * CX - 848, 1632, 3)       # the black mount in the middle (radar)

# dark grey skirt under the white bumper: its seam with the white bumper, the corner pocket's
# lower edge, the blade's lower edge, the wing's edge down to the lip
SEAM_LOW = [(142, 1588), (150, 1591), (162, 1595), (175, 1599), (187, 1603), (200, 1607), (212, 1609.5),
            (225, 1611), (237, 1612.5), (250, 1614), (262, 1615), (267, 1615.5)]
POCKET_EDGE = [(270, 1621), (276, 1627), (282, 1631), (300, 1634.5), (320, 1637.5), (340, 1640.5),
               (355, 1642.5), (370, 1643.5), (386, 1642.5), (402, 1637.7), (425, 1625.7), (448, 1613.7),
               (469, 1601.7), (490, 1588.8), (497, 1583.5)]
BLADE_LOW = [(505, 1581), (520, 1577), (540, 1574.5), (560, 1570.5), (578, 1567.5)]
WING_EDGE = [(582, 1567.4), (577, 1574.3), (571, 1580.5), (565.5, 1587), (559.5, 1593), (553.5, 1599),
             (547.8, 1605), (542, 1611.5), (536, 1617.7), (530.5, 1624), (524.5, 1630), (518.5, 1636),
             (512.5, 1642), (506, 1647.8), (500, 1653.2), (493, 1658.2), (485, 1661.8), (477, 1664.5)]
# top of the black lip: under the skirt, then under the intake's bottom rail
LIP_TOP = [(145, 1620), (160, 1621.5), (175, 1625), (200, 1631), (225, 1635.5), (237, 1636.5),
           (253, 1639.5), (277, 1643.5), (301, 1646.5), (325, 1649.5), (349, 1652.5), (373, 1655.5),
           (397, 1658.5), (421, 1660.5), (445, 1663.5), (461, 1664.5), (477, 1664.5), (495, 1666),
           (520, 1666), (CX, 1666)]
# arch cladding: inner edge (its outer edge is the silhouette)
CLAD_IN = [(120.5, 1390), (119.5, 1370), (118, 1340), (117, 1300), (116.5, 1250), (117, 1210), (118, 1190)]

LINES = {                           # name: (px line, how it ends)
    "hood line": (HOOD, "top"),
    "fender seam": (FSEAM, "edge"),
}


def para_cells(m, d=WEB / 2):
    """Cells of a mesh of slanted bars and rows (left half), each inset d from the web centre lines."""
    k, dx = m["k"], d * math.sqrt(1 + m["k"] ** 2)
    xat = lambda i, y: m["x0"] + i * m["pitch"] + k * (y - m["y0"])
    cells = []
    for ya, yb in zip(m["rows"], m["rows"][1:]):
        a, b = ya + d, yb - d
        for i in range(-12, 12):
            q = [(xat(i, a) + dx, a), (xat(i + 1, a) - dx, a), (xat(i + 1, b) - dx, b), (xat(i, b) + dx, b)]
            if min(p[0] for p in q) > CX or max(p[0] for p in q) < 100:
                continue
            q = clip_half(q, (CX - d, 0), (CX - d, 1), (0, 0))     # a web on the centre line
            if len(q) >= 3:
                cells.append(q)
    return cells


def avoid(piece, obstacle, gap=MIN_W):
    """The largest part of a convex piece that keeps gap px from a convex obstacle: the piece is cut
    by the obstacle's edges moved out by gap (tried one at a time), or dropped."""
    grown = grow(obstacle, gap)
    if not clip_convex(piece, grown) or area(clip_convex(piece, grown)) < 1e-6:
        return piece
    best, c = None, centroid(obstacle)
    for a, b in zip(grown, grown[1:] + grown[:1]):
        q = clip_half(piece, a, b, (2 * a[0] - c[0] + b[0] - a[0], 2 * a[1] - c[1] + b[1] - a[1]))
        if len(q) >= 3 and (best is None or area(q) > area(best)):
            if not clip_convex(q, grown) or area(clip_convex(q, grown)) < 1e-3:
                best = q
    return best


def fit(cells, region, obstacles=(), min_w=MIN_W + 1.5):
    """Cells clipped to a (possibly concave) region and kept clear of obstacles; pieces too thin
    to print (or to leave a printable wall) are trimmed or dropped."""
    out = []
    for c in cells:
        q = clip_convex(region, c)
        for ob in obstacles:
            if q and len(q) >= 3:
                q = avoid(q, ob, min_w)
        if not q or len(q) < 3 or area(q) < 1.0:
            continue
        if abs(area(q) - area(c)) < 0.02 * area(c):
            out.append(q)
            continue
        if width(q) < min_w:                  # (opened() lets very flat pieces through)
            continue
        t = opened([q], min_w, min_w, speck=0.1)
        if t and width(t[0]) >= min_w:
            out.append(t[0])
    return out


def bar_x(m, i, y):
    return m["x0"] + i * m["pitch"] + m["k"] * (y - m["y0"])


def tidy(poly, eps=0.5):
    """A clipped piece without the loops and spikes a concave clip can leave at a corner (they
    make the solid self-intersect): loops cut out, then points closer than eps px dropped and
    points where the outline doubles back on itself removed."""
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    pts = list(poly)
    found = True
    while found:                                     # cut out the smaller side of each crossing
        found = False
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            for j in range(i + 2, n):
                if (j + 1) % n == i:
                    continue
                c, d = pts[j], pts[(j + 1) % n]
                d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
                if d1 * d2 < 0 and d3 * d4 < 0:
                    t = d1 / (d1 - d2)
                    x = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                    loop, rest = [x] + pts[i + 1:j + 1], pts[:i + 1] + [x] + pts[j + 1:]
                    pts = rest if area(rest) >= area(loop) else loop
                    found = True
                    break
            if found:
                break
    changed = True
    while changed and len(pts) > 3:
        changed = False
        for i in range(len(pts)):
            a, v, b = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            ua, ub = _unit(a[0] - v[0], a[1] - v[1]), _unit(b[0] - v[0], b[1] - v[1])
            if math.dist(a, v) < eps or ua[0] * ub[0] + ua[1] * ub[1] > math.cos(math.radians(20)):
                pts = pts[:i] + pts[i + 1:]
                changed = True
                break
    return pts


def row_cells(m, lines, region, d=WEB / 2, min_h=MIN_W + 1.5, merge=False):
    """Cells in rows between curves (`lines`: y = f(x), top to bottom; the first and the last are
    the frame's inner edges, the others rows of the mesh, which the cells keep d from), cut by the
    mesh's slanted bars: every cell has the same slant and pitch, and its top and bottom follow the
    curves. With merge, where the rows get too low one cell spans them all. Cells are clipped to
    the region; pieces under half a cell or too narrow go, so only whole cells and cells cut
    cleanly by the frame are left."""
    dx = d * math.sqrt(1 + m["k"] ** 2)
    last = len(lines) - 1

    def meet(i, f, off, side):
        """Where bar i (moved side*dx) crosses the curve f (moved off px down)."""
        lo, hi = 1300.0, 1800.0
        for _ in range(60):
            y = (lo + hi) / 2
            if y - f(bar_x(m, i, y) + side * dx) - off > 0:
                hi = y
            else:
                lo = y
        return bar_x(m, i, y) + side * dx, y

    def cell(i, j0, j1):
        t_off, b_off = (d if j0 > 0 else 0.0), (-d if j1 < last else 0.0)
        ft, fb = lines[j0], lines[j1]
        a, b = meet(i, ft, t_off, 1), meet(i + 1, ft, t_off, -1)
        c, e = meet(i + 1, fb, b_off, -1), meet(i, fb, b_off, 1)
        if b[0] - a[0] < 2 or c[0] - e[0] < 2 or min(e[1] - a[1], c[1] - b[1]) < min_h:
            return None
        xs_t = [a[0] + (b[0] - a[0]) * u / 6 for u in range(1, 6)]
        xs_b = [c[0] + (e[0] - c[0]) * u / 6 for u in range(1, 6)]
        return ([a] + [(x, ft(x) + t_off) for x in xs_t] + [b, c] + [(x, fb(x) + b_off) for x in xs_b] + [e])

    cells = []
    for i in range(-12, 12):
        row = [cell(i, j, j + 1) for j in range(last)]
        if merge and any(q is None for q in row):
            row = [cell(i, 0, last)]
        for q in row:
            if q is None:
                continue
            whole = area(q)
            r = clip_convex(region, q if convex(q) else hull(q))
            if not r or area(r) < 0.5 * whole or width(r) < MIN_W + 1.5:
                continue
            cells.append(tidy(r))
    return cells


def grown(poly_mm, d):
    """A closed mm polygon grown by d mm on every side, with round corners (exact offset)."""
    import cadquery as cq
    from OCP.BRepAdaptor import BRepAdaptor_CompCurve
    from OCP.GCPnts import GCPnts_UniformAbscissa
    wire = cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in poly_mm], close=True).offset2D(d, "arc")[0]
    curve = BRepAdaptor_CompCurve(wire.wrapped)
    pts = GCPnts_UniformAbscissa(curve, 0.02)
    out = [curve.Value(pts.Parameter(i)) for i in range(1, pts.NbPoints() + 1)]
    out = [(p.X(), p.Y()) for p in out]
    return out[:-1] if math.dist(out[0], out[-1]) < 1e-6 else out


def spec():
    outline = sym(SIL)

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, tab_fillets = keyring_tab_ref((102 - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height

    i = SIL.index
    # --- painted body: ends inside the parts drawn over it (skirt, intake, cladding)
    body = sym([(CX, 1600), (560, 1600), (480, 1600), (300, 1615), (265, 1626), (200, 1619), (160, 1610)] +
               SIL[i((142, 1588)):i((121, 1400.5)) + 1] +
               [(114.5, 1386), (111.5, 1350), (110, 1300), (110, 1250), (112, 1205), (114.5, 1188)] +
               SIL[i((117, 1171)):])
    clad_l, clad_r = pair(SIL[i((121, 1400.5)):i((117, 1171)) + 1] + CLAD_IN[::-1])
    skirt_l, skirt_r = pair(SEAM_LOW + POCKET_EDGE + BLADE_LOW + WING_EDGE +
                            [(470, 1672), (400, 1666), (300, 1655), (225, 1645), (175, 1635)] +
                            [(147.5, 1634), (145, 1620), (143.5, 1605)])
    lip = sym(LIP_TOP[::-1] + SIL[:i((145, 1620))][::-1])
    hl_l, hl_r = pair(HEADLIGHT)
    grille = sym(GRILLE)
    grille_in = sym(GRILLE_IN)
    intake = sym(INTAKE + [(275, 1640), (350, 1652), (470, 1668), (500, 1680), (CX, 1680)])
    band = sym(INTAKE + [(275, 1632), (284, 1631)] + BAND_IN[::-1])
    vent = smooth_path(VENT, vertex_tangents([VENT]))

    px_polys = [outline, body, clad_l, clad_r, skirt_l, skirt_r, lip, hl_l, hl_r, grille, grille_in,
                intake, band]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # --- upper grille cells: inside the frame (MIN_W in), clear of the badge, all filled low ------
    up_region = offset(sm(grille_in), MIN_W + 1.5)
    badge_l = [(CX, 1245), (815, 1220), (CX, 1352)]
    up_cells = fit(para_cells(UP_MESH), up_region, [badge_l])

    # --- lower intake cells: above the blades and in the middle (see-through right of the wing's
    # top corner, filled to its left), and in the corner pocket under the blade (filled) ----------
    wing_at = lambda y: interp(sorted((yy, xx) for xx, yy in WING_EDGE), y)
    main = (BAND_IN[:BAND_IN.index((262, 1540)) + 1] + BLADE_TOP +
            [(578, 1570)] + WING_EDGE[1:WING_EDGE.index((512.5, 1642))] + [(wing_at(RAIL), RAIL), (CX, RAIL)])
    main_in = untangle(offset(main, MIN_W + 1.5))
    pocket = (BAND_IN[BAND_IN.index((258, 1550)):] + POCKET_EDGE[1:] + BLADE_BOT[::-1][:-1] + [(265, 1546)])
    pocket_in = untangle(offset(pocket, MIN_W + 3.5))   # (the blade is smoothed, its raw edge is not)
    mount_l = [(848, 1554), (CX + 1, 1554), (CX + 1, 1632), (848, 1632)]
    lo = para_cells(LO_MESH)
    lo_open = [c for c in fit(lo, main_in, [mount_l]) if centroid(c)[0] > 520]
    # left of the wing's top corner the cells are filled; they come in rows that follow the frame:
    # above the blade the band's inner edge, the mesh row at 1507 and the blade's top, in the
    # pocket under the blade one row of tall cells between the blade's lower edge and the
    # pocket's, all cut by the same bars as the mesh (slant and pitch)
    inner = MIN_W + 1.5
    band_y = lambda x: interp(sorted(BAND_IN[:BAND_IN.index((262, 1540)) + 1]), x) + inner
    blade_top_y = lambda x: interp(BLADE_TOP, x) - inner
    above = [c for c in row_cells(LO_MESH, [band_y, lambda x: 1507.0, blade_top_y], main_in)
             if centroid(c)[0] <= 520]
    inner = MIN_W + 3.5
    blade_y = lambda x: interp(sorted(BLADE_BOT), x) + inner
    pocket_y = lambda x: interp(POCKET_EDGE, x) - inner
    lo_shut = above + row_cells(LO_MESH, [blade_y, pocket_y], pocket_in)
    blade_l, blade_r = pair(BLADE)

    # --- headlight inlays -------------------------------------------------------------------------
    lens = circ(*LENS, 48)
    refl = rounded_at([p for p, _ in REFL_CORNERS], [r for _, r in REFL_CORNERS])

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through ----------
    outline_px = SIL + flip(SIL)[1:-1]
    grooves, gaps_v, caps = [], [], []
    for name, (line, end) in LINES.items():
        if end == "top":                     # one line across, both ends off the straight top edge
            ln = smooth_line(line + flip(line)[1:])
            g = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50))
            k = next(j for j, q in enumerate(ln) if q[1] > TOP + 25)
            ends = [stroke(ln[:k + 1]), stroke(ln[-k - 1:])]
            c = [clip_half(e, (0, TOP + CAP_IN), (1, TOP + CAP_IN), (CX, TOP - 50)) for e in ends]
            lns = [(g, stroke(ln), c)]
        else:                                # off the side of the silhouette
            lns = []
            for p in (line, flip(line)[::-1]):
                g, c = groove(smooth_line(p), outline_px)
                lns.append((g, stroke(smooth_line(p)), c))
        for g, gap, c in lns:
            grooves.append((name, mm(g)))
            gaps_v.append((name, mm(gap)))
            caps += [mm(q) for q in c if len(q) >= 3]

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    vent_bar = clip_convex(VENT_BAR, vent) if convex(vent) else clip_convex(vent, VENT_BAR)
    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4; the cove round each fog lamp a step lower (3.2)
        layer("Body", "body_white", BASE_TOP, 3.4, body),
        *[layer("Fog lamp cove", "void", 3.2, 4.0, q) for q in both(ellipse(*COVE, n=96))],
        # arch cladding: dark grey 3.0
        *[q for p in (clad_l, clad_r) for q in sunk("Arch cladding", 3.0, p, "dark_grey", BASE_TOP)],
        # groove floors before the black areas, gaps after them
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g) for n, g in grooves],
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        # upper grille: mesh 2.8, frame 3.0, cells 2.0; the badge ground is mesh (2.8)
        *sunk("Grille", 2.8, grille),
        {**layer("Grille frame", "dark_grey", BASE_TOP, 3.0, grille), "holes": [grille_in]},
        *[layer("Grille cell", "void", 2.0, 4.0, q) for c in up_cells for q in both(c)],
        # side vents 2.4 with the bar across at 2.8
        *[q for p in both(vent) for q in sunk("Side vent", 2.4, p)],
        *[layer("Side vent bar", "black", 0, 2.8, q) for q in both(vent_bar)],
        # lower intake: mesh 2.8, band 3.0, cells see-through in the middle and 2.0 in the corners,
        # blades 3.2, the mount 3.0
        *sunk("Lower intake", 2.8, intake),
        *sunk("Lower intake band", 3.0, band, "dark_grey", BASE_TOP),
        *[layer("Lower intake cell", "void", 2.0, 4.0, q) for c in lo_shut for q in both(c)],
        *[layer("Lower intake opening", "void", 0, 4.0, q) for c in lo_open for q in both(c)],
        *[layer("Blade", "dark_grey", BASE_TOP, 3.2, b) for b in (blade_l, blade_r)],
        layer("Mount", "black", 0, 3.0, mm(box(*MOUNT))),
        # skirt 3.0 (over the intake's edges and the blades' feet), the black lip 2.6 under all
        *[q for p in (skirt_l, skirt_r) for q in sunk("Skirt", 3.0, p, "dark_grey", BASE_TOP)],
        *sunk("Lip", 2.6, lip),
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g) for n, g in gaps_v],
        # headlight inlays: light guide white 3.0, projector field and reflectors silver (flush)
        *[layer("Projector field", "silver", 2.2, 2.8, q) for q in both(PROJ)],
        *[layer("Reflectors", "silver", 2.2, 2.8, q) for q in both(refl)],
        *[layer("Light guide", "white", 2.2, 3.0, q) for q in both(DRL)],
        # fog lamps: black lens rim 2.8 in the cove
        *[q for p in both(ellipse(*LAMP, n=96)) for q in sunk("Fog lamp", 2.8, p)],
        # lenses: white, flush (the owner wants them closed, not see-through)
        *[layer("Projector lens", "white", 2.2, 2.8, q) for q in both(lens)],
        *[layer("Fog lamp lens", "white", 2.2, 2.8, q) for q in both(ellipse(*LAMP_EYE, n=96))],
        # the logo: copper, 0.4 proud of the mesh, in a pocket down to the backing with LOGO_GAP
        # clearance all round (it is printed on its own and glued in)
        layer("Logo pocket", "void", BASE_TOP, 4.0, grown(mm(sym(LOGO_OUTER)), LOGO_GAP)),
        layer("Logo", "copper", BASE_TOP, 3.2, mm(sym(LOGO))),
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_white": [0.961, 0.961, 0.961],
              "white": [0.961, 0.961, 0.961], "dark_grey": [0.271, 0.271, 0.271],
              "silver": [0.6, 0.6, 0.6], "copper": [0.72, 0.47, 0.35]}
    for l in layers:                 # the small inlays keep their shapes
        if l["name"] in ("Light guide", "Projector field", "Reflectors", "Projector lens", "Fog lamp lens",
                         "Logo pocket", "Logo"):
            l["tol"] = 0.002
    return {"name": "cupra_formentor", "colors": colors, "layers": finish(layers)}
