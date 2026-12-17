"""Toyota Prius 2006 (XW20 facelift) front, body color red.

Photo: reference/toyota_prius_2006_front.jpg (1598x2000 px, straight on, studio light, red car).
Coordinates below are photo pixels of the left half (the car's right side); the right half is its
mirror image. Both sides were measured and agree to about a pixel round the axis x = 798.5.

Construction (house style, as the Camry 2006): black backing 1.5 and keyring tab 3.4, red body 3.4
with 3.2 steps, black housings and pockets, chrome and orange inlays.
- Painted parts are red: hood, fenders and the bumper face 3.4; the shelf under the headlights and
  the grille (down to the bumper's top crease) and the pocket round each fog lamp end of the lower
  intake, with the sill under the intake down to the lower crease, 3.2.
- Grooves 0.40 mm (black floor 2.5): hood-fender lines from the top edge into each headlight's top,
  the hood's front edge from headlight to headlight over the grille, the fender-bumper seams from
  each headlight's outer bottom corner out to the side, and the tow hook cover ring (on the car's
  left only, the photo's right).
- Headlights: black housing 2.8; the amber upper reflector and the amber side marker strip as orange
  inlays, the chrome divider and the low beam reflector as one chrome inlay (`headlight_chrome`) with
  a see-through eye at the bulb.
- Grille: two black slots (floor 2.0) under the hood's edge with the red bar between them (3.0).
- No badge recess (owner's choice for this car): the hood is left flat and the owner sticks the
  Toyota logo on top of the red body.
- Lower intake: black floor 2.0 with four black louvre slats and the rims along the top and bottom
  edges (2.6), three posts each side; round fog lamps as chrome lenses (`fog_chrome`, 3.0) with
  the projector as a black dot.
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm (see CLAUDE.md, Printable widths).
"""
import math
import sys
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 798.5, 1541.5         # symmetry axis and lowest point (bumper's bottom edge at the centre) (px)
S = 62.5 / 1282.0               # mm per photo pixel (body 157.5 to 1439.5 px wide)
TOP = 925.0                     # where the hood is cut off (px), 2 mm above the headlights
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



# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre: the bottom is the
# bumper's lower edge (lowest red pixel per column; both sides agree to a pixel), the side per row
# (outermost car pixel; both sides agree). At the bottom corner the bumper's side runs inside the
# tyre beside it (traced on the red, not the row scan). The kink at y 1001 is on both sides.
SIL = [(CX, BOT), (760, 1541.5), (720, 1541.3), (680, 1540.5), (640, 1539.5), (600, 1538.5),
       (560, 1536.6), (520, 1535.3), (480, 1533.5), (440, 1531.6), (400, 1529.5), (370, 1527.0),
       (340, 1525.6), (320, 1527.9), (300, 1529.3), (280, 1527.4), (260, 1525.0), (245, 1523.0),
       (230, 1520.0), (220, 1517.5), (210, 1514.5), (200, 1510.6), (194.2, 1505), (190.7, 1500),
       (185.7, 1490), (182.6, 1480), (179.6, 1470), (176.6, 1460), (174.2, 1450), (172.2, 1440),
       (170.3, 1430), (168.4, 1420), (166.6, 1410), (165.0, 1400), (163.8, 1390), (162.9, 1380),
       (162.0, 1370), (161.0, 1360), (160.2, 1350), (159.4, 1340), (158.6, 1325), (157.9, 1310),
       (157.7, 1290), (157.7, 1270), (158.1, 1250), (158.7, 1235), (159.3, 1220), (160.4, 1205),
       (161.6, 1190), (162.6, 1175), (164.0, 1160), (165.6, 1150), (167.0, 1140), (168.6, 1130),
       (170.5, 1120), (173.0, 1110), (175.8, 1100), (178.6, 1090), (181.9, 1080), (185.4, 1070),
       (188.8, 1060), (192.2, 1050), (195.0, 1042), (198.0, 1033), (201.0, 1027), (203.5, 1021),
       (206.5, 1015), (209.5, 1010), (211.2, 1005), (213.5, 1001.5), (216.5, 999), (218.0, 994),
       (220.5, 985), (222.7, 980), (224.5, 975), (226.2, 970), (228.2, 965), (229.9, 960),
       (231.8, 955), (233.8, 950), (235.8, 945), (237.8, 940), (239.8, 935), (241.3, 930),
       (242.7, TOP), (CX, TOP)]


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


# owner's request: the top corners rounded (R 2.5 mm), so the hood-fender lines leave through the
# curve instead of the straight cut
TOP_R = 2.5 / S
SIL = fillet(SIL, len(SIL) - 2, TOP_R)

# hood-fender line (darkest pixel per row; both sides agree to 0.4 px), from above the cut down into
# the headlight's top edge
HOOD_FENDER = [(272.5, 917), (271.0, 920), (269.9, 923), (268.7, 927), (267.8, 930), (266.9, 933),
               (266.2, 936), (265.5, 939), (264.9, 942), (264.4, 945), (263.9, 948), (263.3, 951),
               (262.9, 954), (262.3, 957), (261.9, 960), (261.5, 963), (261.1, 966.5), (260.8, 970)]
# fender-bumper seam: from the headlight's outer bottom corner down and out to the side (darkest
# pixels per row on the slant, per column along the bottom; both sides agree)
FSEAM = [(218, 1140), (213.2, 1146), (210, 1149), (207, 1152), (204.6, 1155), (202, 1158),
         (199.6, 1161), (197.2, 1164), (195, 1167), (192.6, 1170), (190.2, 1173), (188, 1176),
         (185.8, 1179), (183.4, 1182), (180, 1186.6), (176, 1188), (172, 1187.2), (168, 1186),
         (164, 1184.6), (160, 1183.6), (152, 1182.4)]
# the hood's front edge: the dark gap between the hood and the grille's top lip (centre of the dark
# band per column, both sides), from inside the headlight to the centre (mirrored on)
SHUT = [(405, 1139.4), (412, 1140.2), (420, 1140.7), (430, 1141.3), (440, 1141.9), (450, 1142.6),
        (470, 1143.8), (485, 1144.8), (500, 1145.7), (515, 1146.8), (530, 1147.6), (545, 1148.4),
        (560, 1149.3), (575, 1150.2), (590, 1151.1), (605, 1151.9), (620, 1152.7), (635, 1153.5),
        (650, 1154.2), (665, 1155.0), (680, 1155.7), (695, 1156.3), (710, 1156.9), (725, 1157.5),
        (740, 1158.0), (755, 1158.4), (770, 1158.9), (785, 1159.1), (CX, 1159.1)]
# tow hook cover (the car's left only, the photo's right): centre line of its round seam
TOW = (1170.5, 1316.0, 19.3)

# crease along the bumper's top: the lit shelf under the headlights and grille turns down into the
# bumper face (steepest fall per column, both sides agree); it starts in the headlight's bottom
# outer corner
CREASE = [(222, 1146), (223.5, 1166), (225, 1174), (228, 1181), (232, 1187.5), (240, 1195),
          (248, 1200), (256, 1203.5), (264, 1207.5), (272, 1210.5), (280, 1212.4), (300, 1216.6),
          (320, 1220.2), (340, 1223.0), (360, 1225.6), (380, 1227.9), (400, 1230.2), (420, 1232.1),
          (440, 1234.0), (460, 1235.9), (480, 1237.7), (500, 1239.4), (520, 1240.8), (540, 1242.4),
          (560, 1243.9), (580, 1245.4), (600, 1246.8), (620, 1248.0), (640, 1249.5), (660, 1250.8),
          (680, 1251.8), (700, 1252.9), (720, 1253.8), (740, 1254.7), (760, 1255.4), (780, 1255.9),
          (CX, 1256.4)]

# headlight: the dark edge round it (darkest pixel per column along the top and bottom, per row
# down the sides; both sides agree to half a pixel)
HEADLIGHT = [(244.0, 970.0), (250, 967.0), (255, 965.9), (260, 964.7), (265, 964.5), (270, 964.4),
             (275, 964.6), (280, 965.1), (285, 965.7), (290, 966.6), (295, 967.5), (300, 968.5),
             (305, 969.6), (310, 970.8), (315, 972.0), (320, 973.6), (325, 975.0), (330, 976.6),
             (335, 978.5), (340, 981.2), (344.5, 985), (348.0, 990), (350.5, 995), (353.0, 1000),
             (357.8, 1010), (362.4, 1020), (366.9, 1030), (371.2, 1040), (375.7, 1050), (379.9, 1060),
             (384.2, 1070), (388.4, 1080), (392.6, 1090), (396.9, 1100), (401.1, 1110), (405.1, 1120),
             (409.2, 1130), (413.0, 1140), (416.0, 1150), (419.0, 1160), (421.5, 1166), (423.1, 1171),
             (424.5, 1176), (425.1, 1181), (424.6, 1186), (421.5, 1189.6), (415, 1191.0), (405, 1190.6),
             (395, 1189.6), (385, 1188.3), (375, 1187.2), (365, 1186.0), (355, 1184.8), (345, 1183.6),
             (335, 1182.3), (325, 1180.9), (315, 1179.5), (305, 1178.0), (295, 1176.5), (285, 1174.9),
             (275, 1172.9), (265, 1170.9), (255, 1168.8), (245, 1166.0), (237, 1163.2), (230, 1159.8),
             (225, 1156.0), (220, 1151.5), (216.3, 1147.8), (214.0, 1144), (213.2, 1135), (212.7, 1125),
             (212.6, 1115), (212.8, 1105), (213.3, 1095), (214.1, 1085), (215.0, 1075), (215.8, 1065),
             (216.9, 1055), (218.7, 1045), (220.6, 1035), (222.8, 1025), (224.8, 1015), (226.8, 1005),
             (228.5, 997), (230.4, 990), (232.5, 984), (235.5, 978), (239.0, 973.5)]
HL_WALL = 7.0                    # black housing left round the inlays (0.34 mm)
# the amber upper reflector (orange) above the chrome divider; their split runs down to the inside
AMBER_LOW = ((220, 1033.4), (380, 1052.6))      # bottom edge of the amber chamber
CHROME_TOP = ((220, 1041.4), (380, 1060.6))     # top edge of the chrome divider
# the amber side marker along the outer side, under the divider: a strip 12 px wide, HL_WALL in from
# the housing's edge, and the chrome reflector HL_WALL in from the strip
MARKER = (1064.0, 1140.0, 12.0)                 # top, bottom, width (px)
EYE = (310.0, 1117.0, 20.0)                      # see-through eye at the low beam bulb (2 mm)

# grille: the opening between the hood's edge and the bumper (two black slots meeting at the left end,
# the red bar between them). Top edge per column from the dark band's edge, moved down where the red
# lip under the hood's gap would be thinner than 0.3 mm (it is 0.2 mm on the car)
G_TOP = [(440, 1149.1), (450, 1150.0), (470, 1151.5), (485, 1152.3), (500, 1152.6), (515, 1153.0),
         (530, 1154.1), (545, 1155.1), (560, 1156.6), (575, 1157.8), (590, 1158.7), (605, 1159.2),
         (620, 1159.6), (635, 1160.8), (650, 1161.6), (665, 1162.5), (680, 1163.2), (695, 1164.1),
         (710, 1164.5), (725, 1165.0), (740, 1165.5), (755, 1166.1), (770, 1165.2), (785, 1165.3),
         (CX, 1165.8)]
G_BOTTOM = [(437, 1153.5), (440, 1158.9), (445, 1162.7), (450, 1167.9), (455, 1175.9), (460, 1184.8),
            (465, 1189.4), (470, 1192.0), (485, 1196.4), (500, 1199.2), (515, 1201.2), (530, 1203.3),
            (545, 1205.3), (560, 1207.5), (575, 1209.3), (590, 1211.2), (605, 1213.0), (620, 1214.7),
            (635, 1216.4), (650, 1218.1), (665, 1219.6), (680, 1221.1), (695, 1222.6), (710, 1224.1),
            (725, 1225.5), (740, 1226.7), (755, 1228.0), (770, 1229.1), (785, 1229.6), (CX, 1229.8)]
# the red bar between the slots: its top and bottom edge per column (the slots' edges); at its left
# end, where the slots meet, it is drawn 0.31 mm wide with a round end
G_BAR = [(470, 1169.8, 1174.9), (485, 1171.3, 1177.5), (500, 1172.5, 1179.5), (515, 1173.8, 1181.1),
         (530, 1174.8, 1182.7), (545, 1175.9, 1183.7), (560, 1177.0, 1185.1), (575, 1178.2, 1186.5),
         (590, 1179.3, 1187.5), (605, 1180.4, 1188.9), (620, 1181.5, 1190.3), (635, 1182.5, 1191.7),
         (650, 1183.3, 1193.0), (665, 1184.5, 1193.6), (680, 1185.3, 1194.7), (695, 1186.2, 1195.8),
         (710, 1187.0, 1197.0), (725, 1187.9, 1198.0), (740, 1188.5, 1199.1), (755, 1189.2, 1199.7),
         (770, 1189.8, 1200.5), (785, 1190.2, 1200.5), (CX, 1190.4, 1201.1)]

# lower intake: the edge of the black opening (per column along the top and bottom, per row round the
# left end; both sides agree)
INTAKE = [(CX, 1382.8), (770, 1382.4), (740, 1382.2), (710, 1381.7), (680, 1381.1), (650, 1380.6),
          (620, 1380.1), (590, 1379.5), (560, 1378.6), (530, 1377.9), (500, 1377.1), (470, 1376.2),
          (440, 1375.2), (410, 1374.3), (380, 1373.8), (372, 1374.6), (364, 1376.6), (357, 1380.2),
          (351, 1385.8), (345.3, 1394), (341.5, 1402), (338.8, 1410), (336.7, 1418), (334.8, 1426),
          (333.3, 1434), (332.2, 1442), (332.6, 1448), (334.7, 1454), (338.3, 1458), (342.5, 1461.5),
          (348, 1463.0), (360, 1464.5), (380, 1466.8), (410, 1469.2), (440, 1470.2), (470, 1471.8),
          (500, 1473.6), (530, 1474.8), (560, 1475.8), (590, 1477.4), (620, 1478.6), (650, 1479.2),
          (680, 1479.6), (710, 1480.3), (740, 1481.1), (770, 1481.6), (CX, 1481.8)]
# louvre slats (bright rows of column profiles, both sides): the top and bottom ones lie 3 px inside
# the opening's edge and become rims along it; the four between are printed 0.35 mm wide (0.15 on
# the car), the floor strips between them are 0.55 mm
SLAT_X = [440, 470, 520, 570, 620, 670, 720, 770, CX]
SLATS = [[1378, 1379, 1380, 1382, 1383, 1384, 1385, 1385, 1386],
         [1394, 1396, 1397, 1399, 1401, 1402, 1403, 1403, 1403],
         [1413, 1414, 1416, 1418, 1420, 1421, 1422, 1422, 1422],
         [1431, 1433, 1435, 1436.5, 1438, 1439, 1440, 1441, 1441],
         [1449, 1451, 1453, 1455, 1456, 1457, 1459, 1459, 1460],
         [1465, 1467, 1469, 1471, 1473, 1474, 1475, 1476, 1476.5]]
SLAT_W = 0.35 / S
SLAT_X0 = 433.0                  # the slats start right of the fog lamp
POSTS = [551.0, 653.0, CX]       # vertical posts (peaks of the column profile over the slats)
# fog lamp: the lit lens (rows and columns of its bright disc, both sides) and the projector's dot
FOG = (394.0, 1418.5, 30.5)
FOG_DOT = 8.0

# the pocket round the fog lamp end of the intake and the sill under the intake, a step lower than
# the face: under the fold from the bumper's side corner to the intake's top corner (steepest change
# per column, both sides), round the corner fold that runs down the bumper's side (to the lower
# crease), and over the lower crease, a fine dark line under the intake's lip (darkest pixel per
# column, both sides)
UPPER_FOLD = [(195, 1351.5), (202, 1354), (214, 1357), (226, 1360), (238, 1363), (250, 1364),
              (262, 1366), (274, 1368), (286, 1369), (298, 1370), (310, 1372), (322, 1373),
              (334, 1374), (346, 1373.5), (360, 1374.5), (375, 1378)]
CORNER_FOLD = [(234, 1472), (226, 1461), (216, 1447), (210, 1430), (205, 1405), (200, 1385),
               (195, 1351.5)]
LOWER_CREASE = [(234, 1472), (240, 1474.5), (246, 1477), (252, 1478.4), (258, 1480), (290, 1485),
                (320, 1488), (350, 1490), (380, 1492), (410, 1494), (440, 1496), (470, 1498),
                (500, 1499), (530, 1500), (560, 1501), (590, 1502.5), (620, 1503.5), (650, 1504.5),
                (680, 1505.2), (710, 1506), (740, 1506.8), (770, 1507.3), (CX, 1508)]

LINES = {                           # name: (px line, how it ends)
    "hood-fender line": (HOOD_FENDER, "edge"),
    "fender seam": (FSEAM, "edge"),
}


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
    # the shelf: from the hood's front edge (its groove hides the top) and the headlights' bottom
    # down to the crease
    shelf = sym([(x, y) for x, y in SHUT[::-1]] +
                [(412, 1146), (417, 1170), (419.5, 1184), (400, 1185), (350, 1179), (300, 1171.5),
                 (260, 1164), (237, 1157), (226, 1150)] + CREASE)
    # the pocket round the fog lamp end of the intake and the sill under it (the intake covers its top)
    pod = sym([(CX, 1470), (600, 1468), (400, 1458), (350, 1450), (345, 1420), (355, 1395), (372, 1382)] +
              UPPER_FOLD[::-1][:-1] + CORNER_FOLD[::-1] + LOWER_CREASE[1:])
    # grille opening: the top edge keeps 0.3 mm of red lip under the hood's groove
    shut_y = lambda x: yat(SHUT, x)
    top = [(x, max(y, shut_y(x) + GROOVE_W / 2 + MIN_W + 0.3)) for x, y in G_TOP]
    grille = sym(top[::-1] + G_BOTTOM)
    # the red bar: at least 0.31 mm wide, round at its left end
    bar_top, bar_bot = [], []
    for x, t, b in G_BAR:
        c, w = (t + b) / 2, max(b - t, MIN_W + 0.3)
        bar_top.append((x, c - w / 2))
        bar_bot.append((x, c + w / 2))
    x0, c0 = G_BAR[0][0], (bar_top[0][1] + bar_bot[0][1]) / 2
    r0 = (bar_bot[0][1] - bar_top[0][1]) / 2
    bar = sym(bar_top[::-1][:-1] + arc(x0, c0, r0, -90, -270, 10) + bar_bot[1:])
    intake = sym(INTAKE)

    px_polys = [outline, hl_l, hl_r, shelf, pod, grille, bar, intake]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # --- headlights: amber chamber and chrome reflector inside a 0.34 mm black wall ---------------
    amber, chrome, markers, eyes = [], [], [], []
    for hl, mirror in ((hl_l, False), (hl_r, True)):
        inner = tidy(untangle(offset(sm(hl), HL_WALL)))
        side = (lambda p: flip(p)) if mirror else (lambda p: p)
        pt = (lambda p: (2 * CX - p[0], p[1])) if mirror else (lambda p: p)
        a = clip_half(inner, pt(AMBER_LOW[0]), pt(AMBER_LOW[1]), pt((300, 1000)))
        c = clip_half(inner, pt(CHROME_TOP[0]), pt(CHROME_TOP[1]), pt((300, 1120)))
        # the chrome stops HL_WALL short of the side marker strip
        ys = range(int(MARKER[0]), int(MARKER[1]) + 1, 4)
        outer = [(yat([(yy, xx) for xx, yy in HEADLIGHT if xx < 240 and 1030 < yy < 1150], yy), yy) for yy in ys]
        cl = [(x + HL_WALL + MARKER[2] / 2, yy) for x, yy in outer]
        c = clip_half(c, pt((cl[0][0] + MARKER[2] / 2 + HL_WALL, 1050)),
                      pt((cl[-1][0] + MARKER[2] / 2 + HL_WALL, 1150)), pt((320, 1100)))
        amber.append(a)
        chrome.append(c)
        markers.append(side(strip_along(cl, MARKER[2])))
        eyes.append(circ(*pt(EYE[:2]), EYE[2], 96) if mirror else circ(*EYE, n=96))

    # --- lower intake: slats and rims along a px polyline, posts ---------------------------------
    i_top = INTAKE[:13]
    i_bot = INTAKE[-13:]
    sl = lambda k, x: interp(list(zip(SLAT_X, SLATS[k])), x)
    xs = [SLAT_X0] + SLAT_X
    slats = [bar_band([(x, sl(k, x)) for x in xs], SLAT_W) for k in (1, 2, 3, 4)]
    hw = SLAT_W / 2
    rim_top = sym([(CX, yat(i_top, CX) - 1.5)] + [(x, yat(i_top, x) - 1.5) for x in xs[::-1][1:]] +
                  [(x, sl(0, x) + hw) for x in xs])
    rim_bot = sym([(CX, sl(5, CX) - hw)] + [(x, sl(5, x) - hw) for x in xs[::-1][1:]] +
                  [(x, yat(i_bot, x) + 1.5) for x in xs])
    posts = []
    for x in POSTS:
        a, b = x - hw, x + hw
        p = [(a, yat(i_top, a) - 1.5), (b, yat(i_top, b) - 1.5), (b, yat(i_bot, b) + 1.5), (a, yat(i_bot, a) + 1.5)]
        posts.append(p)
        if x != CX:
            posts.append(flip(p))
    fogs = [circ(*FOG, n=96), flip(circ(*FOG, n=96))]
    dots = [circ(FOG[0], FOG[1], FOG_DOT, 48), flip(circ(FOG[0], FOG[1], FOG_DOT, 48))]

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through --------
    grooves, gaps, caps = [], [], []
    for name, (line, end) in LINES.items():
        for ln in (smooth_line(line), smooth_line(flip(line)[::-1])):
            if end == "top":                 # leaves through the straight top edge
                g = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50))
                c = [clip_half(stroke(ln), (0, TOP + CAP_IN), (1, TOP + CAP_IN), (CX, TOP - 50))]
            else:
                g, c = groove(ln, outline_px)
            grooves.append((name, mm(g), []))
            gaps.append((name, mm(stroke(ln)), []))
            caps += [mm(q) for q in c]
    shut = smooth_line(SHUT + flip(SHUT)[1:])        # one line from headlight to headlight
    grooves.append(("hood front edge", mm(stroke(shut)), []))
    gaps.append(("hood front edge", mm(stroke(shut)), []))
    tx, ty, tr = TOW
    ring = (mm(circ(tx, ty, tr + GROOVE_W / 2, 96)), [mm(circ(tx, ty, tr - GROOVE_W / 2, 96))])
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
        # painted body: 3.4; the shelf under the lamps and grille and the pocket and sill round the
        # lower intake 3.2
        layer("Body", "body_red", BASE_TOP, 3.4, outline),
        layer("Bumper shelf", "void", 3.2, 4.0, shelf),
        layer("Intake pocket and sill", "void", 3.2, 4.0, pod),
        # panel lines before every part they run into, so each part fills its own shape again
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g, holes=h) for n, g, h in grooves],
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g, holes=h) for n, g, h in gaps],
        # headlights: black housing 2.8, orange amber chamber and side marker 3.0, chrome divider and
        # reflector 3.0 round a see-through eye
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *[layer("Amber", "orange", BASE_TOP, 3.0, mm(a)) for a in amber],
        *[layer("Side marker", "orange", BASE_TOP, 3.0, mm(m)) for m in markers],
        *[layer("Reflector", "headlight_chrome", BASE_TOP, 3.0, mm(c)) for c in chrome],
        *[layer("Headlight eye", "void", 0, 4.0, mm(e)) for e in eyes],
        # grille: black slots 2.0 with the red bar 3.0 between them
        *sunk("Grille", 2.0, grille),
        layer("Grille bar", "body_red", BASE_TOP, 3.0, bar),
        # lower intake: black floor 2.0, louvre slats, rims and posts 2.6, chrome fog lenses 3.0
        *sunk("Lower intake", 2.0, intake),
        *[layer("Intake slat", "black", 0, 2.6, mm(s)) for s in slats],
        layer("Intake rim top", "black", 0, 2.6, rim_top),
        layer("Intake rim bottom", "black", 0, 2.6, rim_bot),
        *[layer("Intake post", "black", 0, 2.6, mm(p)) for p in posts],
        *[layer("Fog lamp lens", "fog_chrome", BASE_TOP, 3.0, mm(f), holes=[mm(d)]) for f, d in zip(fogs, dots)],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_red": [0.78, 0.05, 0.06],
              "orange": [0.867, 0.486, 0.059],
              # the headlight reflectors and the fog lamp lenses are chrome, as their own parts so
              # each can get its own filament (as on the Camry)
              "headlight_chrome": [0.957, 0.957, 0.957], "fog_chrome": [0.957, 0.957, 0.957]}
    layers = finish(layers)
    # the step voids and the fender seam's end caps run on past the side into the tab: put the tab
    # back outside the finished silhouette
    restore = tab_restore(tab, tab_fillets, layers[0]["outline"])
    layers.append(layer("Keyring tab (restored)", "black", 0, tab_top, restore, holes=[tab_hole]))
    for l in layers:                 # small round inlays keep their curves
        if l["name"] in ("Headlight eye", "Fog lamp lens", "Side marker",
                         "Panel line tow hook cover", "Panel line tow hook cover (gap)"):
            l["tol"] = 0.002
    return {"name": "toyota_prius_2006", "colors": colors, "layers": layers}
