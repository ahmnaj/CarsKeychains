"""2D shapes for car specs that trace in photo pixels, built on shapely.

Offsets, clips and unions done by shapely stay valid at sharp corners and concave outlines, where
the hand-written clip/offset helpers of the earlier car.py files need tidying up. A car works in
photo px (y down) with shapely polygons and turns them into spec layers with `Scale.layers`.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

# --- smoothing ---------------------------------------------------------------
# The traced polygons have a point every few mm, which prints as visible facets. Each edge
# is replaced by a cubic curve that still passes through every traced point, so shapes and
# the silhouette stay where they were traced. A vertex stays a sharp corner when the outline
# turns more than CORNER_DEG there, or when two polygons that share it leave it in different
# directions; everywhere else all polygons sharing an edge get exactly the same curve.
CORNER_DEG = 50.0
SMOOTH_STEP = 3.0        # px between points on a curve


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


def closed(pts):
    """Smooth shapely polygon through traced px points (corners over CORNER_DEG stay sharp)."""
    return clean(Polygon(smooth_path(pts, vertex_tangents([pts]))))


def poly(pts):
    """Straight-sided shapely polygon."""
    return clean(Polygon(pts))


THIN_PTS = 0.15             # px a traced curve may move when points are dropped


def clean(g):
    """Valid polygon with needless points dropped. This happens once, before shapes are combined:
    parts that share an edge (the silhouette above all) then share the very same points, and
    OpenCascade does not lose material between two slightly different copies of it."""
    return (g if g.is_valid else g.buffer(0)).simplify(THIN_PTS)


def pieces(g, min_area=0.0):
    """The polygons of any shapely result, specks dropped."""
    parts = [g] if isinstance(g, Polygon) else [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon)]
    return [p for p in parts if p.area > min_area]


def grow(g, d):
    """Offset by d px (negative: inwards), corners kept sharp."""
    return g.buffer(d, join_style="mitre", mitre_limit=2.5)


def grow_round(g, d):
    """Exact offset with round corners (clearance round a glued-in part)."""
    return g.buffer(d, quad_segs=16)


def opened(g, w):
    """What is left of g once everything narrower than w px is taken away."""
    return grow(grow(g, -w / 2), w / 2).intersection(g)


def stroke(pts, w, smooth=True):
    """Polyline of width w px with square ends."""
    return LineString(smooth_line(pts) if smooth else pts).buffer(w / 2, cap_style="flat", join_style="mitre")


def rounded(g, r):
    """Round the convex corners of g with radius r px."""
    return grow(g, -r).buffer(r, quad_segs=10)


def ellipse(cx, cy, a, b, n=96):
    return Polygon([(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n))
                    for i in range(n)])


def hex_cell(cx, cy, a, t, h, slope=0.0):
    """Flat-topped mesh cell: a tip to tip, t flat length, h height, sheared by slope (dy/dx)."""
    pts = [(-a / 2, 0), (-t / 2, -h / 2), (t / 2, -h / 2), (a / 2, 0), (t / 2, h / 2), (-t / 2, h / 2)]
    return Polygon([(cx + x, cy + y + slope * x) for x, y in pts])


class Scale:
    """Photo px to mm: axis cx, lowest point bot, s mm per px."""

    def __init__(self, cx, bot, s):
        self.cx, self.bot, self.s = cx, bot, s

    def mm(self, pts):
        return [[(x - self.cx) * self.s, (self.bot - y) * self.s] for x, y in pts]

    def flip(self, g):
        return affinity.scale(g, -1, 1, origin=(self.cx, 0))

    def both(self, g):
        """g and its mirror image as one shape."""
        return unary_union([g, self.flip(g)])

    def layers(self, name, color, z0, z1, g, tol=1e-6, min_area=6.0):
        """One spec layer per polygon of g."""
        return [{"name": name, "color": color, "z": [z0, z1], "tol": tol,
                 "outline": self.mm(p.exterior.coords[:-1]),
                 "holes": [self.mm(h.coords[:-1]) for h in p.interiors]} for p in pieces(g, min_area)]

    def sunk(self, name, top, g, color="black", z0=0, **kw):
        """A part lower than the face: the part itself and empty space above it."""
        return self.layers(name, color, z0, top, g, **kw) + self.layers(name + " (space)", "void", top, 4.0, g, **kw)
