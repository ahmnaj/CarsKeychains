"""MG3 front, body color grey.

Traced from the owner's straight-on studio photo (reference/mg_front.webp, 928x1152 px; a second
photo of a blue MG3, reference/mg3_front2.webp, was used for the badge's shape). The
photo is small, so a pixel here is 0.085 mm: every line below was measured, not drawn by eye
(darkest pixel of each seam on a local-contrast image, steepest brightness change for folds
and edges, both sides of the car compared and agreeing). The car is symmetric about x=463.75
px and 732.5 px wide, scaled to a 62.5 mm face. The keychain runs from the hood (cut 2.6 mm
above the headlights) down to the bottom of the splitter; mirrors, wheels and the windscreen
are left off.

Painted parts are grey. Panel lines are 0.40 mm grooves: the hood shut line (straight across
above the badge, bending down into each headlight's top edge), the short hood-fender line up
from each headlight's outer corner, the fender-bumper seam down from the headlight to the
side, and the gap under each lower bumper corner where the dark grey splitter starts. Folds
are 0.2 mm steps: the hood's centre and the nose between the two long folds are proud, the
face under the nose crease and round the grille and intakes is lower. The body-colour lip
that wraps the grille (the C round its sides, thinning to a line under it) and the lower
bumper corners are the most proud parts.

Black parts: the headlights (white light guide, orange indicator, see-through projector),
the grille (four curved rails, posts and the stacked swept blades that meet in V's at the
centre, all one lattice; the gaps between them filled low, at 1.8; V ornaments on its lower
top band), the C shaped side intakes (diamond mesh, its cells filled low like the grille; up
the narrow slot beside the lip one column of diamonds on the slot's centre line) and the
lower intake (diamond mesh, see-through: the owner wanted only this one open), and the
splitter lip. The splitter's carbon-look top band is dark grey. The MG logo is a blank badge.
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm, free-standing grille bars 0.6 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BADGE_RECESS, BASE_TOP, SURFACE, keyring_tab_ref, layer, rounded_rect  # noqa: E402

CX, BOT = 463.75, 795.0         # symmetry axis and lowest point (the splitter's corner ends) (px)
S = 62.5 / 732.5                # mm per photo pixel (body 97.5 to 830 px wide)
TOP = 475.0                     # where the hood is cut off (px)
GROOVE_W = 0.40 / S             # panel-line grooves are 0.40 mm wide
MIN_W = 0.30 / S                # thinnest rib, rim, wall or gap that prints with a 0.2 nozzle
FIN_W = 0.60 / S                # free-standing bars between see-through openings
SLOT_W = 0.55 / S               # narrowest see-through opening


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
SMOOTH_STEP = 3.5        # px between points on a curve (0.30 mm)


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


def diamond(cx, cy, hw, hh, cut):
    """Flat cell of the lower grille mesh: a diamond with its top and bottom cut off at
    |y - cy| = cut, which leaves the long pointed tips and the fat nodes of the real mesh."""
    f = hw * (1 - cut / hh)
    return [(cx - hw, cy), (cx - f, cy - cut), (cx + f, cy - cut), (cx + hw, cy), (cx + f, cy + cut),
            (cx - f, cy + cut)]



# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre. The splitter's ends
# (in front of the tyres) reach lowest; beside them the tyre shows and the outline follows the
# bumper's lower edge.
SIL = [(CX, 789), (420, 789), (350, 789), (300, 788.5), (260, 786), (249, 786), (247.5, BOT),
       (123, BOT), (122.5, 782), (121, 779), (112, 778.5), (105, 777), (103, 770), (103, 760),
       (102.5, 740), (102, 720), (102, 705), (101.5, 695), (101, 685), (100, 675), (99.5, 665),
       (99, 655), (98, 640), (97.5, 620), (97.5, 600), (97.5, 585), (98, 575), (98.5, 568),
       (99.5, 560), (100.5, 555), (101.5, 550), (102.5, 545), (103.5, 540), (104.5, 535), (107, 530),
       (109.5, 525), (112.5, 520), (115, 515), (118.5, 510), (122, 506), (124, 500), (125, 495),
       (127, 490), (131, 485), (136, 480), (143, TOP), (CX, TOP)]

# hood shut line: straight across above the badge, bending down at x 300 into the headlight's
# top edge, which it follows out to the corner (darkest pixels; both sides agree to 0.3 px)
HOOD = [(201, 543), (206, 540.5), (214, 537.5), (222, 533.5), (228, 532.1), (240, 531.2), (252, 530.8),
        (264, 530.3), (276, 529.9), (282, 529.2), (288, 527.9), (294, 526.0), (300, 524.3), (306, 523.5),
        (320, 523.4), (380, 523.4), (CX, 523.4)]
# hood-fender line: up from the headlight's outer corner towards the windscreen
HOOD_FENDER = [(135.2, 511), (135.4, 506), (136.2, 503), (137.0, 497), (137.9, 491), (139.0, 487),
               (141.2, 483.5), (144.5, 481.2), (148.1, 479), (152, 476), (156, 472)]
# fender-bumper seam: from the headlight's outer side down to the car's side
FENDER_SEAM = [(128, 531), (124.5, 537.5), (122, 541), (118.5, 545), (114.5, 550), (109.5, 555),
               (104.5, 560), (100.5, 565), (96, 570)]

# headlight: outer edge of its black housing (the dark band along the top is part of it)
HL_TOP = [(131, 503.5), (134, 504.3), (142, 509.3), (150, 514.3), (158, 519.3), (166, 523.3), (174, 527.3),
          (182, 530.5), (190, 534.3), (198, 537.3), (206, 540.3), (214, 544.3), (222, 547.3), (230, 551.3),
          (238, 554.3), (246, 558.3), (254, 562.3), (262, 565.3), (270, 568.5)]
HL_TIP = (274, 573.5)
HL_BOT = [(272, 577), (265, 581.5), (256, 584.5), (246, 586), (238, 586.3), (230, 585.5), (222, 585.3),
          (214, 584.5), (206, 584.3), (190, 583.5), (170, 583.3), (150, 582.7), (142, 582), (134, 580.5),
          (129, 578), (126, 574)]
HL_SIDE = [(124.7, 565), (124.4, 550), (124.7, 535), (125.6, 520), (127.3, 511), (129, 506)]
HEADLIGHT = HL_TOP + [HL_TIP] + HL_BOT + HL_SIDE
DRL = [(137, 514.8)] + [(x, y + 9.5) for x, y in HL_TOP[2:] if x <= 190]   # white light guide
AMBER = [(204, 566.5), (222, 568.5), (240, 570.8), (258, 573), (265, 575.5), (258, 579.3), (240, 580.6),
         (222, 580.2), (205, 579.2), (202, 573)]                       # indicator
EYE = (163.5, 557.5, 13)                                               # projector (see-through)
# MG octagon: blank badge. Both photos show it foreshortened, as it sits on a nose sloping back:
# its 45 degree corners measure 13.5 px across but only 12 down. Unsquashed by 13.5/12 (true shape
# about 1.16:1), top kept where it is, 0.3 mm below the hood line groove.
BADGE_Y = lambda y: 529.5 + (y - 529.5) * 13.5 / 12
BADGE = [(CX - 11, 529.5), (CX + 11, 529.5), (CX + 24.5, BADGE_Y(541.5)), (CX + 24.5, BADGE_Y(555)),
         (CX + 11.5, BADGE_Y(567)), (CX - 11.5, BADGE_Y(567)), (CX - 24.5, BADGE_Y(555)),
         (CX - 24.5, BADGE_Y(541.5))]

# the long fold that runs from the hood down beside the nose (the centre is proud), and the
# crease under the nose where the bumper face turns down towards the grille (steepest
# brightness change; both sides agree)
FOLD_HOOD = [(280.5, 465), (284.5, 476), (286.5, 481), (288.5, 486), (290.5, 491), (293.5, 496),
             (294.5, 501), (296.5, 506), (298.5, 511), (300.5, 516), (302.5, 521), (303.6, 523.4)]
FOLD_NOSE = [(303.6, 523.4), (304.5, 526), (306.5, 531), (308.5, 536), (310.5, 541), (311.5, 546),
             (313.5, 551), (315.5, 558), (317.5, 564), (320.5, 569)]
CREASE = [(320.5, 569), (326, 571.8), (330, 572.5), (340, 573.5), (350, 574), (360, 574.5), (380, 575.5),
          (410, 576), (430, 576.5), (CX, 576.5)]
# lower edge of the lit bumper face under the headlight: below it the face turns in round the
# grille lip and the side intake (a step down)
LOWFACE = [(320.5, 569), (318.8, 576), (317, 584), (314, 591), (308, 594.8), (294, 595.5), (270, 595.5),
           (250, 595.5), (230, 595.6), (210, 596.5), (190, 597.2), (170, 598.2), (150, 600.5),
           (140, 603.5), (130, 608.5), (125, 614), (121.8, 621), (121, 626), (123.5, 632)]

# the body-colour lip round the grille: down its side and along its bottom as a thin line to
# the centre; over the top corner it thins to a tip at x 281
BLADE_LOW = [(150, 679), (158, 683.5), (166, 688.5), (174, 693), (182, 696.5), (190, 699), (198, 701.5),
             (206, 704), (214, 706.5), (222, 709), (230, 711), (238, 713), (246, 715), (250, 716.5),
             (265, 719.5), (280, 723), (295, 726), (300, 726.8), (310, 728), (325, 729), (340, 730),
             (355, 730.5), (400, 730.8), (CX, 731.5)]
J = (300, 726.8)                    # where the lip, the side intake and the lower corner meet
BLADE_OUT = [(150, 679), (145.5, 675), (143.5, 668), (143, 660), (143, 650), (145, 640), (149, 630),
             (157.5, 620), (168, 612), (179, 606.5), (190, 605), (210, 603.3), (230, 602.3), (250, 601.5),
             (270, 601.5), (276, 602)]
TIP = (281, 603.2)
# grille opening (the lip's inner edge)
GR_IN = [(276, 604.6), (264, 605.5), (252, 606.5), (240, 608.5), (225, 610.5), (210, 612.3), (198, 614.8),
         (190, 617.5), (184.5, 620), (177, 630), (171, 640), (166.5, 650), (164, 660), (162.8, 668),
         (163.2, 673), (165.5, 677), (170, 681), (174, 684), (182, 687), (190, 690), (198, 693.5),
         (206, 696.5), (214, 699), (222, 702), (230, 704), (238, 706.3), (246, 708.5), (250, 709.5),
         (265, 714), (280, 717.8), (295, 720.3), (310, 722.3), (325, 724), (340, 725), (355, 726),
         (400, 726.3), (CX, 726.5)]
GR_TOP = [(CX, 615.5), (376, 615.5), (352, 614.5), (336, 613.5), (320, 612.5), (312, 610.5), (306, 608.5),
          (300, 606.5), (288, 606.5), TIP]

# side intake (black, diamond mesh): a C round the lip, from its top corner down the side and
# along under the lip to a point at J
CI_OUT = [(179, 606.5), (165, 605.5), (155, 605.8), (148, 606.8), (140, 609.5), (133, 613.5), (127.5, 619),
          (123.5, 627), (120.5, 638), (118.5, 650), (117, 670), (115.5, 690), (115, 710), (115.5, 725),
          (117.5, 732.5), (122, 737)]
# lower bumper corner (body colour): its top edge closes the side intake
WEDGE_TOP = [(122, 737), (135, 736), (150, 735), (166, 738), (190, 741), (214, 742.5), (230, 741),
             (246, 736), (265, 731), (280, 729.5), (295, 728.5)]
WEDGE_R = [(303, 730), (295, 737.5), (280, 745), (265, 751.5), (250, 758.5), (243, 764.7)]
WEDGE_END = [(116.5, 751), (117, 742.5)]
# gap under the corner, where the splitter starts (groove): out of the lower intake to the side
GAP_LOW = [(255, 759.5), (243, 764.7), (230, 771.3), (215, 772.8), (200, 771.8), (180, 768.8),
           (160, 766.5), (140, 763.3), (126, 760), (120, 762.1), (116, 763.5), (103, 767.3), (96, 769)]
# lower intake (black, diamond mesh) under the lip, down to the splitter
LI_BOT = [(CX, 763), (420, 763), (350, 761), (300, 761), (270, 764.5), (255, 767.5), (246, 770)]
# splitter: carbon-look top band (dark grey), black lip under it
BAND_BOT = [(104.43, 775), (112, 775), (126, 775), (140, 777), (160, 778), (180, 780), (200, 781),
            (215, 782), (230, 783), (240, 784), (250, 781), (270, 776), (300, 774.5), (350, 774),
            (CX, 773.5)]

# grille: four rails (bowed up towards the ends), posts, and in every bay a swept blade from
# the outer post at one rail down to the inner post at the next; at the centre the blades
# of both sides meet in V's. Measured from row and column brightness profiles.
RAILS = [628, 655, 682, 708, 731]   # centre heights; the last one runs under the grille
RAIL_BOW = 5.2                      # rails rise this much 214 px out from the centre
POSTS = [150, 212.5, 289, 368, CX]  # the first one lies outside the grille: the outer bay
BLADE_T = (8.0, 12.0)               # blade thickness (px, vertical) at its outer and inner end
ORN = [289, 368, CX]                # V ornaments on the top band, over the posts
FILL = 1.8                          # low fill in the grille gaps and side intake cells
RIM = MIN_W + 0.6                   # black rim between the lip and the see-through openings

# diamond mesh of the intakes: the real one is 19 x 12.9 px; printed 1.3x coarser, same shape
MESH_DX, MESH_DY = 25.0, 8.5        # pitch across, half pitch down (px)
MESH_Y0 = 741.7
WEB = 0.40 / S

# panel lines: (px line, floor, runs across the centre)
LINES = {
    "hood shut line": (HOOD, 2.5, True),
    "hood-fender line": (HOOD_FENDER, 2.5, False),
    "fender seam": (FENDER_SEAM, 2.5, False),
    "splitter gap": (GAP_LOW, 2.5, False),
}


def rail_y(k, x):
    return RAILS[k] - RAIL_BOW * ((CX - x) / 214.0) ** 2


def lerp_y(a, b, x):
    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])


def grille_parts():
    """Left half of the grille: (blades, openings) in photo px, before clipping."""
    blades, holes = [], []
    h = FIN_W / 2
    to, ti = BLADE_T
    for r in range(4):
        for b in range(4):
            xo, xi = POSTS[b], POSTS[b + 1]
            yo, yi = rail_y(r, xo), rail_y(r + 1, xi)
            up_a, up_b = (xo, yo - to / 2), (xi, yi - ti / 2)          # blade edges
            lo_a, lo_b = (xo, yo + to / 2), (xi, yi + ti / 2)
            blades.append([up_a, up_b, lo_b, lo_a])
            xl = xo + h if b else xo - 40
            xr = xi - h
            # above the blade: under rail r, left of the inner post
            ra, rb = (xo, rail_y(r, xo) + h), (xi, rail_y(r, xi) + h)
            xa = xo + (ra[1] - up_a[1]) * (xi - xo) / ((up_b[1] - up_a[1]) - (rb[1] - ra[1]))
            holes.append([(xa, lerp_y(ra, rb, xa)), (xr, lerp_y(ra, rb, xr)), (xr, lerp_y(up_a, up_b, xr))])
            # below the blade: over rail r+1, right of the outer post
            sa, sb = (xo, rail_y(r + 1, xo) - h), (xi, rail_y(r + 1, xi) - h)
            xb = xo + (sa[1] - lo_a[1]) * (xi - xo) / ((lo_b[1] - lo_a[1]) - (sb[1] - sa[1]))
            holes.append([(xl, lerp_y(lo_a, lo_b, xl)), (xb, lerp_y(sa, sb, xb)), (xl, lerp_y(sa, sb, xl))])
    return blades, holes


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


def opened(pieces, w, keep=SLOT_W):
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
        if len(r) >= 3 and area(r) * S * S >= 0.5:      # no specks
            out.append(r)
    return out


def ornaments(top):
    """V ornaments on the grille's top band: two arms from the top edge down to each post."""
    out = []
    for p in ORN:
        for dx in (-10, 10):
            if p == CX and dx > 0:
                continue                    # the right arm of the centre V is the mirror
            out.append(stroke([(p + dx, interp(top, p + dx) - 2), (p, rail_y(0, p))], 0.5 / S))
    return out


def mesh_cells(x_lo, x_hi, rows):
    t = math.atan2(MESH_DY, MESH_DX / 2)
    hw = MESH_DX / 2 - WEB / 2 / math.sin(t)
    hh = MESH_DY - WEB / 2 / math.cos(t)
    cells = []
    for j in rows:
        cy = MESH_Y0 + j * MESH_DY
        x0 = CX + (MESH_DX / 2 if j % 2 else 0)
        for k in range(-30, 31):
            cx = x0 + k * MESH_DX
            if x_lo - MESH_DX <= cx <= x_hi + MESH_DX:
                cells.append(diamond(cx, cy, hw, hh, hh))
    return cells


def side_cells():
    """Mesh of a side intake: the lattice in its lower corner; up the narrow slot beside the
    grille lip (too narrow for staggered rows: they would leave every other row as thin
    halves) one column of the same diamonds on the slot's centre line, in the lattice's rhythm."""
    t = math.atan2(MESH_DY, MESH_DX / 2)
    hw = MESH_DX / 2 - WEB / 2 / math.sin(t)
    hh = MESH_DY - WEB / 2 / math.cos(t)
    base = MESH_Y0 - 7 * MESH_DY                    # lowest slot row: a whole lattice cell
    cells = [c for c in mesh_cells(110, 310, range(-17, 1)) if min(y for _, y in c) + hh >= base - 1]
    left = sorted([(y, x) for x, y in CI_OUT[:12]])
    right = sorted([(y, x) for x, y in BLADE_OUT[:9]])
    cy = base - 2 * MESH_DY
    while cy > 600:
        cx = (interp(left, cy) + interp(right, cy)) / 2
        cells.append(diamond(cx, cy, hw, hh, hh))
        cy -= 2 * MESH_DY
    return cells


def sort_cells(cells, region):
    """Clip cells to the region: whole cells tall enough are see-through, cut ones closed."""
    open_, shut = [], []
    for c in cells:
        for q in clipped([c], region, MIN_W):
            ys = [y for _, y in q]
            whole = area(q) > 0.98 * area(c)
            (open_ if whole and max(ys) - min(ys) >= SLOT_W else shut).append(q)
    return open_, shut


def spec():
    outline = sym(SIL)
    outline_px = SIL + flip(SIL)[1:-1]

    # keyring tab as on the reference models, hole at 53% of the height
    hole_y = 0.53 * (BOT - TOP)
    y = BOT - hole_y
    side = seg(SIL, (98, 640), (97.5, 600))
    side_x = next(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(side, side[1:])
                  if y1 <= y <= y0)
    tab, tab_hole, tab_fillets = keyring_tab_ref((side_x - CX) * S, hole_y * S, mm(outline))

    # --- painted body ---------------------------------------------------------------------------
    # the body stops inside the splitter band: it never shares the bottom silhouette with the
    # black lip (separately simplified copies of one edge leave crumbs)
    body = sym([(CX, 771.5)] + [(x, y - 2) for x, y in BAND_BOT[-2:0:-1]] + [(103, 768.5)] +
               seg(SIL, (103, 760), (CX, TOP)))
    # hood outside the folds and the fenders: a step lower than the hood centre
    hood_out = pair([(90, 465)] + FOLD_HOOD + HOOD[13:1:-1] + [(200, 552), (140, 552)] +
                    FENDER_SEAM[1:] + [(90, 570)])
    nose = sym([(CX, 523.4)] + FOLD_NOSE + CREASE[1:])
    lowface = sym([(CX, 576.5)] + CREASE[-2::-1] + LOWFACE[1:] + [(132, 645), (CX, 645)])
    blade = sym([(CX, 731.5)] + BLADE_LOW[-2::-1] + BLADE_OUT[1:] + [TIP] + GR_IN)
    wedge_l = WEDGE_TOP + [J] + WEDGE_R + GAP_LOW[2:10] + WEDGE_END
    wedge = pair(wedge_l)

    # --- black and dark grey parts ----------------------------------------------------------------
    ci_l = CI_OUT + WEDGE_TOP[1:] + seg(BLADE_LOW, J, (150, 679)) + seg(BLADE_OUT, (150, 679), (179, 606.5))[1:-1]
    ci = pair(ci_l)
    li = sym(LI_BOT + [WEDGE_R[-1]] + WEDGE_R[-2::-1] + [J] + BLADE_LOW[BLADE_LOW.index(J) + 1:])
    grille = sym(GR_TOP + GR_IN)
    band = sym([(CX, 755), (300, 755), (260, 758)] + GAP_LOW[1:12] + [(103, 770)] + BAND_BOT)
    lip = sym([(CX, 773.5)] + BAND_BOT[-2::-1] + seg(SIL, (105, 777), (CX, 789)))
    hl_l, hl_r = pair(HEADLIGHT)

    # smoothed outlines (the same curves finish() gives them) to clip the patterns to
    px_polys = [outline, body, *hood_out, nose, lowface, blade, *wedge, *ci, li, grille, band, lip, hl_l, hl_r]
    tangents = vertex_tangents(px_polys)
    sm = lambda p: smooth_path(p, tangents)

    # grille: blades and V's on a black frame at 2.4, see-through between them
    g_s = sm(grille)
    g_in = untangle(offset(g_s, RIM))
    blades_l, holes_l = grille_parts()
    band_cut = [(x, rail_y(0, x) - FIN_W / 2) for x in range(100, 830, 10)] + [(830, 560), (100, 560)]
    g_band = clip_convex(g_s, band_cut)
    orns = [q for o in ornaments(GR_TOP[::-1]) for q in [clip_convex(g_s, o)] if len(q) >= 3]
    g_open = opened(clipped(holes_l, g_in, MIN_W), 0.36 / S)

    # intake meshes: see-through cells, cut ones closed
    ci_in = untangle(offset(sm(ci[0]), RIM))
    # side intakes: every cell a closed pocket, also where the frame cuts it, so the mesh
    # runs on unbroken round the whole C
    ci_cells = opened(clipped(side_cells(), ci_in, MIN_W), 0.36 / S, MIN_W)
    li_in = untangle(offset(sm(li), RIM))
    li_open, li_shut = sort_cells(mesh_cells(240, CX, range(-2, 4)), li_in)
    li_open = [q for q in li_open if max(x for x, _ in q) <= CX + 0.01]       # left half, mirrored
    li_shut = [q for q in li_shut if max(x for x, _ in q) <= CX + 0.01]

    # --- lamps, badge ------------------------------------------------------------------------------
    drl = stroke(smooth_line(DRL), 0.5 / S)
    eyes = both(circ(*EYE))
    badge = mm(BADGE)

    # panel lines: a black floor plus a void above it, so the body is cut clean through
    grooves, gaps, caps = [], [], []
    for name, (line, floor, across) in LINES.items():
        for ln in ([smooth_line(line + flip(line)[1:])] if across else
                   [smooth_line(line), smooth_line(flip(line)[::-1])]):
            if line is HOOD_FENDER:          # leaves through the straight top edge
                g, c = clip_half(stroke(ln), (0, TOP), (1, TOP), (CX, TOP + 50)), []
            else:
                g, c = groove(ln, outline_px)
            grooves.append((name, floor, mm(g)))
            gaps.append((name, floor, mm(stroke(ln))))
            caps += [mm(q) for q in c]

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    def lr(pts):
        return [mm(pts), mm(flip(pts))]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        layer("Keyring tab", "black", 0, SURFACE, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, BASE_TOP, f) for f in tab_fillets],
        # painted body: 3.2, hood sides and fenders 3.0, nose 3.4, face round the grille 3.0,
        # grille lip and lower corners 3.4
        layer("Body", "body_grey", BASE_TOP, 3.2, body),
        *[layer("Hood side", "void", 3.0, 4.0, q) for q in hood_out],
        layer("Nose", "body_grey", BASE_TOP, 3.4, nose),
        layer("Lower face", "void", 3.0, 4.0, lowface),
        layer("Grille lip", "body_grey", BASE_TOP, 3.4, blade),
        *[layer("Lower corner", "body_grey", BASE_TOP, 3.4, q) for q in wedge],
        *sunk("Splitter band", 3.0, band, "dark_grey", BASE_TOP),
        # groove floors before the black areas, gaps after them
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer(f"Panel line {n}", "black", 0, z, g) for n, z, g in grooves],
        *sunk("Splitter lip", 2.6, lip),
        *sunk("Headlight L", 2.6, hl_l),
        *sunk("Headlight R", 2.6, hl_r),
        # side intakes: mesh at 2.4 with its cells as pockets down to the low fill at 1.8
        *[q for i, p in enumerate(ci) for q in sunk(f"Side intake {'LR'[i]}", 2.4, p)],
        *[layer("Side intake cell", "void", FILL, 4.0, q) for p in ci_cells for q in lr(p)],
        # lower intake: the one see-through mesh
        *sunk("Lower intake", 2.2, li),
        *[layer("Intake closed cell", "void", FILL, 4.0, q) for p in li_shut for q in lr(p)],
        *[layer("Intake opening", "void", 0, 4.0, q) for p in li_open for q in lr(p)],
        # grille: rails, posts and blades at 2.8, the top band under the lip 0.4 lower, the
        # gaps between them filled to 1.8
        *sunk("Grille", 2.8, grille),
        layer("Grille top band", "void", 2.4, 4.0, mm(g_band)),
        *[layer("Grille gap", "void", FILL, 4.0, q) for p in g_open for q in lr(p)],
        *[layer("Grille ornament", "black", 0, 2.8, q) for p in orns for q in lr(p)],
        *[layer(f"Panel line {n} (gap)", "void", z, 4.0, g) for n, z, g in gaps],
        *[layer("Light guide", "white", 2.0, 2.6, q) for q in lr(drl)],
        *[layer("Indicator", "orange", 2.0, 2.6, q) for q in lr(AMBER)],
        *sunk("Badge", 3.4 - BADGE_RECESS, badge),
        *[layer("Projector", "void", 0, 4.0, e) for e in eyes],
    ]
    colors = {"black": [0.02, 0.02, 0.02], "body_grey": [0.749, 0.749, 0.749],
              "dark_grey": [0.271, 0.271, 0.271], "white": [0.961, 0.961, 0.961],
              "orange": [0.867, 0.486, 0.059]}
    return {"name": "mg3", "colors": colors, "layers": finish(layers)}
