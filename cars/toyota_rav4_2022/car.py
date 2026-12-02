"""Toyota RAV4 (2022, XA50 LE) front, body color red.

Traced from the owner's straight-on photo (reference/toyota_rav4_front.jpg, 1611x2000 px;
the car in the photo is grey, the keychain is red). Coordinates below are photo pixels: the
silhouette comes from a scan against the grey background, lines from the darkest pixels of
each seam, steps from the steepest brightness change, details from zoomed grids. The car is
symmetric about x=805.2 px and 1358 px wide, scaled to a 62.5 mm face. The keychain runs from
the hood (cut a little above the headlights) down to the bottom of the bumper; wheels,
mirrors and the windscreen are left off as on the other cars, and so are the tyres that show
under the bumper corners.

Painted parts are red; the unpainted lower bumper (the panel under the grille, the cladding
and the skid plate, told apart from the paint by its colour cast in the photo) is dark grey.
Panel lines (hood shut line, hood-fender and fender-bumper lines, the seam round the
unpainted lower bumper, the cladding seam, the skid plate seam and the tow-hook cover) are
0.40 mm grooves; hard edges in the bumper are 0.2 mm steps. The Toyota logo is a blank badge.
Printed with a 0.2 mm nozzle, so nothing is thinner than 0.3 mm: the side vents get 11 slats
0.35 mm wide and apart where the car has about 19, the grille rims and bars are at least
0.3 mm. Parking sensors are left off (owner's choice).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BADGE_RECESS, BASE_TOP, SURFACE, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 805.2, 1480.0         # symmetry axis and lowest point of the skid plate (px)
S = 62.5 / 1358.0               # mm per photo pixel
TOP = 850.0                     # where the hood is cut off (px)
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


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre. Below 1290 the
# tyre shows beside and under the bumper; the outline follows the bumper and cladding there.
SIL = [(CX, 1480), (410, 1480), (404, 1477), (400, 1470), (396, 1462), (388, 1458), (345, 1457),
       (321.5, 1456.5), (300, 1456), (270, 1455), (240, 1452.5), (225, 1451), (210, 1448),
       (195, 1444.5), (188, 1441), (181, 1434), (175, 1426), (171, 1418), (167, 1410),
       (164, 1402), (161, 1394), (158, 1386), (155, 1378), (152, 1366), (153.5, 1356),
       (152, 1346), (149, 1336), (146.5, 1325), (145, 1314), (143.5, 1302), (140, 1292),
       (135, 1286), (133, 1280), (131.5, 1265), (130, 1250), (129, 1235), (128, 1215),
       (127, 1190), (126.3, 1165), (126, 1145), (126.3, 1120), (127, 1095), (127.5, 1085),
       (128, 1062), (129, 1050), (130, 1040), (131, 1030), (132, 1020), (134, 1010),
       (136.5, 1005), (139, 995), (140.5, 985), (142, 975), (143.8, 967.3), (147.5, 955),
       (151, 945), (155.5, 935), (160, 925), (164.5, 915), (170, 905), (175.5, 895), (181, 885),
       (187.5, 875), (194.5, 865), (201.5, 855), (205.5, TOP), (CX, TOP)]

# headlight housing: outer edge of its black border (top edge = hood edge)
J = (340, 909.3)                    # where the hood shut line leaves the headlight
HL_TOP = [(221, 863), (225, 865.2), (232.5, 871.5), (240, 877.8), (247.5, 881.5), (255, 884.7),
          (262.5, 887.5), (270, 890), (285, 894.6), (300, 898.9), (315, 903), (330, 906.9), J,
          (345, 911), (360, 915.3), (375, 918.9), (390, 922.5), (405, 926), (420, 929.6),
          (435, 933), (450, 936.6), (465, 940), (482, 948)]
HL_RIGHT = [(472, 958), (465.6, 966), (451.4, 974), (439.4, 982), (428, 990), (417.6, 998),
            (407.6, 1006), (398, 1014), (388.5, 1022), (379.3, 1030), (370.5, 1038), (367, 1040)]
HL_BOTTOM = [(361, 1037.5), (349, 1033.5), (337, 1029.5), (325, 1025), (313, 1021), (301, 1017),
             (289, 1012.5), (277, 1008), (265, 1003), (253, 998.5), (241, 994), (229, 989),
             (217, 984), (207, 978.5)]
FS0 = (196, 920)                    # fender-bumper seam leaves the headlight here
HL_LEFT = [(200, 973), (195, 965), (192.3, 955), (191.8, 942), (193, 930), FS0, (201, 909),
           (205, 899), (209, 887), (214, 875), (218, 868)]
HEADLIGHT = HL_TOP + HL_RIGHT + HL_BOTTOM + HL_LEFT
DRL = [(231, 902), (249, 903), (251, 927), (275, 935), (300, 942), (325, 948), (350, 954),
       (375, 960), (395, 964), (408, 957), (430, 952), (433, 958), (413, 966), (410, 976),
       (395, 976), (375, 971), (350, 965), (325, 959), (300, 953), (275, 946), (255, 940),
       (240, 936), (231, 931)]                                   # white light guide
AMBER = [(216, 893), (222, 889), (224, 897), (224, 962), (220, 967), (214, 962), (213, 905)]
EYE = (291, 971, 13)                                             # projector lens

# hood shut line (darkest pixels), from the headlight to the centre
SHUT = [J, (360, 908.5), (380, 908), (400, 907.6), (420, 907.2), (440, 906.8), (460, 906.4),
        (480, 906), (500, 905.8), (520, 905.5), (540, 905.2), (560, 905.1), (580, 905),
        (600, 904.9), (640, 904.7), (680, 904.6), (720, 904.4), (760, 904.3), (CX, 904.3)]
HOOD_FENDER = [(225, 840), (224, TOP), (222.6, 858), (221.5, 867.5)]   # into the headlight
FJ = (143.8, 967.3)                 # fender-bumper seam meets the silhouette
FSEAM = [FS0, (189.5, 925.5), (183, 931), (177, 936), (171, 941), (165.5, 946), (160, 951),
         (155, 956), (150, 961), (146.5, 964.5), FJ]

# black trim bar from headlight tip to headlight tip (behind the badge)
BAR = [(CX, 936.3), (730, 936.4), (690, 936.6), (650, 936.8), (610, 937.1), (570, 937.6),
       (530, 938.3), (510, 938.9), (490, 940.6), (470, 941.5), (468, 952.5), (476, 959),
       (486, 961.5), (500, 962), (600, 961.8), (CX, 961.5)]
BAR_LOW = [(CX, 951.5), (690, 951.6), (610, 952), (550, 952.4), (510, 952.8), (490, 953),
           (478, 953.5), (476, 959), (486, 961.5), (500, 962), (600, 961.8), (CX, 961.5)]  # its lower step
BADGE = (CX, 992, 69, 56)           # Toyota emblem: blank badge in its outline

# bumper facets round the headlight (steepest brightness change)
SHOULDER = [(136.5, 1005), (150, 1009.5), (159, 1014.1), (169, 1018.7), (179, 1022.2),
            (190, 1024.5), (210, 1028), (230, 1032), (250, 1036), (270, 1039), (290, 1043),
            (310, 1046), (330, 1049), (350, 1052), (370, 1055), (381, 1057)]   # crease under the lamp
T = (314, 1096)
S_LEFT = [(381, 1057), (379, 1060), (365, 1070), (349, 1080), (342, 1084), (328, 1090), T]
S_LOWER = [(376, 1106.5), (360, 1107), (340, 1106), (325, 1103), T]
S_TOP = [(470, 970), (490, 978), (510, 985)]
CREASE1 = [(527, 995), (510, 1000.5), (490, 1006.5), (470, 1018), (450, 1030), (430, 1051),
           (424, 1060), (418, 1066), (412, 1072), (406, 1078), (400, 1084), (395, 1090),
           (389, 1097), (383, 1103), (376, 1106.5)]          # light top face / grille-side band
WEDGE = [(305, 1089.9), (290, 1089.1), (280, 1088.3), (270, 1087.6), (260, 1087), (250, 1086.5),
         (242, 1091)]                                        # overhang above the corner
# side vent (black, slatted)
VENT = [(186, 1102), (192, 1098), (198, 1095), (204, 1094), (215, 1093.5), (226, 1094),
        (229, 1110), (231, 1122), (233, 1130), (235, 1138), (237, 1146), (239, 1154), (242, 1162),
        (243.5, 1170), (244.5, 1180), (243, 1188), (240, 1194), (235, 1202), (230, 1210),
        (226, 1218), (221, 1226), (217, 1234), (212, 1242), (208, 1250), (204, 1258), (199, 1266),
        (195, 1274), (190, 1281), (187, 1288), (182, 1284), (178, 1280), (174, 1274), (170, 1263),
        (166.5, 1251), (165, 1239), (165, 1227), (166, 1215), (167, 1203), (168, 1191),
        (169, 1179), (170, 1167), (171, 1155), (173, 1143), (175, 1131), (177, 1119), (182, 1107)]
FOLD = [(187, 1288), (195, 1295), (201, 1297.5), (207, 1301), (213, 1307), (219, 1312),
        (225, 1316), (231, 1319), (237, 1322), (250, 1330.5), (262, 1337.5)]

# grille: outer edge of its black border
GRILLE = [(CX, 997), (700, 997.1), (600, 997.7), (560, 998), (540, 999), (528, 1000.5),
          (518, 1003), (508, 1007), (498, 1012.5), (489, 1019), (481, 1026), (474, 1032.5),
          (466, 1039), (459, 1045.5), (453, 1051.5), (447, 1057.5), (441, 1063.5), (435.5, 1069.5),
          (430.5, 1075.5), (425.5, 1081.5), (419.5, 1087.5), (414, 1093.5), (409, 1099.5),
          (404.5, 1105.5), (400.5, 1111.5), (397.5, 1117.5), (395, 1123.5), (393.5, 1130),
          (393.5, 1136), (394.5, 1142), (396.5, 1148), (398.5, 1154), (400.5, 1160), (402.5, 1166),
          (405, 1171), (408.5, 1175), (414, 1177), (422, 1175.5), (430, 1173), (440, 1168.5),
          (450, 1164.7), (460, 1162), (470, 1160.1), (490, 1158.3), (510, 1157.7), (550, 1157.3),
          (CX, 1157.3)]
G_RIM = 9                           # raised black rim inside the border
HEX_ROWS = [(1010, 1024), (1051, 1064.5), (1092, 1105.5), (1133, 1146)]   # see-through cells
BANDS = [(y0 - 7, y1 + 7) for y0, y1 in HEX_ROWS]                         # slats round them
HEX_X = [CX - 101.6 * k for k in range(5)]                                # cell / divider x
HEX_HALF, HEX_TIP = 28.5, 7

# lower bumper (unpainted)
SEAM_TOP = [(CX, 1190.5), (760, 1190.5), (700, 1190.7), (640, 1190.8), (580, 1191.1),
            (540, 1191.7), (520, 1192), (500, 1192.7), (480, 1194.3)]
JC = (247.5, 1365)                  # lower-bumper seam meets the cladding seam
DF = (270.4, 1343)                  # the fold under the vent runs into it here
DIAG = [(475.5, 1195), (460, 1199), (449.4, 1203), (440, 1207.6), (434.1, 1211), (421.5, 1219),
        (410.2, 1227), (399.5, 1235), (389.1, 1243), (378.8, 1251), (368.6, 1259), (358.9, 1267),
        (349.1, 1275), (339.4, 1283), (329.8, 1291), (320.2, 1299), (311, 1307), (301.7, 1315),
        (292.6, 1323), (283.6, 1331), (274.8, 1339), DF, (266, 1347), (257.5, 1355), JC]
CLAD_L = [JC, (240, 1364.8), (225, 1364.9), (210, 1363.4), (195, 1361.3), (180, 1358.8),
          (165, 1356), (153.5, 1356)]
CLAD_R = [JC, (270, 1365.5), (285, 1366), (300, 1366.7), (311, 1367.2), (330, 1368), (345, 1369),
          (360, 1369.7), (375, 1370.3), (390, 1371), (400, 1371.5), (415, 1372.5), (433, 1373.5)]
LIP_STEP = [(CX, 1211.7), (740, 1211.8), (650, 1212.1), (560, 1212.6), (500, 1213.9),
            (470, 1218.5), (460, 1222.5), (450, 1228.5), (440, 1235.5), (430, 1240), (420, 1248.5),
            (410, 1256.5), (400, 1265.5), (390, 1275), (380, 1286), (370, 1300), (360, 1309.5),
            (350, 1319.5), (340, 1329.5), (330, 1340), (320, 1351), (311, 1367.2)]
PANEL_TOP = [(CX, 1276), (690, 1276), (600, 1276.8), (540, 1277.6), (510, 1278.5), (490, 1280.5),
             (480, 1283), (474, 1286), (465, 1292), (457, 1298), (451, 1304), (445, 1310),
             (439, 1316), (433, 1322), (429, 1328), (425, 1334), (420, 1340), (414, 1346),
             (409, 1352), (405, 1358), (402, 1365), (400, 1371.5)]
LEDGE_TOP = [(CX, 1388.5), (470, 1388), (450, 1385.5), (440, 1380.5), (433, 1373.5)]  # 0.3 mm above the seam
LOWER_GRILLE = [(CX, 1319.5), (500, 1320), (480, 1320.5), (466, 1325), (456, 1331), (447, 1339),
                (440, 1347), (435, 1356), (432, 1365)] + LEDGE_TOP[::-1]
LG_BARS = [(1338, 1345), (1357.5, 1364.5)]
LG_POSTS = [573, 650, 727.5, CX]
LG_FILL = 498                       # left of this the lower grille is closed
SKID_LINE = [(CX, 1400.8), (740, 1400.7), (650, 1400.7), (560, 1400.6), (500, 1400.2), (440, 1400),
             (380, 1400), (355, 1400.6), (347, 1402), (341, 1405.5), (336, 1410.5), (332.5, 1415.5),
             (330, 1420.5), (328, 1425.5), (326, 1430.5), (324, 1437), (322.5, 1446), (321.5, 1456.5)]
SKID_RECESS = [[(449, 1431.5), (581, 1431.5), (584, 1456), (444, 1456)]]
COVER = (392.4, 1243.8, 40, 23.5, 6, -41)   # tow-hook cover: centre, half sizes, radius, angle

# panel lines: (px line, floor, runs across the centre)
LINES = {
    "hood shut line": ([(334, 912.5)] + SHUT, 2.5, True),
    "hood-fender line": (HOOD_FENDER, 2.5, False),
    "fender-bumper seam": ([(202, 915)] + FSEAM + [(137.5, 973.5)], 2.5, False),
    "lower bumper seam": ([(244.5, 1367.5)] + DIAG[::-1] + SEAM_TOP[::-1], 2.5, True),
    "cladding seam": ([(145, 1355.6)] + CLAD_L[::-1] + CLAD_R[1:] + [(439, 1374)], 2.5, False),
    "skid plate seam": ([(321, 1464)] + SKID_LINE[::-1], 2.5, True),
}


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]
    half = GROOVE_W / 2

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    side = seg(SIL, (127, 1190), (127, 1095))
    y = BOT - hole_y
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(side, side[1:])
                  if y1 <= y <= y0)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))

    # --- body colour faces ---------------------------------------------------
    hood = sym([(CX, TOP), (224, TOP), HL_TOP[0]] + seg(HL_TOP, HL_TOP[1], J) + SHUT[1:])
    fender = Px([(205.5, TOP), (224, TOP), HL_TOP[0]] + seg(HL_LEFT, (218, 868), FS0) +
                FSEAM[1:] + seg(SIL, FJ, (205.5, TOP))[1:-1])
    # light face round the lamp: under it, round its tip and down beside the grille
    frame = Px([FJ] + FSEAM[-2:0:-1] + seg(HL_LEFT, FS0, HL_LEFT[0]) + HL_BOTTOM[::-1] +
               HL_RIGHT[::-1][:-1] + S_TOP + CREASE1 + S_LOWER[1:] + S_LEFT[-2::-1] +
               SHOULDER[-2::-1] + seg(SIL, SHOULDER[0], FJ)[1:-1])
    frame_r = Px(flip(frame))
    # face between the shoulder crease and the corner, over the vent
    f2 = Px(SHOULDER + S_LEFT[1:] + WEDGE + VENT[5::-1] + [(172, 1094), (150, 1089)] +
            seg(SIL, (127.5, 1085), SHOULDER[0])[:-1])
    # band between the light face and the grille
    gside = Px(CREASE1 + [(404.5, 1106.5)] + seg(GRILLE, (404.5, 1105.5), (528, 1000.5)))
    # lower lip of the corner: under the vent, down to the cladding seam
    swoosh = Px(FOLD + seg(DIAG, DF, JC)[:] + CLAD_L[1:] + seg(SIL, (153.5, 1356), (133, 1280))[1:] +
                [(160, 1278), (182, 1284)])

    # painted part of the car: everything above the seam round the unpainted lower bumper
    painted = sym(SEAM_TOP + DIAG + CLAD_L[1:] + seg(SIL, (153.5, 1356), (CX, TOP))[1:])

    # --- unpainted lower bumper --------------------------------------------------
    lower = sym(SEAM_TOP + DIAG + CLAD_L[1:] + seg(SIL, (153.5, 1356), (CX, BOT))[1:])
    lip = sym(SEAM_TOP + DIAG + CLAD_R[1:5] + LIP_STEP[-2::-1])
    ledge = sym(LEDGE_TOP + CLAD_R[-2:0:-1] + CLAD_L + seg(SIL, (153.5, 1356), (CX, BOT))[1:])
    panel = sym(PANEL_TOP + CLAD_R[-2:] + LEDGE_TOP[-2::-1])
    skid = sym(SKID_LINE + seg(SIL, (321.5, 1456.5), (CX, BOT))[1:])
    recesses = [p for r in SKID_RECESS for p in both(r)]
    x = 739
    recesses.append(mm([(x, 1431.5), (2 * CX - x, 1431.5), (2 * CX - x + 4, 1456), (x - 4, 1456)]))

    # --- grille ------------------------------------------------------------------
    grille = sym(GRILLE)
    g_out = hull(GRILLE + flip(GRILLE))
    g_in = offset(GRILLE + flip(GRILLE)[1:-1], G_RIM)
    rim = layer("Grille rim", "black", 0, 2.8, grille, holes=[mm(g_in)])
    xs = [x for x in HEX_X] + [2 * CX - x for x in HEX_X[1:]]
    xs += [xs[-1] + 101.6, HEX_X[-1] - 101.6]
    slats = clipped([[(300, a), (1310, a), (1310, b), (300, b)] for a, b in BANDS], g_in)
    posts = clipped([[(x - 4.5, b0), (x + 4.5, b0), (x + 4.5, a1), (x - 4.5, a1)]
                     for x in xs for (_, b0), (a1, _) in zip(BANDS, BANDS[1:])], g_in)
    # the slat strip between the rim and the top and bottom rows of cells would be too thin
    # beside the rim: raise it to the rim's height so the two read as one
    rim_strips = clipped([[(300, BANDS[0][0] - 10), (1310, BANDS[0][0] - 10), (1310, HEX_ROWS[0][0] + 1),
                           (300, HEX_ROWS[0][0] + 1)],
                          [(300, HEX_ROWS[-1][1] - 1), (1310, HEX_ROWS[-1][1] - 1), (1310, 1180),
                           (300, 1180)]], offset(GRILLE + flip(GRILLE)[1:-1], 4), min_w=0)
    cells = clipped([hexcell(x, y0, y1, HEX_HALF, HEX_TIP) for x in xs for y0, y1 in HEX_ROWS], g_in)
    gap = 10                    # 0.33 mm square to the slanted hexagon ends
    halves = clipped([notched(x + HEX_HALF - HEX_TIP + gap, x + 101.6 - HEX_HALF + HEX_TIP - gap,
                              y0 + 1, y1 - 1, HEX_TIP) for x in sorted(xs)[:-1] for y0, y1 in HEX_ROWS],
                     g_in)

    # --- lower grille --------------------------------------------------------------
    lgr = sym(LOWER_GRILLE)
    lg_out = hull(LOWER_GRILLE + flip(LOWER_GRILLE))
    lg_in = inset(lg_out, 7)
    lg_frame = clipped([[(300, 1377.5), (1310, 1377.5), (1310, 1400), (300, 1400)]], inset(lg_out, 3))
    lg_bars = clipped([[(300, a), (1310, a), (1310, b), (300, b)] for a, b in LG_BARS], lg_in)
    lg_posts = clipped([[(x - 4, 1300), (x + 4, 1300), (x + 4, 1400), (x - 4, 1400)]
                        for x0 in LG_POSTS for x in {x0, 2 * CX - x0}], lg_in)
    lg_fill = clipped([[(300, 1300), (LG_FILL, 1300), (LG_FILL, 1400), (300, 1400)],
                       [(2 * CX - LG_FILL, 1300), (1310, 1300), (1310, 1400), (2 * CX - LG_FILL, 1400)]],
                      lg_in)

    # --- vents, lamps, badge ------------------------------------------------------------
    v_out = hull(VENT)
    vent_l, vent_r = pair(VENT)
    v_in = offset(VENT, 7)
    v_gaps = slat_gaps(v_in)
    hl_l, hl_r = pair(HEADLIGHT)
    drl_l, drl_r = pair(DRL)
    amber_l, amber_r = pair(AMBER)
    eyes = both(circ(*EYE))
    badge = mm(ellipse(*BADGE))
    bar = sym(BAR)
    bar_low = sym(BAR_LOW)
    cx, cy, hw, hh, r, deg = COVER
    cover = [(turned_box(cx, cy, hw + half, hh + half, r + half, deg),
              turned_box(cx, cy, hw - half, hh - half, max(r - half, 1), deg))]
    cover = [(mm(o), mm(i)) for o, i in cover] + [(mm(flip(o)), mm(flip(i))) for o, i in cover]

    # panel lines: a black floor plus a void above it, so the body is cut clean through
    grooves, gaps, caps = [], [], []
    for name, (line, floor, across) in LINES.items():
        if across:
            ln = smooth_line(line + flip(line)[1:])
            g, c = groove(ln, outline_px)
            grooves.append((name, floor, mm(g)))
            gaps.append((name, floor, mm(stroke(ln))))
            caps += [mm(q) for q in c]
        else:
            ln = smooth_line(line)
            g, c = groove(ln, outline_px)
            for sd, g, v in zip("LR", both(g), both(stroke(ln))):
                grooves.append((f"{name} {sd}", floor, g))
                gaps.append((f"{name} {sd}", floor, v))
            caps += [q for cap in c for q in both(cap)]

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        layer("Keyring tab", "black", 0, SURFACE, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, BASE_TOP, f) for f in tab_fillets],
        layer("Body", "body_red", BASE_TOP, SURFACE, painted),
        layer("Hood", "body_red", BASE_TOP, 3.2, hood),
        *[layer(f"Fender {sd}", "body_red", BASE_TOP, 3.2, p) for sd, p in zip("LR", (fender, Px(flip(fender))))],
        *[layer(f"Upper bumper face {sd}", "body_red", BASE_TOP, 3.4, p) for sd, p in zip("LR", (frame, frame_r))],
        *[layer(f"Face over the vent {sd}", "body_red", BASE_TOP, 3.2, p) for sd, p in zip("LR", (f2, Px(flip(f2))))],
        *[layer(f"Grille side band {sd}", "body_red", BASE_TOP, 3.2, p) for sd, p in zip("LR", (gside, Px(flip(gside))))],
        *[layer(f"Corner lower lip {sd}", "body_red", BASE_TOP, 3.2, p) for sd, p in zip("LR", (swoosh, Px(flip(swoosh))))],
        # unpainted lower bumper: lip under the seam, recessed panel round the lower grille,
        # cladding ledge and the skid plate standing proud
        *sunk("Lower bumper", 2.8, lower, "dark_grey", BASE_TOP),
        layer("Lower bumper lip", "dark_grey", BASE_TOP, 3.0, lip),
        layer("Cladding", "dark_grey", BASE_TOP, 3.2, ledge),
        layer("Skid plate", "dark_grey", BASE_TOP, 3.4, skid),
        *[layer("Skid plate recess", "void", 3.2, 4.0, p) for p in recesses],
        layer("Lower grille panel", "void", 2.6, 4.0, panel),
        # groove floors before the black areas, gaps after them
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, z, g) for n, z, g in grooves],
        *[layer("Tow-hook cover line", "black", 0, 2.5, o, holes=[i]) for o, i in cover],
        *sunk("Trim bar", 2.8, bar),
        layer("Trim bar lower step", "void", 2.6, 4.0, bar_low),
        *sunk("Grille", 2.0, grille),
        *[layer("Grille slat", "black", 0, 2.6, mm(p)) for p in slats + posts],
        *[layer("Grille half cells", "void", 2.3, 4.0, mm(p)) for p in halves],
        rim,
        *[layer("Grille rim", "black", 0, 2.8, mm(p)) for p in rim_strips],
        *[layer("Grille opening", "void", 0, 4.0, mm(p)) for p in cells],
        *sunk("Lower grille", 2.0, lgr),
        *[layer("Lower grille bar", "black", 0, 2.4, mm(p)) for p in lg_bars + lg_posts + lg_fill],
        layer("Lower grille rim", "black", 0, 2.6, lgr, holes=[mm(lg_in)]),
        *[layer("Lower grille rim", "black", 0, 2.6, mm(p)) for p in lg_frame],
        *sunk("Vent L", 2.4, vent_l),
        *sunk("Vent R", 2.4, vent_r),
        *[layer("Vent slot", "void", 2.0, 4.0, q) for p in v_gaps for q in both(p)],
        *sunk("Badge", SURFACE - BADGE_RECESS, badge),
        *[layer(f"Panel line {n} (gap)", "void", z, 4.0, g) for n, z, g in gaps],
        *[layer("Tow-hook cover line (gap)", "void", 2.5, 4.0, o, holes=[i]) for o, i in cover],
        # headlights after the gaps: the shut line and the fender lines end inside them
        *sunk("Headlight L", 2.8, hl_l),
        *sunk("Headlight R", 2.8, hl_r),
        *[layer("Light guide", "white", 2.0, 2.8, p) for p in (drl_l, drl_r)],
        *[layer("Side marker", "orange", 2.0, 2.8, p) for p in (amber_l, amber_r)],
        *[layer("Projector", "void", 0, 4.0, e) for e in eyes],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_red": [0.78, 0.05, 0.06],
              "dark_grey": [0.271, 0.271, 0.271], "white": [0.961, 0.961, 0.961],
              "orange": [0.867, 0.486, 0.059]}
    return {"name": "toyota_rav4_2022", "colors": colors, "layers": finish(layers)}
