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
The grille panel is sculpted as overlapping ribbons, each with a rolled lip casting a shadow
below it; the ribbons run across the panel and merge into the one below where they meet. Each
lip's lower edge is traced column by column (the steepest fall into its shadow; the panel is a
mirror image about the centre to 0.99 correlation) and a groove 0.2 deep hangs under it, as wide
as the shadow is deep (0.3 to 0.4 mm, none where it is faint), narrowing where the next ribbon
closes up, so 0.3 mm of panel always stays between them. Grooves 0.40 mm: the hood-fender lines (above each headlight's
top corner), the fender-bumper seams from each headlight's outer bottom corner to the side, and
the charge port cover (left side only). The blank badge is the rounded-square emblem's outline,
black, 0.3 below the panel.

Black parts: the gloss strip under the hood's front edge (3.0) from headlight to headlight; the
headlights (2.8) with a silver chrome inlay (3.0: the U-shaped light guide and the upper lens band
as one part, 0.3 mm of black left round it), the dark inner housing with the see-through
projector lens and three silver LED cubes; the fog lamp intakes: a rim (2.6) round a recess (2.2)
that runs out into the pointed arm, with three purple light guides each (2.8), chevrons pointing in
that run together at the intake's foot; and the black band (2.8) that runs from each intake's foot round the lower
grille as its frame, with a channel (2.4) along it that runs into the grille's bottom row. The
lower grille (three rows between two bowed bars, 2.8): closed side panels (2.6) with louvre
trays (2.2), dark openings beside them (pockets down to the backing, none see-through: the owner
had the middle one closed), two posts (2.6), and the cooler core (floor 2.0) with one fin per row and dividers
(2.4).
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


def wave_line(line, step=1.5):
    """A wave (x, y, shadow) polyline resampled every step px, ordered left to right."""
    if line[0][0] > line[-1][0]:
        line = line[::-1]
    out = [line[0]]
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / step))
        out += [tuple(a[j] + (b[j] - a[j]) * k / n for j in range(3)) for k in range(1, n + 1)]
    return out


def ray_hit(p, n, lines, own, reach):
    """Distance along n from p to the first other line it crosses (reach if none)."""
    best = reach
    for k, ln in enumerate(lines):
        if k == own or min(q[1] for q in ln) > p[1] + reach or max(q[1] for q in ln) < p[1] - reach:
            continue
        for a, b in zip(ln, ln[1:]):
            ex, ey = b[0] - a[0], b[1] - a[1]
            den = n[0] * ey - n[1] * ex
            if abs(den) < 1e-12:
                continue
            qx, qy = a[0] - p[0], a[1] - p[1]
            t = (qx * ey - qy * ex) / den
            u = (qx * n[1] - qy * n[0]) / den
            if 0 < t < best and 0 <= u <= 1:
                best = t
    return best


def wave_grooves(waves, badge):
    """One groove polygon under each wave line: as wide as its shadow is deep (0.3 to 0.4 mm, none
    where it is faint), narrower where the next line below closes up (keeping WAVE_RIDGE of panel),
    tapering at its free ends and stopping square at the badge's surround."""
    lines = [[(p[0], p[1]) for p in w] for w in waves]
    bring = badge + badge[:1]
    def badge_dist(p):
        return min(seg_dist(p, a, b) for a, b in zip(bring, bring[1:]))
    def extended(ln):                # each line carried on along its end tangents, so a groove
        a, b = ln[1], ln[0]          # beside another line's end narrows before it, not at it
        c, d = ln[-2], ln[-1]
        ua = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        ud = (d[0] - c[0]) / math.dist(c, d), (d[1] - c[1]) / math.dist(c, d)
        return [(b[0] + ua[0] * WAVE_EXT, b[1] + ua[1] * WAVE_EXT)] + ln + \
            [(d[0] + ud[0] * WAVE_EXT, d[1] + ud[1] * WAVE_EXT)]
    others = [extended(ln) for ln in lines]
    out = []
    for k, (ln, wv) in enumerate(zip(lines, waves)):
        far = [badge_dist(p) >= WAVE_BADGE + WAVE_W for p in ln]
        ns, ws = [], []
        for i, p in enumerate(ln):
            a, b = ln[max(i - 1, 0)], ln[min(i + 1, len(ln) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            m = math.hypot(dx, dy) or 1.0
            n = (-dy / m, dx / m) if dx >= 0 else (dy / m, -dx / m)
            shade = wv[i][2]
            w = 0.0
            if far[i] and shade >= WAVE_FAINT:
                w = WAVE_W0 + (WAVE_W - WAVE_W0) * min(1.0, (shade - WAVE_FAINT) / (WAVE_DEEP - WAVE_FAINT))
                w = min(w, ray_hit(p, n, others, k, 3 * WAVE_W) - WAVE_RIDGE)
            ns.append(n)
            ws.append(w)
        i = 0
        while i < len(ln):
            if ws[i] < WAVE_MIN:
                i += 1
                continue
            j = i
            while j < len(ln) and ws[j] >= WAVE_MIN:
                j += 1
            run = list(range(i, j))
            blunt0 = i > 0 and not far[i - 1]
            blunt1 = j < len(ln) and not far[j]
            s = [0.0]
            for a, b in zip(run, run[1:]):
                s.append(s[-1] + math.dist(ln[a], ln[b]))
            if s[-1] >= 25:
                top, low = [], []
                for q, t in zip(run, s):
                    taper = 1.0
                    if not blunt0:
                        taper = min(taper, t / WAVE_TAPER)
                    if not blunt1:
                        taper = min(taper, (s[-1] - t) / WAVE_TAPER)
                    w = ws[q] * max(0.0, taper) ** 0.6
                    top.append(ln[q])
                    low.append((ln[q][0] + ns[q][0] * w, ln[q][1] + ns[q][1] * w))
                out.append(top + low[::-1])
            i = j
    return out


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
# the wave panel: the lower edge of each ribbon's rolled lip (the sharp top edge of its shadow),
# tracked column by column as the steepest fall into the shadow, then smoothed. Each ribbon runs on
# until it merges into the one below or fades; ribbons that reach the centre carry on mirrored.
# Third value: how deep the shadow is there (fall in brightness; under 12 faint, over 30 deep).
WAVES = [
    [(446, 1073.6, 9), (450, 1074.5, 10), (459, 1077.9, 12), (463, 1079.7, 12), (475, 1085.9, 21), (491, 1092, 37), (501, 1095.8, 32), (509, 1099.5, 27), (513, 1101.3, 31), (517, 1102.5, 34), (521, 1102.7, 33), (529, 1102, 30), (532, 1101.8, 33), (545, 1101.6, 43), (552, 1101.7, 46), (558, 1102.3, 49), (563, 1103.3, 51), (569, 1104.9, 54), (580, 1108.6, 52), (598, 1114.7, 34), (602, 1116, 35), (606, 1117.1, 37), (609, 1117.5, 37), (613, 1117.5, 33), (620, 1116.9, 32), (624, 1116.5, 37), (637, 1115.8, 58), (650, 1115, 63), (661, 1114.8, 57), (669, 1115.3, 58), (676, 1116.4, 62), (686, 1118.4, 66), (698, 1121.3, 58), (717, 1126, 25), (720, 1126.6, 23)],
    [(566, 1079.2, 18), (594, 1079.6, 32), (604, 1080.2, 33), (634, 1084.7, 26), (654, 1087.6, 20)],
    [(522, 1083.4, 19), (533, 1082.4, 21), (544, 1082.5, 27), (550, 1082.8, 30), (559, 1084.3, 32), (571, 1086.8, 30), (583, 1089.7, 24), (588, 1090.5, 22)],
    [(486, 1084.7, 12), (494, 1084.5, 17), (506, 1084.8, 31), (514, 1085.5, 36), (520, 1087, 37), (534, 1091.3, 36), (547, 1095.2, 23), (550, 1095.9, 22)],
    [(674, 1088.7, 18), (685, 1087.8, 22), (709, 1086.9, 25), (726, 1086.3, 21), (742, 1086.6, 20)],
    [(452, 1091.9, 9), (457, 1093.3, 11), (469, 1098.3, 16), (475, 1101.5, 16), (484, 1107.5, 22), (489, 1110.3, 25), (502, 1115.8, 39), (511, 1119.8, 37), (518, 1123, 32), (521, 1124.2, 33), (524, 1125, 34), (529, 1125.5, 35), (537, 1125.4, 43), (546, 1125.3, 53), (554, 1125.2, 54), (559, 1125.6, 54), (563, 1126.3, 54), (568, 1127.5, 54), (574, 1129.4, 55), (587, 1134.2, 50), (601, 1139.5, 36), (606, 1141.4, 41), (609, 1142.4, 45), (612, 1142.9, 46), (617, 1143, 41), (624, 1142.4, 36), (629, 1141.9, 42), (641, 1141.4, 56), (652, 1141, 59), (661, 1141, 58), (669, 1141.4, 56), (676, 1142.3, 55), (684, 1143.7, 57), (692, 1145.5, 59), (705, 1148.8, 53), (708, 1149.6, 49), (725, 1152.7, 23), (730, 1153.6, 21)],
    [(614, 1095.5, 22), (622, 1094.4, 25), (627, 1094.1, 30), (642, 1093.7, 36), (651, 1093.5, 36), (665, 1093.8, 41), (674, 1094.5, 41), (684, 1095.9, 40), (701, 1098.8, 30), (718, 1101.7, 19)],
    [(562, 1098.5, 27), (572, 1097.7, 35), (575, 1097.6, 39), (587, 1097.7, 44), (595, 1097.7, 45), (603, 1098.2, 46), (611, 1099.5, 46), (636, 1104.6, 46), (646, 1106.7, 34), (655, 1108.9, 26), (658, 1109.4, 26)],
    [(484, 1106.1, 23), (497, 1105.4, 28), (505, 1105.3, 37), (511, 1105.4, 40), (516, 1105.9, 42), (521, 1107, 43), (528, 1109.2, 49), (538, 1112.9, 53), (544, 1115.1, 47), (553, 1118.7, 32), (556, 1119.9, 32), (560, 1121.1, 35), (566, 1121.6, 36), (574, 1121.2, 42), (577, 1121, 47), (586, 1120.9, 54), (596, 1120.8, 52), (603, 1121, 53), (609, 1121.6, 54), (621, 1124.2, 63), (632, 1127.5, 63), (643, 1130.7, 50), (659, 1135, 30), (662, 1135.9, 30), (667, 1136.9, 33), (673, 1136.9, 31), (682, 1135.8, 34), (695, 1134.8, 49), (711, 1132.9, 55), (719, 1132.4, 52), (728, 1132.3, 51), (734, 1132.8, 45), (742, 1133.4, 24)],
    [(674, 1110.4, 22), (684, 1109.4, 31), (698, 1108.7, 49), (711, 1108, 51), (716, 1107.8, 48), (726, 1107.8, 44), (734, 1108.4, 37), (742, 1109, 19)],
    [(464, 1115.3, 10), (468, 1116.3, 12), (472, 1118, 15), (478, 1121, 17), (487, 1126, 19), (492, 1128, 24), (497, 1128.8, 28), (509, 1128.8, 36), (517, 1129.1, 36), (522, 1129.6, 35), (526, 1130.4, 37), (531, 1131.8, 42), (537, 1133.9, 49), (546, 1137.8, 50), (560, 1143.7, 37), (562, 1144.6, 37), (568, 1146.2, 39), (572, 1146.4, 38), (581, 1146, 40), (584, 1145.8, 43), (598, 1145.6, 51), (607, 1145.7, 52), (613, 1146.3, 53), (617, 1147, 53), (622, 1148.3, 57), (633, 1151.6, 63), (647, 1155.9, 54), (650, 1156.8, 50), (662, 1160.2, 36), (665, 1161.1, 36), (669, 1162, 38), (673, 1162.5, 38), (679, 1162.4, 36), (687, 1161.7, 40), (701, 1160.4, 57), (709, 1159.7, 60), (719, 1159.1, 58), (731, 1159.1, 54), (739, 1159.8, 46), (744, 1160.2, 38)],
    [(496, 1134.2, 19), (502, 1136.1, 24), (513, 1141.3, 36), (524, 1146.6, 29), (530, 1148.9, 31), (533, 1149.6, 33), (536, 1149.9, 35), (555, 1150, 42), (562, 1150, 39), (570, 1150.9, 42), (575, 1152.2, 46), (582, 1154.4, 52), (591, 1157.9, 53), (607, 1164.2, 36), (609, 1165, 36), (613, 1166.3, 39), (617, 1167.2, 42), (624, 1167.7, 40), (632, 1167.4, 40), (644, 1167, 53), (656, 1166.6, 49), (666, 1166.6, 46), (673, 1167, 47), (679, 1167.8, 48), (686, 1169.1, 52), (701, 1172.9, 55), (711, 1175.4, 46), (722, 1177.5, 36), (726, 1178.3, 35), (731, 1178.9, 36), (736, 1179.1, 34), (750, 1178.5, 17)],
    [(476, 1140.8, 9), (479, 1141.6, 10), (482, 1142.8, 11), (495, 1150.1, 13), (500, 1152.2, 14), (506, 1153.1, 15), (524, 1153.3, 22), (532, 1154.4, 24), (537, 1155.9, 27), (543, 1158.1, 34), (556, 1163.8, 39), (567, 1168.6, 32), (574, 1170.8, 34), (580, 1171.2, 35), (597, 1170.7, 42), (607, 1170.7, 38), (617, 1171.5, 34), (623, 1172.7, 36), (631, 1174.7, 44), (643, 1178.3, 51), (656, 1182.1, 42), (664, 1184.5, 35), (669, 1185.7, 35), (674, 1186.5, 36), (678, 1186.8, 36), (683, 1186.8, 34), (694, 1186.1, 38), (707, 1185.4, 45), (718, 1184.7, 40), (734, 1184.9, 31), (742, 1185.5, 28), (749, 1186.4, 27), (756, 1187.8, 23), (769, 1190.9, 14), (774, 1191.6, 11)],
    [(504, 1158.6, 11), (507, 1159.3, 11), (511, 1160.8, 13), (526, 1168.1, 19), (530, 1170, 19), (538, 1173.1, 19), (544, 1174, 18), (567, 1174.5, 22), (571, 1174.8, 24), (575, 1175.5, 25), (583, 1177.8, 28), (598, 1183, 36), (614, 1188.6, 26), (620, 1190.3, 26), (625, 1191.2, 27), (629, 1191.6, 27), (635, 1191.6, 27), (657, 1190.9, 32), (662, 1190.8, 31), (669, 1191, 29), (676, 1191.6, 29), (690, 1193.8, 30), (709, 1197.8, 31), (727, 1201.6, 23), (737, 1202.9, 24), (747, 1202.6, 25), (767, 1200.8, 30), (784, 1199.2, 25), (798, 1198.8, 24)],
    [(490, 1167.7, 8), (493, 1168.4, 8), (495, 1169.2, 8), (505, 1174.5, 7), (510, 1176.4, 8), (515, 1177, 9), (525, 1177.1, 11), (534, 1177.5, 11), (539, 1178.2, 13), (543, 1179.2, 15), (553, 1183, 19), (569, 1189.9, 18), (575, 1192.5, 17), (578, 1193.6, 17), (581, 1194.2, 17), (585, 1194.6, 17), (597, 1194.3, 19), (608, 1194.5, 20), (616, 1195, 20), (623, 1195.9, 19), (629, 1196.9, 21), (635, 1198.3, 24), (657, 1204.2, 22), (669, 1207.4, 21), (675, 1208.7, 22), (680, 1209.3, 23), (684, 1209.6, 23), (689, 1209.5, 21), (723, 1207.7, 26), (737, 1207.9, 25), (744, 1208.5, 24), (753, 1209.7, 25), (787, 1215.4, 18), (793, 1216.1, 19), (798, 1216.3, 20)],
    [(518, 1185.6, 8), (524, 1187.3, 9), (540, 1195.1, 9), (545, 1196.9, 11), (551, 1197.7, 11), (575, 1198.3, 15), (583, 1199.3, 16), (593, 1202, 17), (609, 1207.7, 17), (619, 1210.9, 16), (624, 1212.3, 16), (629, 1213.1, 17), (638, 1213.6, 17), (670, 1213.6, 18), (681, 1214.1, 18), (694, 1216.1, 17), (728, 1222.7, 15), (740, 1224, 16), (751, 1223.9, 14), (781, 1221.3, 15), (790, 1220.8, 13), (798, 1220.7, 13)],
    [(532, 1201.1, 7), (542, 1201.5, 8), (549, 1202.9, 9), (560, 1206.6, 12), (580, 1214.5, 8), (587, 1216.5, 8), (591, 1217.1, 9), (595, 1217.3, 9), (619, 1217.2, 11), (628, 1217.8, 10), (636, 1219.4, 10), (669, 1227.3, 11), (680, 1229.4, 10), (685, 1229.9, 10), (691, 1230.1, 9), (720, 1228.8, 11), (741, 1229, 9), (748, 1229.6, 9), (759, 1231.1, 10), (788, 1235.9, 8), (798, 1236.5, 9)],
    [(590, 1223.1, 6), (593, 1223.5, 7), (597, 1224.4, 7), (624, 1232.5, 7), (633, 1234.4, 8), (641, 1234.9, 7), (668, 1234.5, 8), (685, 1235.3, 8), (696, 1236.6, 8), (730, 1242.6, 7), (740, 1243.9, 8), (748, 1244, 8), (784, 1241.3, 8), (798, 1240.7, 9)],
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
# the three purple light guides as one outline (chevrons pointing in, converging at the foot). Each
# guide's edges were measured per row (half-maximum of the purple's colour cast), widened to 0.32 mm
# where narrower (measured across the guide, not the row) and moved apart where needed (the top ends
# to the right, lower down outwards to the walls) so 0.36 mm of black stays between them and 0.33 mm
# to the intake's edge. Where that no longer fits the gaps close with round ends, as the real guides
# run together at the foot: the first gap at 1358 (on the car about 1392), the second at 1396 (1407).
FOG_GUIDES = [(189.06, 1234.00), (190.03, 1241.00), (192.77, 1257.00), (193.27, 1261.00),
              (193.45, 1264.00), (193.43, 1267.00), (193.22, 1270.00), (192.85, 1273.00),
              (192.14, 1277.00), (191.22, 1281.00), (185.83, 1300.00), (184.53, 1305.00),
              (182.62, 1313.00), (181.54, 1317.00), (179.66, 1323.00), (174.57, 1338.00),
              (171.53, 1348.00), (170.79, 1351.00), (170.43, 1353.00), (170.18, 1355.00),
              (170.06, 1357.00), (169.99, 1366.00), (169.53, 1378.00), (169.46, 1382.00),
              (169.64, 1387.00), (170.27, 1392.00), (170.88, 1395.00), (171.62, 1398.00),
              (173.59, 1405.00), (176.28, 1414.00), (176.43, 1415.17), (176.88, 1416.25),
              (177.60, 1417.19), (178.53, 1417.90), (179.62, 1418.35), (180.78, 1418.50),
              (181.95, 1418.35), (183.04, 1417.90), (183.97, 1417.19), (184.69, 1416.25),
              (185.14, 1415.17), (185.29, 1414.00), (187.72, 1407.00), (188.27, 1405.00),
              (189.35, 1400.00), (190.27, 1397.00), (192.80, 1391.00), (195.51, 1384.00),
              (197.19, 1380.00), (204.73, 1363.00), (208.09, 1356.00), (209.41, 1353.00),
              (215.90, 1335.00), (217.43, 1331.00), (219.11, 1327.00), (221.55, 1322.00),
              (224.89, 1316.00), (229.06, 1309.00), (235.87, 1298.00), (239.28, 1292.00),
              (240.77, 1289.00), (241.96, 1286.00), (242.49, 1284.00), (242.78, 1282.00),
              (242.82, 1281.00), (242.69, 1279.00), (242.05, 1276.00), (241.04, 1273.00),
              (237.07, 1263.00), (235.31, 1258.00), (231.23, 1245.00), (229.98, 1240.00),
              (229.84, 1238.96), (229.44, 1237.99), (228.80, 1237.15), (227.96, 1236.51),
              (226.99, 1236.11), (225.95, 1235.97), (224.91, 1236.11), (223.94, 1236.51),
              (223.11, 1237.15), (222.47, 1237.99), (222.06, 1238.96), (221.93, 1240.00),
              (223.54, 1247.00), (226.77, 1258.00), (229.01, 1264.00), (232.86, 1273.00),
              (233.60, 1275.00), (234.20, 1277.00), (234.61, 1279.00), (234.75, 1281.00),
              (234.57, 1283.00), (234.10, 1285.00), (233.38, 1287.00), (232.50, 1289.00),
              (230.44, 1293.00), (228.68, 1296.00), (222.96, 1305.00), (219.93, 1310.00),
              (214.20, 1320.00), (211.62, 1325.00), (209.95, 1329.00), (207.72, 1335.00),
              (201.55, 1353.00), (200.26, 1356.00), (197.73, 1361.00), (195.29, 1367.00),
              (191.28, 1376.00), (188.31, 1383.00), (187.12, 1386.00), (186.09, 1389.00),
              (185.55, 1391.00), (185.22, 1392.98), (184.85, 1393.89), (184.25, 1394.67),
              (183.47, 1395.27), (182.56, 1395.64), (181.58, 1395.77), (180.60, 1395.64),
              (179.69, 1395.27), (178.91, 1394.67), (178.31, 1393.89), (177.94, 1392.98),
              (177.81, 1392.00), (178.01, 1390.00), (178.20, 1389.00), (179.10, 1386.00),
              (182.27, 1378.00), (187.00, 1367.00), (189.35, 1361.00), (192.13, 1355.00),
              (192.97, 1353.00), (199.00, 1335.00), (205.13, 1318.00), (207.42, 1312.00),
              (210.72, 1304.00), (216.70, 1291.00), (218.38, 1287.00), (219.39, 1284.00),
              (219.92, 1282.00), (220.44, 1279.00), (220.61, 1277.00), (220.64, 1275.00),
              (220.53, 1273.00), (220.30, 1271.00), (219.80, 1268.00), (218.47, 1262.00),
              (215.19, 1249.00), (212.44, 1236.00), (212.31, 1235.01), (211.92, 1234.08),
              (211.31, 1233.28), (210.52, 1232.67), (209.59, 1232.29), (208.60, 1232.16),
              (207.60, 1232.29), (206.68, 1232.67), (205.88, 1233.28), (205.27, 1234.08),
              (204.89, 1235.01), (204.76, 1236.00), (207.59, 1250.00), (211.10, 1263.00),
              (212.45, 1269.00), (212.91, 1272.00), (213.12, 1275.00), (212.97, 1278.00),
              (212.44, 1281.00), (211.60, 1284.00), (210.51, 1287.00), (203.64, 1302.00),
              (201.53, 1307.00), (198.35, 1315.00), (190.22, 1338.00), (185.18, 1354.00),
              (185.04, 1355.04), (184.64, 1356.01), (184.00, 1356.84), (183.16, 1357.48),
              (182.19, 1357.89), (181.15, 1358.02), (180.11, 1357.89), (179.14, 1357.48),
              (178.31, 1356.84), (177.67, 1356.01), (177.27, 1355.04), (177.13, 1354.00),
              (179.76, 1345.00), (182.27, 1337.00), (183.64, 1333.00), (186.94, 1324.00),
              (189.46, 1316.00), (191.98, 1305.00), (195.35, 1293.00), (197.80, 1285.00),
              (198.85, 1281.00), (199.53, 1278.00), (200.07, 1275.00), (200.80, 1269.00),
              (200.98, 1266.00), (201.00, 1264.00), (200.73, 1260.00), (200.27, 1257.00),
              (198.96, 1250.00), (196.89, 1238.00), (196.16, 1233.06), (195.80, 1232.19),
              (195.23, 1231.44), (194.48, 1230.87), (193.61, 1230.51), (192.67, 1230.39),
              (191.74, 1230.51), (190.86, 1230.87), (190.12, 1231.44), (189.54, 1232.19),
              (189.18, 1233.06)]
# the intake's recess (2.2) inside its rim (2.6): the outline 8 px in (0.37 mm, the rim's width on the
# car), except where the guides run along the rim: there the floor between them would be thinner than
# 0.3 mm, so it ends in a round end and the guides stand against the rim (the recess runs on 0.5 px
# inside them, under the purple)
FOG_RECESS = [(174.42, 1332.54), (175.71, 1332.26), (176.25, 1332.49), (176.57, 1332.98),
              (176.58, 1333.48), (173.78, 1342.15), (172.01, 1348.12), (171.09, 1352.07),
              (170.68, 1355.02), (170.53, 1358.00), (170.49, 1366.01), (169.98, 1380.00),
              (169.96, 1383.00), (170.07, 1385.98), (170.60, 1390.91), (171.60, 1395.87),
              (173.49, 1402.86), (176.75, 1413.82), (176.94, 1415.07), (177.41, 1416.12),
              (177.93, 1416.79), (178.66, 1417.37), (179.71, 1417.84), (180.83, 1417.99),
              (181.86, 1417.84), (182.82, 1417.43), (183.64, 1416.79), (184.31, 1415.86),
              (184.65, 1414.99), (184.83, 1413.79), (187.25, 1406.84), (187.78, 1404.86),
              (189.13, 1398.88), (190.19, 1395.83), (192.34, 1390.82), (195.04, 1383.82),
              (196.73, 1379.80), (204.27, 1362.80), (208.54, 1353.79), (209.72, 1350.82),
              (214.33, 1337.83), (216.97, 1330.82), (219.11, 1325.79), (220.58, 1322.77),
              (221.20, 1321.60), (221.45, 1321.30), (222.09, 1321.07), (222.65, 1321.25),
              (222.92, 1321.54), (223.27, 1322.24), (223.65, 1322.76), (224.12, 1323.19),
              (224.81, 1323.59), (225.42, 1323.78), (226.06, 1323.85), (226.70, 1323.80),
              (227.32, 1323.62), (228.28, 1323.02), (230.07, 1321.05), (232.61, 1318.59),
              (235.22, 1316.45), (237.92, 1314.57), (240.61, 1312.91), (246.10, 1309.94),
              (249.08, 1308.51), (252.19, 1307.20), (255.52, 1305.99), (261.57, 1304.26),
              (264.67, 1303.54), (270.72, 1302.40), (276.57, 1301.56), (282.75, 1300.82),
              (298.28, 1299.26), (322.26, 1297.36), (331.57, 1296.42), (335.53, 1295.93),
              (336.30, 1295.72), (336.86, 1295.43), (337.36, 1295.04), (337.86, 1294.44),
              (338.14, 1293.88), (338.35, 1293.10), (338.37, 1292.47), (338.28, 1291.84),
              (337.92, 1290.97), (336.93, 1289.71), (335.64, 1288.47), (334.39, 1287.53),
              (331.32, 1285.81), (321.36, 1281.07), (311.95, 1276.90), (306.51, 1274.74),
              (263.67, 1258.88), (257.71, 1256.58), (251.83, 1253.95), (246.22, 1251.04),
              (243.39, 1249.41), (236.99, 1245.34), (235.86, 1245.09), (234.73, 1245.24),
              (233.70, 1245.78), (232.60, 1246.96), (232.15, 1247.11), (231.59, 1246.98),
              (231.15, 1246.49), (230.76, 1245.15), (229.72, 1241.12), (229.33, 1239.05),
              (228.97, 1238.21), (228.40, 1237.49), (227.67, 1236.94), (226.82, 1236.60),
              (225.91, 1236.49), (224.42, 1236.77), (223.78, 1236.54), (223.46, 1236.05),
              (223.39, 1235.11), (223.23, 1234.49), (222.95, 1233.91), (222.56, 1233.39),
              (214.66, 1225.83), (210.19, 1221.69), (200.13, 1212.54), (195.00, 1208.09),
              (194.05, 1207.39), (193.35, 1207.05), (192.42, 1206.87), (191.47, 1206.96),
              (190.72, 1207.25), (190.08, 1207.70), (189.54, 1208.30), (189.19, 1208.96),
              (187.70, 1212.93), (186.62, 1216.13), (184.94, 1222.10), (183.14, 1230.55),
              (183.08, 1231.16), (183.15, 1232.26), (182.54, 1233.77), (181.33, 1240.48),
              (176.92, 1269.10), (173.26, 1300.84), (171.76, 1316.29), (170.72, 1329.06),
              (170.78, 1329.93), (171.04, 1330.69), (171.49, 1331.39), (172.08, 1331.93),
              (172.81, 1332.33), (173.59, 1332.53)]
WAVE_W = 0.40 / S                # wave grooves: widest (deep shadow)
WAVE_W0 = 0.30 / S               # narrowest full width (faint shadow)
WAVE_FAINT, WAVE_DEEP = 12, 30   # shadow depth (see WAVES) for no groove and for the widest
WAVE_MIN = 0.12 / S              # narrower than this the groove pinches out
WAVE_TAPER = 0.8 / S             # free ends taper over this length
WAVE_BADGE = 0.40 / S            # waves stop this far from the badge recess (its surround)
WAVE_RIDGE = 0.34 / S            # panel left between a groove and the next line below (0.3 and a margin)
WAVE_EXT = 0.6 / S               # line ends carried on this far when looking for the next line

# the black band from the intake's foot round the lower grille (its frame): upper and lower edge
# (iso-contour), from its left end (1.5 px into the intake) to the centre
BAND = [(CX, 1396), (560, 1396), (509, 1396), (494, 1396.8), (478, 1399.7), (458, 1406.7), (434, 1416.5),
        (410, 1427.3), (384, 1437.3), (370, 1441.3), (360, 1442.5), (354, 1442.3), (347, 1441.5),
        (336, 1439.3), (311, 1433.3), (304, 1430.7), (282, 1425.3), (245, 1413.5), (207, 1401.3),
        (199, 1397.2), (184.5, 1434.2), (192, 1434.5), (198, 1433.7), (213, 1438.7), (245, 1449.7),
        (264, 1455.7), (280, 1460.7), (300, 1467.3), (355, 1481.3), (373, 1484.5), (385, 1486.5),
        (404, 1489.5), (421, 1491.5), (434, 1492.5), (449, 1493.5), (469, 1494.5), (500, 1496),
        (560, 1497.5), (620, 1499), (680, 1500), (740, 1500.5), (CX, 1501)]
# the lower grille's opening inside it: 0.3 mm of frame along the top and bottom; on the left the
# rows above the bottom bar end where they are still 0.45 mm tall (the frame closes the tip, under
# the bar), the bottom row runs on to the frame's tip, and under the side panels its edge is the bottom row's louvre step
# (darkest pixel per column), below which the frame carries on
OPENING = [(CX, 1403.5), (500, 1404), (480, 1407.5), (460, 1414), (440, 1422), (420, 1432), (400, 1441),
           (397.5, 1442.3), (396.5, 1453.5), (376, 1455.2), (374, 1462), (380, 1471.5), (392, 1476.6), (404, 1478.3),
           (416, 1479.6), (428, 1480.7), (440, 1481.4), (452, 1482), (464, 1482.3), (476, 1482.4),
           (490, 1482.6), (494, 1484), (497, 1488.5), (500, 1489), (560, 1490.5), (600, 1491.5),
           (680, 1492.5), (CX, 1493)]
# the two bars across it (bright centre per column; they bow down towards the middle; 0.28 mm on
# the car, printed 0.35)
G_BARS = [[(420, 1428.3), (446, 1428.2), (470, 1427.8), (490, 1427.6), (510, 1427.7), (530, 1427.9),
           (546, 1428), (562, 1428.4), (574, 1428.8), (586, 1429.4), (598, 1430), (614, 1430.3),
           (630, 1430.8), (650, 1431.1), (670, 1431.4), (694, 1431.6), (718, 1431.8), (746, 1432),
           (CX, 1432)],
          [(376, 1454.7), (386, 1455.8), (402, 1456.2), (418, 1457), (434, 1457.9), (450, 1458.3),
           (470, 1459.1), (498, 1459.4), (526, 1460.1), (546, 1460.3), (566, 1461.1), (586, 1462),
           (606, 1462.6), (626, 1463.4), (646, 1464.1), (674, 1464.4), (702, 1464.7), (730, 1465),
           (758, 1465.1), (CX, 1465.1)]]
G_BAR_W = 0.35 / S
# behind the bars, from the side: closed side panels whose rows are louvred (a tray above a step
# line, the upper row a tray all the way), ending in a wall at x 490 to 499; dark openings (x 499 to
# 537); two posts (x 541 and 555.5, 0.28 mm on the car, printed 0.35 with 0.3 between them); then
# the cooler core, its fins (about 0.28 mm apart) drawn as one 0.35 mm fin per row, and thin
# dividers at x 648 and on the centre line
SIDE_END = 499.0                    # side panel ends (its wall from SIDE_WALL)
SIDE_WALL = 490.5
ROW2_STEP = [(400, 1446.6), (416, 1447), (428, 1447.6), (440, 1448), (452, 1448.3), (470, 1448.4),
             (488, 1448.1), (SIDE_WALL, 1448.1)]
G_POSTS = [541.0, 555.5]
G_DIVIDERS = [648.0, CX]
CORE_X = G_POSTS[1] + 0.35 / S / 2       # the core starts at the second post's right edge
# the black band's channel: the facet between its two fine dark lines (darkest pixel per column,
# fitted), from near the fog lamp intake into the bottom row of the grille, where its lower line is
# the louvre step
CHANNEL_TOP = [(226, 1417.8), (240, 1422.2), (260, 1428.5), (280, 1434.6), (300, 1440.6), (320, 1446.2),
               (340, 1451.3), (360, 1455.9), (380, 1459.8), (398, 1462.6)]
CHANNEL_BOT = [(226, 1431.7), (240, 1436.6), (260, 1443.2), (280, 1449.3), (300, 1454.8), (320, 1460),
               (340, 1464.8), (360, 1469.3), (380, 1473.7), (398, 1477.5)]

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

    # --- grille panel waves: a groove 0.2 deep under each ribbon's lip (its shadow), as wide as
    # 0.4 mm where the next ribbon below leaves room for it and 0.3 mm of panel, narrowing where the
    # ribbons close up; free ends taper, ends at the badge's surround stop square
    badge_px = sym(BADGE)
    waves = []
    for w in WAVES:
        mirror = [(2 * CX - x, y, v) for x, y, v in w[::-1]]
        if w[-1][0] >= CX - 1.5:             # runs to the centre: one ribbon across with its mirror
            waves.append(wave_line(w[:-1] + [(CX, *w[-1][1:])] + mirror[1:]))
        else:
            waves += [wave_line(w), wave_line(mirror)]
    waves = wave_grooves(waves, badge_px)

    # --- headlights ---------------------------------------------------------------------------------
    eye = circ(*EYE, n=64)
    cubes = [box(*c, 2.0) for c in CUBES]

    # --- fog lamps and lower grille -----------------------------------------------------------------
    o_clip = hull(offset(sm(opening), -1.5))        # bars, posts and fins run 1.5 px under the frame
    g_bars = [clip_convex(bar_band(b, G_BAR_W), o_clip) for b in G_BARS]
    bar_y = lambda k, x: interp(G_BARS[k], x)
    half = G_BAR_W / 2
    # side panels and their trays (rectangles that run on under the frame: it is put back after)
    side = box(330, 1390, SIDE_END + 1.5, 1500, 0.01)
    top_y = bar_y(0, 470)
    trays = [box(330, 1390, SIDE_WALL, top_y, 3.0),                              # upper row
             box(330, top_y, SIDE_WALL, ROW2_STEP[-1][1], 3.0)]                  # middle row
    row3 = [(x, y) for x, y in G_BARS[1] if x <= 470] + [(SIDE_WALL, bar_y(1, SIDE_WALL))]
    trays.append(row3 + [(SIDE_WALL, 1486), (380, 1486)])                      # bottom row: frame cuts it
    # the middle row's tray stops on its step line, the corner into the wall rounded (3 px)
    y2 = ROW2_STEP[-1][1]
    corner = [(SIDE_WALL - 3 + 3 * math.sin(math.radians(a)), y2 - 3 + 3 * math.cos(math.radians(a)))
              for a in range(90, -1, -15)]
    trays[1] = [(330, top_y), (SIDE_WALL, top_y)] + corner + ROW2_STEP[::-1][2:] + \
        [(330, ROW2_STEP[0][1])]
    # dark openings between the side panels and the posts: pockets down to the backing (the middle
    # row was see-through; the owner had it closed)
    x0, x1 = SIDE_END, G_POSTS[0] - half + 1.5
    holes_open = [box(x0, 1390, x1, bar_y(0, x0) - 0.5, 0.01),
                  box(x0, bar_y(0, x0), x1, bar_y(1, x0), 0.01),
                  box(x0, bar_y(1, x0) + 0.5, x1, 1500, 0.01)]
    side = clip_convex(side, o_clip)
    trays = [clip_convex(t, o_clip) for t in trays]
    holes_open = [clip_convex(h, o_clip) for h in holes_open]
    posts = [box(x - half, 1390, x + half, 1505, 0.01) for x in G_POSTS]
    posts += [flip(q) for q in posts]
    posts = [clip_convex(q, o_clip) for q in posts]
    dividers = [box(x - half, 1390, x + half, 1505, 0.01) for x in G_DIVIDERS]
    dividers += [flip(q) for q in dividers[:-1]]
    dividers = [clip_convex(q, o_clip) for q in dividers]
    # one fin per row in the core, half-way between the frame and the bars
    xs = [CORE_X - 1.5] + [x for x, _ in G_BARS[0] if CORE_X < x < CX] + [CX]
    o_top = lambda x: interp(OPENING[:8][::-1], x) if x <= 500 else interp([(500, 1404), (CX, 1403.5)], x)
    o_bot = lambda x: interp([(500, 1489), (560, 1490.5), (600, 1491.5), (680, 1492.5), (CX, 1493)], x)
    fin_lines = [[(x, (o_top(x) + bar_y(0, x) - half) / 2) for x in xs],
                 [(x, (bar_y(0, x) + bar_y(1, x)) / 2) for x in xs],
                 [(x, (bar_y(1, x) + half + o_bot(x)) / 2) for x in xs]]
    fins = [clip_convex(bar_band(f, G_BAR_W), o_clip) for f in fin_lines]
    y0, y1 = CHANNEL_TOP[0][1], CHANNEL_BOT[0][1]               # round end near the intake
    cap = [(CHANNEL_TOP[0][0] - (y1 - y0) / 2 * math.sin(math.radians(a)),
            (y0 + y1) / 2 - (y1 - y0) / 2 * math.cos(math.radians(a))) for a in range(30, 151, 30)]
    channel_l, channel_r = pair(CHANNEL_TOP[::-1] + cap + CHANNEL_BOT)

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
        # fog lamp intakes: rim 2.6, recess 2.2, the purple light guides 2.8 standing in it; then the
        # black band 2.8 round the lower grille
        *sunk("Fog lamp intake L", 2.6, intake_l),
        *sunk("Fog lamp intake R", 2.6, intake_r),
        *[layer("Fog lamp recess", "void", 2.2, 4.0, q) for q in both(FOG_RECESS)],
        *[layer("Light guide", "purple", BASE_TOP, 2.8, q) for q in both(FOG_GUIDES)],
        *sunk("Lower band", 2.8, band),
        *sunk("Lower grille", 2.0, opening),
        # side panels 2.6, their louvre trays 2.2; dark openings (pockets to the backing); then the
        # frame is put back round the opening, its channel cut 2.4, and the posts 2.6, core fins and
        # dividers 2.4 and bars 2.8 go in
        *[layer("Grille side", "black", BASE_TOP, 2.6, q) for q in both(side)],
        *[layer("Grille tray", "void", 2.2, 4.0, q) for t in trays for q in both(t)],
        *[layer("Grille pocket", "void", BASE_TOP, 4.0, q) for h in holes_open for q in both(h)],
        layer("Lower frame", "black", 0, 2.8, band, holes=[opening]),
        *[layer("Band channel", "void", 2.4, 4.0, q) for q in (channel_l, channel_r)],
        *[layer("Grille post", "black", BASE_TOP, 2.6, mm(q)) for q in posts],
        *[layer("Grille fin", "black", BASE_TOP, 2.4, mm(q)) for q in fins],
        *[layer("Grille divider", "black", BASE_TOP, 2.4, mm(q)) for q in dividers],
        *[layer("Grille bar", "black", BASE_TOP, 2.8, mm(b)) for b in g_bars],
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
        if l["name"] in ("Light guide", "Fog lamp recess", "Projector", "Grille wave", "LED cube", "Headlight chrome"):
            l["tol"] = 0.002
    return {"name": "white_ev_wave_grille", "colors": colors, "layers": layers}
