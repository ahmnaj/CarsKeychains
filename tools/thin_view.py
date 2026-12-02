"""Find details too thin to print with the owner's 0.2 mm nozzle (under 0.3 mm).

Usage: python tools/thin_view.py cars/<car>/car.py|spec.json out.png [min_mm]

Paints the spec's layers into a voxel grid (0.03 mm, 0.1 mm slabs) the same way the build
does (each layer replaces what was there; a void empties it), takes the top surface, and
marks every area of one colour and height that a 0.3 mm disc cannot reach: thin ribs,
slats, rims, walls between inlays and holes, steps, and see-through slots. Thin areas are
drawn red over a height image and listed (photo px when the car.py has S/CX/BOT). The
narrow end of a taper always shows a small red tip; anything longer than a tip needs fixing.
Grooves (0.40 mm) are wider than the limit and do not show.
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

RES, DZ, ZMAX = 0.03, 0.1, 4.0


def load(path):
    path = Path(path)
    if path.suffix == ".py":
        mod_spec = importlib.util.spec_from_file_location("car", path)
        car = importlib.util.module_from_spec(mod_spec)
        mod_spec.loader.exec_module(car)
        return car.spec(), car
    return json.loads(path.read_text()), None


def main(src, out, min_mm=0.3):
    spec, car = load(src)
    min_mm = float(min_mm)
    pts = [p for l in spec["layers"] for p in l["outline"]]
    x0, x1 = min(p[0] for p in pts) - 0.5, max(p[0] for p in pts) + 0.5
    y0, y1 = min(p[1] for p in pts) - 0.5, max(p[1] for p in pts) + 0.5
    w, h = int((x1 - x0) / RES) + 1, int((y1 - y0) / RES) + 1
    nz = int(round(ZMAX / DZ))
    names = [c for c in spec["colors"]]
    vol = np.zeros((h, w, nz), np.uint8)
    pix = lambda poly: [((x - x0) / RES, (y1 - y) / RES) for x, y in poly]
    for l in spec["layers"]:
        im = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(im)
        d.polygon(pix(l["outline"]), fill=1)
        for hole in l.get("holes") or []:
            d.polygon(pix(hole), fill=0)
        m = np.asarray(im, bool)
        k0, k1 = int(round(l["z"][0] / DZ)), int(round(min(l["z"][1], ZMAX) / DZ))
        cid = 0 if l["color"] == "void" else names.index(l["color"]) + 1
        sub = vol[:, :, k0:k1]
        sub[m] = cid
    filled = vol > 0
    top = np.where(filled.any(2), nz - np.argmax(filled[:, :, ::-1], axis=2), 0)
    col = np.take_along_axis(vol, np.clip(top - 1, 0, nz - 1)[:, :, None], 2)[:, :, 0]
    inside = ndi.binary_fill_holes(top > 0)
    key = top.astype(np.int32) * 256 + col
    key[~inside] = -1
    key[inside & (top == 0)] = -2                          # see-through
    r = min_mm / 2 / RES - 0.5                         # half a cell slack for the raster
    yy, xx = np.mgrid[-int(r) - 1:int(r) + 2, -int(r) - 1:int(r) + 2]
    disc = xx * xx + yy * yy <= r * r
    thin = np.zeros_like(inside)
    for k in np.unique(key):
        if k == -1:
            continue
        m = key == k
        thin |= m & ~ndi.binary_opening(m, disc)
    labels, n = ndi.label(thin)
    found = []
    for i, sl in enumerate(ndi.find_objects(labels), 1):
        area = (labels[sl] == i).sum() * RES * RES
        size = max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) * RES
        if size < 2 * min_mm:                              # tips of tapers and corners
            continue
        k = key[labels == i][0]
        if k >= 0:                                         # merges into a neighbour one layer away?
            sl2 = tuple(slice(max(s.start - 3, 0), s.stop + 3) for s in sl)
            m = labels[sl2] == i
            ring = key[sl2][ndi.binary_dilation(m, iterations=2) & ~m]
            ring = ring[ring >= 0]
            if len(ring) and all(r % 256 == k % 256 and abs(r // 256 - k // 256) <= 1 for r in np.unique(ring)):
                thin[labels == i] = False
                continue
        cy, cx = [(s.start + s.stop) / 2 for s in sl]
        mx, my = x0 + cx * RES, y1 - cy * RES
        what = "see-through" if k == -2 else f"{names[k % 256 - 1]} at {k // 256 * DZ:.1f}"
        at = f"px ({mx / car.S + car.CX:.0f}, {car.BOT - my / car.S:.0f})" if car and hasattr(car, "S") \
            else f"mm ({mx:.2f}, {my:.2f})"
        found.append((size, f"{what:22s} {size:5.2f} mm long  {area:6.3f} mm2  {at}"))
    for _, line in sorted(found, reverse=True):
        print(line)
    print(f"{len(found)} thin areas longer than {2 * min_mm:.1f} mm")
    shade = np.where(inside, 60 + top * 170 // nz, 255).astype(np.uint8)
    img = np.stack([shade] * 3, 2)
    img[key == -2] = (140, 190, 240)
    img[thin] = (255, 0, 0)
    Image.fromarray(img).save(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
