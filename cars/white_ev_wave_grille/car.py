"""White EV hatch/MPV with a wave-textured grille panel and purple fog lamp light guides, body white.

Photo: reference/white_ev_wave_grille_front.jpg (1598x2000 px, straight-on studio shot; the owner
did not name the model). Coordinates below are photo pixels: the silhouette from the dark line
along the body's edge (per row, both sides agree to a pixel about x = 798) and, low down, where
the bumper ends over the tyres and the shadow under the car; seams from the darkest pixel per row
or column of each line; the crease and steps from the steepest brightness change; the lamps and
black parts from iso-contours of the dark pixels; details from zoomed grids. The car is 1362 px
wide at the fenders (117 to 1479 px), scaled to a 62.5 mm face, so a pixel is 0.046 mm. The
keychain runs from the hood (cut 12 px above the headlights' top corners) to the bottom of the
bumper's lower lip; mirrors, windscreen, wheels and tyres are left off.

Painted parts are white: hood, fenders and the bumper face 3.4. The sharp crease that runs from
under each headlight down to the lower grille is a hard edge inside the bumper, so it is a step:
the bumper corner outside it is 3.2, the recessed bezel round each fog lamp intake 3.0. The
bumper's underside below its lower crease is 3.2 and the lower lip under the seam beneath it 3.0.
The wave texture of the grille panel is engraved: each wave's shaded trough is a tapered dash
0.2 mm deep (traced trough by trough from a local-contrast map; the panel is a mirror image about
the centre to 0.99 correlation). Grooves 0.40 mm: the hood-fender lines (above each headlight's
top corner), the fender-bumper seams from each headlight's outer bottom corner to the side, and
the charge port cover (left side only). The blank badge is the rounded-square emblem's outline,
black, 0.3 below the panel.

Black parts: the gloss strip under the hood's front edge (3.0) from headlight to headlight; the
headlights (2.8) with a silver chrome inlay (3.0: the U-shaped light guide and the upper lens band
as one part, 0.3 mm of black left round it), the dark inner housing with the see-through
projector lens and three silver LED cubes; the fog lamp intakes (2.6) with three purple light
guides each (2.8), and the black band (2.8) that runs from each intake's foot round the lower
grille as its frame. The lower grille: a floor (2.0) with two bars (2.8) and posts (2.4); its
middle channel is see-through between the posts either side of the centre (0.6 mm centre post).
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 798.0, 1563.0         # symmetry axis and lowest point (the lower lip) (px)
S = 62.5 / 1362.0               # mm per photo pixel (fenders 117 to 1479 px)
TOP = 880.0                     # where the hood is cut off (px)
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


def lens(line, w):
    """A dash along a px polyline, w px wide in the middle and tapering to a point at both ends."""
    n = len(line)
    s = [0.0]
    for a, b in zip(line, line[1:]):
        s.append(s[-1] + math.dist(a, b))
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1.0
        h = w / 2 * max(0.0, math.sin(math.pi * s[i] / s[-1])) ** 0.25
        left.append((x - dy / m * h, y + dx / m * h))
        right.append((x + dy / m * h, y - dx / m * h))
    return left[:-1] + [line[-1]] + right[::-1][1:-1] + [line[0]]


def capped(line, w):
    """A stroke along a px polyline, w px wide, with round ends."""
    n = len(line)
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1.0
        left.append((x - dy / m * w / 2, y + dx / m * w / 2))
        right.append((x + dy / m * w / 2, y - dx / m * w / 2))
    def cap(p, q):                                   # half circle round p, away from q
        a0 = math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))
        return [(p[0] + w / 2 * math.cos(math.radians(a0 + 90 - 180 * k / 8)),
                 p[1] + w / 2 * math.sin(math.radians(a0 + 90 - 180 * k / 8))) for k in range(1, 8)]
    return left + cap(line[-1], line[-2]) + right[::-1] + cap(line[0], line[1])


def bar_band(line, w):
    """A bar w px tall along a near-horizontal px line, from its left end to the mirrored right end."""
    full = line + flip(line)[1:]
    return stroke(smooth_line(full), w)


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

# silhouette from the bottom centre round the left side to the top centre. Bottom: the lower lip's
# edge over the shadow under the car (per column), then the bumper corner's edge over the tyre.
# Side: the dark line along the body's edge (per row, both sides agree); the headlight's outer top
# corner reaches the edge at y 905 to 930 (the lamp shares these points)
SIL_HL = [(206, 905), (202, 914), (198, 922), (194, 930)]
SIL = [(CX, 1561), (700, 1561), (600, 1562.5), (560, 1563), (500, 1563), (470, 1561.5), (455, 1558.5),
       (440, 1556.5), (420, 1555.5), (400, 1555), (380, 1554), (360, 1553), (340, 1551), (320, 1548),
       (300, 1545), (280, 1542), (260, 1539), (240, 1536.5), (220, 1534), (200, 1529), (192, 1527),
       (184, 1525), (176, 1523), (168, 1519), (160, 1514), (156, 1510), (152, 1505), (148, 1500),
       (144, 1493), (140, 1485), (136, 1476), (132, 1465), (128, 1452), (126.5, 1446), (125.5, 1440),
       (125, 1425), (124.5, 1410), (123.5, 1395), (122, 1380), (121, 1365), (120, 1350), (119, 1328),
       (118, 1300), (117, 1275), (117, 1225), (117.5, 1210), (118.5, 1195), (120, 1180), (120.5, 1168),
       (121, 1155), (120.5, 1140), (120.3, 1130), (121, 1120), (122, 1112), (123, 1104), (124, 1096),
       (126, 1088), (127, 1080), (129, 1072), (132, 1064), (135, 1056), (138, 1048), (141, 1040),
       (144, 1032), (148, 1024), (152, 1016), (156, 1008), (159, 1000), (163, 992), (167, 985),
       (170, 978), (174, 970), (178, 962), (182, 954), (186, 946), (190, 938)] + SIL_HL[::-1] + \
      [(210, 896), (213, 888), (215, TOP), (CX, TOP)]

# hood-fender line: darkest pixel per row (x 232 on both sides), from above the cut into the
# headlight's top corner
HOOD_FENDER = [(232.6, 870), (232.3, 880), (232, 888), (232, 896), (232.5, 903)]
# fender-bumper seam: from the headlight's outer bottom corner straight down and out to the side
# (darkest pixel per row of a local-contrast map, both sides agree)
FSEAM = [(178, 1072.5), (170, 1078), (166.5, 1081), (162, 1088), (158, 1096), (154, 1104), (149, 1112),
         (144, 1120), (138.5, 1128), (133, 1136), (128, 1144), (123, 1151), (120, 1156), (114, 1164)]
# charge port cover (left side only): centre line of its seam, an upright ellipse
COVER = (439.0, 1356.5, 21.0, 23.6)

# the gloss black strip under the hood's front edge, from inside each headlight's tip to the centre
# (top and bottom edge per column)
STRIP_TOP = [(444, 1029), (452, 1034.5), (460, 1035), (480, 1037), (500, 1039), (520, 1041), (540, 1043),
             (560, 1044), (580, 1045), (600, 1047), (620, 1048), (640, 1048.5), (660, 1049), (680, 1050),
             (700, 1051), (740, 1051.5), (760, 1052), (CX, 1052)]
STRIP_BOT = [(CX, 1070), (720, 1070), (680, 1069), (640, 1068), (620, 1067), (600, 1066), (580, 1065),
             (560, 1063.5), (540, 1062), (520, 1061), (500, 1059), (480, 1056.5), (460, 1054.5),
             (449, 1052.5), (444, 1050)]

# headlight: outer edge of its dark outline (iso-contour of the dark pixels); the tip ends where the
# strip begins, the white notch under the LED block is body colour
HEADLIGHT = [(235, 897.2), (254, 906.8), (278, 920.8), (441, 1025.2), (450, 1031.5), (453, 1037),
             (453, 1046), (449, 1052.4), (415, 1043.2), (396, 1036.8), (384, 1033.6), (382, 1034.5),
             (380.6, 1037), (379.6, 1048), (378.3, 1058), (377.2, 1063), (374, 1066.5), (371, 1068.2),
             (363, 1068.2), (314, 1052.8), (298, 1048.5), (293, 1047.5), (289, 1047.6), (287, 1048.5),
             (285.8, 1050), (285.6, 1052), (286.5, 1054), (290, 1056.3), (302, 1061.8), (304, 1063.7),
             (304.4, 1065), (302.5, 1069), (295, 1076.5), (289, 1079.2), (282, 1079.8), (250, 1081.3),
             (210, 1082.3), (191, 1082.4), (184, 1081.2), (180.7, 1080), (176, 1075.3), (174.5, 1072),
             (174, 1068), (172.4, 1050), (172, 1035), (173.5, 1022), (176.5, 1010), (178.5, 1000),
             (180.5, 985), (184.8, 968), (188.6, 960), (193.8, 945), (199, 937)] + SIL_HL[::-1] + \
            [(214, 903.8), (224, 898.8), (228, 898.2), (231.5, 896.5)]
# its silver chrome (the U-shaped light guide round the outer side and bottom, joined at the top
# corner to the upper lens band that runs to the tip): the headlight shrunk by 0.3 mm, less the
# dark inner housing (traced from the pixels under 80 in the lamp), slivers under 0.3 mm dropped
SILVER = [
    (211.8, 1029), (211.5, 1011), (216.8, 971.1), (219.8, 965), (224.1, 963), (232, 963.6), (242, 966.8),
    (252, 972.2), (268.1, 977.8), (290.9, 988.1), (306.9, 993.8), (318.2, 999.3), (334.9, 1004.8), (349.1, 1011.2),
    (370, 1019), (374, 1022), (373.6, 1027.1), (374.4, 1028.5), (375.8, 1029.3), (377.7, 1029.4), (382.6, 1027.2),
    (385.1, 1027.2), (398.1, 1030.6), (417, 1037), (442.3, 1043.8), (443.6, 1043.9), (445.1, 1043.4), (445.9, 1042.5),
    (446.4, 1041), (446.3, 1038.5), (445, 1036.2), (437.3, 1030.6), (274.6, 926.4), (250.8, 912.5), (232.7, 903.7),
    (225.8, 905.2), (216.4, 909.9), (210.8, 911.3), (209.8, 912.6), (202.3, 928.2), (202.4, 930.4), (205.2, 935),
    (205.3, 938.7), (199.7, 947.9), (194.8, 962.2), (190.9, 970.5), (187, 986.1), (184.9, 1001.3), (179.9, 1023.4),
    (178.6, 1035.5), (178.9, 1049.7), (180.9, 1070.3), (183.8, 1073.8), (186, 1074.9), (191.8, 1075.9), (209.9, 1075.8),
    (249.7, 1074.8), (281.6, 1073.3), (287.5, 1072.7), (291.2, 1071), (293.2, 1068.8), (293.6, 1066.7), (292.5, 1064.8),
    (286.8, 1062), (282.9, 1059.4), (280, 1055.9), (278.7, 1055.1), (268, 1055.2), (259.7, 1049.7), (235.3, 1044.7),
    (227, 1044.4), (221, 1042.2), (214.8, 1036),
]
WAVES = [
    [(572, 1082), (581, 1082.1), (590, 1082.4), (599, 1082.9), (608, 1083.7), (617, 1084.9), (626, 1086.2), (635, 1087.5), (641, 1088.1)],
    [(527, 1084.3), (536, 1084.4), (545, 1084.9), (554, 1086), (563, 1087.6), (572, 1089.5), (581, 1091.6), (587, 1092.7)],
    [(491, 1086.4), (500, 1086.9), (509, 1087.7), (518, 1089.2), (527, 1091.5), (536, 1094.3), (545, 1096.3)],
    [(461, 1088.6), (470, 1089.1), (479, 1090.6), (488, 1093.5), (497, 1097), (506, 1099.9), (509, 1100.5)],
    [(686, 1090.2), (695, 1090), (704, 1089.9), (713, 1089.7), (722, 1089.7), (731, 1090), (740, 1090.1), (743, 1090)],
    [(620, 1096.6), (629, 1096.5), (638, 1096.3), (647, 1096.1), (656, 1096.1), (665, 1096.4), (674, 1097.2), (683, 1098.3), (692, 1099.7), (701, 1101.2), (710, 1102.6), (713, 1102.8)],
    [(569, 1099.8), (578, 1099.9), (587, 1100), (596, 1100.2), (605, 1101.1), (614, 1102.6), (623, 1104.5), (632, 1106.4), (641, 1108.2), (650, 1109.7), (653, 1109.9)],
    [(527, 1104.1), (536, 1104), (545, 1103.8), (554, 1104.1), (563, 1105.7), (572, 1108.4), (581, 1111.6), (590, 1114.5), (599, 1116.3)],
    [(494, 1107.6), (503, 1107.6), (512, 1107.8), (521, 1109.4), (530, 1112.6), (539, 1116), (548, 1119.1), (551, 1119.7)],
    [(470, 1110.6), (479, 1111), (488, 1112.8), (497, 1116.2), (506, 1120.3), (515, 1123.8), (518, 1124.4)],
    [(677, 1111.9), (686, 1111.9), (695, 1111.5), (704, 1110.8), (713, 1110.3), (722, 1110.2), (731, 1110.8), (737, 1111.6)],
    [(617, 1118.7), (626, 1118.8), (635, 1118.4), (644, 1117.8), (653, 1117.3), (662, 1117.2), (671, 1118), (680, 1119.7), (689, 1121.9), (698, 1124.1), (707, 1126.2), (716, 1127.4)],
    [(569, 1123.3), (578, 1123.5), (587, 1123.3), (596, 1123.2), (605, 1123.6), (614, 1125), (623, 1127.4), (632, 1130.3), (641, 1132.9), (650, 1135), (656, 1135.9)],
    [(530, 1127.3), (539, 1127.6), (548, 1127.4), (557, 1127.7), (566, 1129.4), (575, 1132.4), (584, 1135.9), (593, 1139), (599, 1140.3)],
    [(497, 1130.9), (506, 1131.1), (515, 1131.3), (524, 1132.2), (533, 1134.9), (542, 1138.9), (551, 1142.6), (560, 1145.3)],
    [(476, 1133.4), (485, 1133.8), (494, 1135.2), (503, 1139), (512, 1143.6), (521, 1147.6), (524, 1148.4)],
    [(677, 1138.1), (686, 1138.1), (695, 1137.4), (704, 1136.4), (713, 1135.3), (722, 1134.7), (731, 1135.2), (737, 1136.2)],
    [(623, 1144.2), (632, 1144.2), (641, 1143.9), (650, 1143.5), (659, 1143.3), (668, 1143.6), (677, 1144.8), (686, 1146.7), (695, 1149), (704, 1151.3), (713, 1153.2), (722, 1154.1)],
    [(575, 1148), (584, 1148.2), (593, 1148.1), (602, 1148), (611, 1148.6), (620, 1150.3), (629, 1153.1), (638, 1156), (647, 1158.7), (656, 1161), (665, 1162.4)],
    [(536, 1151.9), (545, 1152.2), (554, 1152.3), (563, 1152.3), (572, 1153.7), (581, 1156.7), (590, 1160.3), (599, 1163.8), (608, 1166.1)],
    [(509, 1155.2), (518, 1155.5), (527, 1155.9), (536, 1157.8), (545, 1161.5), (554, 1165.7), (563, 1169.1), (566, 1169.8)],
    [(488, 1158.3), (497, 1158.7), (506, 1160.9), (515, 1165.3), (524, 1170), (533, 1173.3)],
    [(680, 1163.9), (689, 1163.9), (698, 1163.4), (707, 1162.5), (716, 1161.6), (725, 1161.3), (734, 1161.7), (740, 1163.2)],
    [(626, 1169.5), (635, 1169.7), (644, 1169.5), (653, 1169.1), (662, 1168.9), (671, 1169.2), (680, 1170.3), (689, 1172.3), (698, 1174.8), (707, 1177.1), (716, 1179), (725, 1180.2), (734, 1180.9), (743, 1181.1), (752, 1180.4), (755, 1180.1)],
    [(581, 1173.3), (590, 1173.4), (599, 1173.3), (608, 1173.2), (617, 1173.9), (626, 1175.7), (635, 1178.4), (644, 1181.4), (653, 1184), (662, 1186.1), (668, 1187)],
    [(548, 1176.3), (557, 1176.5), (566, 1176.8), (575, 1177.8), (584, 1180.6), (593, 1184), (602, 1187.3), (611, 1189.6)],
    [(521, 1179.4), (530, 1179.7), (539, 1180.7), (548, 1183.4), (557, 1187.5), (566, 1191.2), (569, 1191.9)],
    [(683, 1188.7), (692, 1188.7), (701, 1188.4), (710, 1187.7), (719, 1187), (728, 1186.8), (737, 1187.2), (746, 1188.3), (755, 1190.1), (764, 1192), (770, 1193)],
    [(635, 1193.8), (644, 1193.9), (653, 1193.5), (662, 1193.1), (671, 1193.4), (680, 1194.3), (689, 1195.9), (698, 1198), (707, 1200.1), (716, 1201.8), (722, 1202.6)],
    [(593, 1196.6), (602, 1196.8), (611, 1197), (620, 1197.8), (629, 1199.3), (638, 1201.6), (647, 1204.2), (656, 1206.7), (665, 1208.3)],
    [(557, 1200), (566, 1200.2), (575, 1200.7), (584, 1201.9), (593, 1204.6), (602, 1208), (611, 1210.5)],
    [(749, 1204.6), (758, 1204.2), (767, 1203.4), (776, 1202.4), (785, 1201.5), (794, 1201.2), (797, 1201.2)],
    [(695, 1211.4), (704, 1211.3), (713, 1210.6), (722, 1210.2), (731, 1210.1), (740, 1210.5), (749, 1211.5), (758, 1213), (767, 1214.7), (776, 1216), (782, 1216.6)],
    [(641, 1215.9), (650, 1216), (659, 1216), (668, 1216), (677, 1216.2), (686, 1217), (695, 1218.5), (704, 1220.4), (713, 1222.3), (719, 1223.1)],
    [(602, 1219.7), (611, 1219.6), (620, 1219.7), (629, 1220.4), (638, 1222.3), (647, 1224.5), (656, 1226.8), (662, 1228)],
]
# projector lens (see-through) and the three LED cubes (silver), each kept 0.3 mm off the chrome
# and the housing's edge
EYE = (256.5, 1003.5, 16.0)
CUBES = [(301, 1007, 315.5, 1039.5), (328, 1017.5, 343.5, 1048.5), (356.5, 1030.5, 368.5, 1056.5)]

# the crease from under the headlight to the lower grille's frame (steepest change per row, both
# sides agree to a pixel): a step, the bumper corner outside it a level lower
CREASE = [(336, 1056), (342, 1070), (347, 1080), (354, 1088), (359, 1096), (364, 1104), (369, 1112),
          (373, 1120), (377, 1128), (382, 1136), (386, 1144), (390, 1152), (394, 1160), (398, 1168),
          (402, 1176), (406, 1184), (410, 1192), (413, 1200), (417, 1208), (420, 1216), (424, 1224),
          (426, 1228), (428, 1232), (431, 1240), (435, 1248), (438, 1256), (441, 1264), (444, 1272),
          (447.5, 1280), (450.5, 1288), (452, 1292), (454, 1296), (457, 1304), (459.5, 1312),
          (462.5, 1320), (465.5, 1328), (468, 1336), (470, 1344), (472.5, 1352), (474, 1360), (476, 1368),
          (477.5, 1380), (479, 1392), (480, 1404)]
# the bumper corner's lower edge where it runs round under the fog lamp intake to the side (the
# corner turns into the face below; soft, so drawn as the band's lower edge carried on)
CORNER_BOT = [(186, 1436), (170, 1438), (155, 1439.5), (140, 1440.5), (125.6, 1442)]
# the fog lamp bezel: its upper edge runs from the crease to the intake's top corner (steepest
# change per column, both sides), its outer edge down beside the intake (per row)
BROW = [(426, 1228), (410, 1224.5), (395, 1221), (380, 1216.5), (365, 1212), (350, 1209), (335, 1205),
        (320, 1202), (305, 1198), (290, 1195), (275, 1192), (260, 1189), (245, 1186), (225, 1182.5),
        (205, 1180), (190, 1179), (175, 1179.5), (163, 1185), (155, 1194), (150, 1210), (148, 1240),
        (149, 1270), (150, 1300), (149.5, 1340), (148.5, 1380), (149.5, 1410), (153, 1424), (160, 1431),
        (170, 1433.5)]

# fog lamp intake (black, iso-contour of the dark pixels): its outer edge, the arm that points in to
# the centre and the inner edge down to the foot, where the black band begins
INTAKE = [(186, 1434.6), (182, 1433.3), (179, 1431.2), (173.7, 1424), (168.7, 1414), (166, 1405), (163, 1394),
          (162, 1385), (161.5, 1370), (161.8, 1345), (163, 1325), (165, 1303), (167, 1285), (169, 1268),
          (171, 1255), (174, 1236), (178, 1217), (183.5, 1202), (188, 1197.7), (192, 1197.5), (196, 1199),
          (202, 1203.5), (218, 1218), (233, 1232), (245, 1241), (258, 1248), (275, 1254.5), (295, 1262),
          (315, 1269.5), (335, 1278.7), (341, 1282.5), (345.5, 1288), (347, 1294), (346, 1299), (343, 1302),
          (337, 1303.8), (320, 1305.6), (296, 1307.5), (272, 1310.3), (258, 1313.6), (247, 1318.5),
          (238, 1324.5), (230, 1333.6), (224.7, 1341), (215.7, 1356), (202.7, 1384), (199.5, 1394),
          (200.6, 1398)]
# three purple light guides (centre lines from the brightness peaks per row; spread apart to keep
# 0.3 mm of black between them where they converge, and the outer two end where that no longer
# fits, a little above the real ones), 0.30 mm wide
GUIDES = [[(190.3, 1234), (191.9, 1240), (194.3, 1246), (196.8, 1252), (197.9, 1258), (198.5, 1264),
           (198.2, 1270), (196.9, 1276), (195.3, 1282), (193.7, 1288), (192, 1294), (190.3, 1300),
           (188.7, 1306), (187, 1312), (185.3, 1318), (183.8, 1324), (182.2, 1330), (179.8, 1336),
           (177.6, 1342), (175.8, 1348), (174.3, 1354), (172.8, 1360)],
          [(204.8, 1234), (206.4, 1240), (208.8, 1246), (211.2, 1252), (213.7, 1258), (215.8, 1264),
           (217.3, 1270), (217.7, 1276), (216.9, 1282), (214.8, 1288), (212, 1294), (209.1, 1300),
           (206.3, 1306), (203.8, 1312), (201.3, 1318), (199, 1324), (196.7, 1330), (194.3, 1336),
           (192.1, 1342), (190.3, 1348), (188.8, 1354), (187.2, 1360), (185.8, 1366), (184.3, 1372),
           (183.1, 1378), (182.3, 1384), (181.8, 1390), (181.3, 1396), (181.1, 1402), (181, 1408),
           (181, 1414)],
          [(219.3, 1234), (220.9, 1240), (223.3, 1246), (225.7, 1252), (228.2, 1258), (232, 1264),
           (235.7, 1270), (238.1, 1276), (238.3, 1282), (236.5, 1288), (233.7, 1294), (230.5, 1300),
           (227.2, 1306), (223.5, 1312), (220.1, 1318), (217, 1324), (213.8, 1330), (210.6, 1336),
           (207.8, 1342), (205, 1348), (203.2, 1354), (201.7, 1360)]]
GUIDE_W = 0.30 / S
WAVE_W = 0.45 / S                # grille panel wave dashes, widest point

# the black band from the intake's foot round the lower grille (its frame): upper and lower edge
# (iso-contour), from its left end (1.5 px into the intake) to the centre
BAND = [(CX, 1396), (560, 1396), (509, 1396), (494, 1396.8), (478, 1399.7), (458, 1406.7), (434, 1416.5),
        (410, 1427.3), (384, 1437.3), (370, 1441.3), (360, 1442.5), (354, 1442.3), (347, 1441.5),
        (336, 1439.3), (311, 1433.3), (304, 1430.7), (282, 1425.3), (245, 1413.5), (207, 1401.3),
        (199, 1397.2), (184.5, 1434.2), (192, 1434.5), (198, 1433.7), (213, 1438.7), (245, 1449.7),
        (264, 1455.7), (280, 1460.7), (300, 1467.3), (355, 1481.3), (373, 1484.5), (385, 1486.5),
        (404, 1489.5), (421, 1491.5), (434, 1492.5), (449, 1493.5), (469, 1494.5), (500, 1496),
        (560, 1497.5), (620, 1499), (680, 1500), (740, 1500.5), (CX, 1501)]
# the lower grille's opening inside it (0.3 mm of frame along the top and bottom; on the left it
# narrows to a point where the band's inner channel begins)
OPENING = [(CX, 1403.5), (500, 1404), (480, 1407.5), (460, 1414), (440, 1422), (420, 1432), (400, 1441),
           (385, 1447), (372, 1452), (378, 1462), (390, 1471), (410, 1479), (440, 1485), (470, 1488),
           (500, 1489), (560, 1490.5), (600, 1491.5), (680, 1492.5), (CX, 1493)]
# two bars across it (centre rows, 0.3 mm on the car, printed 0.35) and the posts (x), the two
# close posts at x 545 and 555 drawn as one 0.5 mm post, the centre post 0.6 mm (see-through slots
# either side of it)
G_BARS = [[(380, 1431), (CX, 1431)], [(370, 1462.5), (CX, 1462.5)]]
G_BAR_W = 0.35 / S
G_POSTS = [(498.5, 0.35 / S), (550.0, 0.50 / S), (647.0, 0.35 / S)]

# blank badge: the rounded-square emblem's seam (darkest pixel along rays from its centre)
BADGE = [(CX, 1087), (787, 1087.3), (775, 1088.3), (764.4, 1091.5), (756.1, 1096.3), (751, 1104.4),
         (748.9, 1113.6), (748, 1122.7), (748.5, 1131.5), (749, 1140.1), (751, 1148.6), (753.8, 1157),
         (758, 1165.1), (764.9, 1171), (773.5, 1173.9), (781.8, 1175.9), (790.1, 1176.6), (CX, 1177)]

# the bumper face's lower crease (last bright pixel per column, both sides agree) and the seam
# above the lower lip (darkest pixel per column)
UNDER = [(124, 1456.5), (132, 1461.5), (145, 1468), (160, 1476), (175, 1482), (190, 1488), (205, 1492),
         (220, 1496), (235, 1501), (250, 1504.5), (265, 1508.5), (280, 1513), (295, 1517), (310, 1520),
         (325, 1524), (340, 1527.5), (355, 1531), (370, 1532.5), (385, 1529), (400, 1525), (415, 1519),
         (430, 1513.5), (445, 1513), (460, 1513.5), (500, 1514), (540, 1515), (580, 1515.5), (620, 1516),
         (700, 1516.5), (740, 1517), (CX, 1517)]
LIP = [(422, 1556), (440, 1548.5), (460, 1547.5), (500, 1548), (540, 1548), (580, 1549), (620, 1550),
       (660, 1550.5), (700, 1551), (CX, 1551)]

LINES = {                           # name: (px line, how it ends)
    "hood-fender line": (HOOD_FENDER, "top"),
    "fender seam": (FSEAM, "edge"),
}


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
    intake_l, intake_r = pair(INTAKE)
    band = sym(BAND)
    opening = sym(OPENING)
    strip = sym(STRIP_TOP[::-1] + STRIP_BOT[::-1])
    badge = sym(BADGE)

    # bumper corner outside the crease (3.2): the crease, through the black band and the intake to
    # the corner's lower edge, out past the side, up to the fender seam and along it into the
    # headlight, then inside the headlight (round the white notch) back to the crease
    corner = CREASE + [(440, 1450), (300, 1452), (220, 1428), (192, 1431)] + CORNER_BOT + \
        [(108, 1442), (108, 1170)] + FSEAM[::-1][:-1] + [(200, 1076), (240, 1077), (284, 1075), (300, 1066),
                                                          (290, 1044), (330, 1053)]
    # fog lamp bezel (3.0): the crease from the brow down to the level of the intake's arm tip, in
    # through the arm and the intake (black, refilled later) to its foot, round the bezel's outer edge
    # and along the brow back to the crease
    i = CREASE.index((426, 1228))
    j = CREASE.index((452, 1292))
    bezel = CREASE[i:j + 1] + [(344, 1297), (300, 1290), (200, 1300), (180, 1400), (180, 1430)] + BROW[::-1][:-1]
    # bumper underside below the face's lower crease (3.2) and the lower lip below its seam (3.0)
    under = sym([(CX, UNDER[-1][1])] + UNDER[::-1][1:] + [(110, 1458), (110, 1580), (CX, 1580)])
    lip = sym([(CX, LIP[-1][1])] + LIP[::-1][1:] + [(410, 1562), (410, 1580), (CX, 1580)])
    corner_l, corner_r = pair(corner)
    bezel_l, bezel_r = pair(bezel)

    px_polys = [outline, hl_l, hl_r, intake_l, intake_r, band, opening, badge, corner_l, corner_r,
                bezel_l, bezel_r, under, lip]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # --- grille panel waves: tapered dashes 0.45 mm wide in the middle, engraved 0.2 deep ---------
    # where two waves' dashes overlap (the pattern is staggered) the shorter one is cut back, so 0.3
    # mm of panel stays between them
    lines = []
    for w in WAVES:
        if w[-1][0] >= CX - 1.5:             # runs to the centre: one dash across with its mirror
            lines.append(w[:-1] + [(CX, w[-1][1])] + flip(w)[1:])
        else:
            lines += [list(w), flip(w)[::-1]]
    def dist(p, line, closed=False):
        pts = line + line[:1] if closed else line
        return min(seg_dist(p, a, b) for a, b in zip(pts, pts[1:]))
    def half(line):                          # the lens's half-width at each point (as in lens())
        s = [0.0]
        for a, b in zip(line, line[1:]):
            s.append(s[-1] + math.dist(a, b))
        return [WAVE_W / 2 * max(0.0, math.sin(math.pi * t / s[-1])) ** 0.25 for t in s]
    def length(line):
        return sum(math.dist(a, b) for a, b in zip(line, line[1:]))
    kept, outlines = [], []
    for ln in sorted(lines, key=lambda l: -length(l)):
        ln = smooth_line(ln)
        while len(ln) > 2 and length(ln) >= 40:      # shorten until the whole dash keeps MIN_W clear
            h = half(ln)
            bad = [i for i, p in enumerate(ln)
                   if any(dist(p, o, True) - h[i] < MIN_W or dist(p, k) < WAVE_W
                          for k, o in zip(kept, outlines))]
            if not bad:
                break
            if bad[0] < len(ln) / 2:
                ln = ln[1:]
            if bad[-1] >= len(ln) / 2 and len(ln) > 2:
                ln = ln[:-1]
        if length(ln) >= 40:
            kept.append(ln)
            outlines.append(lens(ln, WAVE_W))
    waves = outlines

    # --- headlights ---------------------------------------------------------------------------------
    eye = circ(*EYE, n=64)
    cubes = [box(*c, 2.0) for c in CUBES]

    # --- fog lamps and lower grille -----------------------------------------------------------------
    guides = [capped(smooth_line(g), GUIDE_W) for g in GUIDES]
    o_clip = hull(offset(sm(opening), -1.5))        # bars and posts run 1.5 px under the frame
    g_bars = [clip_convex(bar_band(b, G_BAR_W), o_clip) for b in G_BARS]
    posts = [box(x - w / 2, 1390, x + w / 2, 1505, 0.01) for x, w in G_POSTS]
    posts += [flip(p) for p in posts]
    posts.append(box(CX - FIN_W / 2, 1390, CX + FIN_W / 2, 1505, 0.01))
    g_posts = [clip_convex(p, o_clip) for p in posts]
    # see-through: the middle channel between the posts either side of the centre
    y0, y1 = G_BARS[0][0][1] + G_BAR_W / 2, G_BARS[1][0][1] - G_BAR_W / 2
    x0, x1 = G_POSTS[2][0] + G_POSTS[2][1] / 2, CX - FIN_W / 2
    slots = [box(x0, y0, x1, y1, 1.0)]
    slots.append(flip(slots[0]))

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
    cover = ellipse(*COVER, n=72)
    ring = (mm(offset(cover, -GROOVE_W / 2)), [mm(offset(cover, GROOVE_W / 2))])
    grooves.append(("charge port cover", *ring))
    gaps.append(("charge port cover", *ring))

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        # keyring tab one flat height, fillets included, level with the body's top
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4; the bumper corners outside the crease 3.2, the fog lamp bezels 3.0, the
        # underside 3.2 and the lower lip 3.0
        layer("Body", "body_white", BASE_TOP, 3.4, outline),
        *[layer("Bumper corner", "void", 3.2, 4.0, q) for q in (corner_l, corner_r)],
        *[layer("Fog lamp bezel", "void", 3.0, 4.0, q) for q in (bezel_l, bezel_r)],
        layer("Bumper underside", "void", 3.2, 4.0, under),
        layer("Lower lip", "void", 3.0, 4.0, lip),
        *[layer("Grille wave", "void", 3.2, 4.0, mm(w)) for w in waves],
        # panel lines before every part they run into, so each part fills its own shape again
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, 2.5, g, holes=h) for n, g, h in grooves],
        *[layer(f"Panel line {n} (gap)", "void", 2.5, 4.0, g, holes=h) for n, g, h in gaps],
        # gloss black strip under the hood's front edge 3.0
        *sunk("Hood strip", 3.0, strip),
        # headlights: black housing 2.8, silver chrome and LED cubes 3.0, see-through lens
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *[layer("Headlight chrome", "silver", BASE_TOP, 3.0, q) for q in both(SILVER)],
        *[layer("LED cube", "silver", BASE_TOP, 3.0, q) for c in cubes for q in both(c)],
        *[layer("Projector", "void", 0, 4.0, q) for q in both(eye)],
        # fog lamp intakes 2.6 with purple light guides 2.8; the black band 2.8 round the lower
        # grille: floor 2.0, bars 2.8, posts 2.4, see-through middle
        *sunk("Fog lamp intake L", 2.6, intake_l),
        *sunk("Fog lamp intake R", 2.6, intake_r),
        *[layer("Light guide", "purple", BASE_TOP, 2.8, q) for g in guides for q in both(g)],
        *sunk("Lower band", 2.8, band),
        *sunk("Lower grille", 2.0, opening),
        *[layer("Grille post", "black", BASE_TOP, 2.4, mm(p)) for p in g_posts],
        *[layer("Grille bar", "black", BASE_TOP, 2.8, mm(b)) for b in g_bars],
        *[layer("Grille slot", "void", 0, 4.0, mm(s)) for s in slots],
        # blank badge 0.3 below the panel
        *sunk("Badge", 3.1, badge),
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_white": [0.961, 0.961, 0.961],
              "silver": [0.6, 0.6, 0.6], "purple": [0.53, 0.33, 0.68]}
    layers = finish(layers)
    # the corner step voids and the fender seam's end caps run on past the side into the tab: put
    # the tab back outside the finished silhouette
    restore = tab_restore(tab, tab_fillets, layers[0]["outline"])
    layers.append(layer("Keyring tab (restored)", "black", 0, tab_top, restore, holes=[tab_hole]))
    for l in layers:                 # small curved inlays keep their curves
        if l["name"] in ("Light guide", "Projector", "Grille wave", "LED cube", "Headlight chrome"):
            l["tol"] = 0.002
    return {"name": "white_ev_wave_grille", "colors": colors, "layers": layers}
