"""MINI Cooper (R50, 2004 facelift) front, body British racing green with white bonnet stripes.

Photo: reference/mini_cooper_r50_front.jpg (1598x2000 px, straight on, studio light, green car with
white bonnet stripes, Union Jack roof and two driving lamps on the grille). Coordinates below are
photo pixels of the left half (the car's right side); the right half is its mirror image. Both sides
were measured and agree to about a pixel round the axis x = 799.

Construction (house style), heights as printed (the owner's MINI review: the black flares and
valance stand level with the keyring tab, so everything above the backing is LIFT = 0.2 higher than
the heights written in spec(), which are the usual ones): black backing 1.5 and keyring tab 3.4, green
body 3.6, black housings and pockets, white, chrome and orange inlays.
- Painted parts are green: the clamshell bonnet (with the headlights in it) and the bumper face 3.6;
  the recessed band round the fog lamps and the lower intake 3.4.
- White bonnet stripes: inlays through the green, flush at 3.6, from the cut to the grille.
- Black plastic: the wheel-arch flares down both sides and the lower valance 3.4 (level with the
  tab), and the bottom lip below the valance's fold standing 0.2 proud of it, 3.6 (the owner: up,
  as on the car; its middle section reaches higher, with an S-bend near the intake's ends).
- Grooves 0.40 mm (black floor 2.7): the bonnet's lower edge from side to side (it runs under the
  headlights and along the bottom of the grille), and the seam between each lower flare and the
  valance (black floor 3.0).
- Headlights: black ring 3.0 round a chrome bezel 3.8; inside it a chrome reflector 3.2 with the two
  small projector lenses as see-through eyes in black rings and the bulb cap as a black ring.
- Grille: black opening 2.2 with the chrome surround (the arch and top bar, 3.8) and three chrome
  bars 3.6; the two driving lamps on it as chrome rims 4.1 round chrome lenses 3.6 with a black ring
  and bulb ring, each on a black bracket 3.2 that stands behind the bars (the owner: no notch in them).
- Logo (owner's request for this car only): the winged badge without the MINI lettering, which
  would be too small to print. Chrome wings 3.8 with one feather line (the lower feathers 3.6), a
  roundel ring 3.8 round a black disc 3.6 where the lettering is; its own part (`logo_chrome`, same
  chrome RGB) on the backing. Drawn 0.16 mm higher than on the car so 0.3 mm of green stays between
  it and the grille surround.
- Bumper: orange indicators in black rings, the chrome strip (hooked lower bar and upper bar, 3.8)
  in a black frame 2.7, chrome fog lamp rings 3.6 round black lenses with see-through eyes, and the
  lower intake, measured column by column: a black frame 3.2 (a rim along the top, a ledge over
  the chrome bar 3.6, a band under it and a wider band along the bottom that follows the round ends)
  round two strips of diamond mesh 2.8. The mesh (drawn at 1.4x the real cell size, 0.4 mm webs)
  runs from end to end, cut cleanly by the frame: see-through cells, closed at both ends where a
  plate backs the real mesh and where the frame cuts a cell.
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm (see CLAUDE.md, Printable widths).
"""
import math
import sys
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 799.0, 1542.0         # symmetry axis and lowest point (the valance's bottom edge at the centre) (px)
S = 62.5 / 1290.0               # mm per photo pixel (body 154 to 1444 px wide, at the wheel arches)
TOP = 955.0                     # where the hood is cut off (px), 1.1 mm above the headlight rings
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


def fillet(pts, i, r, step=2.0):
    """Round the corner pts[i] with an arc of radius r (px): the arc is tangent to the next edge
    and to the chord back to the point on the polyline as far behind as the tangent length, and
    replaces every point in between."""
    P = np.array(pts[i], float)
    d2 = np.subtract(pts[i + 1], P)
    d2 /= np.hypot(*d2)
    t, d1 = 0.0, np.subtract(pts[i - 1], P)
    for _ in range(5):
        d1 = d1 / np.hypot(*d1)
        half = np.arccos(np.clip(d1 @ d2, -1, 1)) / 2
        t = r / np.tan(half)
        j, run = i, 0.0                       # walk back along the polyline by t
        while run + np.hypot(*np.subtract(pts[j - 1], pts[j])) < t:
            run += np.hypot(*np.subtract(pts[j - 1], pts[j]))
            j -= 1
        seg = np.subtract(pts[j - 1], pts[j])
        Q = np.array(pts[j]) + seg * (t - run) / np.hypot(*seg)
        d1 = Q - P
    d1 = d1 / np.hypot(*d1)
    bis = (d1 + d2) / np.hypot(*(d1 + d2))
    C = P + bis * r / np.sin(half)
    A, B = P + d1 * t, P + d2 * t
    a0, a1 = np.arctan2(*(A - C)[::-1]), np.arctan2(*(B - C)[::-1])
    da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
    n = max(3, int(abs(da) * r / step))
    arc = [(float(C[0] + r * math.cos(a0 + da * k / n)), float(C[1] + r * math.sin(a0 + da * k / n)))
           for k in range(n + 1)]
    return list(pts[:j]) + arc + list(pts[i + 1:])

def yat(pts, x):
    """y of a px edge (points in any x order) at x."""
    return interp(sorted(pts), x)


def strip_along(line, w, n=8):
    """A band w px wide along a px polyline, with round ends."""
    band = stroke(line, w)
    half = len(band) // 2
    left, right = band[:half], band[half:]
    caps = []
    for (a, b) in ((line[-2], line[-1]), (line[1], line[0])):
        u = _unit(b[0] - a[0], b[1] - a[1])
        ang = math.degrees(math.atan2(u[1], u[0]))
        caps.append(arc(b[0], b[1], w / 2, ang + 90, ang - 90, n)[1:-1])
    return left + caps[0] + right + caps[1]



def rell(cx, cy, a, b, th, n=120):
    """Ellipse in photo px with half-axis a along the direction th (degrees, y down) and b across."""
    t = math.radians(th)
    c, s = math.cos(t), math.sin(t)
    out = []
    for i in range(n):
        u = 2 * math.pi * i / n
        x, y = a * math.cos(u), b * math.sin(u)
        out.append((cx + c * x - s * y, cy + s * x + c * y))
    return out


def shifted(path, d, away):
    """An open px polyline moved d px along its normals, to the side away from the point `away`."""
    out = []
    for i, (x, y) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        n = _unit(-(b[1] - a[1]), b[0] - a[0])
        if n[0] * (away[0] - x) + n[1] * (away[1] - y) > 0:
            n = (-n[0], -n[1])
        out.append((x + n[0] * d, y + n[1] * d))
    return out


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre. The bottom is the
# valance's lower edge (a faint step from its underside to the floor's shadow, per column; both
# sides agree). At the corner the tyre stands in front: the valance's lip ends in a short vertical
# edge (x 302) and above it the flare's outer edge sweeps round (its highlight line, traced in a
# local-contrast map) and runs up the side outside the tyre. Above the tyre the side per row
# (outermost car pixel; both sides agree to half a pixel).
SIL = [(CX, BOT), (780, 1542), (740, 1541), (700, 1539.5), (650, 1538.5), (600, 1537.5), (550, 1537),
       (500, 1537), (440, 1537), (400, 1535.5), (370, 1533.5), (340, 1531), (320, 1528.5), (308, 1527.5),
       (304, 1525.5), (302.5, 1520), (302, 1512), (301, 1504), (295, 1501.8), (290, 1500.5),
       (270, 1495.5), (250, 1486), (227, 1471), (214.5, 1461), (205, 1446), (200, 1432),
       (196.5, 1420), (193.5, 1410), (190.5, 1400), (188, 1390), (185.5, 1380), (184, 1370),
       (181.5, 1360), (179, 1350), (177, 1340), (175, 1330), (172.5, 1320), (171, 1310),
       (169.5, 1300), (167.5, 1290), (166, 1280), (163.5, 1270), (162, 1260), (161, 1250),
       (159.5, 1240), (159.5, 1230), (159, 1220), (159, 1210), (157.5, 1200), (156.5, 1190),
       (156, 1180), (155, 1170), (154.5, 1160), (154, 1150), (154, 1140), (154, 1130), (154, 1120),
       (154, 1110), (154.5, 1100), (155, 1090), (156, 1080), (158, 1070), (161, 1060), (165.5, 1050),
       (170, 1040), (175.5, 1030), (182, 1020), (190.5, 1010), (195.7, 1002), (200, 995),
       (203, 990), (210.5, 980), (217.5, 970), (224, 960), (224.5, TOP), (CX, TOP)]
# the top corners rounded (R 2.5 mm), as the owner asked on the Prius 2006
SIL = fillet(SIL, len(SIL) - 2, 2.5 / S)
FLARE_TIP = (200, 995)          # the arch flare starts here on the side (a point of SIL)

# the flares' and valance's border with the green paint (first green pixel per row down the sides,
# per column along the bottom: green has G - R > 5, the black plastic none; both sides agree to a
# pixel), from the flare's tip down the side, round the bumper's lower corner and along the bumper's
# bottom (the lip under the intake) to the centre
CLAD_EDGE = [FLARE_TIP, (204, 1003), (201.5, 1010), (196, 1020), (193, 1030), (189, 1040), (187, 1050),
             (187, 1060), (187, 1070), (186, 1080), (185, 1090), (185, 1100), (186, 1110), (187, 1120),
             (188, 1130), (188, 1140), (188.5, 1150), (189.5, 1160), (191, 1170), (192, 1180),
             (193.5, 1190), (195, 1200), (197, 1210), (199, 1220), (199, 1230), (200, 1240), (204, 1250),
             (205.5, 1260), (204.5, 1270), (203.5, 1280), (204, 1290), (206.5, 1300), (208.5, 1310),
             (210.5, 1320), (212.5, 1330), (214.5, 1340), (218, 1350), (220, 1360), (223, 1370),
             (226, 1380), (229, 1390), (232, 1400), (235, 1410), (239.5, 1420), (244.5, 1427.5),
             (250, 1432.5), (260, 1436.5), (275, 1439), (290, 1440.5), (300, 1442), (312, 1448.5),
             (325, 1456.5), (337, 1462), (350, 1466), (375, 1471.5), (400, 1477), (425, 1481.5),
             (450, 1485.5), (475, 1490.5), (500, 1493.5), (525, 1495.5), (550, 1496.5), (575, 1498.5),
             (600, 1499.5), (650, 1501), (700, 1502.5), (750, 1503), (CX, 1503)]
# the bonnet's lower edge: the dark gap under the headlights (darkest pixel per column, both sides
# agree to half a pixel), on under the grille's bottom bar (the dark band's centre) to the centre
SEAM = [(145, 1206), (160, 1208.5), (170, 1210), (180, 1212), (190, 1213.5), (200, 1215.5), (210, 1217.5),
        (220, 1219), (230, 1220), (240, 1221.5), (250, 1222.3), (260, 1223), (270, 1224), (280, 1224.5),
        (290, 1225), (300, 1225.3), (310, 1225.7), (320, 1226), (330, 1226.6), (340, 1227), (350, 1227.4),
        (360, 1227.6), (370, 1228), (380, 1228.3), (390, 1228.6), (400, 1229), (420, 1229.5), (440, 1230),
        (460, 1230.3), (490, 1231), (510, 1231.4), (530, 1232), (550, 1232.5), (600, 1233.5),
        (650, 1234.2), (700, 1234.8), (750, 1235), (CX, 1235)]
# the seam between each lower flare and the valance: from the bumper's lower corner down to the
# silhouette at the fold (darkest pixel per row in a local-contrast map; both sides)
CLAD_SEAM = [(249, 1430), (251, 1436), (254, 1443), (257.5, 1455), (260, 1465), (262.5, 1475),
             (265.5, 1485), (268.7, 1494), (271.5, 1503)]

# white bonnet stripes: their edges per row (steepest change; the mirrored right stripe agrees to
# half a pixel), from the cut down to the grille
STRIPE_L = [(555, TOP), (553.1, 970), (551.7, 990), (550.6, 1010), (549.6, 1030), (549, 1050),
            (548.7, 1070), (548.8, 1090), (549, 1105), (549, 1126)]
STRIPE_R = [(697, TOP), (696.3, 970), (696.2, 990), (696.4, 1010), (696.9, 1030), (697.5, 1050),
            (698.4, 1070), (699.4, 1090), (700.4, 1105), (701.2, 1126)]

# headlight: the dark gap round the chrome bezel and the bezel's inner edge (the lens), each an
# ellipse fitted to the darkest / steepest pixels along its normals (tilted 6.5 and 10 degrees)
HL_GAP = (308.34, 1091.29, 114.35, 94.96, -83.5)
HL_LENS = (308.13, 1091.91, 93.27, 75.68, -80.2)
HL_WALL = 7.0                    # black left round the reflector inside the bezel (0.34 mm)
# the two small projectors (their outer rings) and the bulb cap in the upper reflector
PROJ = [(278.0, 1129.0, 28.0, 22.5, 90), (324.5, 1136.5, 35.5, 34.0, 90)]
BULB = (325.0, 1051.0, 14.7)

# grille: the chrome surround's outer edge (the arch on the left, then the top bar), and its inner
# edge (the arch, hidden under the driving lamp, then the top bar's bottom), per row on the arch
# and per column along the bar
SUR_OUT = [(422.3, 1240), (427, 1230.5), (428, 1226), (430, 1222), (432, 1219), (434, 1216), (436, 1213),
           (438, 1210), (440, 1207), (442, 1204), (444, 1201), (446, 1198), (448, 1195), (450, 1192),
           (453, 1189), (455, 1186), (458, 1183), (460, 1180), (462.5, 1177), (465, 1174), (468, 1171),
           (471, 1168), (474, 1165), (478, 1162), (481, 1159), (485, 1156), (490, 1153), (495, 1150),
           (500, 1147), (507, 1144), (516, 1140.5), (528, 1135.5), (545, 1130.5), (565, 1127.5),
           (600, 1126.2), (630, 1125.8), (660, 1125), (700, 1124), (750, 1123.2), (CX, 1123)]
SUR_IN = [(CX, 1139.5), (750, 1140), (700, 1141), (660, 1142), (620, 1142.5), (590, 1143.5),
          (560, 1146), (540, 1151), (525, 1158), (516, 1165), (513, 1168), (509, 1171), (505, 1174),
          (502, 1177), (499, 1180), (496, 1183), (493, 1186), (490, 1189), (488, 1192), (485, 1195),
          (483, 1198), (481, 1201), (479, 1204), (477, 1207), (475, 1210), (473, 1213), (472, 1216),
          (470, 1219), (468, 1222), (466, 1225), (465, 1230.5)]
# the bars below the top bar (top, bottom, left end: inside the arch)
BARS = [(1155.0, 1167.5, 512), (1185.0, 1197.5, 480), (1216.0, 1228.3, 462)]
RIM_GAP = 6.5                    # black left round the surround, the strip and the bar (0.31 mm)
# driving lamps: chrome rim (outer edge, inner edge 0.34 mm in), the lens 0.3 mm inside a black
# ring, the bulb cap's ring; each on a black bracket that stands on the bottom bar
SPOT = (567.0, 1157.0, 50.5)
SPOT_RIM, SPOT_LENS = 43.5, 37.3
SPOT_BULB = (566.5, 1155.0, 14.7)
BRACKET = [(564, 1203), (582, 1203), (584, 1211), (590, 1213), (590, 1220), (557, 1220), (557, 1213),
           (562, 1211)]

# logo (the owner asked for it on this car only, without the lettering, which would be too small):
# the winged badge's outline (its dark edge line, per row and column), the roundel a true circle as
# wide as it is (the photo's is foreshortened to 0.88 of its height) and the wings stretched by the
# same factor. The chrome stays 1 px inside that edge line. Its rings are 2 to 3 px wide on the car:
# here one chrome ring LOGO_RING wide round the black disc where the lettering is. The wings' feather
# lines are 4 to 6 px apart: only the clearest one (y 1093 on the car) is drawn, as a 0.2 step down
# to the lower feathers.
BADGE_UP = 3.3                  # 0.16 mm higher than on the car: 0.3 mm of green stays above the grille
BADGE = (CX, 1092.8 - BADGE_UP, 20.3)
WING = [(x, y - BADGE_UP) for x, y in [(781.5, 1082.5), (770, 1082.2), (760, 1082.0)] +
        [(755.0 + 3.1 * math.cos(math.radians(a)), 1085.0 + 3.1 * math.sin(math.radians(a)))
         for a in range(-90, -271, -30)] + [(760, 1091.5), (768, 1097.5), (775, 1103), (784.2, 1106.7)]]
LOGO_RING = 6.5
FEATHER_Y = 1092.8 + (1093.0 - 1092.8) / 0.88 - BADGE_UP

# indicator: the lens (its edge fitted to a circle) in a black ring
INDICATOR = (308.0, 1290.5, 28.0, 34.5)
# bumper strip: the outer edge of the lower bar with its hook at the left end, the hook's top, the
# hook's inner edge and the lower bar's top; the upper bar's top and bottom (per column and row)
A_OUT = [(432, 1265), (434, 1270), (437, 1276), (441, 1282), (446, 1288), (452, 1294), (459, 1300),
         (464, 1304), (470, 1308), (480, 1311), (495, 1314), (520, 1316), (560, 1317), (650, 1317.5),
         (CX, 1318)]
A_IN = [(469, 1265), (472, 1272), (475, 1276), (478, 1280), (481, 1284), (485, 1288), (490, 1292),
        (495, 1294.5), (500, 1296.5), (510, 1299), (520, 1300.3), (560, 1301.5), (650, 1302.5), (CX, 1303)]
B_TOP = [(CX, 1273), (700, 1272.5), (600, 1271), (520, 1269.5), (478, 1269)]
B_BOT = [(492.5, 1287), (520, 1287.5), (560, 1288), (650, 1289.5), (CX, 1290.5)]
FRAME_TOP = [(426, 1258.5), (470, 1258.5), (480, 1262.5), (520, 1263), (600, 1264.5), (700, 1266),
             (CX, 1266.5)]

# fog lamp: chrome ring (fitted circle), the dark lens inside it, a see-through eye in the lens;
# the round pocket it sits in ends the recessed band
FOG = (334.5, 1413.0, 31.0, 22.0, 14.0)
POCKET_R = 44.0
# the recessed band's top edge: the fold from the pocket's top to its pointed end over the intake
# (darkest pixel per column, both sides)
CREASE = [(380, 1368), (400, 1369), (420, 1370), (440, 1370.3), (460, 1371), (480, 1371.8),
          (500, 1372.2), (520, 1372.6), (540, 1373), (560, 1373.4), (580, 1374), (590, 1375)]
# lower intake: the edge of the dark opening (per column along the top and bottom, per row round the
# left end; both sides)
INTAKE = [(CX, 1385), (750, 1385), (700, 1385), (650, 1385), (600, 1384.5), (560, 1384), (520, 1383.5),
          (480, 1383), (470, 1384), (465, 1385), (460, 1387.5), (456, 1391), (452, 1396), (449.3, 1401),
          (448, 1410), (448, 1420), (448.5, 1430), (449.5, 1440), (452, 1446), (456, 1455), (460, 1460),
          (465, 1464), (470, 1467), (480, 1472), (500, 1477), (530, 1480.5), (560, 1483), (600, 1487),
          (650, 1489), (700, 1490), (750, 1490), (CX, 1490)]
# chrome bar across it: centre line and height (per column), round left end at x 411
I_BAR = [(416.5, 1429.2), (420, 1429.5), (450, 1431), (500, 1433.5), (550, 1435), (600, 1436.5),
         (650, 1437.5), (700, 1438), (750, 1438.5), (CX, 1439)]
I_BAR_W = 11.0
# diamond mesh: the real cells are 18 x 16 px (0.87 x 0.78 mm, autocorrelation of the mesh), drawn
# 1.4x as big (25.2 x 22.4 px) with 0.4 mm webs: the smallest size whose see-through openings stay
# 0.55 mm across, so each strip shows about 1.5 rows (the car's about 2). The intake's structure per
# column (texture in a brightened crop, both sides agree to a pixel): a thin rim at the top, the upper
# mesh, a flat ledge LEDGE px tall above the bar, the bar, a thin band, the lower mesh, and a frame
# band LOW_RIM px tall along the bottom that follows the round ends. At both ends (x < END_X) a plate
# backs the mesh: there its cells are closed.
MESH_W, MESH_H = 18.0 * 1.4, 16.0 * 1.4
LEDGE = 10.0
LOW_RIM = 10.0
END_X = 552.0
# the valance's fold: the top edge of the bottom lip (steepest fall per column, both sides agree to
# half a pixel); the lip's middle section reaches 7 px higher, with an S-bend at x 460 to 490
FOLD = [(301, 1504), (320, 1505.7), (340, 1509), (360, 1511.5), (380, 1513.7), (400, 1515.8),
        (420, 1518), (440, 1519.7), (455, 1520), (463, 1519.6), (470, 1517.3), (480, 1514.5),
        (490, 1512.7), (500, 1512.2), (520, 1512.4), (540, 1513.3), (560, 1514.2), (580, 1515.2),
        (600, 1516), (620, 1516.8), (640, 1517.3), (660, 1517.7), (680, 1518.2), (700, 1518.7),
        (740, 1519.1), (780, 1519.4), (CX, 1519.4)]

LINES = {                           # name: (px line, how it ends), for tools/ends_view.py
    "bonnet edge": (SEAM, "edge"),
    "flare-valance seam": (CLAD_SEAM, "edge"),
}
LIFT = 0.2                          # every height above the backing raised by this (see spec())


def cut_by(poly, f, keep_below):
    """The part of a closed px polygon below (y > f(x)) or above a curve y = f(x) that crosses it
    twice, closed along the curve."""
    side = lambda q: (q[1] - f(q[0])) * (1 if keep_below else -1)
    n = len(poly)
    start = next(i for i in range(n) if side(poly[i]) > 0 >= side(poly[i - 1]))
    pts = poly[start:] + poly[:start]

    def cross(a, b):
        lo, hi = 0.0, 1.0                       # a outside, b inside
        for _ in range(40):
            t = (lo + hi) / 2
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            lo, hi = (lo, t) if side(q) > 0 else (t, hi)
        return (a[0] + (b[0] - a[0]) * hi, a[1] + (b[1] - a[1]) * hi)
    out = [cross(pts[-1], pts[0])]
    for i, q in enumerate(pts):
        if side(q) <= 0:
            out.append(cross(q, pts[i - 1]))
            break
        out.append(q)
    xa, xb = out[-1][0], out[0][0]
    k = max(2, int(abs(xb - xa) / 8))
    out += [(xa + (xb - xa) * i / k, f(xa + (xb - xa) * i / k)) for i in range(1, k)]
    return out


def mesh_cells(strips):
    """The intake mesh as one diamond lattice MESH_W x MESH_H (webs WEB) over both strips, its rows
    following each strip's middle line. `strips`: for each, the strip, the same grown 1.5 px and
    shrunk by MIN_W. A cell that crosses the strip's edge runs on under the frame (clipped to the
    grown strip; the frame is put back over it), so the frame cuts it cleanly. A cell that stops
    just short of the edge or grazes it along one of its sides (a side within 25 degrees of the
    edge's direction, its middle within 1.5 MIN_W of it) has that side pushed out under the frame,
    and a tip that just touches the edge is drawn out under it, so no hairline wedge or neck of mesh
    and no sliver of cell is left. A cell of
    which at least 3/4 shows is see-through, unless it is in an end (where a plate backs the mesh);
    other cells are closed pockets if at least 1/5 of one shows and it is MIN_W wide, smaller ones
    are left out. Returns (see-through cells, pockets)."""
    t = math.atan2(MESH_H / 2, MESH_W / 2)
    p = MESH_W / 2 - WEB / 2 / math.sin(t)
    q = MESH_H / 2 - WEB / 2 / math.cos(t)
    whole = 2 * p * q
    open_, shut = [], []
    for region, big, small in strips:
        ys = lambda x: [y for (x0, y0), (x1, y1) in zip(region, region[1:] + region[:1])
                        if min(x0, x1) <= x <= max(x0, x1) and x0 != x1
                        for y in [y0 + (y1 - y0) * (x - x0) / (x1 - x0)]]
        xs = [v[0] for v in region]
        for k in range(-60, 61):
            xc = CX + k * MESH_W / 2
            if not min(xs) - MESH_W < xc < max(xs) + MESH_W:
                continue
            xm = min(max(xc, min(xs) + 40), max(xs) - 40)        # rows held straight round the ends
            col = ys(xm)
            mid = (min(col) + max(col)) / 2
            for m in range(-3, 4):
                yc = mid + (MESH_H / 4 if k % 2 else -MESH_H / 4) + m * MESH_H
                d = [(xc - p, yc), (xc, yc - q), (xc + p, yc), (xc, yc + q)]
                seen = clip_convex(region, d)
                if not seen:
                    continue
                f = area(seen) / whole
                def wedge(a, b):
                    v = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    e0, e1 = min(zip(region, region[1:] + region[:1]), key=lambda e: seg_dist(v, *e))
                    turn = abs(math.atan2(b[1] - a[1], b[0] - a[0]) - math.atan2(e1[1] - e0[1], e1[0] - e0[0]))
                    turn = math.degrees(turn) % 180
                    return seg_dist(v, e0, e1) < 1.5 * MIN_W and min(turn, 180 - turn) < 25
                near = [i for i in range(4) if wedge(d[i], d[(i + 1) % 4])]
                # a tip that just touches the edge (from 1 px inside, MIN_W / 2 for a cell with a side
                # pushed out, to 2 px outside it) runs on
                # MIN_W further, under the frame, so it leaves no neck of mesh or sliver of pocket
                gap = lambda v: (1 if inside(v, region) else -1) * min(
                    seg_dist(v, a, b) for a, b in zip(region, region[1:] + region[:1]))
                reach = MIN_W / 2 if near else 1.0               # wider at the ends' pushed cells
                tips = [i for i in range(4) if -2.0 < gap(d[i]) < reach] if inside((xc, yc), region) else []
                if tips:
                    d = list(d)
                    for i in tips:
                        u = _unit(d[i][0] - xc, d[i][1] - yc)
                        d[i] = (d[i][0] + u[0] * MIN_W, d[i][1] + u[1] * MIN_W)
                    seen = clip_convex(region, d)
                    f = area(seen) / whole
                if near:                                         # a side close along the edge
                    d = list(d)
                    for i in near:
                        a, b = d[i], d[(i + 1) % 4]
                        n = _unit(-(b[1] - a[1]), b[0] - a[0])
                        if n[0] * (a[0] - xc) + n[1] * (a[1] - yc) < 0:
                            n = (-n[0], -n[1])
                        push = 1.5 * MIN_W + 1.5
                        d[i] = (a[0] + n[0] * push, a[1] + n[1] * push)
                        d[(i + 1) % 4] = (b[0] + n[0] * push, b[1] + n[1] * push)
                    seen = clip_convex(region, d)
                    f = area(seen) / whole
                if area(seen) > 0.999 * area(d):
                    piece = d
                else:
                    piece = tidy(clip_convex(big, d))
                if f >= 0.75 and min(xc, 2 * CX - xc) >= END_X:
                    open_.append(piece)
                elif f >= 0.2 and width(seen) >= MIN_W:
                    shut.append(piece)
    return open_, shut


def spec():
    assert FLARE_TIP in SIL
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    y = BOT - hole_y
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(SIL, SIL[1:])
                  if y1 <= y <= y0)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height (Cupra review)

    # --- body and black plastic ------------------------------------------------------------------
    k = SIL.index(FLARE_TIP)
    sil_x = lambda yy: yat([(b, a) for a, b in SIL[1:k + 1]], yy)      # side x at a row (below the tip)
    # the flares and the valance: from the green border out to the silhouette
    clad = sym(CLAD_EDGE[::-1] + SIL[k - 1::-1])
    # the green body stops 4 px inside the black (so it shares no edge with it and the black covers
    # its edge), and runs on up the silhouette from the flare's tip to the cut
    inner = []
    for x, yy in CLAD_EDGE[1:-1]:
        if yy < 1428:                                    # down the side: towards the silhouette
            inner.append((max(x - 4, sil_x(yy) + 1.0), yy))
        else:                                            # along the bottom: downwards
            inner.append((x, yy + 4))
    body = sym([(CX, 1507)] + inner[::-1] + [FLARE_TIP] + SIL[k + 1:])
    stripes = [Px(STRIPE_L + STRIPE_R[::-1]), Px(flip(STRIPE_L + STRIPE_R[::-1]))]
    # the recessed band: the fog lamp's round pocket, the crease to its pointed end, the intake's top
    # and (below the black's edge, where it changes nothing) back round under the intake
    fx, fy = FOG[:2]
    a_bot = math.degrees(math.atan2(1446 - fy, 302 - fx))            # the pocket meets the black
    band = sym([(CX, 1386), (600, 1385.5), (592, 1378)] + CREASE[::-1] + [(fx + 20, 1368.5)] +
               arc(fx, fy, POCKET_R, -90, -180, 12)[1:] + arc(fx, fy, POCKET_R, 180, a_bot, 10)[1:] +
               [(300, 1460), (320, 1480), (500, 1508), (CX, 1512)])

    hl_gap_l = rell(*HL_GAP)
    hl_lens_l = rell(*HL_LENS)

    # grille: the surround's arch and top bar, the opening 0.31 mm round it
    sur = sym(SUR_IN + [(427, 1230.5)] + SUR_OUT[2:])
    opening_side = shifted(SUR_OUT, RIM_GAP, (CX, 1180))
    seam_y = lambda x: yat(SEAM, x)
    # the opening's bottom runs 2.5 px below the groove, so 0.3 mm of black shows under the bars
    g_bot = [(x, seam_y(x) + GROOVE_W / 2 + 2.5) for x in (CX, 750, 700, 650, 600, 550, 500, 460, 440)]
    opening = sym(g_bot + [(opening_side[0][0], seam_y(440) + GROOVE_W / 2 + 2.5)] + opening_side[1:])

    # bumper strip: the hooked lower bar, the upper bar, a black frame round both
    chrome_a = sym(A_IN[::-1] + A_OUT)
    chrome_b = sym(B_TOP + B_BOT)
    frame_side = shifted(A_OUT, RIM_GAP, (CX, 1290))
    frame = sym(FRAME_TOP[::-1] + frame_side)

    intake = sym(INTAKE)
    i_bar_line = I_BAR + flip(I_BAR)[1:]
    # the bottom lip: below the fold, out to the silhouette
    j = SIL.index(FOLD[0])
    lip = sym(FOLD[::-1] + SIL[j - 1::-1])
    px_polys = [outline, clad, body, *stripes, band, lip, sur, opening, chrome_a, chrome_b, frame, intake]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # --- headlights: black ring, chrome bezel, reflector with projector eyes and the bulb cap ------
    hl = []
    for mirror in (False, True):
        m = flip if mirror else (lambda p: p)
        pt = (lambda p: (2 * CX - p[0], p[1])) if mirror else (lambda p: p)
        gap = m(hl_gap_l)
        lens = m(hl_lens_l)
        house = offset(gap, -3.5)
        bezel = offset(gap, 3.0)
        refl = offset(lens, HL_WALL)
        projs = [m(rell(*P, n=96)) for P in PROJ]
        rings = [offset(p, -3.5) for p in projs]
        # under the projectors' centres the chrome between their rings and the black wall would be
        # thinner than 0.3 mm: there the rings run on 6.5 px further, to the wall
        cl = [pt(P[:2]) for P in PROJ]
        below = (cl[0][0], cl[0][1] + 200)
        seats = [clip_half(clip_convex(lens, offset(p, -10.0)), cl[0], cl[1], below) for p in projs]
        eyes = [offset(p, 3.5) for p in projs]
        bx, by, br = BULB
        bulb = (circ(*pt((bx, by)), br, 64), circ(*pt((bx, by)), br - MIN_W - 0.3, 64))
        hl.append(dict(house=house, bezel=bezel, lens=lens, refl=refl, rings=rings, eyes=eyes, bulb=bulb,
                       seats=seats))

    # --- grille bars, driving lamps ---------------------------------------------------------------
    bars = [[(x0, y0), (2 * CX - x0, y0), (2 * CX - x0, y1), (x0, y1)] for y0, y1, x0 in BARS]
    spots = []
    for mirror in (False, True):
        pt = (lambda p: (2 * CX - p[0], p[1])) if mirror else (lambda p: p)
        sx, sy = pt(SPOT[:2])
        bx, by = pt(SPOT_BULB[:2])
        spots.append(dict(disc=circ(sx, sy, SPOT[2], 128), top=circ(sx, sy, SPOT_RIM, 128),
                          ring=(circ(sx, sy, SPOT_RIM, 128), circ(sx, sy, SPOT_LENS, 128)),
                          bulb=(circ(bx, by, SPOT_BULB[2], 64), circ(bx, by, SPOT_BULB[2] - MIN_W - 0.3, 64)),
                          bracket=BRACKET if not mirror else flip(BRACKET)))

    # --- logo ------------------------------------------------------------------------------------
    bxc, byc, brr = BADGE
    a1 = math.degrees(math.atan2(WING[0][1] - byc, WING[0][0] - bxc))
    a2 = math.degrees(math.atan2(WING[-1][1] - byc, WING[-1][0] - bxc))
    badge_l = arc(bxc, byc, brr, -90, a1, 10)[:-1] + WING + arc(bxc, byc, brr, a2, 90, 10)[1:]
    badge = badge_l[::-1] + flip(badge_l[::-1])[1:-1]
    logo = tidy(offset(badge, 1.0))
    roundel = circ(bxc, byc, brr - 1.0, 128)
    disc = circ(bxc, byc, brr - 1.0 - LOGO_RING, 96)
    # the lower feathers: everything of the logo below the feather line (the roundel is put back)
    feathers = [(bxc - 60, FEATHER_Y), (bxc + 60, FEATHER_Y), (bxc + 60, byc + brr + 3), (bxc - 60, byc + brr + 3)]

    # --- indicators, fog lamps -------------------------------------------------------------------
    ix, iy, ir, ih = INDICATOR
    fr, fl, fe = FOG[2:]
    lamps = []
    for mirror in (False, True):
        pt = (lambda p: (2 * CX - p[0], p[1])) if mirror else (lambda p: p)
        ic, fc = pt((ix, iy)), pt((fx, fy))
        lamps.append(dict(ind_house=circ(*ic, ih, 96), ind=circ(*ic, ir, 96),
                          fog=circ(*fc, fr, 96), fog_lens=circ(*fc, fl, 96), fog_eye=circ(*fc, fe, 64)))

    # --- lower intake: chrome bar in a black slot, mesh cells ------------------------------------
    bar = strip_along(smooth_line(i_bar_line), I_BAR_W, 10)
    slot = strip_along(smooth_line(i_bar_line), I_BAR_W + 2 * RIM_GAP, 10)
    bar_c = lambda x: yat(I_BAR, min(x, 2 * CX - x))
    i_sm = sm(intake)
    ledge = lambda x: bar_c(x) - I_BAR_W / 2 - LEDGE                # the ledge's top over the bar
    foot = lambda x: bar_c(x) + I_BAR_W / 2 + MIN_W                 # the band's foot under it
    # each strip, the same grown 1.5 px (cells run on under the frame) and shrunk by MIN_W
    mesh_up = [cut_by(offset(i_sm, MIN_W + g), lambda x: ledge(x) - g, False) for g in (0, -1.5, MIN_W)]
    mesh_lo = [cut_by(offset(i_sm, LOW_RIM + g), lambda x: foot(x) + g, True) for g in (0, -1.5, MIN_W)]
    cells, pockets = mesh_cells([mesh_up, mesh_lo])

    # --- panel lines -----------------------------------------------------------------------------
    seam_line = smooth_line(SEAM + flip(SEAM)[1:])
    seam_floor, seam_caps = groove(seam_line, outline_px)
    clad_grooves, clad_caps = [], []
    # the flare-valance seam stops at the green's edge: cut along the bumper corner's tangent
    for line in (smooth_line(CLAD_SEAM), smooth_line(flip(CLAD_SEAM)[::-1])):
        flipme = line[0][0] > CX
        a, b = ((244.5, 1427.5), (260, 1436.5))
        if flipme:
            a, b = (2 * CX - a[0], a[1]), (2 * CX - b[0], b[1])
        g, c = groove(line, outline_px)
        clad_grooves.append(clip_half(g, a, b, line[-1]))
        clad_caps += c

    def sunk(name, top, shape, color="black", z0=0, holes=None):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape, holes), layer(name + " (space)", "void", top, 4.0, shape, holes)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included, level with the body's top
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4 with the white stripes through it
        layer("Body", "body_green", BASE_TOP, 3.4, body),
        *[layer("Bonnet stripe", "white", BASE_TOP, 3.4, s_) for s_ in stripes],
        # black plastic: flares and valance 3.2 (3.4 after the lift, level with the tab), the bottom
        # lip standing 0.2 proud of the valance (the owner: up, as on the car)
        *sunk("Flares and valance", 3.2, clad),
        layer("Bottom lip", "black", 0, 3.4, lip),
        # the recessed band round the fog lamps and the lower intake 3.2
        layer("Recessed band", "void", 3.2, 4.0, band),
        # panel lines before every part they run into, so each part fills its own shape again
        *[layer("Panel line end", "void", BASE_TOP, 4.0, mm(c)) for c in seam_caps + clad_caps],
        layer("Panel line bonnet edge", "black", 0, 2.5, mm(seam_floor)),
        layer("Panel line bonnet edge (gap)", "void", 2.5, 4.0, mm(stroke(seam_line))),
        *[x for g in clad_grooves for x in sunk("Panel line flare-valance seam", 2.8, mm(g))],
    ]
    # headlights
    for h in hl:
        layers += [
            *sunk("Headlight ring", 2.8, mm(h["house"])),
            layer("Headlight bezel", "chrome", BASE_TOP, 3.6, mm(h["bezel"])),
            *sunk("Headlight lens", 2.8, mm(h["lens"])),
            layer("Headlight reflector", "chrome", BASE_TOP, 3.0, mm(h["refl"])),
            *sunk("Bulb cap ring", 2.8, mm(h["bulb"][0]), holes=[mm(h["bulb"][1])]),
            # the right projector stands in front of the left one: each ring, then its eye
            *[x for r in h["seats"] for x in sunk("Projector seat", 2.8, mm(r))],
            *[x for r, e in zip(h["rings"], h["eyes"])
              for x in sunk("Projector ring", 2.8, mm(r)) + [layer("Projector eye", "void", 0, 4.0, mm(e))]],
        ]
    layers += [
        # logo: chrome 3.6, the lower feathers 3.4 (level with the green), the roundel 3.6 round a
        # black disc 3.4 where the lettering is
        layer("Logo", "logo_chrome", BASE_TOP, 3.6, mm(logo)),
        layer("Logo lower feathers", "void", 3.4, 4.0, mm(feathers)),
        layer("Logo roundel", "logo_chrome", BASE_TOP, 3.6, mm(roundel)),
        *sunk("Logo centre", 3.4, mm(disc)),
        # grille: black opening 2.0, chrome surround 3.6 and bars 3.4, the driving lamps on brackets
        *sunk("Grille", 2.0, opening),
        # the lamps' brackets stand behind the bars (the owner: the bars are not cut by them)
        *[x for sp in spots for x in sunk("Driving lamp bracket", 3.0, mm(sp["bracket"]))],
        layer("Grille surround", "chrome", BASE_TOP, 3.6, sur),
        *[layer("Grille bar", "chrome", BASE_TOP, 3.4, mm(b)) for b in bars],
    ]
    for sp in spots:
        layers += [
            layer("Driving lamp", "chrome", BASE_TOP, 3.9, mm(sp["disc"])),
            layer("Driving lamp lens", "void", 3.4, 4.0, mm(sp["top"])),
            *sunk("Driving lamp lens ring", 3.0, mm(sp["ring"][0]), holes=[mm(sp["ring"][1])]),
            *sunk("Driving lamp bulb ring", 3.0, mm(sp["bulb"][0]), holes=[mm(sp["bulb"][1])]),
        ]
    for lp in lamps:
        layers += [
            *sunk("Indicator housing", 3.0, mm(lp["ind_house"])),
            layer("Indicator", "orange", BASE_TOP, 3.4, mm(lp["ind"])),
            layer("Fog lamp ring", "chrome", BASE_TOP, 3.4, mm(lp["fog"])),
            *sunk("Fog lamp lens", 2.6, mm(lp["fog_lens"])),
            layer("Fog lamp eye", "void", 0, 4.0, mm(lp["fog_eye"])),
        ]
    layers += [
        # bumper strip: black frame 2.5, chrome bars 3.6
        *sunk("Bumper strip frame", 2.5, frame),
        layer("Bumper strip lower bar", "chrome", BASE_TOP, 3.6, chrome_a),
        layer("Bumper strip upper bar", "chrome", BASE_TOP, 3.6, chrome_b),
        # lower intake: the bar's slot 3.0 (where the bar runs on over the green), the mesh 2.6 with
        # see-through cells and pockets, the frame 3.0 round both strips (the rim, the ledge over the
        # bar, the band under it and the frame band along the bottom), the bar 3.4
        *sunk("Intake bar slot", 3.0, mm(slot)),
        *sunk("Lower intake", 2.6, intake),
        *[layer("Mesh cell", "void", 0, 4.0, mm(c)) for c in cells],
        *[layer("Mesh pocket", "void", BASE_TOP, 4.0, mm(c)) for c in pockets],
        layer("Intake frame", "black", 0, 3.0, intake, holes=[mm(mesh_up[0]), mm(mesh_lo[0])]),
        layer("Intake bar", "chrome", BASE_TOP, 3.4, mm(bar)),
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_green": [0.07, 0.24, 0.2],
              "white": [0.961, 0.961, 0.961], "chrome": [0.957, 0.957, 0.957],
              "orange": [0.867, 0.486, 0.059], "logo_chrome": [0.957, 0.957, 0.957]}
    layers = finish(layers)
    # the owner (MINI review): the black flares and valance stand level with the keyring tab, so
    # every part above the backing is LIFT higher than drawn above (body 3.6, flares 3.4, tab 3.4)
    for l in layers:
        if l["name"] == "Backing" or l["name"].startswith("Keyring tab"):
            continue
        l["z"] = [z + LIFT if z > BASE_TOP + 1e-6 else z for z in l["z"]]
    # the panel line end caps run on past the side into the tab: put it back outside the silhouette
    restore = tab_restore(tab, tab_fillets, layers[0]["outline"])
    layers.append(layer("Keyring tab (restored)", "black", 0, tab_top, restore, holes=[tab_hole]))
    for l in layers:                 # round parts keep their curves
        if any(w in l["name"] for w in ("Headlight", "Projector", "Bulb", "Driving lamp", "Indicator",
                                        "Fog lamp", "Mesh", "Intake bar", "Logo")):
            l["tol"] = 0.002
    return {"name": "mini_cooper_r50", "colors": colors, "layers": layers}
