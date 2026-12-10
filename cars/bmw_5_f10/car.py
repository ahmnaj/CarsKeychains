"""BMW 5 Series (F10 LCI, M Sport) front, body color charcoal.

Traced from the owner's straight-on studio photo (reference/bmw_5_f10_front.webp, 895x1120 px).
Coordinates below are photo pixels: the silhouette from a scan of each row against the grey wall
(the car is symmetric about x=447.25 px and 784 px wide at the fenders, 55 to 839, scaled to a
62.5 mm face, so a pixel is 0.080 mm), seams from the darkest pixel per row or column on a
local-contrast image, folds from the steepest brightness change (both sides of the car agree to a
pixel), and the outlines of the lamps, kidneys and intakes from brightened, zoomed crops. The
photo's car is black; on the keychain the paint is charcoal, so the black parts stand out. The
keychain runs from the hood (cut 3.4 mm above the headlights) down to the bottom of the bumper;
mirrors, wheels (the tyres show beside the lower bumper) and the windscreen are left off.

Painted parts are charcoal (3.4), level with the keyring tab. Panel lines are 0.40 mm grooves: the
hood shut line from headlight to headlight across the top of the roundel, the hood-fender lines
from the top edge down into each headlight's top, the fender-bumper seams from each headlight's
outer corner out to the side, and the tow hook cover on the left of the bumper (the right side has
none). The headlight washer covers are left off (the owner: too crowded for what they add). Height steps (0.2 mm) for the folds inside
one part: the hood's power dome (the hood's sides 3.2, the dome 3.4) and the sloped strip under
each headlight down to its crease (3.2). The panel lines go in before the parts they run into, so
a groove cuts only the body and stops at the edge of a headlight.

Black parts: the headlights (two white angel-eye rings with a white LED bar in each, recessed eyes,
and the white light guide along the lamp's bottom that turns up at its inner end), the kidneys
(gloss black frames 3.6, the most proud part, with 12 vertical slats each at 3.0 on a 2.4 floor),
the central intake (closed side panels and the bar under the mesh at 3.0, honeycomb mesh at 2.6
with closed cells to 2.0: the real cells are 0.5 mm tall, too fine, so the mesh has half as many
rows and columns of cells twice the size, in the real cells' proportions), and the side intakes (2.6, the openings either side of
the fog lamp down to 1.8 with the bar across them, the fog lamp a silver lens in a black ring).
The BMW roundel is a blank round badge (3.35 mm across), 0.3 mm below the nose, for the owner's
own logo; the hood line is lifted a little over it so the circle is not squashed against it.
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 447.25, 849.0         # symmetry axis and lowest point (bottom of the bumper) (px)
S = 62.5 / 784.0                # mm per photo pixel (fenders 55 to 839 px)
TOP = 535.0                     # where the hood is cut off (px)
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
SMOOTH_STEP = 3.0        # px between points on a curve (0.24 mm)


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




def ring(poly, d):
    """A band d px wide round a closed px polygon, centred on it: (outer, inner)."""
    return tidy(offset(poly, -d / 2)), tidy(offset(poly, d / 2))


def rect(cx, cy, length, h):
    return [(cx - length / 2, cy + h / 2), (cx + length / 2, cy + h / 2),
            (cx + length / 2, cy - h / 2), (cx - length / 2, cy - h / 2)]


def extend(line, d0=0.0, d1=0.0):
    """A px polyline lengthened by d0 px before its first point and d1 px past its last."""
    (ax, ay), (bx, by) = line[0], line[1]
    (cx, cy), (dx, dy) = line[-2], line[-1]
    u, v = _unit(ax - bx, ay - by), _unit(dx - cx, dy - cy)
    return [(ax + u[0] * d0, ay + u[1] * d0)] + list(line[1:-1]) + [(dx + v[0] * d1, dy + v[1] * d1)]


def band(y0, y1, x0=0.0, x1=2 * CX):
    return [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]




# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre: the bumper's bottom edge,
# its side (inside the tyre that shows beside it), the fender's side and its top curve up to the cut
SIL = [(CX, 849.0), (400, 849.0), (350, 848.5), (300, 847.5), (250, 847.5), (200, 847.3), (150, 845.6),
       (120, 844.6), (100, 843.8), (88, 842.8), (80, 841.2), (76, 838), (73, 831), (70.5, 820), (68, 808),
       (65.5, 795), (63.5, 782), (61.5, 768), (60, 755), (58.5, 740), (57, 725), (56, 712), (55.2, 700),
       (55, 685), (55, 660), (55, 640), (55.5, 628), (56.5, 618), (57.5, 608), (59, 597), (61, 589),
       (64, 582), (68, 576), (72.5, 570.5), (78, 565), (83, 560), (88, 555), (91.5, 550), (95.5, 545),
       (100, 540), (104.5, 535), (CX, TOP)]

# BMW roundel on the nose: a blank round badge for the owner's logo (the owner's review: a true
# circle, as wide as the roundel, not the photo's foreshortened ellipse): centre and radius
BADGE = (CX, 592.5, 21.0)
# hood shut line (darkest pixels): from inside the headlight's top across the top of the roundel.
# The round badge is taller than the photo's ellipse, so the line is lifted to keep 0.3 mm of body
# above it: 8.6 px at the centre, spread over the whole line from the lamps (no lift there) as a
# parabola flat at the centre, so the line keeps its gentle arc (a lift over the middle alone bent it).
HOOD_PX = [(198, 596.5), (205, 594), (212, 590.8), (220, 588.4), (230, 586.8), (240, 585.3), (250, 583.8),
           (260, 582.3), (280, 579.6), (300, 578.0), (320, 576.9), (340, 576.0), (360, 575.0), (380, 574.2),
           (390, 573.9), (400, 573.7), (410, 573.6), (420, 573.6), (430, 573.6), (CX, 573.6)]
HOOD_LIFT = 8.6


def hood_y(x):
    """The (lifted) hood line's y at px x, on the left half."""
    u = max(0.0, min(1.0, (x - HOOD_PX[0][0]) / (CX - HOOD_PX[0][0])))
    return interp(HOOD_PX, x) - HOOD_LIFT * (1 - (1 - u) ** 2)


HOOD = [(x, hood_y(x)) for x, _ in HOOD_PX]
HOOD_LINE = HOOD + flip(HOOD)[1:]
# hood-fender line: from above the cut down into the headlight's top edge
HOOD_FENDER = [(116, 525), (116, 533), (116.2, 541), (117, 549), (118, 557), (118.6, 563), (119.5, 568),
               (120.8, 573), (122.5, 578), (124, 584)]
# the power dome's edge (steepest brightness change, both sides agree): from the cut down to the
# shut line; the hood's sides are a step lower than the dome
DOME = [(379, 525), (379, 535), (380, 540), (381, 545), (383, 550), (386.5, 555), (390.5, 560), (395, 565)]
DOME.append((396.5, hood_y(396.5)))     # it ends on the lifted hood line

# headlight: outer edge of the dark housing (its top edge is the hood's edge)
HEADLIGHT = [(105, 578.5), (115, 577), (122, 577.5), (140, 581), (160, 585), (180, 589), (200, 593),
             (212, 597), (221, 601), (228, 606), (233, 614), (237, 623), (241, 633), (244, 642),
             (246.5, 650), (244, 654.5), (230, 655), (200, 654), (170, 654), (143, 654), (120, 651.5),
             (105, 648), (95, 645), (87, 640), (80, 634), (75, 627), (72.5, 619), (72.5, 610), (74, 601),
             (79, 592), (87, 585), (96, 581)]
# angel eyes (white rings, outer ellipse centre and radii, ring width) and the LED bar in each
EYES = [((131.5, 617.0), 30.0, 23.5), ((188.0, 621.0), 26.5, 20.5)]
EYE_W = 5.5
EYE_BARS = [(119.5, 614.5, 143.5, 619.5), (171.5, 618.5, 204.5, 623.5)]   # centred in the rings
# light guide along the lamp's bottom, turning up at its inner end (centre line of the bright pixels)
DRL_W = 4.0
DRL = [(86, 627), (92, 633), (99, 638), (110, 642.5), (122, 646), (135, 647.5), (150, 647.2), (165, 647.2),
       (190, 647.6), (205, 648.4), (218, 648.8), (226, 648), (228.1, 643), (226.8, 636), (223.5, 630)]
# the crease under the lamp (steepest brightness change); the strip above it slopes back to the lamp
EYELID = [(86, 644), (90, 652), (92, 659), (100, 664.5), (108, 667.5), (116, 669), (124, 670.5),
          (132, 671.5), (148, 673.5), (164, 675.5), (180, 677), (196, 678), (212, 679.5), (228, 680.5),
          (244, 681), (253.5, 681.6), (252, 677), (249, 672), (246, 668), (243, 663), (241.5, 658),
          (243, 650), (180, 650), (120, 647), (95, 641)]

# kidney: the outer edge of the gloss black frame (darkest pixels of the gap round it)
KIDNEY = [(268, 621), (274, 615.5), (280, 612.5), (286, 611), (292, 610), (304, 609), (322, 608), (350, 608),
          (382, 608), (394, 609), (406, 610), (418, 611), (424, 613), (430, 615.5), (436, 620), (439.5, 626),
          (441.3, 633), (441.8, 645), (441.6, 660), (440.5, 673), (437.5, 684), (432, 692), (424, 697.5),
          (410, 700), (380, 700.8), (350, 700.8), (320, 699.3), (302, 695.5), (290, 688.5), (280, 679.5),
          (273, 668.5), (268, 656), (265.6, 643), (265.6, 632)]
KID_FRAME = 7.0                            # frame width (px)
KID_SLATS = [284.5, 298.0, 311.3, 324.4, 337.0, 350.0, 363.0, 376.0, 389.0, 401.8, 414.5, 427.5]
KID_SLAT_W = 5.5

# central intake: top edge, the curved outer side and the bottom (top of the lip under it)
CENTRAL = [(CX, 765.5), (300, 765.5), (268, 765.5), (262, 766.5), (258.5, 769.5), (257.5, 775), (259, 782),
           (261, 790), (263.5, 797), (266.5, 804), (270.5, 811), (275.5, 818), (281, 824), (287, 829),
           (294, 832.5), (305, 835.5), (320, 837.5), (340, 838.7), (370, 839.6), (400, 840.1), (CX, 840.3)]
MESH_X = 313.5                              # the mesh begins here; left of it a closed panel
MESH_Y = (765.5, 824.0)                     # the mesh's rows; below them the bar over the lip
# honeycomb, measured by autocorrelation: columns 11.75 px apart, each column's cells 6 px tall,
# the next column half a cell lower; cells 15 px from tip to tip with 8.5 px flat tops and bottoms.
# Too fine to print (0.48 mm cells): drawn at twice the size, same proportions (1.9 x 0.96 mm).
CELL_HX, CELL_H, CELL_A = 23.5, 12.0, 17.0

# side intake: the black opening, its right wall and the hooked tip of the blade under it
SIDE = [(97, 818), (97, 790), (97.5, 775), (99.5, 765), (104, 757.5), (111, 753), (120, 751.5), (160, 751),
        (205, 751.3), (210, 753), (213.5, 760), (217, 770), (220.5, 780), (224, 790), (228, 800), (234, 807),
        (242, 812.5), (250, 817.5), (257.5, 822.5), (250, 826), (240, 830), (225, 833), (200, 831),
        (175, 828.5), (150, 826), (125, 824), (110, 822.5), (101, 821.5)]
FOG = (154.0, 785.0, 24.0, 18.0)            # centre, black ring radius, silver lens radius
SIDE_OPEN = [[(104, 758), (125, 758), (125, 804), (104, 804)],
             [(182, 758), (205, 758), (213, 806), (182, 806)]]
SIDE_BAR = (784.5, 4.5)                     # the bar across both openings: centre y, height

# tow hook cover (left side only): the seam round it
TOW = [(235.5, 716), (260, 716.5), (267.5, 737.5), (240.5, 738)]

# fender-bumper seam: from the headlight's outer corner out to the side (darkest pixels)
FENDER_SEAM = [(82, 628), (78, 627.3), (76, 627.5), (73, 628.8), (70, 630.2), (67, 631.8), (64, 633),
               (61, 633.8), (58, 634.2), (54, 635), (50, 636)]

LINES = {                           # name: (px line, how it ends)
    "hood line": (HOOD_LINE, "lamps"),
    "hood-fender line": (HOOD_FENDER, "top"),
    "fender seam": (FENDER_SEAM, "edge"),
}


def spec():
    outline = sym(SIL)

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, tab_fillets = keyring_tab_ref((55.0 - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height

    hl_l, hl_r = pair(HEADLIGHT)
    # the hood's sides: between the hood-fender line, the dome's edge, the shut line and the lamp
    i = HOOD.index
    hood_side_l, hood_side_r = pair([(116, 515), (379, 515)] + DOME[1:] + HOOD[:i(HOOD[14]) + 1][::-1] +
                                    [(200, 593), (180, 589), (160, 585), (140, 581)] + HOOD_FENDER[::-1][1:])
    lid_l, lid_r = pair(EYELID)

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through -----------
    grooves, gaps_v, caps = [], [], []
    ln = smooth_line(HOOD_LINE)                          # lamp to lamp
    grooves.append(("hood line", mm(stroke(ln))))
    gaps_v.append(("hood line", mm(stroke(ln))))
    for p in (HOOD_FENDER, flip(HOOD_FENDER)[::-1]):     # off the straight top edge
        ln = smooth_line(p)
        g = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50))
        k = next(j for j, q in enumerate(ln) if q[1] > TOP + 25)
        caps.append(mm(clip_half(stroke(ln[:k + 1]), (0, TOP + CAP_IN), (1, TOP + CAP_IN), (CX, TOP - 50))))
        grooves.append(("hood-fender line", mm(g)))
        gaps_v.append(("hood-fender line", mm(stroke(ln))))
    outline_px = list(outline)
    for p in (FENDER_SEAM, flip(FENDER_SEAM)):           # off the side
        g, cs = groove(smooth_line(p), outline_px)
        assert len(cs) == 1
        grooves.append(("fender seam", mm(g)))
        gaps_v.append(("fender seam", mm(g)))
        caps += [mm(c) for c in cs]
    # the seam's end cap runs off the side across the top edge of the keyring tab, where its fillet
    # begins: put the tab and the fillet back outside the car's side (the same side segment the
    # groove is trimmed on)
    a, b = mm([(55.5, 628), (55, 640)])
    keep = mm([(30, 634)])[0]
    top_fillet = max(tab_fillets, key=lambda f: max(q[1] for q in f))
    near = mm(band(620, 646))                            # only round the cap, not down the side
    tab_patch = [clip_convex(clip_half(top_fillet, a, b, keep), near),
                 clip_convex(clip_half(tab, a, b, keep), near)]
    rings = []                                           # seams round small covers: (outer, inner) px
    rings.append(ring(rounded_at(TOW, [3.0] * 4, 6), GROOVE_W))

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    # --- headlight inlays ---------------------------------------------------------------------------
    eyes_out = [ellipse(c[0], c[1], rx, ry, 96) for c, rx, ry in EYES]
    eyes_in = [ellipse(c[0], c[1], rx - EYE_W, ry - EYE_W, 96) for c, rx, ry in EYES]
    drl = stroke(smooth_line(DRL), DRL_W)
    bars = [box(*b, 2.0) for b in EYE_BARS]

    # --- kidneys ------------------------------------------------------------------------------------
    kid = smooth_path(KIDNEY, vertex_tangents([KIDNEY]))
    kid_in = offset(kid, KID_FRAME)
    slat_room = offset(kid, KID_FRAME - 1.5)             # slats tuck 1.5 px under the frame
    # the last slat runs close along the frame's curved inner side: the floor strip between them
    # would be thinner than 0.3 mm, so the slat is widened into the frame there
    slats = [clip_convex(slat_room, band(590, 720, x - KID_SLAT_W / 2,
                                         x + KID_SLAT_W / 2 + (MIN_W + 1 if x == KID_SLATS[-1] else 0)))
             for x in KID_SLATS]

    # --- central intake -----------------------------------------------------------------------------
    cen_px = sym(CENTRAL)
    cen = smooth_path(cen_px, vertex_tangents([cen_px]))
    panel = clip_half(cen, (MESH_X, 0), (MESH_X, 1), (0, 0))
    bar = clip_half(cen, (0, MESH_Y[1]), (1, MESH_Y[1]), (CX, 900))
    keep_cells = band(MESH_Y[0] + MIN_W, MESH_Y[1] - MIN_W, MESH_X + MIN_W, 2 * CX - MESH_X - MIN_W)
    cells = []
    for c in lattice(CX, (MESH_Y[0] + MESH_Y[1]) / 2, CELL_HX, CELL_H, CELL_A,
                     (MESH_X, MESH_Y[0], 2 * CX - MESH_X, MESH_Y[1])):
        q = clip_convex(c, keep_cells)           # whole cells, and cells cut cleanly by the frame
        if q and area(q) >= 0.5 * area(c) and max(y for _, y in q) - min(y for _, y in q) >= MIN_W:
            cells.append(q)

    # --- side intakes -------------------------------------------------------------------------------
    side = smooth_path(SIDE, vertex_tangents([SIDE]))
    opens = [rounded(o, 2.5) for o in SIDE_OPEN]
    side_bars = [clip_convex(band(SIDE_BAR[0] - SIDE_BAR[1] / 2, SIDE_BAR[0] + SIDE_BAR[1] / 2),
                             offset(o, -1.5)) for o in SIDE_OPEN]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4; the hood's sides and the strip under each lamp a step lower (3.2)
        layer("Body", "body_charcoal", BASE_TOP, 3.4, outline),
        *[layer("Hood side", "void", 3.2, 4.0, p) for p in (hood_side_l, hood_side_r)],
        *[layer("Under the headlight", "void", 3.2, 4.0, p) for p in (lid_l, lid_r)],
        # panel lines before every part they run into: each part fills its own shape again, so a
        # groove cuts only the body it belongs to (the owner's rule)
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g) for n, g in grooves],
        *[layer("Panel line cover", "black", 0, 2.5, mm(o), holes=[mm(h)]) for o, h in rings],
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g) for n, g in gaps_v],
        *[layer("Panel line cover (gap)", "void", 2.5, 4.0, mm(o), holes=[mm(h)]) for o, h in rings],
        *[layer("Keyring tab (seam end)", "black", 0, tab_top, f) for f in tab_patch],
        # headlights: black housings 2.8, the eyes inside the rings recessed to 2.4
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *[layer("Headlight eye", "void", 2.4, 4.0, p) for e in eyes_in for p in both(e)],
        # kidneys: floor 2.4, gloss black frames 3.6, slats 3.0
        *[q for p in both(kid) for q in sunk("Kidney", 2.4, p)],
        *[layer("Kidney frame", "black", 0, 3.6, o, holes=[h]) for o, h in zip(both(kid), both(kid_in))],
        *[layer("Kidney slat", "black", 0, 3.0, p) for s in slats for p in both(s)],
        # blank badge for the roundel, 0.3 below the nose
        *sunk("Badge", 3.1, mm(circ(*BADGE, 96))),
        # central intake 2.6 (the mesh's webs): side panels and the bar over the lip 3.0, cells to 2.0
        *sunk("Central intake", 2.6, mm(cen)),
        *[layer("Central intake panel", "black", 0, 3.0, p) for p in both(panel)],
        layer("Central intake bar", "black", 0, 3.0, mm(bar)),
        *[layer("Intake mesh cell", "void", 2.0, 4.0, mm(c)) for c in cells],
        # side intakes 2.6: the openings beside the fog lamp 1.8 with the bar across them
        *[q for p in both(side) for q in sunk("Side intake", 2.6, p)],
        *[layer("Side intake opening", "void", 1.8, 4.0, p) for o in opens for p in both(o)],
        *[layer("Side intake bar", "black", 0, 2.6, p) for s in side_bars for p in both(s)],
        *[layer("Fog lamp ring", "black", 0, 2.8, p) for p in both(circ(FOG[0], FOG[1], FOG[2], 72))],
        # inlays: fog lamp lens silver 3.0; angel eyes, eye bars and light guide white 3.0
        *[layer("Fog lamp lens", "silver", 2.2, 3.0, p) for p in both(circ(FOG[0], FOG[1], FOG[3], 72))],
        *[layer("Angel eye", "white", 2.0, 3.0, o, holes=[h])
          for eo, ei in zip(eyes_out, eyes_in) for o, h in zip(both(eo), both(ei))],
        *[layer("Eye bar", "white", 2.0, 2.8, p) for b in bars for p in both(b)],
        *[layer("Light guide", "white", 2.0, 3.0, p) for p in both(drl)],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_charcoal": [0.21, 0.22, 0.23],
              "white": [0.961, 0.961, 0.961], "silver": [0.6, 0.6, 0.6]}
    for l in layers:                 # the small inlays keep their shapes
        if l["name"] in ("Light guide", "Angel eye", "Eye bar", "Fog lamp lens", "Kidney frame",
                         "Panel line cover", "Panel line cover (gap)", "Badge", "Badge (space)"):
            l["tol"] = 0.002
    return {"name": "bmw_5_f10", "colors": colors, "layers": finish(layers)}
