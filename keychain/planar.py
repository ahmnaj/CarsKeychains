"""Build a keychain from a layer spec without 3D cuts (spec key "planar": true).

The layers' outlines are laid over each other once, in 2D, which splits the face into regions; the
layers are painted into each region in order, like geometry.build does with solids, and give it its
stack of colours. Per colour, equal slabs are extruded and fused. Every part takes its edges from the
same set of points, so neighbours fit exactly, crumbs under MIN_CELL join their neighbour, and the
finished volume must equal area times height, which catches anything OpenCascade drops.
"""
import cadquery as cq
import shapely
from shapely.geometry import Polygon
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

from .geometry import FUZZY_TRIES, VOID, simplify

GRID = 1e-4            # mm, common grid of all points
MIN_CELL = 2e-3        # mm2, smaller regions join the neighbour they share the longest edge with


def partition(spec):
    """[(polygon, {z interval index: colour})], z levels."""
    levels = sorted({z for l in spec["layers"] for z in l["z"]})
    shapes = []
    for l in spec["layers"]:
        tol = l.get("tol", 0.01)
        p = Polygon(simplify(l["outline"], tol), [simplify(h, tol) for h in l.get("holes") or []])
        shapes.append(p if p.is_valid else p.buffer(0))
    lines = shapely.unary_union([shapely.set_precision(s.boundary, GRID) for s in shapes], grid_size=GRID)
    cells = [c for c in polygonize(lines)]
    tree = STRtree(shapes)
    stacks = []
    for c in cells:
        q, stack = c.representative_point(), {}
        for i in sorted(tree.query(q, predicate="within")):
            l = spec["layers"][i]
            for k, (a, b) in enumerate(zip(levels, levels[1:])):
                if l["z"][0] <= a and b <= l["z"][1]:
                    stack[k] = l["color"]
        stacks.append({k: v for k, v in stack.items() if v != VOID})
    # crumbs take over the stack of their main neighbour, smallest first
    ctree = STRtree(cells)
    thin = lambda c: c.area < MIN_CELL or c.buffer(-0.006).is_empty
    small = {i for i, c in enumerate(cells) if thin(c)}
    for i in sorted(small, key=lambda i: cells[i].area):
        near = [(cells[i].boundary.intersection(cells[j].boundary).length, j)
                for j in ctree.query(cells[i]) if j != i and j not in small]
        if near and max(near)[0] > 0.3 * cells[i].length / 2:
            stacks[i] = stacks[max(near)[1]]
    return list(zip(cells, stacks)), levels


def _stack(solids, fuzzy):
    """Fuse slabs that only touch: in glue mode OpenCascade skips looking for crossing walls."""
    from OCP.BOPAlgo import BOPAlgo_GlueEnum
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.TopTools import TopTools_ListOfShape
    algo = BRepAlgoAPI_Fuse()
    args, tools = TopTools_ListOfShape(), TopTools_ListOfShape()
    args.Append(solids[0].wrapped)
    for t in solids[1:]:
        tools.Append(t.wrapped)
    algo.SetArguments(args)
    algo.SetTools(tools)
    algo.SetFuzzyValue(fuzzy)
    algo.SetGlue(BOPAlgo_GlueEnum.BOPAlgo_GlueShift)
    algo.SetRunParallel(True)
    algo.Build()
    if not algo.IsDone():
        raise RuntimeError("fuse failed")
    return cq.Shape.cast(algo.Shape())


def build(spec):
    """Return {color_name: cq.Shape} with non-overlapping bodies."""
    cells, levels = partition(spec)
    bodies = {}
    for color in spec["colors"]:
        slabs = []                                        # [z0, z1, region, ids of its cells]
        for k, (a, b) in enumerate(zip(levels, levels[1:])):
            ids = frozenset(i for i, (_, s) in enumerate(cells) if s.get(k) == color)
            if slabs and slabs[-1][3] == ids and slabs[-1][1] == a:
                slabs[-1][1] = b
            elif ids:
                slabs.append([a, b, unary_union([cells[i][0] for i in ids]), ids])
        volume, solids = 0.0, []
        for a, b, region, _ in slabs:
            volume += region.area * (b - a)
            for p in getattr(region, "geoms", [region]):
                wire = lambda ring: cq.Wire.makePolygon([cq.Vector(x, y, a) for x, y in ring.coords[:-1]], close=True)
                face = cq.Face.makeFromWires(wire(p.exterior), [wire(h) for h in p.interiors])
                solids.append(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, b - a)))
        if not solids:
            continue
        tried = []
        for fuzzy in FUZZY_TRIES:
            try:
                body = solids[0] if len(solids) == 1 else _stack(solids, fuzzy)
                body = body.clean()
            except Exception as e:                       # noqa: BLE001 - OpenCascade raises many types
                tried.append(f"fuzzy={fuzzy}: {e}")
                continue
            if abs(body.Volume() - volume) < 1e-3 * volume and all(s.isValid() for s in body.Solids()):
                bodies[color] = body
                break
            tried.append(f"fuzzy={fuzzy}: {body.Volume():.2f} mm3 instead of {volume:.2f}, valid {body.isValid()}")
        else:
            raise RuntimeError(f"could not build {color}:\n  " + "\n  ".join(tried))
    return bodies
