"""Range Rover Velar (R-Dynamic) front, body red.

Photo: reference/range_rover_velar_front.jpg (1790x2240 px, straight on, studio light). Coordinates
below are photo pixels of the left half (the car's right side); the right half is its mirror image.
Edges were read per row and column on both sides of the car (red minus green for the paint, brightness
for the chrome and lamps); the sides agree to about a pixel round the axis x = 894.75. The car is
1353 px wide (218 to 1571), scaled to a 62.5 mm face, so a pixel is 0.046 mm. The keychain runs from
the hood (cut 1.9 mm above the headlights) to the bottom of the skid plate; mirrors, wheels (the tyres
show beside the lower bumper) and windscreen are left off.

Construction (house style): black backing 1.5 and keyring tab 3.4, red body 3.4.
- The hood is a separate piece: headlights and grille part it from the bumper from side to side. Above
  the fold over its nose it is a 0.2 step lower.
- Grooves 0.40 mm (black floor 2.5): the bumper line between the fog lamp units, and the fender
  seams from the headlights out to the side.
- Headlights: black glass 2.8 (trim panel along the bottom 3.0) with a recessed chamber 2.4, two
  silver LED modules and the white light guides (the L, the ring, and the short bar beside the grille).
- Grille: black floor 2.0, silver bars 3.2, silver surround 3.6, black frame 3.2. The bars are 0.31 mm
  wide (0.25 on the car) and moved up to 0.04 mm so the narrow slots between them stay 0.3 mm open.
  Blank oval badge 2.9 on the right-hand side, where the car has it.
- Fog lamp units 3.0 with a recess and white lamps; side intakes with a mesh and two copper blades.
  The blades are the fifth colour: each sits in a pocket down to 2.4 with 0.16 mm clearance all round.
- Lower intake: the car's mesh drawn 2.1 times larger (its real webs are 0.1 mm), whole cells
  see-through, cells cut by the frame closed; the radar cover is an oval on the right-hand side only.
- Lower valance, bar and skid plate: black in steps from 2.6 to 3.4.
Built with the planar builder (keychain/planar.py). Left off: the RANGE ROVER lettering (strokes 0.23 mm), washer covers and parking sensors.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shapely.geometry import LineString, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from keychain.parts import BASE_TOP, keyring_tab_ref  # noqa: E402
from keychain.shapes import (Scale, closed, ellipse, grow, grow_round, hex_cell, opened, pieces,  # noqa: E402
                             poly, rounded, smooth_line, stroke)

CX, BOT = 894.75, 1659.0        # symmetry axis and lowest point (px)
S = 62.5 / 1353.0               # mm per photo pixel
TOP = 990.0                     # where the hood is cut off (px)
GROOVE_W = 0.40 / S
MIN_W = 0.31 / S                # thinnest rib, wall or gap (6.7 px)
CLEAR = 0.16 / S                # clearance round the glued-in blades
CAP_IN = 0.6                    # groove end caps reach this far (px) inside the silhouette
BODY = "body_red"
PX = Scale(CX, BOT, S)
FAR = 2 * CX

# --- outline -----------------------------------------------------------------
# from the bottom centre round the left side to the top centre
SIL = [(CX, 1640), (800, 1640), (700, 1640), (620, 1640.2), (566, 1640.5), (559, 1644), (550, 1647.6), (535, 1648.6),
       (490, 1648.6), (479, 1649), (472, 1651.8), (464, 1656), (454, 1658.4), (440, 1659), (400, 1659), (360, 1658.6),
       (346, 1657.6), (335, 1655), (326, 1650), (319, 1642), (313, 1631), (308, 1621), (303.5, 1612), (301, 1604.5),
       (290, 1601.6), (270, 1596.6), (256, 1591.5), (248, 1586.2), (243.8, 1580), (241.3, 1570), (238.6, 1556),
       (235.6, 1542), (233.4, 1530), (231.3, 1515), (229.4, 1498), (227.5, 1480), (226, 1462), (224.8, 1443),
       (223.7, 1420), (222.5, 1395), (221.2, 1370), (220, 1345), (219, 1315), (218.3, 1280), (218, 1240), (218.2, 1200),
       (219, 1178), (220.6, 1160), (222.8, 1147), (226, 1135), (232, 1123), (240.5, 1110.5), (249, 1098), (257, 1085),
       (264, 1072.5), (270, 1061), (275, 1050), (280.5, 1040), (286, 1031), (292.5, 1020), (297, 1010), (301.5, 1000),
       (306, TOP), (CX, TOP)]

# --- hood, headlight and grille ------------------------------------------------
HOOD_EDGE = [(283.5, 1028), (286.5, 1034), (289.5, 1040), (293.5, 1045), (298, 1048.8), (306, 1053.4), (314, 1056.6),
             (322, 1059), (330, 1061), (340, 1063.3), (380, 1071), (420, 1077), (460, 1082.5), (500, 1086.1),
             (540, 1089.4), (580, 1091.2), (620, 1092.5), (660, 1093.6), (700, 1094.2), (740, 1094.9), (820, 1095.6),
             (CX, 1095.8)]
HOOD_FOLD = [(270, 1011), (310, 1011.5), (340, 1012.8), (370, 1015.6), (405, 1020), (440, 1024.8), (475, 1029.8),
             (510, 1034.4), (545, 1037), (580, 1038.8), (615, 1039.8), (650, 1040.3), (720, 1041.2), (800, 1041.5),
             (CX, 1041.8)]
FACE_LOW = [(CX, 1273.2), (848, 1273.1), (800, 1272.5), (752, 1271.5), (716, 1270.7), (680, 1269.4), (644, 1268),
            (608, 1266.2), (584, 1264.8), (572, 1263.5), (560, 1261.2), (548, 1256.7), (542, 1253.1), (536, 1248.5),
            (529, 1240.4), (524, 1233), (520.4, 1226.5), (517, 1219.5), (514, 1211.5), (511.4, 1203.5), (508.2, 1194.7),
            (472, 1189.5), (436, 1183.6), (400, 1177.5), (376, 1173.4), (352, 1168.7), (328, 1163.9), (304, 1158.6),
            (292, 1155.1), (280.5, 1151), (273, 1146), (268.6, 1139), (266.6, 1130), (266.3, 1118), (267, 1100),
            (268.3, 1080), (270, 1061), (262, 1046), (270, 1025)]
# seam between the headlight and the grille's frame
LAMP_SEAM = [(476, 1070), (479.4, 1085), (481.8, 1096), (485.5, 1111), (489, 1123.4), (493.4, 1128.7), (502, 1131.6),
             (508.6, 1136.4), (513.4, 1147.5), (518, 1160), (520.8, 1169), (519.8, 1175), (515, 1178.6), (506, 1179.8),
             (508.4, 1195), (511, 1203)]
LAMP_TRIM = [(258, 1118.5), (268, 1121.5), (285, 1130), (300, 1136.6), (340, 1146), (400, 1158.2), (411, 1163.6),
             (440, 1169.2), (500, 1178.4), (507, 1179.8)]             # upper edge of the panel under the glass
GUIDE_MAIN = [(291, 1060.6), (290, 1080), (290, 1100), (291.6, 1110), (295.2, 1118), (302, 1125), (313, 1129),
              (340, 1134.8), (370, 1141.2), (396.5, 1146.8), (392, 1136.2), (370, 1131.7), (345, 1126.7),
              (323, 1121.7), (312, 1117.6), (305.2, 1111), (302, 1101), (301, 1085), (301, 1062.7)]
GUIDE_RING = [(402.6, 1122.5), (500, 1136.8), (513.8, 1169.6), (412, 1155.2)]
RING_HOLE = [(412.6, 1131.4), (492.6, 1143.2), (500.2, 1160.6), (418.6, 1148.2)]
GUIDE_BAR = [(463.6, 1090.8), (473.8, 1091.9), (482.6, 1125.6), (472.2, 1123.4)]
CHAMBER = [(296, 1072), (301, 1062.7), (330, 1068.4), (380, 1078.4), (420, 1084.4), (463.6, 1090.8), (472.2, 1123.4),
           (471, 1132.5), (402.6, 1122.5), (396, 1121.5), (391.5, 1136), (390, 1139), (345, 1130), (312, 1122),
           (299, 1117), (296, 1100)]
MODULES = [[(314.6, 1076), (380.6, 1086), (384.4, 1100), (328, 1098.4), (319.8, 1094)],
           [(391.4, 1088.2), (457.8, 1097.4), (453.6, 1111.6), (404, 1108), (396, 1102.6)]]

CHROME_OUT = [(508.6, 1080), (511, 1094), (513.7, 1108), (517.6, 1124), (522, 1140), (526.4, 1156), (530.9, 1172),
              (535.6, 1188), (541, 1204), (547.4, 1220), (552, 1228.4), (558.8, 1236.8), (567, 1243.4), (577, 1247.6),
              (590, 1249.8), (620, 1251.8), (660, 1253.4), (700, 1254.7), (740, 1255.7), (800, 1256.7), (850, 1257.1),
              (CX, 1257.2)]
CHROME_IN = [(CX, 1248.3), (820, 1247.8), (780, 1247.2), (740, 1246.2), (700, 1245), (660, 1243.2), (620, 1241),
             (600, 1239.3), (590, 1238), (582, 1236), (575, 1232.4), (569.4, 1227.8), (563.2, 1220), (555.8, 1204),
             (550.3, 1188), (545.2, 1172), (540.4, 1156), (535.8, 1140), (531.5, 1124), (527.2, 1108), (524.6, 1094),
             (522, 1080)]
# grille bars: y of each flat, outwards from the middle of the car (every flat is one pitch wide);
# neighbouring bars run close together at every second flat and wide apart between them
BARS = [[1103.5, 1112, 1103, 1111, 1102, 1110, 1100, 1106],
        [1133, 1124, 1132.6, 1123, 1131.6, 1121.6, 1129, 1118],
        [1145, 1154, 1145, 1153, 1144, 1151.4, 1140.6, 1148],
        [1174.5, 1165, 1174, 1165, 1173, 1163, 1169.6, 1159.6],
        [1186, 1195, 1186, 1194.4, 1185, 1192, 1181, 1187.6],
        [1216.6, 1207.6, 1216, 1206.6, 1214.6, 1204.8, 1210, 1200],
        [1228, 1236.4, 1227.6, 1235.4, 1225.6, 1231, 1222, 1228]]
BADGE = (1138.5, 1177.9, 32.0, 16.1)                   # right side only

# --- bumper --------------------------------------------------------------------
# its first 3 mm run up to 0.15 mm low, so its upper edge carries on from the fog lamp unit's
BUMPER_LINE = [(518, 1376.4), (530, 1377), (560, 1377), (590, 1376.9), (620, 1376.8), (650, 1376.9), (680, 1377.3),
               (710, 1378), (770, 1378.6), (830, 1379), (CX, 1379.2)]
FENDER_SEAM = [(274, 1111.5), (265, 1120.4), (256, 1130), (248.2, 1140), (239.3, 1150), (231.2, 1160), (223, 1170), (214, 1181)]
FOG = [(276.8, 1391), (278, 1384), (281, 1375), (285.6, 1366.8), (290.4, 1361.2), (296.6, 1357.3), (306, 1355),
       (316, 1354.8), (336, 1356.7), (366, 1359.8), (396, 1363), (426, 1365.5), (456, 1368), (496, 1370.4),
       (528.4, 1372.6), (525.6, 1377.5), (520, 1384.6), (512, 1393.9), (504, 1401.2), (496, 1405.9), (488, 1408.6),
       (480, 1409.8), (464, 1410.8), (440, 1410.8), (420, 1409.6), (391, 1406), (350, 1400.6), (310, 1395)]
FOG_RECESS = [(301, 1384), (303, 1375.5), (307.6, 1369), (314, 1366.4), (324, 1366.6), (360, 1370), (400, 1374),
              (440, 1377.6), (481, 1380.4), (476.6, 1388), (469.6, 1395), (460, 1399.4), (446, 1400.2), (410, 1398),
              (370, 1394.2), (330, 1389.8), (301.6, 1386.8)]
FOG_LAMPS = [[(325, 1355), (403.4, 1355), (402.6, 1382.6), (331, 1376)], [(411, 1355), (427, 1355), (426, 1387.4), (410.6, 1386.2)]]

SIDE = [(276.4, 1388), (275.4, 1393), (273.4, 1401), (271.3, 1409), (269.5, 1417), (267.9, 1425), (266.7, 1433),
        (265.5, 1441), (264.3, 1449), (263.2, 1457), (262.3, 1465), (261.2, 1473), (260.6, 1485), (261, 1497),
        (262.8, 1505), (266, 1513.4), (271.6, 1520.6), (280, 1526.6), (290, 1530.4), (305, 1534), (330, 1538.8),
        (360, 1544), (392, 1549)]                      # outer edge of the side intake, down to its foot
SIDE_RIGHT = [(362, 1531), (369, 1508), (377, 1482), (387, 1458), (396, 1432), (405.4, 1402)]
SIDE_MESH = [(276, 1385), (391.6, 1400), (391, 1405), (383, 1427), (373.4, 1455), (365, 1480), (357, 1506),
             (351, 1517.4), (344.4, 1522.4), (335, 1523.4), (318, 1522), (300, 1519.8), (285, 1515), (276.4, 1508),
             (271.4, 1499)]
# mesh in the side intake: first cell (x, y), slope and number of rows of each opening
SIDE_ROWS = [(299, 1405.2, 0.125, 2), (292, 1457.6, 0.125, 2), (305, 1505.4, 0.13, 1)]
BARS_SIDE = [[(262, 1423.5), (300, 1428.4), (345, 1435.5), (383, 1441.5), (374, 1458.5), (350, 1454.8), (300, 1447.4),
              (258, 1441)],
             [(256, 1475), (291, 1480), (340, 1487.6), (366, 1491.4), (359, 1508.6), (330, 1505), (300, 1500.4),
              (256, 1493.4)]]
BLADES = [[(299, 1427.8), (345, 1435.4), (395, 1442.8), (434.6, 1447.6), (430.4, 1457.4), (395, 1454.2), (366, 1450.8),
           (352, 1446.8), (306, 1437.4)],
          [(291, 1479.8), (340, 1487.4), (380, 1493.4), (409.4, 1497.4), (404, 1507), (372, 1503.8), (350, 1501),
           (337, 1497), (298, 1489.4)]]
STRIP = [(200, 1456), (225.6, 1463.4), (235, 1467.6), (248, 1471.4), (268, 1476), (268, 1493.6), (255, 1491.8),
         (240, 1488), (227.6, 1482), (200, 1470)]

LOW_OPEN = [(CX, 1454.2), (820, 1454.1), (760, 1453.8), (700, 1453.4), (640, 1453), (595, 1452.6), (565, 1452.6),
            (550, 1453), (535, 1453.8), (520, 1456.2), (505, 1461.5), (496.8, 1466.2), (487.8, 1474), (481, 1482),
            (475.4, 1490), (469.8, 1498), (464.4, 1506), (459.3, 1514), (454.4, 1522), (449.5, 1530), (444.7, 1538),
            (440, 1546), (435.4, 1554), (430.2, 1562), (427.4, 1567), (423, 1577), (418, 1588), (431, 1598),
            (445, 1609), (456, 1603.6), (470, 1597), (485, 1593.6), (500, 1592.6), (CX, 1592.8)]
MESH_LOW = [(436, 1577.4), (480, 1579.6), (540, 1583), (600, 1584.8), (700, 1585.6), (CX, 1585.6)]
VALANCE_TOP = [(200, 1520), (226, 1535.4), (236, 1541.6), (243, 1545.4), (252, 1548.4), (272, 1552.4), (284, 1554.2),
               (308, 1557.3), (332, 1560), (356, 1562), (380, 1564), (404, 1565.5), (429.5, 1566.4)]
SPEAR = [(327, 1590), (345, 1587.8), (418, 1587.6), (431, 1598), (445, 1609), (424, 1607.4), (403, 1605), (370, 1601),
         (345, 1596.4)]                                # dark hollow in the valance's corner
BAR_LOW = [(CX, 1620.4), (700, 1620.4), (520, 1620.4), (490, 1620), (478, 1617), (470.4, 1610.8), (467.4, 1603.6),
           (469.6, 1597.2)]
SKID = [(290, 1609), (304, 1612.4), (340, 1615.6), (370, 1620), (400, 1625.6), (440, 1632), (480, 1635.6), (530, 1637.8),
        (572, 1640.6), (572, 1670), (290, 1670)]
VALANCE_SEAM = [(404.6, 1602), (402.8, 1609), (404, 1616), (409, 1626), (411, 1630)]
RADAR = (1217.5, 1504.5, 48.6, 25.0)                   # right side only

LINES = {                                              # for tools/ends_view.py
    "fender seam": (FENDER_SEAM, "edge"), "bumper line": (BUMPER_LINE, "parts"),
}


def half(path):
    """Left half given as a path between two points on the axis -> the whole symmetric shape."""
    pts = smooth_line(path)
    return poly(pts + [(FAR - x, y) for x, y in reversed(pts) if abs(x - CX) > 0.01])


def grille_bars():
    """The seven silver bars, each a line of flats joined by slanted steps, full width (px lines)."""
    out = []
    for i, flats in enumerate(BARS):
        pitch, right = 50.1 - 0.32 * i, []
        for k, y in enumerate(flats):
            near = 1 if (i + k) % 2 else -1             # next bar close below (1) or close above (-1)
            if 0 <= i + near < len(BARS):               # the slot between them stays 0.3 mm open
                y -= near * max(0.0, 2 * MIN_W + 0.3 - abs(BARS[i + near][k] - y)) / 2
            if i == 0 and near < 0:                     # keep the slot under the hood 0.3 mm open
                y = max(y, LineString(HOOD_EDGE).intersection(
                    LineString([(CX - k * pitch, 0), (CX - k * pitch, 2000)])).y + 1.5 * MIN_W)
            c = CX - k * pitch
            right += [(c + pitch / 2 - 6.4, y), (c - pitch / 2 + 6.4, y)]
        left = [p for p in right if p[0] < CX]
        out.append(left[::-1] + [(FAR - x, y) for x, y in left])
    return out


def mesh(region, cells, whole=0.85, least=0.33):
    """Cut a mesh region into cells: (open cells, closed cells cut by the edge, strips along the
    edge too thin to print, which become part of the frame)."""
    through, closed_ = [], []
    for c in cells:
        for p in pieces(opened(c.intersection(region), MIN_W)):
            if p.area >= whole * c.area:
                through.append(p)
            elif p.area >= least * c.area:
                closed_.append(p)
    cut = unary_union(through + closed_)
    left = region.difference(cut)
    thin = [p for p in pieces(left.difference(opened(left, MIN_W - 0.3).buffer(0.2)), 1.5)
            if p.distance(region.exterior) < 0.5]
    return unary_union(through), unary_union(closed_), unary_union([p.buffer(0.4) for p in thin])


def spec():
    outline = half(SIL)
    o = lambda g: g.intersection(outline)              # black floors stop at the silhouette
    both, L, sunk = PX.both, PX.layers, PX.sunk
    out_mm = PX.mm(outline.exterior.coords[:-1])

    # keyring tab as on the reference models, hole at 53% of the height, level with the body
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, fillets = keyring_tab_ref((218.0 - CX) * S, hole_y * S, out_mm)
    black = lambda name, z1, pts, holes=(): {"name": name, "color": "black", "z": [0, z1], "outline": pts,
                                             "holes": list(holes), "tol": 0.004}
    to_px = lambda pts: poly([(x / S + CX, BOT - y / S) for x, y in pts])
    tab_px = unary_union([to_px(tab)] + [to_px(f) for f in fillets])

    # --- panel lines ---------------------------------------------------------------------------------
    line = both(stroke(BUMPER_LINE[:-1] + [(CX + 1, 1379.2)], GROOVE_W))
    seams = both(stroke(FENDER_SEAM, GROOVE_W))
    caps = seams.difference(outline.buffer(-CAP_IN))
    notch = caps.intersection(tab_px).difference(outline)

    # --- hood, headlights, grille -----------------------------------------------------------------------
    hood_top = half([(CX, 960), (250, 960)] + HOOD_FOLD)
    face = both(poly(smooth_line(HOOD_EDGE) + smooth_line(FACE_LOW)))
    seam = smooth_line(LAMP_SEAM)
    lamp = face.intersection(poly([(200, 1000)] + seam + [(511, 1300), (200, 1300)]))
    trim = lamp.intersection(poly(smooth_line(LAMP_TRIM) + [(507, 1300), (200, 1300), (200, 1118)]))
    below = poly([(200, 1036)] + [(x, y + 7.4) for x, y in smooth_line(HOOD_EDGE)] + [(CX, 1400), (200, 1400)])
    below = both(below)                                # everything more than 0.34 mm under the hood's edge
    chrome_out = half(CHROME_OUT)
    chrome_in = half(CHROME_IN)
    frame = face.difference(both(lamp)).difference(chrome_out).intersection(below)
    chrome = chrome_out.difference(chrome_in).intersection(below)
    opening = face.intersection(grow(chrome_in, 1.5)).intersection(below.union(box(526, 1080, FAR - 526, 1200)))
    badge = ellipse(*BADGE)
    bars = []
    for i, ln in enumerate(grille_bars()):
        if i in (3, 4):                                 # these two run flat into the badge
            ln = [(x, y) for x, y in ln if not 1110 < x < 1167]
        bars.append(LineString(ln).buffer(MIN_W / 2, cap_style="flat", join_style="mitre"))
    bars = unary_union(bars).intersection(opening)

    main_guide = closed(GUIDE_MAIN)
    ring_out = rounded(poly(GUIDE_RING), 6.0)
    ring = ring_out.difference(rounded(poly(RING_HOLE), 2.0))
    chamber = poly(CHAMBER).union(ring_out.buffer(-2)).difference(ring_out)
    chamber = unary_union([p for p in pieces(chamber.difference(main_guide)) if p.area > 60])
    modules = unary_union([rounded(poly(m), 2.0) for m in MODULES])
    guides = unary_union([main_guide, ring, rounded(poly(GUIDE_BAR), 1.0)])

    # --- fog lamps and side intakes ------------------------------------------------------------------------
    fog = closed(FOG)
    recess = closed(FOG_RECESS)
    fog_lamps = rounded(unary_union([poly(p) for p in FOG_LAMPS]).intersection(recess), 1.5)
    side_mesh = closed(SIDE_MESH).difference(fog)
    channel = poly(smooth_line(SIDE) + SIDE_RIGHT + [(300, 1380)]).difference(fog)
    dark = unary_union([side_mesh, channel.intersection(box(250, 1380, 285, 1493))])
    side_bars = unary_union([poly(b) for b in BARS_SIDE]).intersection(channel)
    blades = [rounded(poly(b), 1.2) for b in BLADES]
    pockets = [grow_round(b, CLEAR) for b in blades]
    under = [unary_union([p, poly([(x, y + 3.4) for x, y in p.exterior.coords[:-1]])]) for p in pockets]
    side_bars = opened(side_bars.difference(unary_union(under)), MIN_W)
    side_room = side_mesh.difference(side_bars.buffer(0.5)).difference(unary_union(under))
    P, R, cells = 42.0, 22.4, []
    for x0, y0, slope, rows in SIDE_ROWS:               # rows run along the edge above them
        cells += [hex_cell(x0 + P / 2 * i, y0 + R / 2 * j + slope * P / 2 * i, 28, 8, 9, slope)
                  for j in range(rows) for i in range(8) if (i + j) % 2 == 0]
    side_cells = []
    for room in pieces(side_room, 60):
        a, b, _ = mesh(room, cells, least=0.5)
        side_cells += [a, b]
    side_cells = unary_union(side_cells)
    strip = o(poly(smooth_line(STRIP[:5]) + smooth_line(STRIP[5:])))

    # --- lower intake and valance --------------------------------------------------------------------------
    low = half(LOW_OPEN)
    radar = ellipse(*RADAR)
    net = grow(low, -7.0).intersection(half([(CX, 1400), (380, 1400)] + MESH_LOW)).difference(radar)
    P, R = 56.0, 28.0
    cells = [hex_cell(CX + P / 2 * i, 1466.5 + R / 2 * j, 36, 12, 14)
             for i in range(-18, 19) for j in range(-1, 11) if (i + j) % 2 == 0]
    through, closed_cells, thin = mesh(net, cells)
    vt = smooth_line(VALANCE_TOP)
    valance = half([(CX, 1592.7), (429.5, 1592.7)] + vt[::-1] + [(200, 1700), (CX, 1700)]).difference(low).union(
        half([(CX, 1592), (445, 1609), (445, 1700), (CX, 1700)]).difference(low))
    lower = o(valance.union(low))
    bar = half([(CX, 1592.7), (500, 1592.6), (485, 1593.6), (470, 1597)] + smooth_line(BAR_LOW)[::-1][1:])
    band = o(half([(CX, 1612), (488, 1612), (476, 1616), (474, 1632), (490, 1636.6), (530, 1639), (560, 1650), (CX, 1650)]))
    band = band.difference(bar)
    skid = o(both(closed(SKID)))
    spear = both(closed(SPEAR).union(poly([(410, 1588.5), (418, 1587.6), (445, 1609), (420, 1606)])).difference(low))
    vseam = both(stroke(VALANCE_SEAM, GROOVE_W))

    layers = [
        # the mesh's open cells are holes in the backing and the bumper: far quicker than cutting each
        *L("Backing", "black", 0, BASE_TOP, outline.difference(through)),
        black("Keyring tab", 3.4, tab, [tab_hole]),
        *[black("Keyring tab fillet", 3.4, f) for f in fillets],
        *L("Body", BODY, BASE_TOP, 3.4, outline.difference(low.buffer(-1.0))),
        *L("Hood above the fold", "void", 3.2, 4.0, hood_top),
        # panel lines, before every part they run into
        *L("Panel line end", "void", BASE_TOP, 4.0, caps),
        *L("Panel line", "black", 0, 2.5, unary_union([line, o(seams)])),
        *L("Panel line (gap)", "void", 2.5, 4.0, unary_union([line, seams])),
        *L("Keyring tab (seam end)", "black", 0, 3.4, notch, min_area=0.5),
        # headlights and grille
        *L("Face", "black", 0, 2.0, o(face)),
        *L("Face (space)", "void", 2.0, 4.0, face),
        *L("Headlight glass", "black", 0, 2.8, o(both(lamp))),
        *L("Headlight trim", "black", 0, 3.0, o(both(trim))),
        *L("Headlight chamber", "void", 2.4, 4.0, both(chamber)),
        *L("Grille frame", "black", 0, 3.2, frame),
        # fog lamps, side intakes and the strip out to the wheel arch
        *L("Side intake channel", "void", 3.0, 4.0, both(channel)),
        *sunk("Side strip", 3.0, both(strip)),
        *sunk("Side intake", 2.4, both(dark)),
        *L("Side intake cell", "void", 1.6, 4.0, both(side_cells)),
        *sunk("Fog lamp unit", 3.0, both(fog)),
        *L("Fog lamp recess", "void", 2.4, 4.0, both(recess)),
        *L("Side intake bar", "black", 0, 3.2, both(side_bars)),
        *sunk("Blade pocket", 2.4, both(unary_union(under))),
        # lower intake, valance, bar and skid plate
        *L("Lower bumper", "black", 0, 3.0, lower.difference(through)),
        *L("Lower bumper (space)", "void", 3.0, 4.0, valance.union(low)),
        *L("Lower intake frame (space)", "void", 2.8, 4.0, low),
        *L("Lower intake mesh (space)", "void", 2.2, 4.0, net.difference(thin).difference(through)),
        *L("Lower intake closed cell", "void", 1.5, 4.0, closed_cells),
        *L("Valance hollow", "void", 2.6, 4.0, spear),
        *L("Valance seam", "void", 2.6, 4.0, vseam),
        *L("Skid plate", "void", 2.6, 4.0, skid),
        *L("Under the bar", "void", 2.8, 4.0, band),
        *L("Bumper bar", "black", 0, 3.4, bar),
        # inlays
        *L("Grille bar", "silver", BASE_TOP, 3.2, bars),
        *sunk("Badge", 2.9, badge),
        *L("Grille surround", "silver", BASE_TOP, 3.6, chrome),
        *L("Headlight module", "silver", 2.0, 2.8, both(modules)),
        *L("Headlight light guide", "white", 2.0, 3.0, both(guides)),
        *L("Fog lamp", "white", 2.0, 2.8, both(fog_lamps)),
        *L("Intake blade", "copper", 2.4, 3.8, both(unary_union(blades))),
    ]
    colors = {"black": [0.02, 0.02, 0.02], BODY: [0.70, 0.05, 0.08], "silver": [0.6, 0.6, 0.6],
              "white": [0.961, 0.961, 0.961], "copper": [0.72, 0.43, 0.30]}
    return {"name": "range_rover_velar", "planar": True, "colors": colors, "layers": layers}
