"""Hyundai Sonata Hybrid 2016 (LF) front, body color charcoal.

Photo: reference/hyundai_sonata_hybrid_front.jpg (1598x2000 px, straight on, studio light, silver
car; printed with a charcoal body at the owner's request). 0.0466 mm per px.

Construction (house style): black backing and keyring tab, charcoal body 3.4 with steps at 3.2 and
3.0, panel lines as 0.40 mm grooves, black housings with coloured inlays.
- Headlights: black housing 2.8 with a chrome brow along the top and the slanted inner edge, the
  projector as a chrome ring round a see-through eye, the high-beam reflector as a small chrome disc
  and the amber strip along the bottom (orange). Lamp chrome is its own part (`headlight_chrome`).
- Grille: hexagonal chrome surround standing 3.6 as the most proud part. The upper opening is a
  honeycomb measured row by row: 13 rows of grey horizontal bars (`grille_grey`, 3.0), every other
  row offset by half a pitch, the columns fanning in towards the bottom as on the car; thin black
  webs (2.6) join the bar ends into hexagons whose cells are pockets (2.0). A blank badge (2.7) where
  the Hyundai logo goes. Under the mesh a body-colour panel (3.0) in a black channel (2.2), and the
  surround's bottom carries a black slot with two dividers.
- Lower bumper: a black slot with a closed section at each end (2.4), deep openings (1.8) and three
  posts (2.6); the lip under it a step lower (3.2).
- Fog intakes: black housing 3.0 with 8 white LED dots in a band (2.6) along the top, a slatted
  opening (floor 2.0, 4 slats 2.4 where the car has 5 finer ones) and a chrome hook along the bottom
  and up the inner corner (3.2).
- Grooves: the hood's front edge from lamp to lamp, the fender-bumper seams from each lamp's outer
  corner to the side, and the tow hook cover ring (left side only).
- Steps: the bumper's side face (3.0) left of the fold from the lamp's outer corner down to the
  intake; the up-facing shelf under each lamp (3.2) between that fold, the diagonal fold and the
  edge from the lamp's inner tip down beside the grille.
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 798.7, 1458.6         # symmetry axis and lowest point (bumper's outer lower corners) (px)
S = 62.5 / 1343.0               # mm per photo pixel (body 127.2 to 1470.2 px wide)
TOP = 872.0                     # where the hood is cut off (px), below the mirrors
GROOVE_W = 0.40 / S             # panel-line grooves are 0.40 mm wide
MIN_W = 0.30 / S                # thinnest rib, rim, wall or gap that prints with a 0.2 nozzle
FIN_W = 0.60 / S                # free-standing bars between see-through openings
SLOT_W = 0.55 / S               # narrowest see-through opening
WEB = 0.32 / S                  # mesh webs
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


def tab_restore(tab, fillets, outline):
    """The keyring tab and its fillets outside the car's side (mm): the side-face step void and the
    fender seam's end cap run on past the side into the tab, so this puts it back to its full height.
    Its inner edge is the finished silhouette between the fillets' tangent points."""
    top, bottom = fillets
    q_top, q_bot = top[-3], bottom[-3]
    side = [p for p in outline if p[0] < -20 and q_bot[1] < p[1] < q_top[1]]
    side.sort(key=lambda p: p[1])
    return top[1:-2][::-1] + [top[0]] + tab[1:-1] + [bottom[0]] + bottom[1:-2] + side


def shift(line, d, towards):
    """An open px polyline moved d px along its normals, to the side of the point `towards`."""
    out = []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        nx, ny = _unit(-(b[1] - a[1]), b[0] - a[0])
        if nx * (towards[0] - x) + ny * (towards[1] - y) < 0:
            nx, ny = -nx, -ny
        out.append((x + nx * d, y + ny * d))
    return out


def run(poly, p, q):
    """The run of a closed point list from the point nearest p to the point nearest q, going forward."""
    n = len(poly)
    i = min(range(n), key=lambda k: math.dist(poly[k], p))
    j = min(range(n), key=lambda k: math.dist(poly[k], q))
    return [poly[(i + k) % n] for k in range((j - i) % n + 1)]


def point_in(p, poly):
    """Even-odd test of a point against a polygon."""
    x, y, hit = p[0], p[1], False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def clear_of(poly, e, gap):
    """Cut a convex px polygon square (vertically or horizontally, whichever keeps more) where it
    comes within gap px of the ellipse e (cx, cy, a, b), so bars and cells end square beside the
    badge and leave no tapering wedge of floor; None when too little is left."""
    cx, cy, a, b = e
    A, B = a + gap, b + gap
    ring = [(cx + A * math.cos(2 * math.pi * i / 720), cy + B * math.sin(2 * math.pi * i / 720)) for i in range(720)]
    inside = lambda p: ((p[0] - cx) / A) ** 2 + ((p[1] - cy) / B) ** 2 < 1.0
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    if not any(inside(p) for p in poly) and not any(min(xs) <= p[0] <= max(xs) and min(ys) <= p[1] <= max(ys)
                                                    and point_in(p, poly) for p in ring):
        return poly
    best = None
    c = centroid(poly)
    band_y = [p for p in ring if min(ys) <= p[1] <= max(ys)]
    band_x = [p for p in ring if min(xs) <= p[0] <= max(xs)]
    if band_y:
        if c[0] < cx:
            xc = min(p[0] for p in band_y)
            q = clip_half(poly, (xc, 0), (xc, 1), (xc - 1, 0))
        else:
            xc = max(p[0] for p in band_y)
            q = clip_half(poly, (xc, 0), (xc, 1), (xc + 1, 0))
        best = q
    if band_x:
        if c[1] < cy:
            yc = min(p[1] for p in band_x)
            q = clip_half(poly, (0, yc), (1, yc), (0, yc - 1))
        else:
            yc = max(p[1] for p in band_x)
            q = clip_half(poly, (0, yc), (1, yc), (0, yc + 1))
        if q and len(q) >= 3 and (not best or len(best) < 3 or area(q) > area(best)):
            best = q
    if not best or len(best) < 3 or width(best) < MIN_W:
        return None
    return best


def away_from_ellipse(poly, e, gap):
    """Cut a convex px polygon straight where it comes within about gap px of the ellipse e
    (cx, cy, a, b): the cut is the tangent of the grown ellipse facing the polygon's centre."""
    cx, cy, a, b = e
    A, B = a + gap, b + gap
    to_u = lambda p: ((p[0] - cx) / A, (p[1] - cy) / B)
    if all(math.hypot(*to_u(p)) >= 1.0 for p in poly) and \
            min(math.hypot(*to_u(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))) for p, q in zip(poly, poly[1:] + poly[:1])) >= 1.0:
        return poly
    k = to_u(centroid(poly))
    m = math.hypot(*k) or 1.0
    d = (k[0] / m, k[1] / m)                         # tangent point on the unit circle
    p0 = (cx + d[0] * A, cy + d[1] * B)
    tangent = (-d[1] * A, d[0] * B)                  # tangent direction mapped back to px
    p1 = (p0[0] + tangent[0], p0[1] + tangent[1])
    return clip_half(poly, p0, p1, (p0[0] + d[0] * A, p0[1] + d[1] * B))


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre. The bottom is the
# bumper's lower edge (per column, where the blue-tinted paint ends over the neutral shadow), the
# lower corners follow the bumper inside the tyres, the side is the row scan (both sides agree to
# 0.5 px about x = 798.7)
SIL = [(CX, 1451.4), (700, 1451.4), (600, 1451.4), (520, 1451.5), (480, 1451.9), (440, 1452.6),
       (415, 1453.6), (395, 1454.4), (372, 1454.8), (360, 1456.3), (345, 1458.2), (330, 1458.6),
       (300, 1457.8), (280, 1457.3), (260, 1456.8), (243, 1456.5), (226, 1455.7), (209, 1454.8),
       (191, 1454.3), (180, 1453.8), (173.4, 1452.6), (166.8, 1451.7), (160.3, 1450.5), (155.2, 1449.5),
       (150.1, 1448.3), (145.5, 1445.8), (141.8, 1442.2), (139.5, 1437.0), (137.7, 1431.7), (136.6, 1425.7),
       (135.7, 1419.7), (134.7, 1413.2), (134.0, 1406.5), (133.0, 1399.5), (131.9, 1390), (131.1, 1380),
       (130.1, 1360), (129.2, 1340), (128.4, 1320), (127.75, 1300), (127.3, 1280), (127.1, 1260),
       (127.1, 1240), (127.2, 1220), (127.5, 1200), (127.85, 1180), (128.5, 1160), (129.6, 1140),
       (131.1, 1120), (133.15, 1100), (135.5, 1080), (137.4, 1072), (138.8, 1064), (140.4, 1056),
       (141.9, 1048), (143.3, 1040), (146.4, 1032), (149.9, 1024), (154.4, 1016), (159.4, 1008),
       (164.2, 1000), (169.1, 992), (174.3, 984), (179.9, 976), (185.4, 968), (191.2, 960), (197.3, 952),
       (202.7, 944), (208.5, 936), (214.1, 928), (219.4, 920), (225.3, 912), (231.6, 904), (235.9, 896),
       (240.5, 888), (244.6, 880), (248.6, TOP), (CX, TOP)]

# the hood's front edge (darkest pixel per column; both sides agree): from inside the headlight's top
# edge, where it meets it, across above the grille
SHUT = [(311.0, 1024.0), (319.4, 1017.9), (334.1, 1013.0), (347.9, 1009.2), (363.0, 1007.0), (377.9, 1005.2),
        (393.0, 1004.0), (408.6, 1002.0), (424.8, 1000.8), (440.5, 998.3), (455.2, 997.0), (470.2, 996.2),
        (500.2, 995.2), (540.0, 994.5), (580.0, 993.9), (620.0, 993.0), (660.0, 992.3), (700.0, 992.0),
        (750.0, 992.0), (CX, 992.0)]
# fender-bumper seam: from the headlight's outer lower corner down and out to the side (darkest pixel
# along it, both sides agree)
FSEAM = [(176.0, 1090.0), (170.0, 1095.5), (162.9, 1101.6), (157.7, 1109.5), (153.0, 1117.9),
         (147.6, 1126.7), (142.9, 1136.1), (138.2, 1145.0), (134.1, 1154.5), (130.0, 1165.0),
         (126.0, 1174.0), (120.0, 1186.0)]
# tow hook cover (left side only): centre line of its round seam
TOW = (471.0, 1269.4, 18.5)            # 0.18 mm out from the measured centre: 0.3 mm of body to the grille

# headlight: the dark edge round it (darkest pixel along the top and bottom edges; the outer side
# along the clear lens's edge), from the top tip along the top edge to the inner tip and back
HEADLIGHT = [(215.0, 938.9), (220.4, 950.0), (228.1, 958.5), (236.7, 965.8), (245.3, 973.2), (254.0, 980.4),
             (263.4, 986.9), (273.3, 993.8), (283.6, 1000.1), (293.5, 1007.0), (303.9, 1014.0), (314.9, 1021.0),
             (324.2, 1028.5), (333.8, 1035.9), (341.9, 1044.7), (349.1, 1054.4), (356.0, 1065.5), (362.9, 1076.5),
             (369.1, 1088.4), (375.8, 1100.1), (382.0, 1112.0), (388.0, 1124.0), (393.0, 1134.0), (397.6, 1143.6),
             (400.6, 1150.5), (400.4, 1155.4), (396.0, 1156.4), (386.7, 1155.0), (375.3, 1152.8), (363.7, 1150.1),
             (351.5, 1148.0), (339.5, 1144.9), (327.5, 1142.1), (315.4, 1139.8), (302.8, 1137.1), (290.0, 1134.0),
             (284.0, 1131.1), (278.2, 1127.4), (272.3, 1124.0), (266.0, 1122.0), (252.8, 1118.8), (239.9, 1115.0),
             (226.9, 1111.9), (214.2, 1107.9), (201.8, 1103.3), (190.0, 1099.4), (180.0, 1096.6), (173.0, 1095.0),
             (170.0, 1088.0), (169.2, 1078.0), (169.6, 1066.0), (170.6, 1053.0), (172.5, 1038.0), (175.5, 1023.0),
             (179.5, 1008.0), (184.0, 994.0), (189.0, 981.0), (195.0, 968.0), (201.0, 957.0), (208.0, 947.0)]
HL_RIM = 6.6                    # black housing edge round the inlays (0.31 mm)
BROW_W = 11.0                   # the chrome brow along the slanted top edge (0.51 mm)
BROW_FROM = (175.5, 1023.0)     # the brow runs from the outer side here over the top tip ...
BROW_TO = (375.8, 1100.1)       # ... down the slanted edge to here, above the amber strip
# projector: chrome ring round a see-through eye (ring 0.42 mm, eye 2.4 mm across)
PROJECTOR = (237.5, 1038.0, 35.0)
EYE_R = 26.0
# the high-beam reflector beside it, a small chrome disc (kept 0.3 mm off the brow)
HIGH_BEAM = (316.0, 1067.0, 10.0)
# amber strip along the bottom (orange): its top edge from the photo, its bottom and inner end kept
# HL_RIM inside the housing's edge
AMBER = [(284.0, 1112.0), (300.0, 1114.0), (330.0, 1119.0), (360.0, 1124.5), (379.0, 1128.5), (386.0, 1137.0),
         (389.5, 1145.5), (384.0, 1148.2), (370.0, 1145.0), (345.6, 1139.6), (321.5, 1134.6), (302.8, 1130.6),
         (290.0, 1127.4), (284.0, 1124.4)]

# grille: the chrome surround's outer edge (its dark seam: darkest pixel along the normals; both
# sides agree) and its inner edge (where the chrome ends over the dark mesh and channel). The surround
# is 0.9 mm wide at the top, 0.7 mm along the lower slanted sides
G_OUT = [(CX, 1032.0), (750, 1032.5), (700, 1033.0), (650, 1033.8), (600, 1034.5), (550, 1036.0), (520, 1037.0),
         (500, 1038.0), (480, 1039.2), (469.8, 1040.2), (464.0, 1043.1), (458.4, 1046.9), (453.7, 1049.7),
         (448.5, 1052.8), (443.0, 1056.0), (439.0, 1060.0), (435.0, 1064.0), (432.0, 1068.7), (427.5, 1073.1),
         (423.0, 1078.5), (420.0, 1084.8), (419.0, 1090.9), (419.0, 1097.1), (420.9, 1103.1), (424.3, 1111.4),
         (427.9, 1120.0), (431.6, 1129.0), (435.5, 1138.0), (439.2, 1147.0), (443.2, 1156.6), (447.0, 1163.7),
         (450.3, 1171.0), (454.0, 1178.0), (457.0, 1183.9), (459.9, 1190.2), (463.0, 1196.2), (467.0, 1202.9),
         (471.0, 1209.5), (474.5, 1216.4), (478.2, 1223.4), (482.3, 1230.2), (486.5, 1237.1), (490.0, 1243.2),
         (494.0, 1249.1), (497.5, 1255.5), (501.1, 1261.3), (504.8, 1267.4), (508.8, 1273.4), (512.6, 1279.6),
         (516.7, 1285.7), (520.9, 1291.9), (525.0, 1298.0), (529.6, 1304.0), (534.1, 1310.2), (539.0, 1316.1),
         (543.9, 1321.1), (549.1, 1325.6), (555.4, 1329.1), (561.8, 1332.0), (568.1, 1334.7), (575.0, 1336.0),
         (587.5, 1337.2), (600.0, 1338.0), (625.0, 1338.7), (650.0, 1339.0), (700.0, 1339.8), (CX, 1340.0)]
G_IN = [(CX, 1051.8), (750, 1051.8), (700, 1052.2), (650, 1052.8), (600, 1053.5), (550, 1054.5), (520, 1055.0),
        (500, 1055.5), (486, 1056.3), (477.2, 1057.6), (468.0, 1062.8), (463.0, 1066.0), (459.4, 1069.0),
        (455.5, 1071.9), (450.5, 1076.4), (446.0, 1080.8), (442.0, 1085.6), (439.6, 1090.0), (439.0, 1094.8),
        (439.4, 1100.4), (440.9, 1105.2), (442.5, 1110.4), (444.6, 1115.6), (446.5, 1120.9), (448.7, 1126.2),
        (451.2, 1131.7), (453.9, 1137.1), (456.0, 1142.4), (458.4, 1147.7), (461.2, 1153.3), (463.8, 1159.3),
        (466.2, 1164.9), (469.1, 1170.4), (471.7, 1176.5), (475.0, 1182.7), (477.8, 1188.3), (479.8, 1192.5),
        (482.0, 1196.8), (484.7, 1201.8), (487.2, 1207.0), (489.8, 1211.5), (491.9, 1215.8), (494.2, 1220.1),
        (496.8, 1224.8), (499.6, 1229.6), (502.8, 1235.3), (506.2, 1241.7), (509.9, 1248.0), (513.3, 1253.9),
        (517.0, 1259.7), (520.8, 1265.7), (524.7, 1271.8), (528.8, 1277.7), (532.7, 1283.9), (536.6, 1289.4),
        (539.9, 1293.4), (543.1, 1297.2), (546.3, 1300.4), (551.3, 1304.6), (555.7, 1307.8), (559.9, 1310.3),
        (564.8, 1312.3), (569.6, 1314.1), (574.0, 1315.1), (578.0, 1316.1), (590.0, 1317.8), (600.0, 1318.5),
        (650.0, 1319.2), (700.0, 1319.7), (CX, 1320.0)]
# body-colour panel under the mesh, in a dark channel inside the surround (first bright pixel after
# the channel, per row down its side and per column along the top and bottom)
PANEL = [(CX, 1209.3), (740, 1209.2), (700, 1209.0), (640, 1208.0), (600, 1207.0), (560, 1206.0),
         (530, 1205.5), (514.5, 1205.5), (511.0, 1206.4), (509.8, 1208.5), (511.2, 1212.0), (515.0, 1220.0),
         (519.2, 1228.0), (523.4, 1236.0), (527.7, 1244.0), (531.8, 1252.0), (536.6, 1260.0), (542.0, 1268.0),
         (547.8, 1276.0), (554.1, 1284.0), (561.2, 1292.0), (566.2, 1296.0), (571.4, 1299.8), (578.0, 1302.6),
         (590.0, 1305.0), (600.0, 1306.0), (640.0, 1307.7), (700.0, 1308.8), (CX, 1309.5)]
MESH_BOT = 1205.5               # the mesh's lower black band ends here, where the channel begins
# mesh: 13 rows of grey bars, y = 1065.8 + 10.65 r; bar centres x = CX + j * (98.7 - 1.38 r), j whole on
# odd rows and half on even ones (the columns fan in towards the bottom, both sides agree to a pixel).
# The bars are the flat tops and bottoms of the honeycomb cells, the slanted webs join their ends.
MESH_Y0, MESH_DY = 1065.8, 10.65
MESH_P0, MESH_DP = 98.7, 1.38
MESH_ROWS = 13
BAR_L = 28.0                    # bar length (1.3 mm)
BAR_H = 7.0                     # bar height (0.33 mm; 0.28 on the car)
# Hyundai emblem: a blank oval badge recess (outer edge of its chrome ring)
BADGE = (CX, 1118.5, 67.5, 32.5)
# the slot in the surround's bottom (0.31 mm, between chrome bars of 0.3) with two dividers
G_SLOT_X0 = 585.0               # its rounded left end
G_SLOT_DIV = 700.0              # divider (and its mirror)
G_SLOT_W = 6.6

# lower grille: a black slot across the bumper (first dark pixel per column, both sides agree), its
# left end tapering along the bumper's sweep; closed sections out to x 541, then deep openings
# between posts at 606 (slanted) and the middle
LSLOT = [(CX, 1380.5), (700, 1380.5), (600, 1380.6), (540, 1381.0), (500, 1381.5), (480, 1382.8),
         (472, 1384.0), (464, 1386.0), (456, 1389.0), (448, 1393.0), (440, 1397.0), (432, 1402.0),
         (426, 1406.3), (421.5, 1409.0), (440, 1409.0), (500, 1409.0), (600, 1409.0), (CX, 1409.0)]
LSLOT_DEEP_X = ((541.0, 1380.0), (548.0, 1409.0))   # slanted edge where the deep opening begins
LSLOT_POSTS = [((603.0, 1378.0), (611.5, 1411.0)), ((CX, 1378.0), (CX, 1411.0))]
LSLOT_POST_W = 0.35 / S

# fog intake: its dark outer line (darkest pixel along the normals; both sides agree)
INTAKE = [(194.0, 1264.5), (201.0, 1262.8), (208.0, 1262.2), (215.0, 1263.0), (230.0, 1266.0), (250.0, 1270.0),
          (270.0, 1275.0), (290.0, 1280.3), (310.0, 1285.0), (330.0, 1290.0), (350.0, 1295.5), (375.0, 1303.0),
          (394.0, 1311.0), (411.6, 1320.5), (423.9, 1327.2), (433.0, 1333.5), (438.5, 1339.5), (441.0, 1345.0),
          (437.5, 1348.3), (430.7, 1353.1), (422.1, 1358.0), (415.1, 1363.0), (406.7, 1368.9), (398.3, 1373.5),
          (390.0, 1378.5), (382.1, 1384.0), (374.3, 1389.1), (365.0, 1393.5), (355.0, 1397.0), (345.0, 1398.8),
          (335.0, 1399.0), (320.0, 1398.2), (300.0, 1396.2), (280.0, 1394.2), (260.0, 1392.0), (240.0, 1389.8),
          (220.0, 1386.4), (200.0, 1383.2), (185.0, 1380.8), (172.0, 1378.0), (164.0, 1375.0), (159.5, 1370.0),
          (158.0, 1364.0), (158.3, 1358.0), (159.6, 1352.0), (161.0, 1345.0), (162.5, 1337.5), (164.0, 1330.0),
          (166.0, 1322.0), (168.5, 1313.0), (171.5, 1303.5), (175.0, 1295.0), (179.0, 1285.5), (183.5, 1277.0),
          (188.5, 1270.0)]
FOG_RIM = 8.0                   # the housing's dark frame (0.37 mm)
# the LED band's lower lip (a light line in the photo, measured per column)
LIP = ((150.0, 1278.5), (450.0, 1352.0))
# 8 LED dots (centres of the bright blobs), drawn 0.75 x 0.37 mm with 0.4 mm between them
LEDS = [(209.4, 1276.6), (232.1, 1280.9), (256.7, 1286.2), (281.4, 1292.0), (307.5, 1298.5), (331.4, 1304.8),
        (357.8, 1311.5), (382.9, 1318.2)]
LED_W, LED_H = 16.0, 8.0
# slats in the opening: the car has 5 (0.13 mm) 0.6 mm apart between x 212 and 305; drawn as 4 of
# 0.33 mm, evenly spread between the lip and the chrome hook
SLAT_X = (212.0, 306.0)
SLAT_SLOPES = [0.19, 0.178, 0.166, 0.154]           # they fan out a little, as the real ones (gaps stay 0.3 mm)
SLAT_Y240 = [1315.2, 1329.0, 1342.8, 1356.6]       # centre rows at x = 240
SLAT_W = 6.5                    # 0.30 mm
# chrome hook: a line along the opening's bottom (0.14 mm on the car, drawn 0.33) that widens into a
# wedge up the inner corner (the bright pixels)
HOOK = [(200.0, 1368.5), (260.0, 1374.2), (320.0, 1379.6), (334.0, 1380.4), (352.0, 1368.5), (366.0, 1358.0),
        (377.0, 1349.5), (401.0, 1348.0), (396.0, 1356.0), (382.0, 1366.5), (366.0, 1377.0), (350.0, 1384.6),
        (340.0, 1387.4), (320.0, 1386.8), (260.0, 1381.3), (200.0, 1375.5)]

# folds (steepest brightness change, both sides agree), shown as steps
# the bumper's side face, left of the fold from the lamp's outer corner down to the intake: 3.0
SIDE_FOLD = [(171.0, 1094.0), (166.5, 1100), (169, 1112), (171, 1124), (174, 1136), (176, 1148), (179, 1160),
             (180.5, 1172), (181.3, 1184), (183, 1196), (184, 1208), (185.6, 1220), (187, 1232), (188.6, 1246),
             (190.5, 1259), (192.5, 1268)]
# the shelf under the lamp, above the diagonal fold and left of the edge from the lamp's inner tip: 3.2
SHELF_FOLD = [(180.8, 1170), (195, 1178), (210, 1183), (225, 1187), (240, 1191), (255, 1194), (270, 1198),
              (285, 1202), (300, 1206), (315, 1210), (330, 1213), (345, 1217), (360, 1220), (380, 1224),
              (400, 1228), (420, 1231), (445, 1233.5), (464.5, 1234.5)]
TIP_EDGE = [(464.5, 1234.5), (463.5, 1226), (461, 1214), (456, 1206), (451, 1198), (444, 1190), (436, 1182),
            (427, 1174), (416, 1166), (405, 1159), (398, 1152)]
# the lip under the bumper turns under at the crease along the highlight: 3.2 below it
LIP_CREASE = [(CX, 1426.5), (700, 1426.5), (600, 1426.6), (500, 1427.4), (440, 1429.4), (400, 1433.0),
              (360, 1437.8), (320, 1439.6), (280, 1438.4), (240, 1435.4), (200, 1432.0), (170, 1432.6),
              (152, 1435.0), (139.0, 1438.0)]


LINES = {                           # name: (px line, how it ends); the hood edge runs lamp to lamp
    "hood front edge": (SHUT + flip(SHUT)[1:], "inside"),
    "fender seam": (FSEAM, "edge"),
}


def bar(cx, cy, length, h):
    return [(cx - length / 2, cy - h / 2), (cx + length / 2, cy - h / 2), (cx + length / 2, cy + h / 2),
            (cx - length / 2, cy + h / 2)]


def mesh_x(r, j):
    return CX + j * (MESH_P0 - MESH_DP * r)


def mesh_y(r):
    return MESH_Y0 + MESH_DY * r


def mesh_parts(region, frame_clip):
    """The honeycomb: grey bars (clipped to the opening grown under the frame) and the cells between
    them (hexagons whose flat tops and bottoms are bars and whose points are the ends of the bars in
    the row between), inset by half a web and clipped to the opening inset by MIN_W, away from the
    badge."""
    bars, cells = [], []
    rng = range(-12, 13)
    for r in range(MESH_ROWS):
        for k in rng:
            j = k if r % 2 else k + 0.5
            b = clip_convex(bar(mesh_x(r, j), mesh_y(r), BAR_L, BAR_H), frame_clip)
            if not b:
                continue
            b = clear_of(b, BADGE, MIN_W)
            if b and len(b) >= 3 and area(b) > 0.4 * BAR_L * BAR_H and math.dist(*sorted(b)[::len(b) - 1]) > MIN_W:
                bars.append(b)
    for r in range(-2, MESH_ROWS):
        for k in rng:
            j = k if r % 2 else k + 0.5
            hx = lambda rr, jj, side: mesh_x(rr, jj) + side * BAR_L / 2
            hexa = [(hx(r, j, -1), mesh_y(r)), (hx(r, j, 1), mesh_y(r)), (hx(r + 1, j + 0.5, -1), mesh_y(r + 1)),
                    (hx(r + 2, j, 1), mesh_y(r + 2)), (hx(r + 2, j, -1), mesh_y(r + 2)),
                    (hx(r + 1, j - 0.5, 1), mesh_y(r + 1))]
            c = inset(hexa, WEB / 2)
            if len(c) < 3:
                continue
            c = clip_convex(c, region)
            if not c:
                continue
            c = clear_of(c, BADGE, MIN_W)
            if c and len(c) >= 3 and width(c) >= MIN_W and area(c) * S * S > 0.03:
                cells.append(c)
    return bars, cells


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    y = BOT - hole_y
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(SIL[::-1], SIL[::-1][1:])
                  if y0 <= y <= y1 and x0 < CX and x1 < CX)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4                    # the owner: tab and body at one height (Cupra review)

    # --- shapes ---------------------------------------------------------------------------------
    hl_l, hl_r = pair(HEADLIGHT)
    g_out, g_in, panel = sym(G_OUT), sym(G_IN), sym(PANEL)
    in_l, in_r = pair(INTAKE)
    lslot = sym(LSLOT)
    px_polys = [outline, hl_l, hl_r, g_out, g_in, panel, lslot, in_l, in_r]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # --- headlights -------------------------------------------------------------------------------
    hl = sm(hl_l)
    inner_pt = (280.0, 1070.0)
    edge = run(hl, BROW_FROM, BROW_TO)               # outer side, over the top tip, down the slanted edge
    brow_out = shift(edge, HL_RIM, inner_pt)
    cx, cy, r = PROJECTOR
    ra = r + MIN_W + 0.5                             # the brow keeps 0.3 mm off the projector ring
    slanted = [p for p in edge if p[0] > 280.0]
    brow_in = shift(slanted, HL_RIM + BROW_W, inner_pt)[::-1]
    a_start = math.degrees(math.atan2(brow_in[-1][1] - cy, brow_in[-1][0] - cx)) % 360
    brow_in += arc(cx, cy, ra, a_start, 198.0, 16)[1:]
    brow = tidy(untangle(brow_out + brow_in))
    ring = circ(cx, cy, r, 96)
    eye = circ(cx, cy, EYE_R, 96)
    high = circ(*HIGH_BEAM, n=48)
    amber = rounded(AMBER, 2.0, 4)

    # --- grille -----------------------------------------------------------------------------------
    gi = sm(g_in)
    mesh_poly = clip_half(gi, (0, MESH_BOT), (1, MESH_BOT), (CX, 1100))
    region = inset(mesh_poly, MIN_W)
    frame_clip = clip_half(offset(gi, -1.5), (0, MESH_BOT - 1.0), (1, MESH_BOT - 1.0), (CX, 1100))
    bars, cells = mesh_parts(region, frame_clip)
    badge = ellipse(*BADGE, n=120)
    # the surround's bottom slot: between the inner and outer bottom edges, split by the dividers
    go = sm(g_out)
    gib = sorted(p for p in G_IN if p[1] > 1310)
    gob = sorted(p for p in G_OUT if p[1] > 1330)
    ymid = lambda x: (interp(gib, x) + interp(gob, x)) / 2
    xs = [G_SLOT_X0 + 4 * k for k in range(int((CX - G_SLOT_X0) / 4) + 1)] + [CX]
    centre = [(x, ymid(x)) for x in xs]
    full = centre + [(2 * CX - x, y) for x, y in centre[::-1][1:]]
    slot = stroke(full, G_SLOT_W)
    cap = lambda p: circ(p[0], p[1], G_SLOT_W / 2, 24)
    slot_pieces = []
    cuts = [G_SLOT_DIV, 2 * CX - G_SLOT_DIV]
    dw = MIN_W / 2 + 0.2
    bounds = [(G_SLOT_X0 - 10, cuts[0] - dw), (cuts[0] + dw, cuts[1] - dw), (cuts[1] + dw, 2 * CX - G_SLOT_X0 + 10)]
    for x0, x1 in bounds:
        p = clip_half(clip_half(slot, (x0, 0), (x0, 1), (x0 + 1, 0)), (x1, 0), (x1, 1), (x1 - 1, 0))
        slot_pieces.append(p)
    ends = [cap(full[0]), cap(full[-1])]

    # --- lower slot ---------------------------------------------------------------------------------
    (a, b) = LSLOT_DEEP_X
    deep = clip_half(clip_half(sm(lslot), a, b, (CX, 1395)), (2 * CX - a[0], a[1]), (2 * CX - b[0], b[1]), (CX, 1395))
    deep = tidy(deep)
    posts = []
    for p, q in LSLOT_POSTS:
        st = stroke([p, q], LSLOT_POST_W)
        posts.append(st)
        if p[0] != CX:
            posts.append(flip(st))
    lclip = hull(offset(sm(lslot), -1.5))            # posts tuck 1.5 px under the body
    posts = [clip_convex(p, lclip) for p in posts]

    # --- fog intakes ----------------------------------------------------------------------------------
    fog = sm(in_l)
    fog_in = tidy(untangle(offset(fog, FOG_RIM)))
    band = tidy(clip_half(fog_in, LIP[0], LIP[1], (300, 1250)))
    # the opening: inside the frame, under the lip, above the hook
    hook = rounded(HOOK, 2.5, 4)
    opening = tidy(clip_half(fog_in, LIP[0], LIP[1], (300, 1360)))
    # the dots sit against the band's top edge (1 px into the frame, so no hairline of band above them)
    top_y = lambda x: interp(INTAKE[:13], x) + FOG_RIM / math.cos(math.atan(0.25)) - 1.0
    leds = [box(x - LED_W / 2, top_y(x), x + LED_W / 2, top_y(x) + LED_H, 2.5) for x, _ in LEDS]
    slats = []
    for yc, slope in zip(SLAT_Y240, SLAT_SLOPES):
        line = [(x, yc + slope * (x - 240)) for x in SLAT_X]
        s = stroke(line, SLAT_W)
        s = clip_convex(s, hull(offset(opening, -1.5)))
        if s:
            slats.append(s)
    # under the hook the frame stays at the housing's height: the hook's lower edge, then round
    # outside the intake, clipped to it; right of the wedge it follows the lip
    under = HOOK[len(HOOK) // 2:][::-1] + [(401.0, 1348.0), (404.0, 1340.7), (470.0, 1356.9), (470.0, 1430.0),
                                           (140.0, 1430.0), (140.0, 1376.0)]
    under = tidy(clip_convex(under, hull(fog)))

    # --- steps ----------------------------------------------------------------------------------------
    # (its edge runs 3 px into the intake, which fills its own shape again)
    side_face = SIDE_FOLD + [(x + 3.0, y) for x, y in INTAKE[::-1] if x < 186 and 1272 < y < 1376] + \
        [(160.0, 1377.0), (100.0, 1377.0), (100.0, 1200.0)] + FSEAM[::-1]
    shelf = [(175.0, 1092.0)] + SIDE_FOLD[1:5] + SHELF_FOLD + TIP_EDGE[1:] + [(392.0, 1148.0), (300.0, 1130.0),
                                                                             (220.0, 1105.0), (176.0, 1092.0)]
    lip = LIP_CREASE + [(120.0, 1438.0), (120.0, 1490.0), (CX, 1490.0)]
    lip_full = lip[:-1] + flip(lip)[1:-1]

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through --------
    grooves, gaps, caps = [], [], []
    for name, (line, end) in LINES.items():
        if end == "inside":                  # one line from lamp to lamp, both ends inside a lamp
            g = stroke(smooth_line(line))
            grooves.append((name, mm(g), []))
            gaps.append((name, mm(g), []))
            continue
        for ln in (smooth_line(line), smooth_line(flip(line)[::-1])):
            g, c = groove(ln, outline_px)
            grooves.append((name, mm(g), []))
            gaps.append((name, mm(stroke(ln)), []))
            caps += [mm(q) for q in c]
    tx, ty, tr = TOW
    tow_ring = (mm(circ(tx, ty, tr + GROOVE_W / 2, 72)), [mm(circ(tx, ty, tr - GROOVE_W / 2, 72))])
    grooves.append(("tow hook cover", *tow_ring))
    gaps.append(("tow hook cover", *tow_ring))

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    L = lambda pts: [mm(pts), mm(flip(pts))]         # a left-side px polygon and its mirror, in mm
    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included, level with the body's top
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4; the bumper's side face 3.0, the shelf under each lamp and the lip 3.2
        layer("Body", "body_charcoal", BASE_TOP, 3.4, outline),
        *[layer("Bumper side face", "void", 3.0, 4.0, q) for q in L(side_face)],
        *[layer("Shelf under the lamp", "void", 3.2, 4.0, q) for q in L(shelf)],
        layer("Lower lip", "void", 3.2, 4.0, mm(lip_full)),
        # panel lines before every part they run into, so each part fills its own shape again
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g, holes=h) for n, g, h in grooves],
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g, holes=h) for n, g, h in gaps],
        # headlights: black housing 2.8, chrome brow, projector ring and high-beam disc 3.0 (the
        # projector's eye see-through), amber strip 3.0
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *[layer("Headlight brow", "headlight_chrome", BASE_TOP, 3.0, q) for q in L(brow)],
        *[layer("Projector ring", "headlight_chrome", BASE_TOP, 3.0, q) for q in L(ring)],
        *[layer("High beam", "headlight_chrome", BASE_TOP, 3.0, q) for q in L(high)],
        *[layer("Amber", "orange", BASE_TOP, 3.0, q) for q in L(amber)],
        *[layer("Headlight eye", "void", 0, 4.0, q) for q in L(eye)],
        # grille: black 2.6 (mesh webs and the channel round the panel), cells 2.0, badge recess 2.3,
        # grey bars 3.0, body-colour panel 3.0, chrome surround 3.6 with a black slot (2.8) in its bottom
        *sunk("Grille", 2.6, g_in),
        *[layer("Mesh cell", "void", 2.0, 4.0, mm(c)) for c in cells],
        layer("Badge recess", "void", 2.3, 4.0, mm(badge)),
        *[layer("Mesh bar", "grille_grey", BASE_TOP, 3.0, mm(b)) for b in bars],
        layer("Panel", "body_charcoal", BASE_TOP, 3.0, panel),
        layer("Grille surround", "chrome", BASE_TOP, 3.6, g_out, holes=[g_in]),
        *[q for i, p in enumerate(slot_pieces) for q in sunk(f"Grille slot {i}", 2.8, mm(p))],
        *[q for i, p in enumerate(ends) for q in sunk(f"Grille slot end {i}", 2.8, mm(p))],
        # lower slot: closed ends 2.4, deep openings 1.8, posts 2.6
        *sunk("Lower slot", 2.4, lslot),
        layer("Lower slot opening", "void", 1.8, 4.0, mm(deep)),
        *[layer("Lower slot post", "black", 0, 2.6, mm(p)) for p in posts],
        # fog intakes: black housing 3.0, LED band 2.6 with white LEDs 3.0, opening 2.0 with slats
        # 2.4, chrome hook 3.2
        *sunk("Fog intake L", 3.0, in_l),
        *sunk("Fog intake R", 3.0, in_r),
        *[layer("LED band", "void", 2.6, 4.0, q) for q in L(band)],
        *[layer("Intake opening", "void", 2.0, 4.0, q) for q in L(opening)],
        *[layer("Intake frame under the hook", "black", 0, 3.0, q) for q in L(under)],
        *[layer("Intake slat", "black", 0, 2.4, q) for s in slats for q in L(s)],
        *[layer("LED", "white", BASE_TOP, 3.0, q) for d in leds for q in L(d)],
        *[layer("Intake hook", "chrome", BASE_TOP, 3.2, q) for q in L(hook)],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_charcoal": [0.21, 0.22, 0.23],
              "chrome": [0.957, 0.957, 0.957], "headlight_chrome": [0.957, 0.957, 0.957],
              "grille_grey": [0.271, 0.271, 0.271], "white": [0.961, 0.961, 0.961],
              "orange": [0.867, 0.486, 0.059]}
    layers = finish(layers)
    # the side-face void and the fender seam's end caps run on past the side into the tab: put the tab
    # back outside the finished silhouette
    restore = tab_restore(tab, tab_fillets, layers[0]["outline"])
    layers.append(layer("Keyring tab (restored)", "black", 0, tab_top, restore, holes=[tab_hole]))
    for l in layers:                 # small round inlays keep their curves
        if l["name"] in ("Projector ring", "High beam", "Headlight eye", "Badge recess", "LED", "Amber",
                         "Headlight brow"):
            l["tol"] = 0.002
    return {"name": "hyundai_sonata_hybrid_2016", "colors": colors, "layers": layers}

