"""Kaiyi X3 EV (Cowin X3 EV) front, body color white.

Traced from the owner's straight-on studio photo (reference/kaiyi_x3_ev_front.jpg, 1856x2304 px).
Coordinates below are photo pixels: the silhouette comes from a scan against the grey background
(the white paint is only a little brighter than it, so the edge is where the smoothed brightness
leaves the background level), lines from the darkest pixel per row or column of each seam,
steps from the steepest brightness change, details from zoomed grids and brightness profiles.
The car is symmetric about x=927.5 px and 1568 px wide (the black wheel-arch cladding included),
scaled to a 62.5 mm face, so a pixel is 0.040 mm. The keychain runs from the hood (cut just above
the headlights' top tips, where the hood-fender lines leave the windscreen corner) down to the
bottom of the lower bumper; mirrors, wheels, the windscreen and the tyres that show beside the
lower bumper are left off.

Painted parts are white (3.4). Panel lines are 0.40 mm grooves: the hood shut line, which runs
across above the grille and the headlights and turns up at each headlight's top tip into the
hood-fender line; the fender-bumper seam from the headlight's outer side down into the arch
cladding; and the seam under the grille's chrome strip from one headlight's lower inner corner
to the other. The cove round each fog lamp housing is a 0.2 mm step (3.2). The unpainted lower
bumper and the arch cladding are dark grey (3.0), with the blue trim loop standing on it (3.6),
a blank plate recess (0.2 deep), the lower grille (two rows of openings, see-through in the
middle between 0.6 mm bars, closed recesses towards the ends) and the silver skid plate (3.6,
its centre panel a step lower).

Black parts: the headlights (silver upper lens band and reflector, blue ring under the
see-through projector), the grille (frame and two slats with the blue bars on them, gaps between,
the bottom gap with a row of honeycomb cells filled low as on the owner's last two cars), the
blank badge (0.3 below the slats), the slot across the bumper and the fog lamp housings with their
silver C-shaped light guides. Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, SURFACE, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 927.5, 1668.0         # symmetry axis and lowest point (bottom of the lower bumper) (px)
S = 62.5 / 1568.0               # mm per photo pixel (143.5 to 1711.5 px)
TOP = 905.0                     # where the hood is cut off (px)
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

# silhouette from the bottom centre round the left side to the top centre: the lower bumper's
# bottom edge (it rises in front of the tyre), its outer corner, the arch cladding (the outermost
# edge from y 1111 down) and the fender up to the cut
SIL = [(CX, BOT), (700, 1667.8), (560, 1667.5), (470, 1665), (400, 1663), (360, 1661), (345, 1657),
       (330, 1647), (310, 1641.5), (250, 1640.5), (205, 1640), (199, 1636), (197, 1622), (190, 1608),
       (182, 1592), (175, 1575), (169, 1555), (165, 1535), (162, 1515), (158, 1504), (150, 1498),
       (145.5, 1490), (144, 1450), (143.5, 1400), (143.5, 1300), (143.5, 1250), (144, 1200), (146, 1170),
       (148, 1145), (151, 1130), (155, 1120), (160, 1114), (163, 1111), (166, 1095), (171, 1079),
       (176, 1063), (181, 1047), (188, 1031), (194, 1015), (206, 999), (217, 983), (226, 967), (227, 955),
       (227, 945), (233, 935), (245, 925), (252, 915), (257.5, TOP), (CX, TOP)]

# hood shut line (darkest pixels; it is the top edge of the white strip over the grille and the
# headlights) and, from the headlight's top tip, the hood-fender line up to the cut
HOOD = [(270.5, 890), (269.5, 900), (269.5, 912), (270.5, 925), (273, 935), (280, 942), (290, 949),
        (300, 953), (320, 961.5), (340, 967.5), (360, 974), (400, 986), (440, 996.5), (480, 1006.5),
        (520, 1013), (560, 1017), (600, 1018.5), (650, 1020), (750, 1022), (850, 1023), (CX, 1024)]
# fender-bumper seam: from the headlight's outer side down into the arch cladding
FSEAM = [(224, 1050), (220, 1062), (213, 1072), (208, 1081), (204, 1093), (200, 1103), (195, 1111),
         (191, 1119), (185, 1127), (180, 1135), (176, 1143), (173, 1151), (169, 1159), (166, 1167),
         (163, 1175), (160, 1183), (157, 1191), (152, 1203)]
# seam under the grille's chrome strip, from the headlight's lower inner corner to the centre
GSEAM = [(548, 1184), (560, 1186.5), (580, 1189), (600, 1191.5), (620, 1194), (640, 1197),
         (680, 1203), (720, 1208.5), (760, 1213), (800, 1218.5), (840, 1223), (880, 1227), (CX, 1229)]

# headlight: outer edge of the lamp (lens and black border). Its top runs under the white strip
# below the hood line to a tip where the hood line turns up; its inner end meets the grille.
HEADLIGHT = [(247, 951), (256, 941), (263, 935), (270, 941), (280, 957), (290, 967), (320, 981.5),
             (360, 996), (400, 1011.5), (440, 1027), (480, 1042), (495, 1047), (512, 1061), (527, 1072),
             (534, 1093), (541, 1109), (548, 1125), (556, 1141), (561, 1157), (564, 1173), (564, 1183),
             (556, 1187), (540, 1182), (520, 1178), (500, 1174), (480, 1170), (460, 1166), (440, 1162),
             (420, 1158), (400, 1153), (380, 1149), (360, 1144.5), (340, 1144.5), (330, 1147.5),
             (320, 1148), (300, 1141), (280, 1134), (260, 1124), (245, 1115), (233, 1105), (226, 1095),
             (224, 1085), (222, 1075), (221, 1065), (220, 1055), (221, 1045), (223, 1035), (224, 1025),
             (226, 1015), (229, 1005), (232, 995), (235, 985), (238, 975), (241, 965)]
# the upper lens band (light, over chrome): from the top edge, 0.3 mm in, down to the bright trim
# line that crosses the lamp from the tip to the reflector
BROW = [(272, 958), (280, 965), (290, 975), (320, 989.5), (360, 1004), (400, 1019.5), (440, 1035),
        (480, 1050), (494, 1056), (499, 1066), (494, 1082), (486, 1088), (480, 1080), (470, 1074),
        (460, 1068), (450, 1063), (440, 1059), (420, 1051), (400, 1043), (380, 1036), (360, 1029),
        (340, 1021), (320, 1014), (300, 1005), (290, 1000), (280, 992), (272, 982), (266, 968)]
REFLECTOR = [(455, 1095), (475, 1092), (488, 1096), (497, 1110), (500, 1124), (480, 1128), (458, 1126),
             (452, 1112)]
EYE = (303.4, 1058.8)            # projector: see-through lens, blue ring round its lower part
EYE_R, RING_R0, RING_R1 = 28.0, 36.0, 44.0
RING_A = (12.0, 190.0)          # the blue ring shows from just below the right round to the left

# grille: outer edge of the black opening; its top-left corner meets the headlight, then a white
# wedge of bumper runs up between them
GRILLE = [(CX, 1062), (850, 1061.5), (750, 1061), (650, 1059), (600, 1057), (560, 1055.5), (520, 1052),
          (495, 1047), (512, 1061), (527, 1072), (544, 1077), (563, 1085), (581, 1093), (593, 1101),
          (596, 1109), (599, 1117), (601, 1125), (604, 1133), (607, 1141), (609, 1149), (612, 1157),
          (615, 1165), (618, 1173), (622, 1179), (630, 1183.5), (640, 1185), (680, 1191), (720, 1197),
          (760, 1202.5), (800, 1206.5), (840, 1211), (880, 1215), (CX, 1217.5)]
G_RIM = 12.0                    # frame round the grille (0.48 mm)
# the two grey slats (top and bottom edges) and the gaps between them, where the mesh shows; the
# blue bars stand in front of the mesh just under each slat
SLAT1_TOP = [(450, 1081), (640, 1081), (CX, 1080)]
SLAT1_BOT = [(450, 1099), (640, 1100), (655, 1100.5), (662, 1106), (CX, 1106)]   # into bar 1
SLAT2_TOP = [(450, 1131), (640, 1132), (760, 1130), (CX, 1128)]
SLAT2_BOT = [(450, 1150), (640, 1151), (672, 1152), (680, 1160), (CX, 1160)]   # into bar 2
BAR1 = [(662, 1102.5), (668, 1099.5), (674, 1099), (698, 1101), (734, 1103), (852, 1104), (852, 1114),
        (734, 1113), (698, 1109.5), (674, 1106.5), (667, 1105.5)]
BAR2 = [(680, 1157.5), (686, 1154.5), (698, 1154), (734, 1156), (782, 1158), (852, 1159), (852, 1168),
        (782, 1167), (734, 1166), (698, 1163.5), (686, 1161.5)]
BAR1_BOT = sorted(BAR1[6:] + [BAR1[0]])
BAR2_BOT = sorted(BAR2[6:] + [BAR2[0]])
# honeycomb in the gaps: one row of flat cells per gap (the real mesh, two staggered rows of cells
# 0.5 mm tall, is too fine to print), filled low
CELL_PITCH, CELL_W, CELL_H, CELL_TIP = 36.0, 26.0, 12.0, 5.0
BADGE = (CX, 1139.5, 90.0, 67.5)  # emblem: blank badge in its oval outline
# chrome strip under the grille, between its bottom edge and the seam
STRIP_X0 = 626.0

# slot across the bumper under the grille
SLOT = [(CX, 1274), (800, 1273), (700, 1271), (670, 1269.5), (658, 1270), (650, 1272.5), (660, 1276.5),
        (690, 1282.5), (750, 1286), (800, 1288), (CX, 1290)]

# fog lamp housing (black) and its C-shaped light guide (silver)
HOUSING = [(280, 1288), (300, 1287), (320, 1288), (330, 1289.5), (337, 1292), (341, 1296), (341, 1302),
           (337, 1312), (332, 1324), (326, 1336), (321, 1348), (316, 1360), (311, 1372), (306, 1384),
           (301, 1396), (296, 1408), (291, 1420), (286, 1432), (280, 1444), (274, 1458), (268, 1472),
           (262, 1480), (252, 1486), (237, 1491), (222, 1493.5), (213, 1494), (209.5, 1488), (209.5, 1474),
           (211, 1462), (210.5, 1450), (212.5, 1438), (214.5, 1426), (216.5, 1414), (218.5, 1402), (220.5, 1390),
           (223.5, 1378), (226.5, 1366), (229.5, 1354), (232.5, 1342), (235.5, 1330), (239.5, 1318), (247, 1309),
           (253, 1301), (260, 1296), (270, 1291)]
DRL = [(296, 1358), (298, 1350), (300, 1335), (299, 1324), (294, 1318), (282, 1315), (268, 1316),
       (259, 1321), (253, 1330), (249, 1345), (244, 1365), (240, 1385), (237, 1405), (235, 1425),
       (234, 1445), (235, 1456), (240, 1460), (246, 1456), (251, 1447), (255, 1437), (259, 1430),
       (266, 1427), (272, 1430), (273, 1437), (268, 1450), (262, 1462), (254, 1471), (244, 1477),
       (232, 1477), (225, 1471), (221.5, 1460), (224.5, 1440), (227.5, 1415), (231.5, 1390), (235.5, 1365),
       (240.5, 1342), (245.5, 1325), (251, 1314), (261, 1305), (272, 1298.5), (290, 1297), (304, 1300.5),
       (313, 1306), (317, 1318), (316, 1335), (312, 1350), (307, 1362), (300, 1364)]
DRL_CORNERS = [(296, 1358), (300, 1364), (272, 1430), (273, 1437)]
# the cove round the housing: its edge (steepest brightness change), a step lower than the bumper
COVE_EDGE = [(182, 1512), (182, 1470), (183, 1440), (185, 1410), (188, 1380), (193, 1345), (197, 1320),
             (202, 1300), (210, 1278), (220, 1265), (240, 1257), (260, 1255), (280, 1256), (300, 1260),
             (320, 1265), (340, 1268), (360, 1272), (380, 1277), (400, 1283), (420, 1291), (440, 1302),
             (458, 1316), (472, 1330), (486, 1342)]

# blue trim loop: top edge from the centre out and down to its end beside the arch, back along
# its bottom edge
BLUE_TOP = [(CX, 1330), (800, 1330), (650, 1329), (560, 1329), (530, 1330), (500, 1333), (485, 1338),
            (470, 1345), (455, 1357), (440, 1372), (426, 1388), (412, 1405), (396, 1425), (380, 1446),
            (364, 1467), (348, 1489), (340, 1500), (332, 1509), (324, 1517), (316, 1522), (300, 1525),
            (284, 1525), (268, 1523), (252, 1521), (236, 1518), (220, 1515), (210, 1512.5), (200, 1510.5)]
BLUE_BOT = [(CX, 1353), (800, 1353), (650, 1353), (560, 1354), (530, 1355), (500, 1361), (485, 1368),
            (470, 1379), (440, 1410), (412, 1446), (396, 1466), (388, 1480), (380, 1494), (372, 1510),
            (364, 1522), (356, 1531), (348, 1538), (340, 1543), (332, 1551), (316, 1555), (300, 1554),
            (284, 1551), (268, 1548), (252, 1545), (236, 1542), (220, 1536.5), (212, 1534), (204, 1525)]
# lower edge of the white bumper beside the blue trim's end, down to the arch
WHITE_EDGE = [(200, 1510.5), (195, 1509.5), (182, 1506.5), (170, 1503.5), (160, 1501)]
# the lower bumper's outer corner beside the tyre (shared with the silhouette)
CORNER = [(205, 1640), (199, 1636), (197, 1622), (190, 1608), (182, 1592), (175, 1575), (169, 1555),
          (165, 1535), (162, 1515), (158, 1504)]
# arch cladding: inner edge (its outer edge is the silhouette)
CLAD_IN = [(160, 1114), (157.5, 1135), (156, 1165), (155, 1200), (155.5, 1300), (159, 1360), (163, 1420),
           (166, 1465), (168, 1500)]

# plate recess (the plate itself is the owner's Bambu Studio template)
PLATE = (680, 1362, 2 * CX - 680, 1470, 12)
# lower grille: two rows between the blue trim's ends; see-through in the middle between 0.6 mm
# bars and dividers, closed recesses beside them (left of the divider at x 618)
LG_TOP, LG_BOT = 1477.5, 1545.0
ROWS = [(1486.0, 1503.5), (1518.5, 1536.0)]
LG_OPEN = [(626.0, 764.5), (779.5, 920.5)]       # see-through, either side of the dividers
LG_SIDE = [(477.5, 611.0)]                        # closed, between the dividers at x 470 and 618
SIDE_LEFT = 12.0                                  # the outer recesses stop this far from the trim
# skid plate (silver): the upper face, and below the edge where it turns down a step lower (the
# centre panel, lighter in the photo, the same height)
SKID = [(CX, 1561), (550, 1561), (500, 1563), (470, 1566), (440, 1571), (420, 1577), (400, 1585),
        (390, 1593), (385, 1600), (380, 1607), (376, 1615), (373.5, 1625), (374, 1632), (378, 1636),
        (CX, 1636)]
SKID_PANEL = [(CX, 1596), (850, 1596), (832, 1597.5), (822, 1604), (812, 1611), (800, 1611), (705, 1611),
              (690, 1605), (662, 1595), (640, 1592.5), (560, 1594), (500, 1598), (470, 1604), (440, 1621),
              (420, 1626), (400, 1628), (385, 1633), (380, 1640), (CX, 1640)]

LINES = {                           # name: (px line, how it ends)
    "hood line": (HOOD, "top"),
    "fender seam": (FSEAM, "inside"),
    "grille seam": (GSEAM, "inside"),
}


def shift(pts, dy):
    return [(x, y + dy) for x, y in pts]


def band(x0, x1, top, bot):
    """Quadrilateral between two piecewise-linear edges (px points sorted by x), from x0 to x1."""
    return [(x0, interp(top, x0)), (x1, interp(top, x1)), (x1, interp(bot, x1)), (x0, interp(bot, x0))]


def pieces(region, top, bot, xs):
    """The part of a (possibly concave) region between two edges, cut into convex quadrilaterals
    at the given x (each piece runs a little into the next so they overlap)."""
    out = []
    for a, b in zip(xs, xs[1:]):
        q = clip_convex(region, band(a - 1, b + 1, top, bot))
        if q:
            out.append(q)
    return out


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, tab_fillets = keyring_tab_ref((143.5 - CX) * S, hole_y * S, mm(outline))

    # --- painted body: down to the middle of the blue trim, beside it to the white bumper's
    # lower edge, and up the middle of the arch cladding (both drawn over it)
    body_bot = [(x, y + 12) for x, y in BLUE_TOP] + [(x, y + 5) for x, y in WHITE_EDGE[1:-1]] + \
        [(158, 1504), (150, 1498), (150, 1450), (149.5, 1300), (150, 1200), (152, 1150), (155, 1128), (159, 1117)]
    body = sym(body_bot + SIL[SIL.index((163, 1111)):])       # from the blue trim's centre round to the top
    lower = sym(list(SIL[:SIL.index((158, 1504)) + 1]) + [(160, 1501)] + WHITE_EDGE[::-1][1:] +
                [(x, y + 6) for x, y in BLUE_TOP[::-1]])
    clad_l, clad_r = pair(SIL[SIL.index((158, 1504)):SIL.index((163, 1111)) + 1] + CLAD_IN[1:] + [(162, 1502)])
    cove_l, cove_r = pair(COVE_EDGE + [(x, y + 14) for x, y in BLUE_TOP if x <= 480])
    hl_l, hl_r = pair(HEADLIGHT)
    grille = sym(GRILLE)
    slot = sym(SLOT)
    hs_l, hs_r = pair(HOUSING)
    blue = sym(BLUE_TOP + [(199, 1516.5)] + BLUE_BOT[::-1])     # its end over the lower bumper's corner
    skid = sym(SKID)
    lg = sym([(CX, LG_TOP), (380, LG_TOP), (330, LG_BOT), (CX, LG_BOT)])

    px_polys = [outline, body, lower, clad_l, clad_r, cove_l, cove_r, hl_l, hl_r, grille, slot,
                hs_l, hs_r, blue, skid, lg]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # --- grille: frame 3.0, slats 3.0, gaps between them 2.6, the bottom gap's cells 2.0 ----------
    g_in = untangle(offset(sm(grille), G_RIM))
    xs = list(range(536, 640, 8)) + [700, 760, CX + 1]     # narrow pieces where the frame bends (none
    # in the grille's sharp top corner by the headlight, where the inward offset folds over)
    xs_full = xs + [2 * CX - x for x in reversed(xs[:-1])]
    top_edge = [(400, 1000), (2 * CX - 400, 1000)]
    bot_edge = [(400, 1260), (2 * CX - 400, 1260)]
    mirror_x = lambda e: sorted(e + [(2 * CX - x, y) for x, y in e if x < CX - 0.5])
    s1t, s1b, s2t, s2b = (mirror_x(e) for e in (SLAT1_TOP, SLAT1_BOT, SLAT2_TOP, SLAT2_BOT))
    # (the top and bottom gaps stop where the badge leaves no room for them above or below it)
    xs_side = xs[:-1] + [CX - 45]
    xs_side = [xs_side, [2 * CX - x for x in reversed(xs_side)]]
    gaps = (sum((pieces(g_in, top_edge, s1t, x) for x in xs_side), []) + pieces(g_in, s1b, s2t, xs_full) +
            sum((pieces(g_in, s2b, bot_edge, x) for x in xs_side), []))
    gaps = [untangle(q) for q in gaps if width(q) >= MIN_W / 2]      # no slivers in the frame's tip
    # cells along each gap's centre line, kept MIN_W from the slats, the frame and the badge; under a
    # blue bar they reach right up to it (its side is the wall, nothing thin is left)
    inner = untangle(offset(sm(grille), G_RIM + MIN_W))
    bx, by, ba, bb = BADGE
    bars = [(BAR1[0][0], BAR1_BOT), (BAR2[0][0], BAR2_BOT)]      # where each bar starts, its bottom
    cells = []
    for (top, bot, bar) in ((SLAT1_BOT, SLAT2_TOP, bars[0]), (SLAT2_BOT, None, bars[1])):
        cx = bx - 30
        while cx > 560:
            cx -= 2                                    # scan to the next place a cell fits
            y_top = max(interp(top, x) for x in (cx - CELL_W / 2, cx + CELL_W / 2)) + MIN_W
            under = cx - CELL_W / 2 > bar[0] + 4
            if not under and cx + CELL_W / 2 > bar[0] - MIN_W:
                continue                               # no cell across the bar's tip
            if under:                                  # under a bar the cells reach up to it
                y_top = max(interp(bar[1], x) for x in (cx - CELL_W / 2, cx + CELL_W / 2))
            if bot:
                y_bot = min(interp(bot, x) for x in (cx - CELL_W / 2, cx + CELL_W / 2)) - MIN_W
            else:
                ys = [p[1] for p in inner if abs(p[0] - cx) < CELL_W and p[1] > 1150]
                y_bot = min(ys) if ys else 0
            h = min(CELL_H, y_bot - y_top)
            if h < MIN_W + 0.5:
                continue
            cy = y_top + h / 2 if under else (y_top + y_bot) / 2   # under a bar it hangs from it
            t = min(CELL_TIP, h / 2)
            c = [(cx - CELL_W / 2, cy), (cx - CELL_W / 2 + t, cy - h / 2), (cx + CELL_W / 2 - t, cy - h / 2),
                 (cx + CELL_W / 2, cy), (cx + CELL_W / 2 - t, cy + h / 2), (cx - CELL_W / 2 + t, cy + h / 2)]
            if under:                                  # top corners on the bar's bottom edge
                c[1] = (c[1][0], interp(bar[1], c[1][0]))
                c[2] = (c[2][0], interp(bar[1], c[2][0]))
            clear = all(((x - bx) / (ba + MIN_W)) ** 2 + ((y - by) / (bb + MIN_W)) ** 2 > 1 for x, y in c)
            if clear and all(inside(q, inner) for q in c):
                cells.append(c)
                cx -= CELL_PITCH - 2                   # the next one a web further on
    badge = ellipse(*BADGE, n=96)

    # --- headlight inlays -------------------------------------------------------------------------
    ring = arc(EYE[0], EYE[1], RING_R1, RING_A[0], RING_A[1], 24) + \
        arc(EYE[0], EYE[1], RING_R0, RING_A[1], RING_A[0], 24)
    eye = circ(EYE[0], EYE[1], EYE_R, 64)

    # chrome strip under the grille: from its bottom edge (overlapping into the grille, which it is
    # drawn over) down to the seam groove's top edge
    g_bot = [p for p in GRILLE if p[0] >= STRIP_X0 - 10 and p[1] > 1180]
    strip_top = [(x, y - 3) for x, y in g_bot]       # 3 px over the frame, as wide as the car's
    strip_bot = [(x, interp(GSEAM, x) - GROOVE_W / 2 + 1.5) for x, _ in g_bot]   # 1.5 px into the groove
    strip = sym([(CX, strip_top[-1][1])] + strip_top[::-1][1:] +
                [(STRIP_X0, interp(GSEAM, STRIP_X0) - GROOVE_W / 2 + 1.5)] + strip_bot[1:])

    # --- lower grille: band 2.6, closed recesses 2.2, openings see-through ---------------------------
    lg_side, lg_open = [], []
    for y0, y1 in ROWS:
        for x0, x1 in LG_SIDE:
            lg_side.append(box(x0, y0, x1, y1, 2))
        # outermost recess: from the trim's inner edge (+SIDE_LEFT) to the divider at x 470
        xa = interp(sorted((y, x) for x, y in BLUE_BOT if 1460 < y < 1560 and x > 336), y0)
        xb = interp(sorted((y, x) for x, y in BLUE_BOT if 1460 < y < 1560 and x > 336), y1)
        lg_side.append([(xa + SIDE_LEFT, y0), (LG_SIDE[0][0] - FIN_W, y0), (LG_SIDE[0][0] - FIN_W, y1),
                        (xb + SIDE_LEFT, y1)])
        for x0, x1 in LG_OPEN:
            lg_open.append(box(x0, y0, x1, y1, 2))

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through ----------
    grooves, gaps_v, caps = [], [], []
    for name, (line, end) in LINES.items():
        if end == "top":                     # one line across, both ends off the straight top edge
            ln = smooth_line(line + flip(line)[1:])
            g = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50))
            st = stroke(ln)
            # end caps: the stroke of each end on its own (one clip of the whole line would join
            # the two ends by a zero-width bridge along the edge)
            k = next(i for i, q in enumerate(ln) if q[1] > TOP + 25)
            ends = [stroke(ln[:k + 1]), stroke(ln[-k - 1:])]
            c = [clip_half(e, (0, TOP + CAP_IN), (1, TOP + CAP_IN), (CX, TOP - 50)) for e in ends]
            lns = [(g, st, c)]
        elif name == "grille seam":          # one line across between the two headlights
            ln = smooth_line(line + flip(line)[1:])
            lns = [(stroke(ln), stroke(ln), [])]
        else:
            lns = [(stroke(smooth_line(p)), stroke(smooth_line(p)), []) for p in (line, flip(line)[::-1])]
        for g, gap, c in lns:
            grooves.append((name, mm(g)))
            gaps_v.append((name, mm(gap)))
            caps += [mm(q) for q in c if len(q) >= 3]

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    drl = fair(DRL, DRL_CORNERS, sigma=0.5)
    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included
        layer("Keyring tab", "black", 0, SURFACE, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, SURFACE, f) for f in tab_fillets],
        # painted body 3.4; the cove round each fog lamp a step lower (3.2)
        layer("Body", "body_white", BASE_TOP, 3.4, body),
        *[layer("Fog lamp cove", "void", 3.2, 4.0, q) for q in (cove_l, cove_r)],
        # unpainted lower bumper and arch cladding: dark grey 3.0, plate recess 2.8
        *sunk("Lower bumper", 3.0, lower, "dark_grey", BASE_TOP),
        *[q for p in (clad_l, clad_r) for q in sunk("Arch cladding", 3.0, p, "dark_grey", BASE_TOP)],
        layer("Plate recess", "void", 2.8, 4.0, mm(box(*PLATE))),
        # groove floors before the black areas, gaps after them
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g) for n, g in grooves],
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        # grille: frame and slats 3.0, gaps 2.6, bottom gap cells 2.0
        *sunk("Grille", 3.0, grille),
        *[layer("Grille gap", "void", 2.6, 4.0, mm(q)) for q in gaps],
        *[layer("Grille cell", "void", 2.0, 4.0, q) for c in cells for q in both(c)],
        *sunk("Bumper slot", 2.4, slot),
        *[q for i, p in enumerate((hs_l, hs_r)) for q in sunk(f"Fog lamp housing {'LR'[i]}", 2.8, p)],
        # lower grille: band 2.6, closed recesses 2.2
        *sunk("Lower grille", 2.6, lg),
        *[layer("Lower grille recess", "void", 2.2, 4.0, q) for p in lg_side for q in both(p)],
        # skid plate 3.6, its lower facet 3.4
        layer("Skid plate", "silver", BASE_TOP, 3.6, skid),
        layer("Skid plate lower facet", "void", 3.4, 4.0, mm(sym(SKID_PANEL))),
        layer("Grille strip", "silver", BASE_TOP, 3.4, strip),
        # the strip reaches into the seam groove (no shared edge): its floor painted black again
        *[layer(f"Panel line {n}", "black", 0, 2.5, g) for n, g in grooves if n == "grille seam"],
        # blue trim loop 3.6 and the grille's blue bars 3.2 (0.2 above the slats)
        layer("Blue trim", "blue", BASE_TOP, 3.6, blue),
        *[layer("Grille bar", "blue", 2.4, 3.2, q) for b in (BAR1, BAR2) for q in both(b)],
        *sunk("Badge", 2.7, mm(badge)),
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g) for n, g in gaps_v],
        # headlight inlays: upper lens band and reflector silver, blue ring; fog lamp light guides
        *[layer("Headlight band", "silver", 2.2, 2.8, q) for q in both(BROW)],
        *[layer("Reflector", "silver", 2.2, 2.8, q) for q in both(REFLECTOR)],
        *[layer("Projector ring", "blue", 2.2, 2.8, q) for q in both(ring)],
        *[layer("Light guide", "silver", 2.2, 3.0, q) for q in both(drl)],
        # see-through: projector lenses and the middle of the lower grille
        *[layer("Projector", "void", 0, 4.0, q) for q in both(eye)],
        *[layer("Lower grille opening", "void", 0, 4.0, q) for p in lg_open for q in both(p)],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_white": [0.961, 0.961, 0.961],
              "dark_grey": [0.271, 0.271, 0.271], "silver": [0.6, 0.6, 0.6],
              "blue": [0.18, 0.5, 0.82]}
    for l in layers:                 # the small curved light guides keep their curves
        if l["name"] in ("Light guide", "Projector ring"):
            l["tol"] = 0.002
    return {"name": "kaiyi_x3_ev", "colors": colors, "layers": finish(layers)}
