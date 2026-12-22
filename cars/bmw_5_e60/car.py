"""BMW 5 Series (E60) front, champagne beige, with M-colour stripes in the kidney.

Traced from the owner's straight-on studio photo (reference/bmw_5_e60_front.png, 895x1120 px).
Coordinates below are photo pixels: the silhouette from a scan of each row against the grey wall
(symmetric about x=447 px, 676 px wide at the fenders, 109 to 785, scaled to a 62.5 mm face, so a
pixel is 0.092 mm), seams from the darkest pixel per row or column on both sides of the car, folds
from the steepest brightness change, and the lamps, kidneys and intakes from brightened, zoomed
crops. The keychain runs from the hood (cut 4.4 mm above the headlights) down to the bottom of the
bumper; mirrors, wheels (the tyres show beside the lower bumper) and the windscreen are left off.

Painted parts 3.4, level with the keyring tab. Panel lines are 0.40 mm grooves: the hood line (up
the side of each headlight and off the edge, and across the nose between lamps and kidneys), the
fender-bumper seams, the bumper corner seams from the lower intake out to the side, and the tow
hook cover (left only). They go in before the parts they run into. Height steps: the hood's sides
and the strip round each headlight 3.2, outside the crease that runs from the hood's corner down
past the kidneys; the body-colour lip round the kidneys 3.6; the shaded band under the front lip
3.0; the inner side of the struts in the lower intake 3.0.

Black parts: the headlights (2.8; white brow, orange corner indicator, two white rings round a
recessed eye in each round lamp), the kidneys (frame 3.8, six double slats each 3.2 on a 2.2 floor;
three of the right-hand pairs are light blue, dark blue and red covers, 0.15 mm short of the frame
at both ends so they can be glued in), and the lower intake: slats, bar and two dividers in the
centre (four slats where the car has six finer ones), and beside it the fog lamp, two openings and
the closed panels with a bar across. The roundel is a blank round badge 0.3 mm below the hood. The
headlight washer covers and parking sensors are left off (the owner's choice on earlier cars).
Printed with a 0.2 mm nozzle: nothing thinner than 0.3 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from keychain.parts import BASE_TOP, keyring_tab_ref, layer  # noqa: E402

CX, BOT = 447.0, 822.7          # symmetry axis and lowest point (bottom of the bumper) (px)
S = 62.5 / 676.0                # mm per photo pixel (fenders 109 to 785 px)
TOP = 540.0                     # where the hood is cut off (px)
GROOVE_W = 0.40 / S             # panel-line grooves are 0.40 mm wide
MIN_W = 0.31 / S                # thinnest rib, rim, wall or gap that prints with a 0.2 nozzle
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
SMOOTH_STEP = 3.0        # px between points on a curve (0.28 mm)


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


def both(pts):
    """A left-side px polygon and its mirror image, in mm, not smoothed (small hard-edged parts)."""
    return [mm(pts), mm(flip(pts))]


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


def area(poly):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2


def ellipse(cx, cy, a, b, n=72):
    return [(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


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


def ring(poly, d):
    """A band d px wide round a closed px polygon, centred on it: (outer, inner)."""
    return tidy(offset(poly, -d / 2)), tidy(offset(poly, d / 2))


def band(y0, y1, x0=0.0, x1=2 * CX):
    return [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]


def circ(cx, cy, r, n=72):
    return ellipse(cx, cy, r, r, n)


# --- traced shapes (left side, photo px) -------------------------------------

# silhouette from the bottom centre round the left side to the top centre: the front lip's bottom
# edge, the bumper's side (inside the tyre that shows beside it), the fender and its shoulder
SIL = [(CX, 822), (378, 822), (314, 821), (266, 820), (234, 819), (202, 817.8), (188, 817.4), (180, 818.4),
       (172, 821), (165, 822.7), (155, 822.3), (145, 821), (133, 819.2), (126, 816), (123, 811.5),
       (121, 804), (119.3, 795), (117.3, 785), (115.8, 775), (114.4, 765), (112.2, 750), (110.4, 736),
       (109.3, 720), (109, 700), (109, 680), (109.3, 664), (110, 650), (111, 636), (112.8, 622),
       (114.5, 615), (117, 609.5), (121.5, 603.5), (127, 597), (132, 590.5), (136, 584.5), (139, 578),
       (142.3, 571.5), (147, 565), (152.5, 558.5), (159, 552), (165.5, 545.8), (171.5, 540), (CX, TOP)]

# hood line up the side of the lamp (darkest pixels), off the edge where it meets the silhouette
HOOD_SIDE = [(151, 602), (150.6, 596), (150.2, 590), (149.1, 584), (149, 579), (149.7, 573), (151, 568),
             (152.3, 563.5), (153, 559), (153, 550)]
# hood line across the nose: from inside the lamp to inside the kidney, and between the kidneys
HOOD_NOSE = [(240, 626.4), (248, 626.6), (256, 626.8), (272, 627.2), (288, 627.6), (304, 627.7), (312, 627.8),
             (322, 627.9)]
HOOD_MID = [(427, 626.4), (438, 626.2), (CX, 626.1), (456, 626.2), (467, 626.4)]
# fender-bumper seam: from inside the lamp out to the side
FENDER_SEAM = [(146, 650), (140, 652.7), (137, 654.1), (134, 655.7), (131, 657), (128, 657.9), (125, 658.1),
               (122, 658), (119, 657.7), (116, 657), (113, 656.3), (108, 655.4), (100, 654.4)]
# bumper corner seam: from inside the lower intake out to the side
CORNER_SEAM = [(168, 784.8), (158, 784), (150, 783.1), (142, 782.1), (134, 781), (126, 778.9), (121, 777),
               (117.5, 775.3), (112, 772.6), (106, 769.6)]
TOW = [(266.8, 719), (287, 719), (287, 739.8), (266.8, 739.8)]     # tow hook cover, left side only

# crease from the hood's corner down past the kidney (steepest change, both sides agree); the hood's
# side and the strip round the headlight, outside it, are a step lower
CREASE_HOOD = [(160, 526), (170, 534.5), (179, 542), (188, 549), (200, 558), (213, 568), (226, 579), (238, 590),
               (248, 601), (258, 612), (266, 622), (269.5, 627.2)]
CREASE_NOSE = [(269.5, 627.2), (273, 633), (280, 645), (288, 658), (296, 673), (300.5, 684), (301, 692),
               (297, 696.3), (285, 696.4), (260, 695.8), (230, 695), (200, 693.8), (170, 692.3), (150, 691),
               (138, 689.5), (132.5, 685), (132, 676), (135, 666), (140, 657)]
# outer edge of the raised body-colour lip round the kidneys
NOSE_LIP = [(306, 627.7), (304.8, 640), (307, 653), (312.5, 664), (320, 674), (330, 683), (340, 689),
            (351, 692.8), (366, 695), (388, 696.6), (412, 697.3), (CX, 697.4)]

# headlight: outer edge of the dark housing; its top is the hood's edge
HEADLIGHT = [(150, 588), (144, 588.5), (139.5, 591.5), (136.8, 596), (135.2, 601), (133.2, 606), (131.8, 611),
             (131.4, 616), (132.2, 622), (134, 628), (135.5, 634), (137, 641), (138.3, 647), (140.3, 652.5),
             (144, 658), (149, 663), (156, 667.5), (165, 671), (177, 672.8), (190, 672.8), (203, 671.4),
             (215, 670.4), (240, 670.4), (275.5, 670.6), (274, 665), (270.5, 657), (265, 647), (258, 636.5),
             (251.5, 628.5), (246, 624.2), (240, 621.2), (234, 619.1), (228, 617.4), (216, 614.6), (204, 611.8),
             (192, 608.7), (180, 605.2), (168, 601.5), (162, 599), (156, 595.8), (152, 591.8)]
# lower edge of the white brow, from its outer lobe to the inner end
BROW_LOW = [(138, 602.5), (141, 606.2), (145, 609.8), (150, 612.6), (157, 615.4), (166, 618), (180, 620.2),
            (200, 622.7), (220, 624.8), (240, 627.2)]
BROW_END = 235.5
INDICATOR = [(144, 615.2), (151, 618.2), (161, 621.6), (159.2, 627), (157.6, 633), (157, 641), (157.4, 650),
             (158.6, 657.5), (152.5, 655), (147.5, 648.5), (144.4, 640), (142.8, 630), (142.6, 621)]
# round lamps: centre, outer ring (outer, inner radius), inner ring (outer, inner radius)
EYES = [((187.5, 641.8), (24.0, 20.4), (16.9, 13.3)), ((234.6, 645.0), (19.4, 15.9), (12.4, 7.6))]

# kidney: outer edge of the black frame, dark gap line included
KIDNEY = [(315, 628.5), (320, 625.6), (328, 623), (340, 621), (355, 619.8), (375, 619), (395, 619),
          (410, 619.7), (420, 621.2), (428, 624.2), (434, 628.8), (439, 635), (442.5, 643), (444.2, 652),
          (444.1, 660), (442.4, 669), (438.7, 677), (433, 683), (425, 687.4), (415, 689.9), (400, 690.8),
          (380, 690.3), (362, 688.4), (349, 685.2), (338, 680), (328, 672), (320, 663), (314, 653),
          (311.2, 643), (311.6, 635)]
KID_FRAME = 6.5
KID_PAIRS = [331.6, 350.2, 368.8, 387.3, 405.9, 424.2]             # centre of each double slat
KID_SLAT_W = MIN_W + 0.1                    # each of the two slats, and the gap between them
M_STRIPES = [(3, "m_light_blue"), (2, "m_dark_blue"), (1, "m_red")]   # mirrored pair -> colour

# lower intake, left of the strut: the black opening with the fog lamp
SIDE = [(330, 755.8), (298, 755.4), (266, 755), (234, 754.4), (202, 754), (192, 754.1), (185, 755), (178, 757.7),
        (172, 761.7), (167, 766.9), (164, 772.3), (162.2, 778), (161.1, 783), (161.2, 787), (163, 789.3),
        (167, 790.3), (186, 792.2), (202, 794), (234, 796.6), (266, 798.4), (298, 800), (320, 800.9),
        (341.5, 801.7), (340.5, 794), (339, 787), (337, 780), (334.5, 771), (332, 763)]
FOG = (198.5, 771.3, 17.4, 13.6)            # centre, black ring radius, lens radius
SIDE_BAR = [(200, 775.0), (232, 775.4), (280, 776.6), (345, 778.2)]    # centre line of the bar
SIDE_BAR_W = 3.8
SIDE_PANEL_LOW = [(200, 788), (232, 789.2), (280, 791.6), (330, 794.6)]
SIDE_OPEN = (232.5, 280.0, 758.6)           # the two openings: x0, x1, top
# centre: between the struts
CENTRAL = [(CX, 756), (400, 756), (342, 755.9), (355.5, 802), (380, 802.4), (410, 802.8), (CX, 803)]
STRUT_FACE = [(336, 750), (336, 756), (349.5, 802), (351, 807)]        # inner edge of its bright face
CEN_BAR = (778.5, 4.2)                      # the bar: centre y, height
CEN_SLATS = [762.2, 770.3, 787.4]           # slats at the car's rows, 0.33 mm wide
CEN_SLAT_W = 3.6
CEN_LEDGE = 794.8                           # the ledge along the bottom begins here
CEN_DIV = [(413.5, 750), (418.7, 806)]
# shaded band under the front lip, and the thin lower lip under it
BAND_TOP = [(150, 826), (156, 820), (162, 815.6), (168, 812.4), (176, 810), (186, 809), (202, 809), (234, 810),
            (266, 811), (314, 812), (378, 812.8), (CX, 813)]
BAND_LOW = [(CX, 818.2), (378, 818.2), (314, 817.2), (266, 816.2), (234, 815.2), (202, 814), (188, 813.6),
            (180, 814.8), (174.5, 817.5), (171, 826)]


BODY = "body_champagne"

LINES = {                                   # name: (px line, how it ends), for tools/ends_view.py
    "hood side": (HOOD_SIDE, "edge"), "hood nose": (HOOD_NOSE, "parts"), "hood middle": (HOOD_MID, "parts"),
    "fender seam": (FENDER_SEAM, "edge"), "corner seam": (CORNER_SEAM, "edge"),
}


def c_ring(c, ro, ri, floor):
    """The part of a round ring below the line y = floor(x), as one polygon (px)."""
    def run(r):
        pts = [(c[0] + r * math.cos(math.radians(a / 2)), c[1] + r * math.sin(math.radians(a / 2)))
               for a in range(-180, 540)]            # from the top, clockwise on the page
        return [p for p in pts if p[1] >= floor(p[0])]
    return run(ro) + run(ri)[::-1]


def strip(line, d0, d1):
    """Band between a px curve moved down by d0 and by d1."""
    ln = smooth_line(line)
    return [(x, y + d0) for x, y in ln] + [(x, y + d1) for x, y in reversed(ln)]


def spec():
    outline = sym(SIL)
    outline_px = smooth_path(outline, vertex_tangents([outline]))

    # keyring tab as on the reference models, hole at 53% of the height, level with the body
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, tab_fillets = keyring_tab_ref((109.0 - CX) * S, hole_y * S, mm(outline))
    tab_top = 3.4

    # --- height steps ------------------------------------------------------------------------------
    ch, cn = smooth_line(CREASE_HOOD), smooth_line(CREASE_NOSE)
    hs = smooth_line(HOOD_SIDE)
    hood_side = ch + [(245, 627)] + [(200, 616), (170, 606)] + hs + [(140, 535)]
    lamp_strip = cn + [(150, 650), (200, 640), (245, 627.2)]
    nose_lip = [(CX, 626.1), (380, 640), (330, 627.9)] + smooth_line(NOSE_LIP)
    nose_lip = nose_lip + flip(nose_lip)[1:-1]
    band_line = smooth_line(BAND_TOP) + flip(smooth_line(BAND_TOP))[1:] + \
        flip(smooth_line(BAND_LOW)) + smooth_line(BAND_LOW)[1:]

    # --- panel lines: a black floor plus a void above it, so the body is cut clean through -----------
    grooves, caps = [], []
    for p in (HOOD_NOSE, flip(HOOD_NOSE), HOOD_MID):     # between parts
        grooves.append(mm(stroke(smooth_line(p))))
    for p in (HOOD_SIDE, FENDER_SEAM, CORNER_SEAM):      # off the side
        for q in (p, flip(p)):
            g, cs = groove(smooth_line(q), outline_px)
            assert len(cs) == 1
            grooves.append(mm(g))
            caps += [mm(c) for c in cs]
    # the fender seam's end cap runs into the keyring tab: fill the tab again outside the car's side
    (ax, ay), (bx, by) = (109.3, 664), (110, 650)
    tab_patch = clip_convex(clip_half(tab, *mm([(ax, ay), (bx, by)]), mm([(60, 657)])[0]),
                            mm(band(645, 668, 97, 130)))    # beside the car only, clear of the hole
    tow_o, tow_i = ring(rounded_at(TOW, [3.4] * 4, 6), GROOVE_W)

    def sunk(name, top, shape, color="black", z0=0):
        """A part lower than the face: the part itself and empty space above it."""
        return [layer(name, color, z0, top, shape), layer(name + " (space)", "void", top, 4.0, shape)]

    # --- headlights ---------------------------------------------------------------------------------
    hl = smooth_path(HEADLIGHT, vertex_tangents([HEADLIGHT]))
    low = smooth_line(BROW_LOW)
    brow = [p for p in tidy(offset(hl, MIN_W + 0.2)) if p[0] < BROW_END and p[1] < interp(low, p[0])]
    k = max(range(len(brow)), key=lambda i: math.dist(brow[i], brow[i - 1]))   # start at the gap
    brow = brow[k:] + brow[:k]
    under = [p for p in low if min(p_[0] for p_ in brow) + 1.2 < p[0] < BROW_END]
    under.append((BROW_END, interp(low, BROW_END)))
    brow = brow + (under if brow[-1][0] < brow[0][0] else under[::-1])
    # round the outer tip, where the two edges meet
    tip = min(under, key=lambda p: p[0])
    i = brow.index(tip)
    brow = brow[i:] + brow[:i]
    far = [j for j, p in enumerate(brow) if math.dist(p, tip) > 3.0]
    a, b = brow[far[-1]], brow[far[0]]
    brow = brow[far[0]:far[-1] + 1] + [
        ((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * tip[0] + t * t * b[0],
         (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * tip[1] + t * t * b[1]) for t in [u / 8 for u in range(1, 8)]]
    rings, eyes = [], []
    for c, outer, inner in EYES:
        rings.append((c_ring(c, *outer, lambda x: interp(low, x) + MIN_W + 0.3), None))
        rings.append((ellipse(*c, inner[0], inner[0]), ellipse(*c, inner[1], inner[1])))
        eyes.append(ellipse(*c, inner[1], inner[1]))
    indicator = smooth_path(INDICATOR, vertex_tangents([INDICATOR]))

    # --- kidneys ------------------------------------------------------------------------------------
    kid = smooth_path(KIDNEY, vertex_tangents([KIDNEY]))
    kid_in = tidy(offset(kid, KID_FRAME))
    room = tidy(offset(kid, KID_FRAME - 1.5))            # slats tuck 1.5 px under the frame
    colour = dict(M_STRIPES)
    slats, stripes = [], []                              # px, right-hand ones already mirrored
    w = KID_SLAT_W
    for i, x in enumerate(KID_PAIRS):
        pair_ = [clip_convex(room, band(600, 700, x + a, x + b)) for a, b in ((-1.5 * w, -w / 2), (w / 2, 1.5 * w))]
        slats += pair_
        if i not in colour:
            slats += [flip(q) for q in pair_]
            continue
        cover = flip(clip_convex(tidy(offset(kid, KID_FRAME + 0.15 / S)), band(600, 700, x - 1.5 * w, x + 1.5 * w)))
        mid = 2 * CX - x
        stripes.append((colour[i], cover, band(600, 700, mid - w / 2, mid + w / 2)))

    # --- lower intake -------------------------------------------------------------------------------
    side = smooth_path(SIDE, vertex_tangents([SIDE]))
    bar_px = strip(SIDE_BAR, -SIDE_BAR_W / 2, SIDE_BAR_W / 2)
    y_bar = lambda x: interp(SIDE_BAR, x)
    # the panels end 0.35 mm short of the strut
    panel_up = [(198, 750), (324.8, 750), (326.1, 755.5), (328.2, 763), (330.6, y_bar(330) - SIDE_BAR_W / 2 - MIN_W), (280, y_bar(280) - SIDE_BAR_W / 2 - MIN_W),
                (198, y_bar(198) - SIDE_BAR_W / 2 - MIN_W)]
    panel_low = [(205, y_bar(205)), (332.8, y_bar(332.8)), (335.2, 787), (335, 791), (333, 794), (329, 794.6)] + \
        SIDE_PANEL_LOW[2:0:-1] + [(205, 788)]
    x0, x1, yt = SIDE_OPEN
    opens = [[(x0, yt), (x1, yt), (x1, y_bar(x1)), (x0, y_bar(x0))],
             [(x0, y_bar(x0)), (x1, y_bar(x1)), (x1, interp(SIDE_PANEL_LOW, x1) + 0.4), (x0, interp(SIDE_PANEL_LOW, x0) + 0.4)]]
    fog_ring = clip_convex(side, circ(FOG[0], FOG[1], FOG[2]))
    central = sym(CENTRAL)
    cen_px = smooth_path(central, vertex_tangents([central]))
    cen = lambda y0, y1: clip_convex(cen_px, band(y0, y1))
    cen_rows = [cen(y - CEN_SLAT_W / 2, y + CEN_SLAT_W / 2) for y in CEN_SLATS]
    cen_bar = cen(CEN_BAR[0] - CEN_BAR[1] / 2, CEN_BAR[0] + CEN_BAR[1] / 2)
    div = stroke(CEN_DIV, 3.8)
    div = clip_convex(cen_px, div)
    # inner side of the strut: from the side opening's edge to the bright face
    strut_side = [(326, 755.7)] + [(336, 755.9), (349.5, 802.0), (339, 801.6)]

    layers = [
        layer("Backing", "black", 0, BASE_TOP, outline),
        layer("Keyring tab", "black", 0, tab_top, tab, holes=[tab_hole]),
        *[layer("Keyring tab fillet", "black", 0, tab_top, f) for f in tab_fillets],
        # painted body 3.4, the lip round the kidneys 3.6; the steps under it
        layer("Body", BODY, BASE_TOP, 3.4, outline),
        layer("Kidney lip", BODY, BASE_TOP, 3.6, mm(nose_lip)),
        *[layer("Hood side", "void", 3.2, 4.0, p) for p in both(hood_side)],
        *[layer("Headlight strip", "void", 3.2, 4.0, p) for p in both(lamp_strip)],
        layer("Lip shadow band", "void", 3.0, 4.0, mm(band_line)),
        *[layer("Strut side", "void", 3.0, 4.0, p) for p in both(strut_side)],
        # panel lines before every part they run into
        *[layer("Panel line end", "void", BASE_TOP, 4.0, c) for c in caps],
        *[layer("Panel line", "black", 0, 2.5, g) for g in grooves],
        layer("Panel line cover", "black", 0, 2.5, mm(tow_o), holes=[mm(tow_i)]),
        *[layer("Panel line (gap)", "void", 2.5, 4.0, g) for g in grooves],
        layer("Panel line cover (gap)", "void", 2.5, 4.0, mm(tow_o), holes=[mm(tow_i)]),
        layer("Keyring tab (seam end)", "black", 0, tab_top, tab_patch),
        # headlights 2.8, the eyes recessed to 2.4
        *[q for p in both(hl) for q in sunk("Headlight", 2.8, p)],
        *[layer("Headlight eye", "void", 2.3, 4.0, p) for e in eyes for p in both(e)],
        # kidneys: floor 2.2, slats 3.2, frame 3.8
        *[q for p in both(kid) for q in sunk("Kidney", 2.2, p)],
        *[layer("Kidney slat", "black", 0, 3.2, mm(s)) for s in slats],
        *[layer("Kidney frame", "black", 0, 3.8, o, holes=[h]) for o, h in zip(both(kid), both(kid_in))],
        # blank badge for the roundel, 0.3 below the hood
        *sunk("Badge", 3.1, mm(circ(CX, 603.4, 16.6, 96))),
        # lower intake, beside the struts: floor 2.2, panels 2.6 with openings to 1.6, bar and fog ring 3.0
        *[q for p in both(side) for q in sunk("Side intake", 2.2, p)],
        *[layer("Side intake panel", "black", 0, 2.6, p)
          for s in (panel_up, panel_low) for p in both(clip_convex(side, s) if s is panel_up else s)],
        *[layer("Side intake opening", "void", 1.6, 4.0, p) for o in opens for p in both(o)],
        *[layer("Side intake bar", "black", 0, 3.0, p)
          for p in both(clip_half(bar_px, (332.8, 0), (332.8, 1), (0, 0)))],
        *[layer("Fog lamp ring", "black", 0, 3.0, p) for p in both(fog_ring)],
        # centre: floor 1.8, slats 2.6, dividers 2.8, bar 3.0, ledge along the bottom 2.6
        *sunk("Central intake", 1.8, mm(cen_px)),
        *[layer("Central intake slat", "black", 0, 2.6, mm(r)) for r in cen_rows],
        layer("Central intake ledge", "black", 0, 2.6, mm(cen(CEN_LEDGE, 830))),
        *[layer("Central intake divider", "black", 0, 2.8, p) for p in both(div)],
        layer("Central intake bar", "black", 0, 3.0, mm(cen_bar)),
        # inlays
        *[layer("Fog lamp lens", "white", 2.2, 3.0, p) for p in both(circ(FOG[0], FOG[1], FOG[3]))],
        *[layer("Headlight brow", "white", 2.0, 3.0, p) for p in both(brow)],
        *[layer("Headlight ring", "white", 2.0, 3.0, p, holes=[h] if h else [])
          for o, i in rings for p, h in zip(both(o), both(i) if i else (None, None))],
        *[layer("Indicator", "orange", 2.0, 3.0, p) for p in both(indicator)],
        *[q for col, c, m in stripes for q in
          (layer("M stripe", col, 2.2, 3.2, mm(c)), layer("M stripe middle", "void", 2.8, 4.0, mm(clip_convex(c, m))))],
    ]
    colors = {"black": [0.02, 0.02, 0.02], BODY: [0.72, 0.66, 0.57],
              "white": [0.961, 0.961, 0.961], "orange": [0.867, 0.486, 0.059],
              "m_light_blue": [0.10, 0.55, 0.85], "m_dark_blue": [0.10, 0.14, 0.42], "m_red": [0.80, 0.07, 0.12]}
    fine = ("Headlight", "Fog", "Kidney", "Indicator", "Badge", "Panel line cover")
    for l in layers:                 # small and curved parts keep their shapes
        if l["name"].startswith(fine):
            l["tol"] = 0.002
    return {"name": "bmw_5_e60", "colors": colors, "layers": finish(layers)}
