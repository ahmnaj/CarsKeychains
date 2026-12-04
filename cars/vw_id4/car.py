"""Volkswagen ID.4 front, body color grey.

Traced from the owner's straight-on photo (reference/vw_id4_front.jpg, 1856x2304 px; the car in
the photo is Moonstone grey and so is the keychain). Coordinates below are photo pixels: the
silhouette comes from a scan against the light background, lines from the darkest pixels of
each seam (both sides agree), steps from the steepest brightness change, details from zoomed
grids. The car is symmetric about x=927.5 px and 1232 px wide, scaled to a 62.5 mm face. The
keychain runs from the hood (cut a little above the headlights) down to the bottom of the
bumper; wheels, mirrors and the windscreen are left off as on the other cars.

Painted parts are grey; the unpainted lower bumper (under the seam below the bright bumper
band, told apart from the paint by its colour cast: the paint has a blue tint) is dark grey
with a silver trim strip. Panel lines are 0.40 mm grooves: the hood shut line (down from the
windscreen and straight across well above the light bar), the sharp bumper crease that leaves
each headlight's lower edge and runs across under the badge, and the seam round the unpainted
lower bumper. Hard edges are 0.2 mm steps: the brow edge where the nose folds down over the
headlights into the lip above the light bar (nose proud, fenders and brows lower), the bumper
fold beside the headlight, the step under the crease and the top of the band. The VW logo is
a blank badge.

Two more photos were used for what the studio photo hides: reference/vw_id4_front2.jpg (sunlit,
plate fitted) and reference/vw_id4_front3.webp (side light). Their perspective differs (the
camera is higher and nearer), so only shapes and the order of features come from them; every
position is measured in the first photo, or mapped onto it from features both show. They give
the hood line's real course (the studio photo shows it only faintly; the first trace had
followed the lip edge down to the bar), the bumper crease, the light guide along the lamp's top
edge, the light bar's white line and the thin black strip joining the intakes above the band.
The lower grille mesh is the measured lattice (73.5 px across, rows every 16 px): flat cells
with long pointed tips and fat nodes, 0.55 mm webs, see-through in the middle and closed
towards the ends and in the part rows cut by the seam. Printed with a 0.2 mm nozzle: nothing
thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BADGE_RECESS, BASE_TOP, SURFACE, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 927.5, 1563.5         # symmetry axis and lowest point of the bumper (px)
S = 62.5 / 1232.0               # mm per photo pixel
TOP = 1025.0                    # where the hood is cut off (px)
GROOVE_W = 0.40 / S             # panel-line grooves are 0.40 mm wide
MIN_W = 0.30 / S                # thinnest rib, slat, rim, wall or gap that prints with a 0.2 nozzle
SLAT_W = 0.35 / S               # slats where the car's are finer: fewer, 0.35 wide, 0.35 apart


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
SMOOTH_STEP = 6.0        # px between points on a curve (0.29 mm)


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
                caps.append(clip_half(stroke(line), a, b, end))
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


def slat_gaps(region, w=SLAT_W):
    """The gaps between horizontal slats across a region, slats w wide and w apart, centred in
    its height (for vents whose real slats are too fine to print: fewer, thicker ones). Cut
    them out of a raised black area and the slats are what is left; a margin at the top or
    bottom too thin to print stays part of the rim."""
    y0, y1 = min(y for _, y in region), max(y for _, y in region)
    n = int((y1 - y0 - w) // (2 * w))
    top = (y0 + y1) / 2 - (2 * n - 1) * w / 2
    edges = [y0 - 1] + [top + w * k for k in range(2 * n)] + [y1 + 1]
    x0, x1 = min(x for x, _ in region) - 5, max(x for x, _ in region) + 5
    return clipped([[(x0, a), (x1, a), (x1, b), (x0, b)] for a, b in zip(edges[::2], edges[1::2])],
                   region)


def ellipse(cx, cy, a, b, n=72):
    return [(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def turned_box(cx, cy, hw, hh, r, deg):
    """Rounded rectangle centred on (cx, cy), turned by deg (photo px, y down)."""
    t = math.radians(deg)
    return [(cx + x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t))
            for x, y in rounded_rect(-hw, -hh, hw, hh, r, n=6)]


def hexcell(xc, y0, y1, half, tip):
    """Flat hexagon: pointed ends `tip` px long, total length 2*half."""
    yc = (y0 + y1) / 2
    return [(xc - half, yc), (xc - half + tip, y0), (xc + half - tip, y0), (xc + half, yc),
            (xc + half - tip, y1), (xc - half + tip, y1)]


def notched(xa, xb, y0, y1, tip):
    """Strip between two hexagons, its ends notched round their tips."""
    yc = (y0 + y1) / 2
    return [(xa, y0), (xb, y0), (xb - tip, yc), (xb, y1), (xa, y1), (xa + tip, yc)]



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


def diamond(cx, cy, hw, hh, cut):
    """Flat cell of the lower grille mesh: a diamond with its top and bottom cut off at
    |y - cy| = cut, which leaves the long pointed tips and the fat nodes of the real mesh."""
    f = hw * (1 - cut / hh)
    return [(cx - hw, cy), (cx - f, cy - cut), (cx + f, cy - cut), (cx + hw, cy), (cx + f, cy + cut),
            (cx - f, cy + cut)]


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre. Below the corner
# curve the tyre shows; the outline follows the bumper there.
SIL = [(CX, BOT), (880, 1563.4), (820, 1563.1), (760, 1562.9), (700, 1562.8), (640, 1562.3),
       (580, 1562.2), (520, 1561.7), (460, 1560.9), (400, 1560.4), (380, 1560.4), (369, 1559.5),
       (360, 1555.5), (352.2, 1550), (347.5, 1545), (342, 1541), (336, 1537.5), (330.5, 1533),
       (326.5, 1528), (322, 1523), (318, 1518), (314.6, 1512), (313.8, 1500), (313.4, 1485),
       (313.4, 1470), (313.3, 1455), (313.3, 1440), (313.3, 1425), (313.4, 1410), (313.4, 1395),
       (312.9, 1380), (312.3, 1365), (312, 1350), (311.6, 1335), (311.4, 1320), (311.3, 1305),
       (311.4, 1290), (311.5, 1275), (311.7, 1260), (312.1, 1245), (312.6, 1230), (313.1, 1215),
       (313.2, 1200), (313.2, 1185), (313.2, 1170), (313.4, 1155), (313.9, 1140), (314.5, 1125),
       (315.4, 1110), (316.4, 1100), (317.4, 1095), (319.1, 1090), (321.3, 1085), (324.2, 1080),
       (326.6, 1075), (329.4, 1070), (332.5, 1065), (335.4, 1060), (339.2, 1055), (342.4, 1050),
       (345.4, 1045), (348.8, 1040), (352.1, 1035), (355.8, 1030), (359.3, TOP), (CX, TOP)]

# hood shut line (darkest pixels; both sides agree). It comes down from the windscreen and
# sweeps across well above the light bar: the second and third photos show it plainly, the
# studio photo only faintly (both sides agree on the faint line, centre 1076.5)
HOOD = [(424.5, 1014), (430, 1023.5), (436, 1027.3), (442, 1030.9), (448, 1033.7), (454, 1036.2),
        (460, 1038.3), (466, 1040.7), (472, 1042.3), (478, 1044), (484, 1046), (498, 1049),
        (510, 1052), (522, 1054), (540, 1057.5), (570, 1061.5), (600, 1065.5), (630, 1069),
        (660, 1071.3), (690, 1073), (720, 1074.3), (760, 1075.3), (800, 1076), (860, 1076.3),
        (CX, 1076.5)]
# edge where the nose folds down over the headlight and into the lip above the light bar
# (a hard edge: the brow below it is a step lower). It leaves the hood line at x 522.
BROW = [(522, 1054), (532, 1057.5), (541, 1062), (550, 1067), (560, 1073.5), (570, 1082),
        (580, 1091), (590, 1095.8), (600, 1098), (610, 1099.7), (620, 1101.2), (640, 1103.2),
        (660, 1105), (680, 1106.4), (700, 1107.6), (720, 1108.8), (740, 1109.6), (760, 1110.1),
        (800, 1110.7), (840, 1110.9), (880, 1111.5), (CX, 1112)]
# bumper crease under the light bar: a sharp line out of the headlight's lower edge, down
# and across the car (third photo, mapped onto this one; the faint line here agrees)
SMILE = [(478, 1172), (484, 1179), (489, 1185.9), (497, 1194), (504.3, 1198.9), (512.4, 1203.8),
         (521.3, 1208.7), (531.1, 1213.5), (539.2, 1218.4), (549, 1223.3), (558.9, 1228.2),
         (568.7, 1233.1), (579.5, 1238), (591.1, 1242.8), (604.5, 1247.7), (618.8, 1252.6),
         (640, 1257.8), (660, 1260.2), (680, 1262.4), (720, 1264.4), (760, 1265.5), (800, 1266.4),
         (840, 1267), (880, 1267.3), (CX, 1267.3)]

# headlight: outer edge of the lamp; its inner tip runs into the light bar
HL_TOP = [(339, 1077), (342, 1067), (347.5, 1060.5), (355, 1057.5), (365, 1059.3), (380, 1063.4),
          (395, 1067.8), (410, 1071.9), (425, 1075.9), (440, 1079.4), (455, 1083.1), (470, 1086.9),
          (485, 1090.9), (500, 1095), (520, 1100), (540, 1105), (560, 1110), (580, 1115),
          (600, 1120), (620, 1125.5), (635, 1131), (645, 1134.5)]
HL_BOT = [(645, 1161), (625, 1163.4), (610, 1165.2), (595, 1166), (580, 1167.5), (565, 1171.5),
          (550, 1174), (535, 1175.5), (520, 1175.5), (505, 1177), (490, 1178.4), (475, 1179.8),
          (460, 1180.3), (445, 1179), (430, 1177), (415, 1176), (400, 1175), (385, 1176),
          (370, 1176.5), (356, 1175.5), (346, 1172.5), (340.5, 1168)]
HL_SIDE = [(337.5, 1160), (336, 1145), (335.3, 1125), (335.6, 1105), (336.8, 1090)]
HEADLIGHT = HL_TOP + HL_BOT + HL_SIDE
DRL = [(358, 1078), (357, 1100), (359, 1120), (362, 1137), (368, 1149), (385, 1156.5),
       (410, 1161), (440, 1165), (470, 1166.5), (500, 1166), (530, 1164), (560, 1159),
       (590, 1152), (612, 1146)]                                # white light guide (centre line)
# the guide also runs along the lamp's top edge to the inner tip (plain in the third photo;
# unlit in the studio photo, a light band 0.55 mm under the edge): 0.3 mm of housing each side
TOP_GUIDE = [(357.5, 1084), (359, 1076.5), (363.5, 1071.5), (370, 1070.8), (380, 1074.4),
             (395, 1078.8), (410, 1082.9), (425, 1086.9), (440, 1090.4), (455, 1094.1),
             (470, 1097.9), (485, 1101.9), (500, 1106), (520, 1111), (540, 1116), (560, 1121),
             (580, 1126), (600, 1131), (614, 1134.6)]
# the light bar's white line: it carries on from the light guide round the lamp tip to the
# badge (both photos; set 0.35 mm below the bar's top so its black lip stays 0.3 mm wide)
BAR_LINE = [(600, 1149.5), (612, 1146.5), (630, 1146.5), (700, 1146.5), (800, 1146.5), (885, 1146.5)]
MATRIX = [(379, 1097), (395, 1099), (402, 1101), (407, 1143), (385, 1143)]   # LED matrix
EYE = (440.5, 1128, 24)                                          # projector lens (see-through)

# light bar from the headlight tip to the badge, with its upper lip
BAR = [(632, 1134), (650, 1134.5), (700, 1135.6), (760, 1136), (830, 1135.8), (900, 1135.8),
       (900, 1165.1), (830, 1165.2), (760, 1164.7), (700, 1163.3), (660, 1161.6), (640, 1161.3), (632, 1161)]
BAR_LOW = [(640, 1150), (900, 1150), (900, 1165.1), (830, 1165.2), (760, 1164.7),
           (700, 1163.3), (660, 1161.6), (640, 1161.3)]
BADGE = (CX, 1160, 51)              # VW emblem: blank badge in its outline

# bumper fold from the headlight's outer corner down to the air intake (a hard edge: step)
FOLD = [(337.5, 1167), (338.6, 1180), (339.9, 1195), (342.1, 1210), (345.5, 1225), (350.1, 1240),
        (355.6, 1255), (360.3, 1268), (364.6, 1280), (368, 1290)]

# air intake: outer edge of its black trim ring
IN_LEFT = [(366, 1300), (359, 1308), (354, 1318), (352, 1330), (351.5, 1345), (351, 1360),
           (349, 1375), (347, 1390), (345.5, 1405), (344.5, 1420), (344.5, 1430), (345.5, 1440),
           (348, 1445.5)]
# the intakes are joined by a thin black strip above the band, right across the car (its top
# is where the paint's blue tint ends; the second photo shows it beside the plate)
IN_TOP = [(366, 1300), (373, 1296), (380, 1294.3), (400, 1293.5), (420, 1296.5), (440, 1300.5),
          (460, 1305.1), (480, 1309.8), (500, 1314.8), (512, 1318.2), (520, 1320.4), (540, 1327),
          (560, 1335), (580, 1339), (600, 1343.5), (620, 1348.5), (640, 1352.5), (680, 1355.3),
          (720, 1357.5), (800, 1360), (860, 1360.8), (CX, 1361)]
STRIP_X = 622                       # the strip (sunk deeper than the ring) starts 0.4 mm past it
BAND_TOP = [(CX, 1379), (760, 1379), (700, 1378.6), (640, 1378.1), (622, 1378.2), (600, 1378.3),
            (580, 1381.6), (560, 1385.9), (540, 1391.7), (520, 1397.9), (500, 1404.8), (480, 1412),
            (460, 1419.5), (440, 1426.8), (420, 1433.6), (400, 1439.4), (380, 1443.6),
            (360, 1444.4), (348, 1445.5)]
BAND_END = [(348, 1445.5), (344.5, 1450), (343, 1456), (343, 1462.5)]
# inner edge of the ring (the sloped panel inside it) and the deep opening with three fins
IN_INNER = [(368, 1318), (376, 1315), (385, 1315.5), (400, 1313), (420, 1313.5), (440, 1317),
            (460, 1320.5), (480, 1325), (500, 1331.5), (520, 1334.5), (540, 1338), (555, 1342),
            (575, 1349), (600, 1355), (612, 1359), (614, 1366), (608, 1370.5), (600, 1371),
            (580, 1374), (560, 1378), (540, 1384), (520, 1390), (500, 1397), (480, 1404),
            (460, 1411.5), (440, 1419), (420, 1425.5), (400, 1431.5), (380, 1435.5), (365, 1436.5),
            (357, 1433), (354, 1425), (354, 1410), (355, 1395), (357, 1380), (359, 1365),
            (360, 1350), (361, 1335), (363, 1325)]
CAVITY_CUT = ((510, 1326), (428, 1428))            # the opening ends where the fins end
FINS = [[(352, 1340), (400, 1343.5), (450, 1347.5), (505, 1352)],
        [(352, 1373), (420, 1378), (470, 1381.5)],
        [(352, 1403), (420, 1407.5), (452, 1409.5)]]

# bumper crease under the light bar (a hard edge: step down to the recessed panel above the
# band); where it fades it is led round into the intake ring
CREASE = [(CX, 1300), (900, 1300), (860, 1299.8), (820, 1299.5), (780, 1299), (740, 1298.3),
          (700, 1297.4), (660, 1296.3), (640, 1295), (620, 1288.5), (600, 1283), (578, 1284),
          (556, 1290.5), (536, 1301), (522, 1311), (512, 1318.2)]

# seam between the painted bumper and the unpainted lower bumper, under the band (groove)
SEAM = [(300, 1463), (313.3, 1463), (330, 1463.5), (343, 1462.5), (365, 1461), (380, 1461.5),
        (400, 1462.5), (420, 1463), (440, 1461), (460, 1458.5), (480, 1453.5), (500, 1446.5),
        (520, 1438.7), (540, 1430.9), (560, 1423.5), (580, 1416.5), (600, 1411), (620, 1408.5),
        (640, 1408), (700, 1408), (800, 1408), (CX, 1408)]

# lower grille (black mesh): its top is the seam, the bottom sits on the silver strip
G_END = [(380, 1461.5), (365, 1462), (357, 1465.5), (354, 1472), (356.5, 1480), (361.5, 1490),
         (368, 1498), (376, 1505), (390, 1510), (403, 1512), (427, 1514.5), (460, 1515),
         (490, 1515.2), (520, 1516.2), (550, 1518), (570, 1520), (590, 1521.6)]
G_BOT = [(590, 1521.6), (600, 1522.6), (620, 1523.3), (660, 1524.8), (700, 1525.6), (760, 1526.7),
         (820, 1527.3), (CX, 1527.7)]
STRIP_BOT = [(CX, 1538.7), (880, 1538.7), (820, 1538.3), (760, 1537.6), (700, 1536.9),
             (640, 1535.6), (600, 1534.2), (570, 1533.8), (552, 1533.2)]
STRIP_TIP = [(552, 1533.2), (565, 1529.6), (578, 1525.2), (590, 1521.6)]
# top of the lower face of the bumper (a step down, below the strip and the grille surround)
LFACE_TOP = [(330.5, 1533), (345, 1530), (360, 1527), (380, 1523),
             (400, 1524), (420, 1526), (460, 1529), (500, 1531), (540, 1532.7), (552, 1533.2)]
G_RIM = 4                           # the mesh starts right under the seam groove (its half)
MESH_DX, MESH_DY = 73.5, 16         # mesh lattice: cell pitch across, half pitch down (measured)
MESH_Y0 = 1422                      # first row of cell centres (on the centre line)
MESH_CUT = 9                        # cells are 18 px tall (the real ones 17 to 19)
WEB = 0.55 / S                      # mesh webs 0.55 mm (owner asked for a sturdier mesh than 0.4)
OPEN_X = 290                        # cells within this many px of the centre are see-through

# panel lines: (px line, floor, runs across the centre)
LINES = {
    "hood shut line": (HOOD, 2.5, True),
    "bumper crease": (SMILE, 2.5, True),
    "lower bumper seam": (SEAM, 2.5, True),
}


def mesh_cells():
    """Diamond cells of the grille mesh: rows every MESH_DY, alternate rows offset half a pitch."""
    t = math.atan2(MESH_DY, MESH_DX / 2)
    hw = MESH_DX / 2 - WEB / 2 / math.sin(t)
    hh = MESH_DY - WEB / 2 / math.cos(t)
    cells = []
    for j in range(7):
        cy = MESH_Y0 + j * MESH_DY
        x0 = CX if j % 2 == 0 else CX - MESH_DX / 2
        for k in range(-10, 11):
            cx = x0 + k * MESH_DX
            cells.append((cx, diamond(cx, cy, hw, hh, MESH_CUT)))
    return cells


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    side = seg(SIL, (313.3, 1440), (311.7, 1260))
    y = BOT - hole_y
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(side, side[1:])
                  if y1 <= y <= y0)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))

    # --- painted body ------------------------------------------------------------------------
    painted = sym(SEAM[:0:-1] + seg(SIL, (313.3, 1455), (CX, TOP)))
    x_top = 430 + (TOP - 1023.5) * (436 - 430) / (1027.3 - 1023.5)
    hood = sym([(CX, TOP), (x_top, TOP)] + HOOD[2:])
    # fender and brow round the headlight, below the hood line and the brow edge (the nose
    # between the two stays proud); it runs on down the lamp's outer side into the bumper side
    brow = pair([(x_top, TOP)] + HOOD[2:13] + BROW[1:] + [(CX, 1145), (638, 1145)] +
                [(x, y + 4) for x, y in HL_TOP[::-1]] + [(x + 4, y) for x, y in HL_SIDE[::-1]] +
                [(FOLD[0][0], FOLD[0][1] + 2), (313.6, 1152), (300, 1152), (300, 1000), (x_top, 1000)])
    # the side of the bumper outside the fold, down to the band
    side_face = Px([(313.6, 1150)] + FOLD + IN_LEFT + BAND_END[1:] + [(313.3, 1463)] +
                   seg(SIL, (313.3, 1455), (313.4, 1155)))
    # recessed panel between the crease and the band, over the intake's right end
    panel = sym(CREASE + seg(IN_TOP, (520, 1320.4), (CX, 1361)))
    band = sym(BAND_TOP + BAND_END[1:] + SEAM[4:])

    # --- unpainted lower bumper ------------------------------------------------------------------
    lower = sym(SEAM[:0:-1] + seg(SIL, (313.4, 1470), (CX, BOT)))
    lface = sym([(CX, 1538.7)] + STRIP_BOT[1:] + LFACE_TOP[-2::-1] + seg(SIL, (330.5, 1533), (CX, BOT))[1:])
    # the strip runs 3 px on under the grille (cut back by it) instead of sharing its edge,
    # which left crumbs of dark grey between the two
    strip = sym([(CX, 1524.7)] + [(x, y - 3) for x, y in G_BOT[-2:0:-1]] + STRIP_TIP[::-1] +
                STRIP_BOT[-2::-1])

    # --- lower grille --------------------------------------------------------------------------
    g_left = seg(SEAM, (CX, 1408), (380, 1461.5)) + G_END[1:] + G_BOT[1:]
    grille = sym(g_left)
    g_poly = g_left + flip(g_left)[1:-1]
    # cells keep a web at least 0.3 mm wide next to the rim; a thinner one would not print
    c_in = untangle(offset(g_poly, G_RIM + MIN_W))
    cells = mesh_cells()
    # middle cells are see-through where at least 0.55 mm tall; the rest (the outer cells, and
    # the top and bottom rows cut by the seam and the strip) are closed pockets
    open_cells, shut_cells = [], []
    for cx, c in cells:
        for q in clipped([c], c_in, MIN_W):
            ys = [y for _, y in q]
            tall = max(ys) - min(ys) >= 0.55 / S
            (open_cells if abs(cx - CX) <= OPEN_X and tall else shut_cells).append(q)

    # --- air intakes ------------------------------------------------------------------------------
    intakes = sym(IN_TOP[::-1] + IN_LEFT[1:] + BAND_TOP[-2::-1])
    strip_top = [p for p in IN_TOP if p[0] > STRIP_X]
    in_strip = sym(strip_top[::-1] + [(STRIP_X, interp(IN_TOP, STRIP_X)), (STRIP_X, 1378.2)] +
                   [p for p in BAND_TOP if p[0] > STRIP_X][::-1])
    inner = IN_INNER
    cavity = clip_half(inner, CAVITY_CUT[0], CAVITY_CUT[1], (380, 1380))
    fins = [stroke(f, 0.42 / S) for f in FINS]

    # --- lamps, bar, badge -----------------------------------------------------------------------
    hl_l, hl_r = pair(HEADLIGHT)
    drl = stroke(DRL, 0.5 / S)
    top_guide = stroke(TOP_GUIDE, 0.45 / S)
    bar_line = stroke(BAR_LINE, 0.35 / S)
    eyes = both(circ(*EYE))
    bar = sym([(CX, 1135.8)] + BAR[5::-1] + BAR[:5:-1] + [(CX, 1165.1)])
    bar_low = sym([(CX, 1150)] + BAR_LOW[1::-1] + BAR_LOW[:1:-1] + [(CX, 1165.1)])
    badge = mm(circ(*BADGE, n=96))

    # panel lines: a black floor plus a void above it, so the body is cut clean through
    grooves, gaps, caps = [], [], []
    for name, (line, floor, across) in LINES.items():
        ln = smooth_line(line + flip(line)[1:])
        if line is HOOD:            # both ends leave through the straight top edge
            g, c = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50)), []
        else:
            g, c = groove(ln, outline_px)
        grooves.append((name, floor, mm(g)))
        gaps.append((name, floor, mm(stroke(ln))))
        caps += [mm(q) for q in c]

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        layer("Keyring tab", "black", 0, SURFACE, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, BASE_TOP, f) for f in tab_fillets],
        # painted body: face 3.2; hood, fenders and brows, bumper sides, recessed panel 3.0; band 3.4
        layer("Body", "body_grey", BASE_TOP, 3.2, painted),
        layer("Hood", "void", 3.0, 4.0, hood),
        *[layer("Brow", "void", 3.0, 4.0, q) for q in brow],
        *[layer(f"Bumper side {sd}", "void", 3.0, 4.0, p) for sd, p in zip("LR", (side_face, Px(flip(side_face))))],
        layer("Recessed panel", "void", 3.0, 4.0, panel),
        layer("Bumper band", "body_grey", BASE_TOP, 3.4, band),
        # unpainted lower bumper with the silver strip
        layer("Lower bumper", "dark_grey", BASE_TOP, 3.0, lower),
        layer("Lower bumper face", "void", 2.8, 4.0, lface),
        layer("Trim strip", "silver", BASE_TOP, 3.2, strip),
        # groove floors before the black areas, gaps after them
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, z, g) for n, z, g in grooves],
        *sunk("Light bar", 2.8, bar),
        layer("Light bar lower step", "void", 2.6, 4.0, bar_low),
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *sunk("Intakes", 2.8, intakes),
        layer("Intake strip", "void", 2.6, 4.0, in_strip),
        *[layer("Intake panel", "void", 2.4, 4.0, q) for q in both(inner)],
        *[layer("Intake opening", "void", 2.0, 4.0, q) for q in both(cavity)],
        *[layer("Intake fin", "black", 0, 2.4, q) for f in fins for q in both(f)],
        *sunk("Grille", 2.6, grille),          # the mesh face; no rim (the real cells start at the seam)
        *[layer("Grille closed cell", "void", 2.0, 4.0, mm(p)) for p in shut_cells],
        *[layer("Grille opening", "void", 0, 4.0, mm(p)) for p in open_cells],
        *[layer(f"Panel line {n} (gap)", "void", z, 4.0, g) for n, z, g in gaps],
        *[layer("Light guide", "white", 2.0, 2.8, q) for q in both(drl) + both(top_guide)],
        *[layer("Light bar line", "white", 2.0, 2.8, q) for q in both(bar_line)],
        # badge after the white line, which runs on into it
        *sunk("Badge", 3.2 - BADGE_RECESS, badge),
        *[layer("LED matrix", "white", 2.0, 2.8, q) for q in both(MATRIX)],
        *[layer("Projector", "void", 0, 4.0, e) for e in eyes],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_grey": [0.749, 0.749, 0.749],
              "dark_grey": [0.271, 0.271, 0.271], "silver": [0.6, 0.6, 0.6],
              "white": [0.961, 0.961, 0.961]}
    return {"name": "vw_id4", "colors": colors, "layers": finish(layers)}
