"""Shaded relief of a built car, close to how the slicer shows the top surface.

Usage: python tools/relief.py cars/<car>/out out.png [x0 y0 x1 y1 [res]]   (mm box, mm per px)

Rasterizes the top faces of every colour's STL into a height map, lights it from the upper left,
and colours each part by its filament; black is drawn in greys by height (darker = lower; see-through
holes show the blue background), so steps inside grilles and engraved textures show as they will print.
"""
import glob
import struct
import sys

from pathlib import Path

import numpy as np
from PIL import Image

out_dir, png = sys.argv[1], sys.argv[2]


def load(f):
    data = open(f, 'rb').read()
    if data[:5] == b'solid' and b'facet' in data[:300]:
        v = [list(map(float, l.split()[1:4])) for l in data.decode().splitlines() if l.strip().startswith('vertex')]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack('<I', data[80:84])[0]
    a = np.frombuffer(data[84:84+n*50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return a['v'].reshape(-1, 3, 3).astype(float)


files = sorted(glob.glob(out_dir + '/*.stl'))
box = [float(v) for v in sys.argv[3:7]] if len(sys.argv) >= 7 else None
res = float(sys.argv[7]) if len(sys.argv) >= 8 else 0.025
x0, y0, x1, y1 = box if box else (-40.0, -1.0, 33.0, 33.0)
W, H = int((x1-x0)/res), int((y1-y0)/res)
Z = np.full((H, W), -1.0); C = np.zeros((H, W), int)
cols = {'black': (40, 40, 40), 'white': (235, 235, 235), 'body_white': (235, 235, 235),
        'silver': (160, 160, 170), 'chrome': (200, 200, 210), 'grey': (150, 150, 150),
        'dark_grey': (80, 80, 80), 'purple': (140, 90, 180), 'orange': (220, 120, 20),
        'gold': (225, 210, 50), 'copper': (190, 110, 70), 'blue': (60, 90, 170), 'red': (190, 40, 40)}
names = []
for ci, f in enumerate(files):
    car = Path(out_dir).resolve().parent.name
    name = Path(f).stem[len(car) + 1:]
    names.append(name)
    T = load(f)
    # keep triangles facing up and inside the box
    n = np.cross(T[:,1]-T[:,0], T[:,2]-T[:,0])
    T = T[n[:,2] > 1e-9]
    for t in T:
        xs = (t[:,0]-x0)/res; ys = (y1-t[:,1])/res
        a, b = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), W-1))
        c, d = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), H-1))
        if a > b or c > d: continue
        gx, gy = np.meshgrid(np.arange(a, b+1)+0.5, np.arange(c, d+1)+0.5)
        (ax, bx, cx), (ay, by, cy) = xs, ys
        den = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy)
        if abs(den) < 1e-12: continue
        l1 = ((by-cy)*(gx-cx) + (cx-bx)*(gy-cy))/den
        l2 = ((cy-ay)*(gx-cx) + (ax-cx)*(gy-cy))/den
        l3 = 1-l1-l2
        m = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not m.any(): continue
        z = l1*t[0,2] + l2*t[1,2] + l3*t[2,2]
        sub = Z[c:d+1, a:b+1]; csub = C[c:d+1, a:b+1]
        upd = m & (z > sub)
        sub[upd] = z[upd]; csub[upd] = ci
# hillshade
gy, gx = np.gradient(np.where(Z < 0, 0, Z), res)
nz = 1/np.sqrt(gx**2+gy**2+1)
L = np.array([-1, 1, 1.2]); L = L/np.linalg.norm(L)
shade = np.clip((-gx*L[0] + gy*L[1] + L[2])*nz, 0, 1)
# also darken by height a little so steps show
rgb = np.zeros((H, W, 3))
for ci, name in enumerate(names):
    m = C == ci
    rgb[m] = np.array(cols.get(name, next((v for k, v in cols.items() if k in name), (190, 175, 150))))
hb = 0.55 + 0.45*shade
mb = (C == names.index('black')) if 'black' in names else np.zeros_like(Z, bool)
rgb[mb] = (np.clip(30 + (Z[mb]-1.5)*95, 0, 255))[:, None] * np.array([1, 1, 1.1])
rgb[mb & (Z < 0.5)] = (90, 60, 60)
img = (rgb*hb[..., None]).clip(0, 255)
img[Z < 0] = (120, 150, 200)
Image.fromarray(img.astype(np.uint8)).save(png)
print(names, W, H)
