"""Audi A4 (B8) front, version 2: the standard car (chrome single-frame grille), body color silver.

Built from version 1 (cars/audi_a4_b8, the car with an RS-style honeycomb grille) and the owner's
photo of the standard car (reference/audi_a4_v2_front.jpg, 1790x2240 px). That photo is the same
studio shot as version 1's (reference/audi_a4_front.webp, 928x1152 px, whose grille was edited):
mapped by x' = 463.5 + 0.47386 (x - 894.5), y' = 0.47174 y - 46.18 (fitted on the headlights,
washer covers, intakes and hood, where both photos agree to a pixel), its body, headlights and
seams lie on version 1's trace. So every coordinate below is in version 1's photo px, and
reference/audi_a4_v2_front_aligned.png is the new photo resampled into that frame (for overlays);
what was measured on the new photo is written in its own px and converted with `N`.

Kept from version 1: silhouette above the bumper's lower corners, hood and fender steps, hood-fender
line, hood shut line, fender seam, washer covers, headlights with the traced LED light guides, the
lower slot, the fog lamps and the intakes' outline. Changed (the parts that differ on this car):
- Grille: a chrome surround (3.6, the most proud part; 0.4 mm on the sides, 1 mm at the top as on
  the car) round a black grille of horizontal bars (2.8) and posts set back (2.5) with the cells
  filled low (2.0), and the plate panel (2.8) with the plate holder's seam as a groove. As on
  version 1 there is no badge recess: the bars run on behind where the rings go, and the owner
  glues the logo on top (also the small quattro badge is left off).
- Side intakes: three slanted slats and three ribs (2.6) over cells filled low (2.0), in the
  same frame (2.9) round the same fog lamp, instead of the honeycomb.
- Lower slot: its four dividers and the strip along its bottom edge in chrome (3.2).
- Bottom: version 1's "front lip" was the studio floor between the tyres, seen under the bumper
  (the new photo is lit so that it shows); the car ends at the bumper's lower edge, traced from the
  new photo, and the bumper's sides run in from the tyres that show beside its lower corners.
- Keyring tab level with the body's top (3.4; house rule since the Cupra review).

Painted parts are silver: hood centre and bumper 3.4, hood side, fender and the ledge round each
headlight 3.2, the fender's side 3.0. Chrome is its own part (a separate filament from the body's
silver). Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, SURFACE, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 463.5, 758.6          # symmetry axis and lowest point (the bumper's lower edge) (px)
S = 62.5 / 676.0                # mm per photo pixel (body 125.5 to 801.5 px wide)
TOP = 504.0                     # where the hood is cut off (px)
GROOVE_W = 0.40 / S             # panel-line grooves are 0.40 mm wide
MIN_W = 0.30 / S                # thinnest rib, rim, wall or gap that prints with a 0.2 nozzle
FIN_W = 0.60 / S                # free-standing bars between see-through openings
SLOT_W = 0.55 / S               # narrowest see-through opening
WEB = 0.40 / S                  # mesh webs
CAP_IN = 0.6                    # groove end caps reach this far (px) inside the silhouette


def N(x, y):
    """A point measured on the new photo (reference/audi_a4_v2_front.jpg px) in version 1's px."""
    return (463.5 + 0.47386 * (x - 894.5), 0.47174 * y - 46.18)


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
SMOOTH_STEP = 3.3        # px between points on a curve (0.30 mm)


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

# silhouette from the bottom centre round the left side to the top centre. The bottom is the
# bumper's lower edge (new photo: where its highlight ends over the dark below, per column), a
# little lower under the slot's ends; the side runs in from the tyre over the lower corner (new
# photo: where the body starts beside the tyre, per row); above y 628 the side and the fender are
# version 1's trace.
SIL = [(CX, 757.6), (423.5, 757.4), (395, 757.0), (366.6, 756.9), (338.2, 756.8), (323.9, 756.9),
       (309.7, 757.6), (295.5, BOT), (281.3, 758.4), (267.1, 757.6), (252.9, 756.7), (238.7, 755.6),
       (224.4, 754.7), (210.2, 754.4), (196, 753.8), (191.3, 753.4), (181.8, 751.5), (177.1, 750.6),
       (172.3, 748.7), (167.6, 747.8), (162.8, 745.9), (158.1, 744.0), (153.4, 743.0), (148.6, 741.2),
       (143.5, 736.6), (139.6, 731.6), (137.3, 727.5), (136.0, 720.4), (134.8, 713.3), (133.6, 706.2),
       (131.8, 692.1), (130.4, 677.9), (129.2, 663.8), (128.1, 649.6), (127.4, 635.5), (125.6, 626),
       (125.5, 620), (125.3, 590),
       (125.2, 580), (125.6, 574), (126.5, 568), (127.6, 562), (129, 555), (130.6, 549.5), (133, 545),
       (137, 540), (141.5, 535), (145.5, 530), (149.3, 525), (152, 520), (154.1, 515), (156.5, 510),
       (159.2, 506.5), (161.4, TOP), (CX, TOP)]

# hood-fender line (darkest pixels; both sides agree): a seam (the owner confirmed it on their car)
HOOD_FENDER = [(178.3, 490), (175.2, 493), (173.3, 496), (170.4, 499), (169, 502), (168.1, 505),
               (167.5, 510), (167.2, 516), (167.4, 521), (167.9, 526), (168.6, 532), (169.2, 538),
               (170, 544), (170.5, 552)]                      # into the headlight
# the crease that runs from the windscreen down the hood's side to the headlight's inner corner
# (steepest brightness change): a step down to the hood's side
CREASE = [(231, 490), (237, 500), (240, 505), (243.6, 511), (247, 517), (250.6, 523), (254.1, 529),
          (257.6, 535), (261.2, 541), (264, 546.5), (266.2, 551.5), (268.4, 556.5), (269.5, 562)]
# fender edge: where the fender's top turns down to its side, from the cut into the headlight's
# outer top corner (darkest pixels; both sides agree); the side is a step lower
SHOULDER = [(161, 498), (159.4, 508), (158, 511), (156.1, 514), (155, 517), (153.9, 520), (152.4, 523),
            (151.7, 527), (151.8, 532), (151.9, 538), (152.4, 543), (153, 547), (155, 551), (158, 553.5)]
# crease under the headlight: the ledge the headlight sits on turns down into the bumper face.
# It starts where the fender seam turns out to the side and runs to the grille frame (steepest
# brightness change, both sides agree; the owner's photo shows it all the way to the grille).
# Over the washer cover it follows the cover's top seam, which sits right under it.
HL_CREASE = [(145.6, 613.5), (150, 614), (160, 614.3), (170, 615.2), (176, 616), (180, 617), (183, 619.2),
             (186.5, 620.9), (192, 621.3), (200, 621.7), (208, 622.1), (212.5, 622.2), (216, 621.2),
             (220, 621.1), (230, 622.1), (240, 623.1), (250, 624.2), (260, 625.3), (270, 626.4), (280, 627.4),
             (290, 628.3), (300, 629.2), (310, 630.1), (320, 631), (327, 631.6)]
# hood shut line: on from the headlight's top edge to the grille's top corner
SHUT = [(264, 561), (272, 559.1), (284, 561), (296, 562.8), (308, 564.6), (318, 566.5)]
# fender-bumper seam: down from the headlight's outer corner, then out to the side
FSEAM = [(153, 586), (148, 592.5), (145.7, 600), (145.6, 606), (145.6, 612), (145, 616), (142.5, 619.3),
         (136, 620), (128, 620), (118, 620.5)]
# headlight washer cover (seam round it, centre line)
WASHER = [(184, 621), (212, 622.5), (215.5, 644), (186.5, 642.5)]

# headlight: outer edge of its black border
HEADLIGHT = [(156.8, 549), (160, 547.9), (170, 547.6), (180, 547.6), (190, 548.3), (200, 549.3),
             (210, 550.3), (220, 551.4), (230, 552.5), (240, 553.7), (250, 555.1), (260, 556.6),
             (267, 557.6), (270.3, 559.5), (271.3, 564), (273.7, 572), (276.3, 580), (279.1, 588),
             (281.4, 596), (283.3, 603), (283.3, 606.5), (281, 608.2), (270, 607.5), (260, 606.8),
             (250, 605.8), (240, 605.1), (230, 604), (220, 603.1), (210, 602.2), (200, 601.4),
             (190, 600.4), (180, 598.4), (170, 595.4), (160, 593), (153, 591.8), (150, 590.5),
             (149.5, 585), (149.8, 579), (150.6, 573), (151.8, 565), (153.3, 558), (154.6, 552.5)]
# LED light guides (white), outlines traced from the white pixels (> 200) row by row: the wide
# band down the outer side, which turns along the bottom into the wave; the wave ends 4 px short
# of the bracket's side as on the owner's car (the studio car's touches it)
DRL_MAIN = [(165.0, 558.5), (166.0, 556.8), (169.5, 556.6), (172.2, 557.7), (174.2, 559.3), (174.8, 562),
            (174.9, 566), (175.6, 569), (175.8, 573), (177.2, 576.4), (178.6, 578.5), (179.6, 580.6),
            (181, 582.4), (183, 583.5), (185.5, 584.5), (188, 585.4), (191, 586.4), (196, 587.4),
            (203, 587.7), (209.5, 587.5),
            (212, 586.6), (215, 585.5), (218.5, 584.5), (222, 583.3), (226, 582.1), (231, 581.6),
            (237, 581.8), (243, 582.6), (250, 583.6), (257, 584.6), (262, 585.5), (264.6, 586.6),
            (265.4, 588.5), (265, 591.0),
            (259, 591.2), (251, 590.7), (244, 590.5), (238, 589.8), (232, 590.0), (229, 591.1),
            (225.5, 592.3), (222.5, 593.5), (219.5, 594.5), (215.5, 595.6), (211, 596.5), (204, 596.7),
            (197, 596.4), (190, 596.0), (184, 595.5), (180, 595),
            (178.2, 593.5), (176.6, 591.6), (175, 590.2), (173.4, 588.6), (171.8, 587), (170.3, 585.5),
            (168.8, 584.2), (167.4, 582.5), (167.4, 580), (166.6, 577), (165.8, 573.5), (165.2, 569),
            (165, 564), (164.9, 560.5)]
# the bracket: top bar sloping down to a small rounded corner, straight slanted side, sharp lower
# corner, bottom bar back to the same x as the top bar's end
DRL_BRACKET = [(232, 565.6), (238, 566.5), (243, 567.5), (250, 568.5), (255, 569.5), (261, 570.5),
               (265, 571.5), (268.4, 573.2), (269.6, 576.8), (270.5, 579.4), (271.4, 582),
               (272.4, 585), (273.4, 588), (274.4, 591), (275.4, 594), (276.4, 597), (277.5, 600),
               (277.6, 601.6),
               (267, 601.6), (255, 600.6), (245, 599.6), (237, 598.6), (232, 597.7), (231.8, 593.8),
               (240, 593.9), (251, 594.7), (263, 595.6), (270.4, 596.2),
               (270.3, 593), (269.8, 590), (269.2, 586.5), (268.3, 583.5), (267.3, 581.3), (266.3, 579.3),
               (265.3, 577.4),
               (264, 576.5), (260, 575.6), (255, 574.6), (249, 573.6), (243, 572.6), (238, 571.6),
               (234.5, 570.5), (232.4, 569.6)]
# the only sharp corners of the light guides: the band's square top end and the wave's end; the
# bracket's bar ends, its sharp outer bottom corner and its inner corners, and its outer top corner,
# rounded over 2.5 px; everything between them is faired smooth (`fair`)
DRL_MAIN_CORNERS = [(166.0, 556.8), (174.2, 559.3), (264.6, 586.6), (265, 591.0)]
DRL_BRACKET_CORNERS = [(232, 565.6), (268.4, 573.2), (277.6, 601.6), (232, 597.7), (231.8, 593.8), (270.4, 596.2),
                       (265.3, 577.4), (232.4, 569.6)]
DRL_BRACKET_ROUND = {(268.4, 573.2): 2.5}
EYE = (198, 564.5, 11.5)                                         # projector (see-through)

# grille (single frame): outer edge
GRILLE = [(CX, 552.7), (440, 552.8), (410, 553.4), (380, 554.3), (350, 555.6), (330, 556.9), (320, 558.8),
          (315, 561.3), (311.5, 565.5), (310.2, 570), (310, 574), (310.7, 580), (312.6, 592), (314.8, 604),
          (317.6, 616), (320.4, 628), (323.3, 640), (326.4, 652), (329.4, 664), (332.6, 676), (336, 688),
          (338.6, 697), (341, 704), (343.5, 709), (347.5, 713), (352, 715.5), (360, 717.3), (370, 718),
          (400, 718.6), (CX, 719.1)]
# (the new photo's grille seam lies on this outline to a pixel all round)
# chrome surround: its inner edge (new photo: where the chrome ends inside the seam, per column
# along the top and bottom, per row down the side); 1 mm wide along the top, where its top face
# shows, 0.42 mm down the sides and along the bottom
G_CHROME = [N(894.5, 1292.5), N(845, 1292), N(795, 1293), N(745, 1294), N(695, 1296), N(645, 1298),
            N(620, 1299), N(605, 1301), N(595, 1304), N(589, 1309), N(585.5, 1316), N(584.5, 1330),
            N(584.5, 1345), N(585, 1355), N(587, 1370), N(590, 1385), N(593, 1400), N(597, 1415),
            N(600, 1430), N(604, 1445), N(608, 1460), N(612, 1475), N(616, 1490), N(620, 1505),
            N(625, 1520), N(629, 1535), N(634, 1550), N(639, 1565), N(644, 1580), N(651, 1595),
            N(660, 1603), N(670, 1606.5), N(690, 1609), N(715, 1611), N(765, 1612), N(815, 1613),
            N(894.5, 1613)]
# inside it: horizontal bars (centre rows, from row brightness profiles on both sides: each bar
# shows as two highlights round a dark middle) 0.4 mm tall; posts between them, set back (upper
# rows: x 632 + 52.6 k on the new photo, the lower ones 688 + 51.6 k), 0.35 mm wide (the real ones
# are 0.2 mm); the plate panel between y 1430.5 and 1533 (new photo), its plate holder outlined by
# a seam (x 676, y 1441, the corners rounded 8 px)
G_BARS = [N(0, y)[1] for y in (1323, 1359, 1396, 1573)]
G_PANEL = (N(0, 1430.5)[1], N(0, 1533)[1])
G_POSTS_UP = [CX - k * 0.47386 * 52.55 for k in range(6)]
G_POSTS_LO = [CX - k * 0.47386 * 51.6 for k in range(5)]
G_PLATE = (N(676, 0)[0], N(0, 1441)[1] + 1.0, 8 * 0.47386)   # 1 px lower: 0.3 mm of panel above it
BAR_W = 0.40 / S
POST_W = 0.35 / S

# side intake: outer edge of the black opening
INTAKE = [(174, 671.4), (190, 671.0), (214, 671.5), (238, 672.1), (262, 672.8), (286, 673.8), (296.5, 674.4),
          (300.3, 677.5), (300.6, 684), (303.1, 692), (305.6, 700), (307.9, 708), (308.8, 714), (307, 719.5),
          (302, 724), (294, 728), (286, 730.4), (270, 731.2), (246, 730.5), (222, 729.2), (198, 728.3),
          (174, 726.8), (162, 726), (157.5, 724.5), (155.5, 718), (155.4, 712), (155.7, 704), (156.5, 696),
          (157.3, 688), (158.5, 682), (161, 676.5), (166, 672.6)]
I_RIM = 4.5                         # frame round the slats (0.42 mm)
# three slats, sloping down to the inside, 0.4 mm tall (new photo: the highlight along each slat's
# top edge, per column, plus 2 px) and three ribs set back between them, slanted (new photo: the
# darkest column, per row), 0.35 mm wide
I_SLATS = [(N(380, y0), N(545, y1)) for y0, y1 in ((1551, 1559), (1583, 1591), (1614, 1623))]
I_RIBS = [(N(x0, 1527), N(x1, 1630)) for x0, x1 in ((372, 380), (434, 442), (496, 510))]
SLAT_W = 0.40 / S
RIB_W = 0.35 / S
FOG = (187.5, 698.5)
FOG_LENS, FOG_BEZEL = 11.0, 15.5
FILL = 2.0                          # floor of the cells (the owner wants them filled, not see-through)

# lower slot under the grille, its chrome dividers and the chrome strip along its bottom edge
# (new photo: y 1670 to 1676, 0.26 mm; printed 0.35 mm, from the slot's left tip at x 600)
SLOT = [(CX, 725.4), (400, 725.5), (374, 725.7), (358, 726.5), (350, 727.7), (342, 730.2), (334, 733.9),
        (326, 738.7), (319.5, 742.6), (326, 744.1), (340, 744.1), (CX, 744.1)]
DIVIDERS = [390.5, 438.5]
DIV_W = 0.42 / S
STRIP = (N(600, 0)[0], 744.1 - 0.35 / S)

# hood side and fender, a step lower than the hood centre and the bumper: bounded by the crease,
# the headlight and the fender seam (the grooves hide the step edge); the fender is the same height,
# the hood-fender groove between them; the fender's side (outside the fender edge, beside the
# headlight) a step lower again
SIDE = [(90, 485), (229, 485)] + CREASE[1:] + [(230, 572), (180, 578)] + FSEAM[:-2] + [(90, 620)]
# (above y 527 the side is too narrow to print as its own step: it ends at the silhouette there)
FENDER_SIDE = [(90, 485), (120, 485), (136, 521)] + SHOULDER[6:] + [(155, 575)] + FSEAM[:-2] + [(90, 620)]
# the ledge round the headlight, above the crease and below the hood shut line, a step lower than
# the bumper face
LEDGE = HL_CREASE + [(322, 600), (320, 572)] + SHUT[::-1] + [(262, 590), (200, 594), (152, 588)] + FSEAM[1:5]

LINES = {                           # name: (px line, how it ends)
    "hood-fender line": (HOOD_FENDER, "top"),
    "hood shut line": (SHUT, "inside"),
    "fender seam": (FSEAM, "edge"),
}


def band(a, b, w, along=False):
    """The strip w px wide round the line through a and b, reaching far past both ends: measured
    vertically for a near-horizontal line, horizontally for a near-vertical one (`along`)."""
    return a, b, w, along


def line_at(line, t):
    """y of a near-horizontal line at x = t, or x of a near-vertical one at y = t."""
    (x0, y0), (x1, y1), _, along = line
    if along:
        return x0 + (x1 - x0) * (t - y0) / (y1 - y0)
    return y0 + (y1 - y0) * (t - x0) / (x1 - x0)


def quad(top, bottom, left, right):
    """Cell between two near-horizontal edges (y = f(x)) and two near-vertical ones (x = g(y))."""
    def corner(h, v):
        x, y = v(0.0), 0.0
        for _ in range(8):
            y = h(x)
            x = v(y)
        return (x, y)
    return [corner(top, left), corner(top, right), corner(bottom, right), corner(bottom, left)]


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    y = BOT - hole_y
    side = seg(SIL, (127.4, 635.5), (125.3, 590))
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(side, side[1:])
                  if y1 <= y <= y0)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height (Cupra review)

    # --- shapes ---------------------------------------------------------------------------------
    hl_l, hl_r = pair(HEADLIGHT)
    grille = sym(GRILLE)
    chrome_in = sym(G_CHROME)
    in_l, in_r = pair(INTAKE)
    slot = sym(SLOT)
    side_l, side_r = pair(SIDE)
    fside_l, fside_r = pair(FENDER_SIDE)
    ledge_l, ledge_r = pair(LEDGE)

    px_polys = [outline, hl_l, hl_r, grille, chrome_in, in_l, in_r, slot, side_l, side_r,
                fside_l, fside_r, ledge_l, ledge_r]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # grille: inside the chrome surround a black lip (0.3 mm) at the bars' height (2.8); rows
    # between the bars cut down to the posts' height (2.5) and cells between the posts down to 2.0;
    # the plate panel stays at 2.8
    g_clip = untangle(offset(sm(chrome_in), MIN_W))
    far_l, far_r = 250.0, 2 * CX - 250.0
    upper = [(555.0, G_BARS[0] - BAR_W / 2), (G_BARS[0] + BAR_W / 2, G_BARS[1] - BAR_W / 2),
             (G_BARS[1] + BAR_W / 2, G_BARS[2] - BAR_W / 2), (G_BARS[2] + BAR_W / 2, G_PANEL[0])]
    lower = [(G_PANEL[1], G_BARS[3] - BAR_W / 2), (G_BARS[3] + BAR_W / 2, 725.0)]
    g_rows, g_cells = [], []
    for rows, posts in ((upper, G_POSTS_UP), (lower, G_POSTS_LO)):
        edges = [(posts[k + 1] + POST_W / 2, posts[k] - POST_W / 2) for k in range(len(posts) - 1)]
        edges.append((far_l, posts[-1] - POST_W / 2))
        for y0, y1 in rows:
            g_rows += clipped([box(far_l, y0, far_r, y1, 0.01)], g_clip)
            for x0, x1 in edges:
                for c in clipped([box(x0, y0, x1, y1, 0.01)], g_clip):
                    g_cells += [c, flip(c)]
    # the plate holder's seam: a groove (0.4 below the panel) up its sides and along its top, open
    # at the bottom into the cells below the panel
    px_, py_, pr = G_PLATE
    plate_line = ([(px_, G_PANEL[1] + 1.0), (px_, py_ + pr)] + arc(px_ + pr, py_ + pr, pr, 180, 270, 6)[1:] +
                  [(CX, py_)])
    plate_line = plate_line + flip(plate_line)[1:]
    plate_groove = stroke(smooth_line(plate_line))

    # side intakes: frame 2.9; inside it slats and ribs (2.6) and the cells between them cut down to
    # 2.0, kept 0.3 mm off the fog lamp's bezel
    i_s = sm(in_l)
    i_in = untangle(offset(i_s, I_RIM))
    slats = [band(a, b, SLAT_W) for a, b in I_SLATS]
    ribs = [band(a, b, RIB_W, along=True) for a, b in I_RIBS]
    h_edges = ([lambda x: 600.0] +
               [f for l in slats for f in (lambda x, l=l: line_at(l, x) - l[2] / 2,
                                           lambda x, l=l: line_at(l, x) + l[2] / 2)] +
               [lambda x: 760.0])
    v_edges = ([lambda y: FOG[0] + FOG_BEZEL + MIN_W] +          # cells start 0.3 mm off the bezel
               [f for l in ribs for f in (lambda y, l=l: line_at(l, y) - l[2] / 2,
                                          lambda y, l=l: line_at(l, y) + l[2] / 2)] +
               [lambda y: 340.0])
    i_cells = [p for r in range(4) for c in range(4)
               for p in clipped([quad(h_edges[2 * r], h_edges[2 * r + 1], v_edges[2 * c], v_edges[2 * c + 1])],
                                i_in)]

    # --- lamps ------------------------------------------------------------------------------------
    drl = [fair(DRL_MAIN, DRL_MAIN_CORNERS, sigma=0.4), fair(DRL_BRACKET, DRL_BRACKET_CORNERS, DRL_BRACKET_ROUND)]
    eyes = both(circ(*EYE))
    # the part of the tab the fender seam's end cap would cut, outside the car's straight side
    tab_patch = mm(clip_half(box(114, 612, 140, 629, 0.01), (125.5, 600), (125.5, 640), (100, 620)))
    fog_bezel = both(circ(FOG[0], FOG[1], FOG_BEZEL, 64))
    fog_lens = both(circ(FOG[0], FOG[1], FOG_LENS, 64))

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through --------
    grooves, gaps, caps = [], [], []
    for name, (line, end) in LINES.items():
        lns = ([smooth_line(line + flip(line)[1:])] if end == "across" else
               [smooth_line(line), smooth_line(flip(line)[::-1])])
        for ln in lns:
            if end == "top":                 # leaves through the straight top edge
                g = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50))
                c = [clip_half(stroke(ln), (0, TOP + CAP_IN), (1, TOP + CAP_IN), (CX, TOP - 50))]
            elif end in ("edge", "across"):
                g, c = groove(ln, outline_px)
            else:
                g, c = stroke(ln), []
            grooves.append((name, mm(g), []))
            gaps.append((name, mm(stroke(ln)), []))
            caps += [mm(q) for q in c]
    washer = rounded(WASHER, 4.5)
    for w in (washer, flip(washer)):
        ring = (mm(offset(w, -GROOVE_W / 2)), [mm(offset(w, GROOVE_W / 2))])
        grooves.append(("washer cover", *ring))
        gaps.append(("washer cover", *ring))

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    # lower slot: chrome dividers (tucked under the body above, ending inside the strip: a shared
    # edge left a self-intersecting vertex) and the chrome strip along its bottom edge, tucked
    # 1.5 px under the body below
    dividers = [mm(box(x - DIV_W / 2, 722.5, x + DIV_W / 2, 744.0, 0.01)) for x in DIVIDERS]
    dividers += [mm(flip(box(x - DIV_W / 2, 722.5, x + DIV_W / 2, 744.0, 0.01))) for x in DIVIDERS]
    strip = mm(box(STRIP[0], STRIP[1], 2 * CX - STRIP[0], 745.6, 0.01))

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included, level with the body's top
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body: 3.4; hood sides, fenders and the ledge round the headlights 3.2, fender
        # sides 3.0
        layer("Body", "body_silver", BASE_TOP, 3.4, outline),
        *[layer("Hood side", "void", 3.2, 4.0, q) for q in (side_l, side_r)],
        *[layer("Headlight ledge", "void", 3.2, 4.0, q) for q in (ledge_l, ledge_r)],
        *[layer("Fender side", "void", SURFACE, 4.0, q) for q in (fside_l, fside_r)],
        # groove floors before the black areas, gaps after them
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g, holes=h) for n, g, h in grooves],
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        # grille: black to the bars' height (2.8), rows down to the posts (2.5), cells to 2.0, the
        # plate holder's seam 2.4; the chrome surround round it at 3.6
        *sunk("Grille", 2.8, grille),
        *[layer("Grille row", "void", 2.5, 4.0, mm(q)) for q in g_rows],
        *[layer("Grille cell", "void", FILL, 4.0, mm(q)) for q in g_cells],
        layer("Plate holder seam", "void", 2.4, 4.0, mm(plate_groove)),
        layer("Grille surround", "chrome", BASE_TOP, 3.6, grille, holes=[chrome_in]),
        # side intakes: frame 2.9, slats and ribs 2.6, cells 2.0, fog lamp bezel 2.9
        *[q for i, p in enumerate((in_l, in_r)) for q in sunk(f"Side intake {'LR'[i]}", 2.9, p)],
        *[layer("Intake slats", "void", 2.6, 4.0, q) for q in both(i_in)],
        *[layer("Intake cell", "void", FILL, 4.0, q) for p in i_cells for q in both(p)],
        *[layer("Fog lamp bezel", "black", 0, 2.9, q) for q in fog_bezel],
        # lower slot: black at 2.4 with chrome dividers and bottom strip (3.2)
        *sunk("Lower slot", 2.4, slot),
        layer("Slot strip", "chrome", BASE_TOP, 3.2, strip),
        *[layer("Slot divider", "chrome", BASE_TOP, 3.2, q) for q in dividers],
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g, holes=h) for n, g, h in gaps],
        *[layer("Light guide", "white", 2.2, 2.8, q) for d in drl for q in both(d)],
        *[layer("Fog lamp lens", "white", 2.3, 2.9, q) for q in fog_lens],
        # the fender seam's end cap and gap run on past the side into the tab: fill the tab back
        layer("Keyring tab (seam end)", "black", 0, tab_top, tab_patch),
        *[layer("Projector", "void", 0, 4.0, e) for e in eyes],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_silver": [0.6, 0.6, 0.6],
              "chrome": [0.957, 0.957, 0.957], "white": [0.961, 0.961, 0.961]}
    for l in layers:                 # the small curved light guides keep their curves (0.002 mm)
        if l["name"] == "Light guide":
            l["tol"] = 0.002
    return {"name": "audi_a4_b8_v2", "colors": colors, "layers": finish(layers)}
