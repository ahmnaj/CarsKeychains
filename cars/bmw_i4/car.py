"""BMW i4 (G26, M50) front, body color blue.

Traced from the owner's straight-on studio photo (reference/bmw_i4_front.webp, 895x1120 px).
Coordinates below are photo pixels: the silhouette from a scan of each row against the grey wall
(the car is symmetric about x=446.75 px and 775.5 px wide, 59 to 834.5, scaled to a 62.5 mm face,
so a pixel is 0.081 mm), seams from the darkest pixel per row or column on a local-contrast image,
creases from the steepest brightness change (both sides of the car agree to a pixel), and the
outlines of the black parts, the light guides, the kidney rims and the grille pattern from
thresholded and zoomed crops. The keychain runs from the hood (cut 3.5 mm above the headlights)
down to the bottom of the bumper; mirrors, wheels and the windscreen are left off.

Painted parts are blue (3.4), level with the keyring tab. Panel lines are 0.40 mm grooves: the
hood shut line across above the kidneys from headlight to headlight, the hood-fender lines from
the top edge down into each headlight's top, the fender-bumper seams from each headlight's outer
top corner out to the side, and the tow hook cover on the left side of the
bumper (the right side has none). Height steps (0.2 mm) instead of grooves for the hard edges
inside one part: the hood's two creases (the hood's sides 3.2, the centre 3.4) and the crease
round each side intake (the intake's surround 3.2). The panel lines go in before the parts they
run into, so a groove cuts only the body and stops at the edge of a headlight.

Black parts: the headlights (two white LED light guides in their bent shapes, silver projector
modules inside them), the kidney grille (silver rims 3.6; inside them the closed grille panel at
3.0 and 2.8 with its staggered pattern of small recessed rectangular flaps, and below it slats with the
silver dashes), the bridge between the kidneys (3.2), the lower intake behind them with its slats,
and the side intakes with their slats and the air curtain slot (open down to the backing). The
BMW roundel is a blank badge, 0.3 mm below the nose, for the owner's own logo; the M badge on the
grille is left off. Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 446.75, 829.5         # symmetry axis and lowest point (bottom of the bumper) (px)
S = 62.5 / 775.5                # mm per photo pixel (fenders 59 to 834.5 px)
TOP = 522.0                     # where the hood is cut off (px)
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


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre: the bumper's bottom edge
# (the bright lip edge, which rolls under), the corner above the tyre, the fender's side and its top
# curve up to the cut
SIL = [(CX, 829.5), (420, 829.5), (380, 829.5), (352, 829), (328, 828.5), (304, 827), (290, 825.5),
       (280, 824), (270, 823.2), (260, 823.2), (240, 824), (220, 825), (200, 825.7), (180, 826.7),
       (160, 827.5), (140, 827.5), (120, 826), (110, 824.5), (100, 823), (88, 821.5), (78, 819.5),
       (72, 815), (67, 808), (63.5, 800), (61, 790), (60, 780), (60, 760), (60, 740), (59.5, 720),
       (60, 700), (59.5, 680), (59, 660), (59, 640), (59.5, 625), (60, 612), (61, 600), (62, 590),
       (63.5, 582), (65, 576), (66.5, 570), (68.5, 564), (71.5, 559), (75, 555), (78, 552), (81, 548),
       (84, 544), (87, 540), (90, 536), (93, 532), (96, 528), (99.5, 524), (101.5, TOP), (CX, TOP)]

# hood shut line (darkest pixels): from inside the headlight's top edge across above the roundel
HOOD = [(200, 598.5), (207, 595.5), (215, 592.6), (230, 589.4), (240, 588.3), (260, 586.2), (280, 584.2),
        (300, 582.2), (320, 580.8), (340, 580), (360, 579.9), (380, 579.3), (400, 579.1), (CX, 579.1)]
HOOD_LINE = HOOD + flip(HOOD)[1:]
# hood-fender line: from above the cut down into the headlight's top edge
HOOD_FENDER = [(119.6, 512), (118.7, 519), (117.5, 527), (116.4, 535), (116.5, 543), (117, 551),
               (118, 559), (119, 565), (121, 572), (122.5, 576)]
# the hood's crease (steepest brightness change, both sides agree): the sides of the hood are a step
# lower than its centre; it runs down into the shut line
CREASE = [(289, 512), (290, 522), (293, 528), (296, 534), (300, 540), (304, 548), (308, 556), (312, 564),
          (316, 572), (318.5, 580.5)]

# headlight: outer edge of the dark housing; the inner tip points at the kidney
HEADLIGHT = [(78, 576), (83, 570), (88, 566), (95, 565), (105, 565), (115, 567), (121, 569), (140, 574),
             (160, 580), (180, 585.5), (200, 591), (220, 597), (240, 603.5), (260, 610.5), (275, 615.5),
             (292, 619.5), (282, 622.5), (272, 627), (265, 632), (258, 637), (250, 641), (240, 643.5),
             (228, 644), (200, 641.5), (180, 639.5), (160, 637), (140, 634.5), (120, 632.5), (110, 631),
             (102, 628), (96, 624.5), (91, 620), (87, 615), (84, 609), (81, 601), (79, 592), (78, 584)]
# LED light guides (centre lines of the bright pixels, 6.5 px wide): the outer one down the lamp's
# outer side and along its bottom, turning up at the end; the inner one hooked at the top
DRL_W = 6.5
DRL1 = [(94, 576), (94, 590), (94.5, 600), (95.5, 607), (97.5, 613), (101, 617.5), (106, 620.5), (113, 622),
        (125, 623), (137, 623.3), (144, 622), (150, 619), (156, 616)]
DRL2 = [(171, 595), (165.5, 597.5), (162.8, 602), (162, 609), (162.5, 616), (164.5, 624), (168, 629),
        (175, 631.5), (190, 632.3), (205, 632), (214, 630.5), (221, 628), (227, 626.5)]
# projector modules inside each light guide (silver, 0.35 mm clear of it)
PROJ1 = [(102, 582), (147, 587), (149, 608), (140, 613.5), (103, 612)]
PROJ2 = [(172.5, 603.5), (220, 607), (222.5, 619), (213, 622.5), (174, 622.5), (170.5, 618)]

# BMW roundel on the nose (a blank badge for the owner's logo)
BADGE = (CX, 603.0, 17.0)

# kidney rim: the bright line round the left kidney (brightest pixel per row and column)
RIM = [(294.2, 690), (294.1, 670), (294.3, 657), (295, 649), (296.3, 640), (298.5, 631), (302, 623.5),
       (306.5, 618), (312, 614), (320, 611.5), (330, 610.7), (345, 610.1), (370, 610), (390, 610.6),
       (400, 611.9), (410, 615.5), (418, 620.5), (424, 627), (428, 634), (430.5, 641), (434.5, 649),
       (437.2, 657), (438.3, 665), (439, 680), (439, 720), (438.4, 735), (437.3, 745), (435.5, 753),
       (433, 761), (430, 769), (427, 776), (423.5, 784), (419, 792), (413, 798), (405, 800.8),
       (390, 801.1), (370, 800.4), (355, 799.3), (345, 797.5), (335, 793.5), (325, 786), (317, 777),
       (310.2, 769), (304.7, 761), (300.4, 753), (297.8, 745), (296.4, 737), (295.6, 725), (294.8, 710)]
RIM_OUT, RIM_IN, PANEL_IN = 5.0, 2.5, 8.0  # frame edge outside the rim, rim's inner edge, panel edge (px)
PANEL_FOLD, PANEL_END = 663.0, 731.0       # the closed panel's fold line and its bottom edge
# the panel's flaps: a staggered grid (centres of the marks, measured row by row)
FLAP_ROWS = [(626.0, 0), (640.4, 1), (655.4, 0), (673.8, 1), (690.5, 0), (707.5, 1), (724.0, 0)]
FLAP_X = ([307.5, 337.0, 366.6, 396.1, 425.6], [322.0, 352.0, 381.6, 411.4])
FLAP = (13.5, 5.0)                         # plain rectangles, length x height (px)
# below the panel: slats with silver dashes
DASHES = [(740.0, [308.0, 331.0, 358.3, 386.7, 415.0]), (757.0, [316.5, 344.5, 372.8, 401.5, 426.0]),
          (772.0, [330.3, 358.3, 387.0, 415.3]), (786.0, [343.5, 373.0, 401.5])]
DASH = (13.0, 5.0)
SLAT_H = 4.0
# between the kidneys: the bridge (its top is the bottom of the blue V under the roundel)
BRIDGE = [(CX - 14, 639), (CX + 14, 639), (CX + 14, 806), (CX - 14, 806)]

# crease round the side intake (steepest brightness change along its top, the bright edge line down
# its inner side, where the lower intake begins)
C1_TOP = [(85, 664), (95, 663.5), (105, 664), (115, 666), (125, 667.5), (135, 669), (145, 671), (155, 673),
          (165, 674.5), (175, 676), (185, 678), (195, 679.5), (205, 681), (210, 684)]
C1_SIDE = [(213.5, 690), (216, 697), (220, 705), (225, 712), (228.5, 718), (231.5, 724), (233, 730),
           (234.5, 742), (237.5, 748), (240, 754), (242.5, 760), (245.5, 766), (248.5, 772), (252, 778),
           (255.5, 784), (258.5, 790), (262.5, 796)]
# lower intake behind the kidneys: its top edge from the crease to the kidney, the crease down its
# outer side, its bottom edge (over the bumper lip)
LOW_TOP = [(291, 735.5), (286, 735), (280, 734), (274, 733), (268, 732), (262, 731), (256, 730), (250, 729),
           (244, 728.5), (238, 727.5), (233.5, 727.5)]
LOW_BOT = [(266, 797.3), (270, 797.8), (274, 800), (278, 801.3), (282, 803), (286, 804.5), (290, 806),
           (298, 807), (315, 808.5), (330, 810), (360, 811), (400, 811), (CX, 811)]
LOW_SLATS = [[(252, 759), (306, 765.5)], [(265, 783), (327, 791.5)]]

# side intake: the black opening with the air curtain slot at its outer end
SIDE = [(78.5, 676), (80, 673), (84, 671.5), (92, 671.5), (98, 672.5), (103, 675), (110, 678.5), (120, 682),
        (130, 686), (140, 690), (150, 694), (160, 698.5), (170, 702.5), (176, 705.5), (181, 708.5),
        (185.5, 712), (190, 716.5), (194, 721.5), (197, 727.5), (199.5, 734), (201.5, 742), (203.5, 750),
        (205.5, 758), (207.5, 766), (209, 773), (210, 779), (209.5, 784), (207, 788), (202, 790), (190, 791),
        (170, 793), (150, 795), (130, 796.5), (110, 797), (95, 796.5), (87, 794.5), (82, 791), (79.5, 786),
        (78.5, 775)]
CURTAIN_X = 103.0                          # the air curtain's frame is the intake left of this
CURTAIN = (85, 681.5, 97, 790, 3)          # the slot (open down to the backing)
SIDE_SLATS = [[(101, 697), (125, 699.3), (150, 701.8), (156, 702.4)],
              [(101, 707.5), (105, 711), (109, 716), (115, 722), (121, 725.5), (130, 727.8), (150, 730),
               (175, 732.8), (200, 735.6)],
              [(101, 751), (130, 753.6), (160, 756.3), (190, 758.8), (206, 760.2)],
              [(101, 773), (130, 775.6), (160, 778.4), (190, 780.6), (209, 782)]]
SLAT_W = 5.0

# tow hook cover (left side only): the seam round it
TOW = [(240, 688.6), (250, 689), (262, 690), (270, 691), (274, 693), (276, 697), (276.5, 705), (276.5, 715),
       (275.5, 719.5), (272, 721.5), (262, 721), (252, 719.5), (248, 717.5), (245.5, 713), (242.5, 705),
       (240, 697), (238.7, 692), (238.9, 689.8)]

# fender-bumper seam: from the headlight's outer top corner down and out to the side (darkest pixels,
# both sides agree)
FENDER_SEAM = [(83, 573), (79, 574.3), (77, 575.1), (75, 576), (73, 577.2), (71, 579), (69, 580.2),
               (67, 581.8), (65, 583.2), (63, 585), (60, 587.5), (57, 590)]

LINES = {                           # name: (px line, how it ends)
    "hood line": (HOOD_LINE, "lamps"),
    "hood-fender line": (HOOD_FENDER, "top"),
    "fender seam": (FENDER_SEAM, "edge"),
}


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


def spec():
    outline = sym(SIL)

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, tab_fillets = keyring_tab_ref((59.0 - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height

    hl_l, hl_r = pair(HEADLIGHT)
    low_px = sym([(CX, 740), (298, 740)] + LOW_TOP + C1_SIDE[C1_SIDE.index((233, 730)):] + LOW_BOT)
    low_s = smooth_path(low_px, vertex_tangents([low_px]))
    low = mm(low_s)
    # the step round each side intake: inside the crease, down to the ledge under the intake (the
    # crease's lower part reaches 2 px into the lower intake so the two do not share an edge)
    lower = [(x + 2, y) if y >= 727 else (x, y) for x, y in C1_SIDE]
    flank_l, flank_r = pair([(79.5, 664.5)] + C1_TOP + lower +
                            [(240, 792), (212, 788), (205, 784), (190, 786), (150, 790), (110, 792),
                             (92, 790), (84, 786), (82, 780), (82, 676), (79.5, 671)])
    # the hood's sides: between the hood-fender line, the crease, the shut line and the headlight
    i = HOOD.index
    hood_side_l, hood_side_r = pair([(119.6, 505), (289, 505)] + CREASE[1:] +
                                    HOOD[i((300, 582.2))::-1] +
                                    [(180, 592), (160, 587), (140, 581), (125, 577)] + HOOD_FENDER[::-1][:-1])

    # --- kidneys: the rim and the parts inside it, all from the traced rim line ----------------------
    rim = smooth_path(RIM, vertex_tangents([RIM]))
    kid_out, kid_in = offset(rim, -RIM_OUT), offset(rim, RIM_IN)
    panel = offset(rim, PANEL_IN)
    panel_top = clip_convex(panel, band(500, PANEL_FOLD + 0.5))
    panel_mid = clip_convex(panel, band(PANEL_FOLD - 0.5, PANEL_END))
    flaps_top, flaps_mid = [], []
    keep_top = clip_convex(offset(panel, MIN_W), band(500, PANEL_FOLD - MIN_W))
    keep_mid = clip_convex(offset(panel, MIN_W), band(PANEL_FOLD + MIN_W, PANEL_END - MIN_W))
    for y, k in FLAP_ROWS:
        for x in FLAP_X[k]:
            f = rect(x, y, *FLAP)
            region = keep_top if y < PANEL_FOLD else keep_mid
            c = clip_convex(f, region)
            if c and area(c) > 0.5 * area(f):
                (flaps_top if y < PANEL_FOLD else flaps_mid).append(c)
    slats = [clip_convex(band(y - SLAT_H / 2, y + SLAT_H / 2), offset(rim, -1)) for y, _ in DASHES]
    dash_keep = offset(rim, RIM_IN + MIN_W)
    dashes = []
    for y, xs in DASHES:
        for x in xs:
            d = box(x - DASH[0] / 2, y - DASH[1] / 2, x + DASH[0] / 2, y + DASH[1] / 2, 2.0)
            c = clip_convex(d, dash_keep)
            if c and area(c) > 0.6 * area(d):
                dashes.append(c)

    # --- side intake ------------------------------------------------------------------------------
    side = smooth_path(SIDE, vertex_tangents([SIDE]))
    frame = clip_convex(side, band(600, 820, 0, CURTAIN_X))
    # slats run on to the blue edge of their opening (1.5 px into it, so they share no edge with it);
    # the top slat of the side intake fades into the intake's top edge and stays as traced
    side_in = inset(hull(side), MIN_W)
    side_out = hull(offset(side, -1.5))
    side_slats = [clip_convex(stroke(smooth_line(SIDE_SLATS[0]), SLAT_W), side_in)]
    side_slats += [clip_convex(stroke(extend(smooth_line(s), 0, 15), SLAT_W), side_out) for s in SIDE_SLATS[1:]]
    low_out = offset(low_s, -1.5)
    low_slats = [clip_convex(low_out, stroke(extend(s, 20), SLAT_W)) for s in LOW_SLATS]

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
    seam_caps = []
    for p in (FENDER_SEAM, flip(FENDER_SEAM)):           # off the side
        g, cs = groove(smooth_line(p), outline_px)
        assert len(cs) == 1
        grooves.append(("fender seam", mm(g)))
        gaps_v.append(("fender seam", mm(g)))
        seam_caps += [mm(c) for c in cs]
    caps += seam_caps
    # the seam's end cap runs off the side into the keyring tab's top fillet: put the fillet back
    # outside the car's side (the same side segment the groove is trimmed on)
    a, b = mm([(63.5, 582), (62, 590)])
    keep = mm([(30, 586)])[0]
    top_fillet = max(tab_fillets, key=lambda f: max(q[1] for q in f))
    tab_patch = [clip_half(top_fillet, a, b, keep)]
    tow = smooth_path(TOW, vertex_tangents([TOW]))
    tow_out, tow_in = ring(tow, GROOVE_W)

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4; the hood's sides and the side intakes' surrounds a step lower (3.2)
        layer("Body", "body_blue", BASE_TOP, 3.4, outline),
        *[layer("Hood side", "void", 3.2, 4.0, p) for p in (hood_side_l, hood_side_r)],
        *[layer("Side intake surround", "void", 3.2, 4.0, p) for p in (flank_l, flank_r)],
        # panel lines before every part they run into: each part fills its own shape again, so a
        # groove cuts only the body it belongs to (the owner's rule)
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g) for n, g in grooves],
        layer("Panel line tow hook cover", "black", 0, 2.5, mm(tow_out), holes=[mm(tow_in)]),
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g) for n, g in gaps_v],
        layer("Panel line tow hook cover (gap)", "void", 2.5, 4.0, mm(tow_out), holes=[mm(tow_in)]),
        *[layer("Keyring tab (seam end)", "black", 0, tab_top, f) for f in tab_patch],
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        # grille: the lower intake and the kidneys 2.4, the bridge between the kidneys 3.2
        *sunk("Lower intake", 2.4, low),
        *[q for p in both(kid_out) for q in sunk("Kidney", 2.4, p)],
        *sunk("Kidney bridge", 3.2, mm(BRIDGE)),
        *[layer("Kidney inside", "void", 2.4, 4.0, p) for p in both(kid_in)],
        # the closed panel: 3.0 above its fold, 2.8 below, flaps recessed 0.4
        *[layer("Grille panel", "black", 0, 2.8, p) for p in both(panel_mid)],
        *[layer("Grille panel top", "black", 0, 3.0, p) for p in both(panel_top)],
        *[layer("Grille flap", "void", 2.6, 4.0, p) for f in flaps_top for p in both(f)],
        *[layer("Grille flap", "void", 2.4, 4.0, p) for f in flaps_mid for p in both(f)],
        *[layer("Grille slat", "black", 0, 2.8, p) for s in slats for p in both(s)],
        *[layer("Lower intake slat", "black", 0, 2.8, p) for s in low_slats for p in both(s)],
        # side intakes 2.4: slats 2.8, the air curtain's frame 3.0 with its slot open to the backing
        *[q for p in both(side) for q in sunk("Side intake", 2.4, p)],
        *[layer("Air curtain frame", "black", 0, 3.0, p) for p in both(frame)],
        *[layer("Air curtain", "void", BASE_TOP, 4.0, p) for p in both(box(*CURTAIN))],
        *[layer("Side intake slat", "black", 0, 2.8, p) for s in side_slats for p in both(s)],
        # blank badge for the roundel, 0.3 below the nose
        *sunk("Badge", 3.1, mm(circ(*BADGE, 72))),
        # kidney rims: silver, the most proud part (3.6); dashes silver 3.0 on the slats
        *[layer("Kidney rim", "silver", BASE_TOP, 3.6, o, holes=[h])
          for o, h in zip(both(kid_out), both(kid_in))],
        *[layer("Grille dash", "silver", BASE_TOP, 3.0, p) for d in dashes for p in both(d)],
        # headlight inlays: light guides white 3.0, projectors silver (flush with the housing)
        *[layer("Projector", "silver", 2.2, 2.8, q) for p in (PROJ1, PROJ2) for q in both(rounded(p, 2))],
        *[layer("Light guide", "white", 2.2, 3.0, q) for p in (DRL1, DRL2)
          for q in both(stroke(smooth_line(p), DRL_W))],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_blue": [0.1, 0.27, 0.68],
              "white": [0.961, 0.961, 0.961], "silver": [0.6, 0.6, 0.6]}
    for l in layers:                 # the small inlays keep their shapes
        if l["name"] in ("Light guide", "Projector", "Grille dash", "Grille flap", "Kidney rim"):
            l["tol"] = 0.002
    return {"name": "bmw_i4", "colors": colors, "layers": finish(layers)}
