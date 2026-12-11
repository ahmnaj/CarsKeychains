"""Toyota Camry 2006 (XV30 facelift) front, body color silver.

Photo: reference/toyota_camry_2006_front.png (895x1120 px, straight on, studio light).
Base: the owner's own model of the next Camry (reference/Toyota_Camry2010.stp, Inventor, XV40). Taken
from it: the construction (black backing and tab, silver body in steps, a chrome grille surround
standing 3.6 as the most proud part, the headlights as black housings with see-through eyes, chrome
fog lamps, chrome bars in the lower intake), the size (about 25 mm tall) and the hood-fender
grooves. Changed to the 2006 car, traced from the photo: silhouette, headlights (teardrop, a big
reflector and a projector as see-through eyes in chrome rings, the amber indicator and the amber
corner marker as orange inlays), the grille (a single oval-ended frame with four chrome bars), the
lower intake (two chrome bars, posts set back), the fog lamps (rounded trapezoids) and the bumper.
Following the house rules (not the 2010 model) the logo is a blank badge, the tab is level with the
body (3.4), black parts are raised and the bars stand on the backing.

The headlight rings and fog lamp lenses are chrome but separate parts (`headlight_chrome`,
`fog_chrome`) from the grille and intake chrome, so each can get its own filament.

Painted parts are silver: hood, fenders and the bumper face 3.4; the fender's side, the bumper
shelf under the headlights and grille, and the pocket round each fog lamp 3.2. Grooves 0.40 mm:
hood-fender lines, the fender-bumper seams at the headlights' outer corners, the hood's front edge
from each headlight tip to the grille, and the tow hook cover (left side only). Printed with a
0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 447.0, 822.2          # symmetry axis and lowest point (bumper under the fog lamps) (px)
S = 62.5 / 686.5                # mm per photo pixel (body 103.75 to 790.25 px wide)
TOP = 545.0                     # where the hood is cut off (px)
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


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre: the bottom is the
# bumper's lower edge (per column, where its shading ends over the dark below; both sides agree),
# the side per row (both sides agree to a pixel about x = 447)
SIL = [(CX, 819.7), (435, 819.6), (420, 819.5), (405, 819.5), (390, 819.4), (375, 819.1), (360, 819.0),
       (345, 818.8), (330, 818.5), (315, 818.2), (300, 817.9), (285, 817.7), (270, 817.5), (255, 817.6),
       (240, 818.8), (225, 821.0), (210, BOT), (195, 821.8), (180, 821.3), (165, 820.3), (150, 819.0),
       (146, 818.6), (142, 818.0), (138, 817.2), (134, 816.2), (130, 814.8), (126, 813.1), (122, 810.6),
       (118, 808.8), (115, 806.0), (113, 802.0), (111.3, 795), (109.8, 785), (108.7, 775), (107.8, 765),
       (107.2, 755), (106.4, 745), (105.4, 735), (104.8, 725), (104.5, 710), (104.5, 690), (104.6, 675),
       (104.9, 662), (105.6, 653), (106.6, 645), (107.7, 637), (108.8, 628), (110.5, 620), (112.5, 615),
       (115, 610), (117.8, 605), (120.2, 600), (122.6, 595), (125, 590), (127.4, 585), (129.4, 580),
       (131.4, 575), (133.6, 570), (136.2, 565), (138.6, 560), (141.4, 555), (145.3, 550), (149.4, TOP),
       (CX, TOP)]

# hood-fender line (darkest pixel per row; both sides agree to 0.3 px), from above the cut down into
# the headlight's top edge
HOOD_FENDER = [(171.6, 526), (170.0, 530), (168.5, 534), (167.2, 538), (166.2, 542), (165.3, 546),
               (164.8, 550), (164.2, 554), (164.0, 558), (163.8, 562), (163.7, 566), (163.5, 570),
               (163.5, 576), (163.4, 582), (163.2, 588), (163.0, 595)]
# fender-bumper seam: from the headlight's outer corner down and out to the side (darkest pixels,
# both sides agree)
FSEAM = [(136, 629), (132.2, 636.5), (130.3, 640), (129.2, 642), (128.2, 644), (127.1, 646), (126, 648),
         (124.4, 650.2), (122.4, 652.6), (120.2, 654.6), (118, 655), (116, 654.3), (114, 653.2),
         (112, 652.1), (110, 651.1), (108, 650.1), (104, 648.2), (97, 645.4)]
# the hood's front edge: on from the headlight's top edge past its tip into the grille frame
SHUT = [(285.5, 651), (291.5, 653.5), (298, 654.3), (304, 655), (310, 655.8), (316, 656.6), (322, 657.4),
        (328, 658.6)]
# tow hook cover (left side only): centre line of its seam
TOW = (270.5, 704.5, 290.5, 724.5, 4.0)

# fold where the fender's top turns down to its side (steepest change per row, both sides): a
# vertical line into the headlight's top edge; outside it the side is a step lower
FENDER_SIDE = ([(92, 535), (152.6, 535), (152.6, 556), (152.6, 575), (152.6, 594), (140, 600), (136, 616)] +
               FSEAM[:-1] + [(92, 645)])

# crease along the bumper's top: the shelf under the headlights and grille (above it) turns down
# into the bumper face (steepest change per column, both sides agree)
CREASE = [(97, 678.3), (104.5, 679.3), (122, 681.5), (134, 681.9), (140, 683), (156, 686.5), (172, 688.5),
          (188, 689.7), (204, 691.3), (220, 692.2), (236, 692.7), (252, 693.4), (268, 693.8), (284, 694.5),
          (300, 695), (316, 695.6), (332, 696), (348, 696.4), (380, 696.8), (412, 697.7), (CX, 698.6)]
# the shelf: between the crease and the fender seam, the headlight, the hood's edge and the grille
# (the grooves and the lamps hide its upper edge), a step lower than the face
SHELF = (FSEAM[::-1] + [(160, 646), (276, 656)] + SHUT + [(340, 655), (CX, 655)] + CREASE[::-1])

# headlight: the dark edge round it (darkest pixel per column along the top and bottom, per row
# up the outer side; both sides agree)
HEADLIGHT = [(133.0, 591.0), (136.5, 588.2), (141, 586.7), (148, 586.0), (154, 586.3), (160, 587.3),
             (166, 588.4), (172, 589.8), (178, 591.1), (184, 592.5), (190, 594.2), (196, 596.1),
             (202, 598.1), (208, 600.1), (214, 602.1), (220, 604.3), (226, 607.0), (232, 609.6),
             (238, 612.4), (244, 615.6), (250, 619.2), (256, 623.1), (262, 627.2), (268, 631.6),
             (274, 636.8), (280, 642.3), (286, 648.3), (291, 653.8), (294.5, 658), (296.5, 661.5),
             (296.8, 664.5), (295.5, 666.8), (293, 668), (288.5, 667.6), (284, 667.2), (278, 666.9),
             (272, 666.6), (266, 666.2), (260, 665.9), (254, 665.5), (248, 665.1), (242, 664.7),
             (236, 664.2), (230, 663.8), (224, 663.3), (218, 662.7), (212, 662.1), (206, 661.6),
             (200, 661.0), (194, 660.2), (188, 659.6), (182, 658.9), (176, 658.0), (170, 657.1),
             (164, 656.1), (158, 654.8), (152, 653.2), (146, 651.2), (140, 648.6), (135.5, 645.2),
             (132.4, 640.5), (130.8, 634), (130.2, 625), (130.2, 615), (130.6, 605), (131.4, 597)]
# inside it: the low beam reflector and the projector (chrome rings round see-through eyes), the
# amber indicator; each kept 0.3 mm off the housing's edge and off each other (the photo's
# reflector touches the housing's bottom edge)
REFLECTOR = (179.0, 628.5, 26.5)
PROJECTOR = (227.0, 641.0, 18.0)
RING_W = 0.46 / S
AMBER = (259.5, 650.5, 12.0)
# the amber corner marker at the outer corner (orange inlay), straight sides, rounded corners
MARKER = [(134.6, 601.0), (146.5, 600.0), (153.0, 610.0), (149.0, 624.0), (135.6, 625.0)]

# grille: the outer edge of its dark seam (first dark pixel per row down the side, per column along
# the top and bottom; both sides agree)
GRILLE = [(CX, 616.8), (420, 616.9), (400, 617.1), (380, 617.3), (360, 617.5), (340, 617.8), (320, 618.1),
          (305, 618.4), (297, 618.8), (292.5, 619.6), (290, 621), (289, 623), (289, 625.5), (289.8, 628),
          (291.5, 630.5), (294, 633), (296.5, 635.5), (299, 638.3), (301.5, 640.8), (304, 643.2),
          (306.5, 645.5), (309, 647.8), (311.5, 650), (314, 652.3), (316.5, 655), (318.5, 658),
          (321, 660.5), (324, 662.8), (327.5, 665), (332, 667.3), (337, 669.2), (343, 671), (350, 672.8),
          (358, 674.6), (366, 676), (374, 677.3), (382, 678.3), (390, 679.3), (398, 680), (406, 680.8),
          (414, 681.6), (422, 682.4), (430, 683), (438, 683.4), (CX, 683.6)]
G_RIM = 0.40 / S                # chrome surround (0.4 to 0.5 mm on the car)
# four chrome bars (centre rows from column brightness profiles, both sides), printed 0.35 mm tall
# (0.27 on the car). The lowest two run 1 px higher on the left, where the grille narrows, to keep
# 0.3 mm of floor between them and the frame; the third runs 1 px lower in the middle, along the
# badge's bottom edge (a bar partly under the badge would leave a sliver of chrome)
G_BARS = [[(285, 631.5), (300, 631.5), (320, 632), (340, 632.5), (360, 633), (380, 633.5), (400, 634),
           (420, 634.5), (CX, 635)],
          [(290, 643), (320, 643), (340, 644.5), (360, 645), (380, 646), (400, 647), (420, 647.5),
           (CX, 648.3)],
          [(300, 653), (320, 653.2), (340, 654.8), (360, 656.8), (380, 658), (400, 659.5), (420, 661.3),
           (440, 662.4), (CX, 662.6)],
          [(320, 659.5), (340, 662.1), (350, 663.0), (360, 664.8), (380, 667.5), (400, 669.8), (420, 671.6),
           (440, 672.6), (CX, 672.8)]]
G_BAR_W = 0.35 / S
# the lowest bar meets the frame's lower corner at a shallow angle (the floor between them would
# taper over 1 mm): it ends square 0.3 mm off the frame instead, 1.4 mm short of the photo's
G_BAR4_END = 350.0
# Toyota emblem: a blank badge in its outline (the oval, drawn at its true height: the grille leans
# back, so the photo's oval is a little squashed), 0.3 below the bars
BADGE = (CX, 640.5, 27.5, 20.0)

# lower intake: the edge of the black opening (per row down the slanted side, per column along the
# top and bottom; both sides agree)
INTAKE = [(CX, 760.6), (420, 760.6), (380, 760.5), (340, 760.4), (300, 760.2), (285, 760.0), (274, 759.9),
          (270.2, 760.6), (269.8, 763), (269.5, 767), (268, 770.5), (265, 773.2), (262, 776.5),
          (259.5, 780.5), (257, 784.5), (254.8, 788), (253, 791), (251.8, 794), (252.2, 797), (254.5, 799.4),
          (258, 800.6), (265, 801.2), (280, 801.4), (300, 801.8), (330, 802.4), (360, 803.1), (400, 803.9),
          (CX, 804.3)]
# two chrome bars (centre rows), 0.4 mm tall; posts set back (x 322, 384 and the middle), 0.35 mm
# wide (0.2 on the car)
I_BARS = [[(240, 772.8), (270, 773), (280, 774), (300, 775), (340, 776), (400, 777), (CX, 777.2)],
          [(240, 785.6), (262, 786), (280, 787), (300, 788), (340, 789), (400, 790), (CX, 790.3)]]
I_BAR_W = 0.40 / S
I_POSTS = [322.0, 384.0, CX]
I_POST_W = 0.35 / S

# fog lamp: its dark edge (per column along the top and bottom, per row up the sides; both sides
# agree)
FOG = [(123.5, 748.6), (130, 749.7), (136, 750.9), (142, 752.2), (148, 752.9), (154, 753.5), (160, 754.3),
       (166, 755.2), (172, 755.6), (178, 756.4), (184, 756.7), (190, 757.2), (196, 757.7), (200.5, 758.8),
       (203, 761.5), (203.5, 765), (202, 770), (200, 775), (197.5, 780), (194.5, 784.5), (190.5, 787.4),
       (184, 788.2), (178, 787.9), (172, 787.4), (166, 786.9), (160, 786.3), (154, 785.6), (148, 784.6),
       (142, 783), (137, 780.5), (133.3, 777), (130.8, 773), (129.2, 770), (127.6, 766), (126.2, 762),
       (125.2, 758), (124.3, 754), (123.7, 751)]
FOG_RIM = 0.35 / S              # black bezel round the chrome lens
FOG_DOT = (164.5, 768.0, 5.5)   # the projector in the middle of the lens (a black dot)
# the pocket round the fog lamp, a step lower than the face: under the line that runs on from the
# lamp's top edge to the intake's top corner (darkest pixels, both sides), over the fold under the
# lamp that runs into the intake's bottom corner (steepest change); the lamp's top edge is followed
# 1 px inside the lamp, so no thin strip of pocket is left along it
POD = [(97, 745.8), (106, 746.6), (123.5, 749.6)] + [(x, y + 1.0) for x, y in FOG[1:14]] + \
      [(201, 760.2), (208, 756.5), (216, 754.6), (222, 754.3), (234, 754.6), (246, 755), (258, 755.4),
       (266, 757.5), (271, 762), (276, 768), (262, 795), (254, 800.2), (246, 800.6), (235, 799.8),
       (225, 798.6), (212, 796.8), (200, 794.4), (190, 792.4), (175, 791.4), (160, 790.8), (148, 790.2),
       (138, 789.2), (128, 788), (120, 785), (112, 779.5), (106, 772.5), (97, 765)]

LINES = {                           # name: (px line, how it ends)
    "hood-fender line": (HOOD_FENDER, "top"),
    "fender seam": (FSEAM, "edge"),
    "hood front edge": (SHUT, "inside"),
}


def bar_band(line, w):
    """A bar w px tall along a near-horizontal px line, from its left end to the mirrored right end."""
    full = line + flip(line)[1:]
    full = smooth_line(full)
    return stroke(full, w)


def tab_restore(tab, fillets, outline):
    """The keyring tab and its fillets outside the car's side (mm): the step voids and the fender
    seam's end cap run on past the side into the tab, so this puts it back to its full height.
    Its inner edge is the finished silhouette between the fillets' tangent points."""
    top, bottom = fillets
    q_top, q_bot = top[-3], bottom[-3]
    side = [p for p in outline if p[0] < -20 and q_bot[1] < p[1] < q_top[1]]
    side.sort(key=lambda p: p[1])
    return top[1:-2][::-1] + [top[0]] + tab[1:-1] + [bottom[0]] + bottom[1:-2] + side


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    y = BOT - hole_y
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(SIL, SIL[1:])
                  if y1 <= y <= y0)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height (Cupra review)

    # --- shapes ---------------------------------------------------------------------------------
    hl_l, hl_r = pair(HEADLIGHT)
    grille = sym(GRILLE)
    intake = sym(INTAKE)
    fog_l, fog_r = pair(FOG)
    fside_l, fside_r = pair(FENDER_SIDE)
    shelf_l, shelf_r = pair(SHELF)
    pod_l, pod_r = pair(POD)

    px_polys = [outline, hl_l, hl_r, grille, intake, fog_l, fog_r, fside_l, fside_r, shelf_l, shelf_r,
                pod_l, pod_r]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # grille: chrome surround round a black floor (2.0) with four chrome bars (3.2) running into the
    # surround (same part), cut round the blank badge
    g_in = tidy(untangle(offset(sm(grille), G_RIM)))
    g_clip = hull(offset(sm(grille), G_RIM - 1.5))
    g_bars = [clip_convex(bar_band(b, G_BAR_W), g_clip) for b in G_BARS]
    x4 = G_BAR4_END                  # the lowest bar ends square before it runs into the frame
    g_bars[3] = clip_half(clip_half(g_bars[3], (x4, 0), (x4, 1), (CX, 0)), (2 * CX - x4, 0), (2 * CX - x4, 1), (CX, 0))
    badge = ellipse(*BADGE, n=96)

    # lower intake: black floor 2.2, chrome bars (3.0) and posts set back (2.6), both running on
    # 1.5 px under the body round the opening
    i_clip = hull(offset(sm(intake), -1.5))
    i_bars = [clip_convex(bar_band(b, I_BAR_W), i_clip) for b in I_BARS]
    posts = [box(x - I_POST_W / 2, 740, x + I_POST_W / 2, 815, 0.01) for x in I_POSTS]
    posts += [flip(p) for p in posts[:-1]]
    i_posts = [clip_convex(p, i_clip) for p in posts]

    # --- lamps ------------------------------------------------------------------------------------
    rings = [circ(*REFLECTOR, n=96), circ(*PROJECTOR, n=96)]
    eyes = [circ(REFLECTOR[0], REFLECTOR[1], REFLECTOR[2] - RING_W, 96),
            circ(PROJECTOR[0], PROJECTOR[1], PROJECTOR[2] - RING_W, 96)]
    amber = [circ(*AMBER, n=72), rounded(MARKER, 3.0, 6)]
    fog_lens = [tidy(untangle(offset(sm(f), FOG_RIM))) for f in (fog_l, fog_r)]
    fog_dot = [circ(*FOG_DOT, n=48), flip(circ(*FOG_DOT, n=48))]

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through --------
    grooves, gaps, caps = [], [], []
    for name, (line, end) in LINES.items():
        for ln in (smooth_line(line), smooth_line(flip(line)[::-1])):
            if end == "top":                 # leaves through the straight top edge
                g = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50))
                c = [clip_half(stroke(ln), (0, TOP + CAP_IN), (1, TOP + CAP_IN), (CX, TOP - 50))]
            elif end == "edge":
                g, c = groove(ln, outline_px)
            else:
                g, c = stroke(ln), []
            grooves.append((name, mm(g), []))
            gaps.append((name, mm(stroke(ln)), []))
            caps += [mm(q) for q in c]
    tow = box(*TOW)
    ring = (mm(offset(tow, -GROOVE_W / 2)), [mm(offset(tow, GROOVE_W / 2))])
    grooves.append(("tow hook cover", *ring))
    gaps.append(("tow hook cover", *ring))

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included, level with the body's top
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body: 3.4; the fender's side, the shelf under the lamps and grille and the fog lamp
        # pockets 3.2
        layer("Body", "body_silver", BASE_TOP, 3.4, outline),
        *[layer("Fender side", "void", 3.2, 4.0, q) for q in (fside_l, fside_r)],
        *[layer("Bumper shelf", "void", 3.2, 4.0, q) for q in (shelf_l, shelf_r)],
        *[layer("Fog lamp pocket", "void", 3.2, 4.0, q) for q in (pod_l, pod_r)],
        # panel lines before every part they run into, so each part fills its own shape again
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g, holes=h) for n, g, h in grooves],
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g, holes=h) for n, g, h in gaps],
        # headlights: black housing 2.8, chrome rings 3.0 round see-through eyes, orange 3.0
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *[layer("Reflector ring", "headlight_chrome", BASE_TOP, 3.0, q) for r in rings for q in both(r)],
        *[layer("Amber", "orange", BASE_TOP, 3.0, q) for a in amber for q in both(a)],
        *[layer("Headlight eye", "void", 0, 4.0, q) for e in eyes for q in both(e)],
        # grille: black floor 2.0, chrome bars 3.2, blank badge 2.9, chrome surround 3.6
        *sunk("Grille", 2.0, grille),
        *[layer("Grille bar", "chrome", BASE_TOP, 3.2, mm(b)) for b in g_bars],
        *sunk("Badge", 2.9, mm(badge)),
        layer("Grille surround", "chrome", BASE_TOP, 3.6, grille, holes=[mm(g_in)]),
        # lower intake: black floor 2.2, chrome posts 2.6 and bars 3.0
        *sunk("Lower intake", 2.2, intake),
        *[layer("Intake post", "chrome", BASE_TOP, 2.6, mm(p)) for p in i_posts],
        *[layer("Intake bar", "chrome", BASE_TOP, 3.0, mm(b)) for b in i_bars],
        # fog lamps: black bezel 2.8 round a chrome lens (3.0) with the projector as a black dot
        *sunk("Fog lamp L", 2.8, fog_l),
        *sunk("Fog lamp R", 2.8, fog_r),
        *[layer("Fog lamp lens", "fog_chrome", BASE_TOP, 3.0, mm(f), holes=[mm(d)])
          for f, d in zip(fog_lens, fog_dot)],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_silver": [0.6, 0.6, 0.6],
              "chrome": [0.957, 0.957, 0.957], "orange": [0.867, 0.486, 0.059],
              # the headlight rings and the fog lamp lenses are chrome too, but their own parts, so
              # the owner can give them another filament
              "headlight_chrome": [0.957, 0.957, 0.957], "fog_chrome": [0.957, 0.957, 0.957]}
    layers = finish(layers)
    # the step voids and the fender seam's end caps run on past the side into the tab: put the tab
    # back outside the finished silhouette
    restore = tab_restore(tab, tab_fillets, layers[0]["outline"])
    layers.append(layer("Keyring tab (restored)", "black", 0, tab_top, restore, holes=[tab_hole]))
    for l in layers:                 # small round inlays keep their curves
        if l["name"] in ("Reflector ring", "Amber", "Headlight eye", "Badge", "Badge (space)"):
            l["tol"] = 0.002
    return {"name": "toyota_camry_2006", "colors": colors, "layers": layers}
