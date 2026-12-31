"""Audi RS 4 Avant (B9 facelift, 2020) front, body black.

Photo: reference/audi_rs4_b9_front.jpg (1598x2000 px, straight on, studio light; brighten it, gamma
0.4, to see the shapes). Coordinates are photo pixels of the left half (the car's right side); the
right half is its mirror image round x = 798.5 (both sides agree to a pixel, measured on the mesh's
crossings). The car is 1405 px wide = 62.5 mm, so a pixel is 0.0445 mm. The keychain runs from the
hood, cut 2.3 mm above the headlights, to the bottom of the splitter; mirrors, windscreen and tyres
(they show beside and under the bumper) are left off.

Everything but the lamps is black, so the shapes live from their heights:
- Body 3.4 (its own part, body_black). Steps 3.2: the hood between its two creases, the wheel arch flare,
  the recessed band between the lamp's lit facet and the crest over the intake, the blade under the
  intake; 3.0: the bevels round the grille and the side intake.
- Grooves 0.40 mm (black floor 2.5): hood line, hood front edge along the lamps, fender seams, the
  seam between bumper and lower lip, and the tow hook cover (on the left half only, as on the car).
- Grille and side intakes: the car's own mesh at its real pitch, every crossing measured (NODES,
  SIDE_NODES); only the webs are widened from 0.18 to 0.32 mm. Rim and mesh 2.6, floor 1.6 (closed, the
  owner's choice on the Audi A4). The mesh runs on behind the place of the rings (glued on top).
- Headlights: black glass 3.0, white light segments, silver outline, side marker and two silver-framed
  see-through projectors; the slatted vent beside each lamp.
- Lower opening with posts, bar, slot and splitter in black.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from keychain.parts import BASE_TOP, keyring_tab_ref  # noqa: E402
from keychain.shapes import (Scale, closed, ellipse, grow, opened, pieces, poly, rounded,  # noqa: E402
                             smooth_line, stroke)

CX, BOT = 798.5, 1523.0         # symmetry axis and lowest point (px)
S = 62.5 / 1405.0               # mm per photo pixel
TOP = 960.0                     # where the hood is cut off (px)
GROOVE_W = 0.40 / S
MIN_W = 0.32 / S                # thinnest rib, wall or gap (7.2 px)
CAP_IN = 0.6
HOOD_R = 1.0 / S                # the hood's two top corners
BODY = "body_black"
PX = Scale(CX, BOT, S)
FAR = 2 * CX

# --- outline: from the bottom centre round the left side to the top centre ------------------------
SIL = [(CX, 1523), (600, 1523), (450, 1522.8), (395, 1522.4), (385, 1520.8), (378, 1516.4), (372, 1510), (369, 1508.6),
       (316, 1511.8), (275, 1511.4), (262, 1509.6), (252, 1506), (245, 1502.2), (225, 1501.6), (200, 1500.6), (170, 1498.4),
       (152, 1496), (140, 1493.4), (130, 1489.8), (120, 1485), (115.4, 1475.4), (111.2, 1463), (107.6, 1448),
       (104.6, 1432), (102.4, 1415), (100.4, 1395), (99, 1370), (98, 1350), (97.2, 1330), (96.4, 1305), (96, 1270),
       (95.8, 1235), (96, 1205), (96, 1180), (96, 1160), (96.6, 1130), (97.6, 1100), (99, 1078), (101, 1060),
       (103, 1045), (106, 1031), (110.4, 1021.4), (120, 1010), (130, 998.6), (137.6, 987.4), (142, 976), (146, 966.4),
       (150.6, 960), (CX, 960)]

# --- panel lines (centre of the dark line) --------------------------------------------------------------
HOOD_LINE = [(174, 938), (171, 953), (169.6, 962), (169.6, 970), (169.8, 978), (170.6, 986), (171.8, 994), (173.8, 1002),
             (176.8, 1010), (179.6, 1017)]
HOOD_GAP = [(177.6, 1015.4), (200, 1020.8), (230, 1026.6), (260, 1032.8), (290, 1039), (320, 1045.4), (350, 1052), (380, 1058.6),
            (410, 1065.6), (440, 1072.4), (460, 1076.8), (480, 1081), (500, 1084.8), (512, 1086.4), (524, 1086.8)]
SLOT_TOP = [(508, 1082), (540, 1082), (580, 1081.4), (640, 1080.4), (700, 1079.7), (CX, 1079.4)]
SLOT_LOW = [(508, 1086.4), (513, 1090), (518, 1093.4), (526, 1095.8), (540, 1096.4), (600, 1096.2), (700, 1095.4), (CX, 1095.4)]
FENDER_SEAM = [(170, 1129.6), (163.6, 1134), (159.4, 1139.4), (157.6, 1148), (155.6, 1160), (153, 1173), (150.2, 1183), (146.4, 1190),
               (140.4, 1193.2), (132, 1192), (120, 1188.8), (110, 1185.6), (100, 1182.6), (84, 1177.8)]
LIP_SEAM = [(398, 1405), (411, 1413.6), (430, 1418.6), (450, 1422.2), (470, 1425), (490, 1427.2), (520, 1428.8), (560, 1429.8),
            (620, 1430.6), (700, 1431.2), (CX + 1, 1431.4)]
TOW = [(434, 1256), (420, 1254.4), (400, 1251.6), (384, 1249), (377.6, 1250.6), (375.2, 1257), (376.6, 1267), (380.4, 1279), (385, 1288),
       (390, 1293), (398, 1295.6), (415, 1298.6), (432, 1301), (446, 1303), (456, 1304.4)]

# --- steps in the body -------------------------------------------------------------------------------------
CREASE_IN = [(430, 938), (440, 956), (448.6, 972), (456, 987), (465, 1004), (474, 1020), (483.6, 1036), (494.6, 1052), (502.6, 1068),
             (512, 1088)]
CREASE_OUT = [(304, 938), (311, 953), (319, 967), (329, 982), (339, 1000), (349, 1016), (360, 1033), (371, 1056)]
FLARE = [(139, 975), (139, 990), (139.4, 998), (140.8, 1006), (143.4, 1014), (147, 1022), (156, 1034), (156, 1126), (163.6, 1134)]
FACET = [(158, 1143), (166, 1131), (171, 1134), (173.6, 1140), (180, 1145.4), (192, 1149.8), (210, 1154.4), (240, 1160), (270, 1166),
         (300, 1171.6), (350, 1180), (392, 1187), (412, 1190.6)]
CREST = [(440, 1289), (425, 1282.6), (405, 1275.6), (385, 1269.6), (360, 1261.6), (335, 1255), (300, 1245.6), (260, 1235), (220, 1225),
         (180, 1215.4), (165, 1212.2), (150, 1209.4), (130, 1207), (110, 1205.4), (80, 1204)]
BEVEL_SIDE = [(215, 1476.6), (192, 1477.6), (175, 1476.6), (160, 1474.6), (150, 1467), (138, 1449), (126, 1429), (118, 1413.6), (114, 1400), (113.4, 1380),
              (115, 1345), (118, 1310), (121, 1282), (124, 1258), (128, 1246), (134, 1237.6), (144, 1232.4), (170, 1234.4),
              (200, 1238.6), (250, 1246.6), (300, 1254.6), (325, 1261.6), (350, 1271.4), (377, 1284.6)]
BEVEL_IN = [(340, 1278.4), (310, 1272.8), (290, 1269.2), (276, 1267.6), (262, 1269)]
BLADE = [(123, 1408), (133, 1425), (145, 1443), (158, 1462), (170, 1466.4), (200, 1473), (240, 1480.6), (262, 1484), (285, 1484.8),
         (300, 1482.6), (330, 1475.6), (360, 1468), (400, 1458), (440, 1449.4), (470, 1442.4), (485, 1436.6), (498, 1429)]

# --- grille -------------------------------------------------------------------------------------------------
FRAME_OUT = [(CX, 1105), (700, 1105.6), (600, 1106.6), (560, 1107.4), (540, 1108.4), (525, 1109.8), (514, 1112.8), (500, 1119),
             (480, 1129), (460, 1139), (440, 1150), (420, 1162), (405, 1173), (397, 1180), (392.4, 1186.6), (391.4, 1194), (397, 1212),
             (404, 1233), (413, 1260), (425, 1290), (438, 1318), (452, 1345), (463, 1365), (474, 1383), (482, 1395), (490, 1403),
             (500, 1410), (510, 1414), (522, 1416), (540, 1417.2), (570, 1417.8), (650, 1418.8), (CX, 1419.4)]
FRAME_IN = [(CX, 1113), (700, 1113.2), (600, 1114.2), (560, 1115), (540, 1115.8), (528, 1117), (518, 1119.8), (500, 1128.4),
            (480, 1139), (460, 1150), (440, 1161), (420, 1173.4), (410, 1181), (404.6, 1187.6), (403.4, 1194), (406, 1205), (411.4, 1220),
            (424, 1253), (435, 1277), (447, 1302), (459, 1326), (470, 1347), (478, 1361), (486, 1374), (494, 1385), (502, 1393),
            (512, 1398.8), (522, 1401.4), (540, 1402.8), (600, 1404), (700, 1405), (CX, 1405.6)]
# crossings of the mesh: columns from the middle outwards, rows from the top (mean of both sides)
ROWS = [1097, 1124, 1151, 1178.5, 1206.5, 1233, 1259, 1284.5, 1310, 1335, 1359, 1383.5, 1409]
NODES = [[(757.6, 1097.6), (758.4, 1124.6), (759, 1152), (759.6, 1179.6), (760, 1207.5), (760.5, 1233), (761, 1259), (762, 1285),
          (762, 1310), (762.6, 1335), (763, 1359), (764, 1384), (765, 1410)],
         [(679.4, 1097), (680, 1124), (681, 1152), (682, 1179), (684, 1207), (685, 1233), (687, 1259), (688.5, 1284), (689.5, 1310),
          (691.5, 1335), (693.5, 1359), (695, 1383), (697, 1408.6)],
         [(601.6, 1097), (602.6, 1124), (603.5, 1151), (605.5, 1179), (608, 1206), (610, 1232), (612.5, 1258), (615.5, 1284),
          (618, 1309), (621.5, 1334), (623.5, 1358), (626.5, 1382.5), (629.5, 1407.6)],
         [(523.6, 1097), (525.5, 1123.6), (527, 1149.6), (530, 1176.6), (533, 1203), (536, 1229.6), (539.5, 1255), (542.5, 1281),
          (546.5, 1307), (550.5, 1333), (554.5, 1357), (558.5, 1381), (562.6, 1406)],
         [(446, 1094), (449.6, 1120), (453, 1146), (456.5, 1172), (459.5, 1197), (463.5, 1223), (467.5, 1249), (472.5, 1275),
          (477.5, 1301), (482.5, 1327), (487.6, 1352), (492.6, 1377), (497.6, 1402)],
         [(376, 1090), (379, 1116), (382, 1142), (385, 1168), (388, 1193), (392, 1219), (396, 1245), (401, 1271), (406, 1297),
          (411, 1323), (416, 1348), (421, 1373), (426, 1398)]]

# --- headlight and the vent beside it -------------------------------------------------------------------------
LAMP = [(178.4, 1017), (172.4, 1030), (168, 1050), (164.8, 1080), (163.4, 1100), (163.8, 1115), (166, 1124), (171, 1130.6), (180, 1134.6),
        (200, 1139.4), (250, 1148.4), (300, 1156.4), (325, 1159.2), (338, 1159.2), (352, 1156.4), (370, 1149.8), (400, 1135.6),
        (430, 1120.2), (455, 1107.6), (466.4, 1101.8), (469.6, 1098), (469, 1091.4), (465, 1083), (459, 1073)]
DRL = [[(190.6, 1019), (254.4, 1032.4), (257, 1037), (278, 1070), (256, 1069.4), (244, 1053), (210, 1047), (197, 1043.6), (190.6, 1031)],
       [(279, 1040), (296, 1044), (311, 1070), (294, 1068.6)], [(314, 1047), (331, 1051), (347, 1077.4), (330, 1075.4)],
       [(350, 1055), (365, 1058), (381, 1084), (366, 1082)], [(384, 1061), (398, 1064), (415, 1091.4), (400, 1089.4)],
       [(418.6, 1069), (431.6, 1072), (443.6, 1092), (430.6, 1091)]]
SHELF = [(268, 1081), (300, 1084.8), (350, 1093.6), (400, 1102), (424, 1106.4), (436, 1108.4)]
MARKER = [(183, 1047), (193.8, 1062.4), (195, 1122.6), (188, 1121.2), (180.8, 1115.6), (177.4, 1105), (177.6, 1085), (179.6, 1060)]
MODULES = [[(202, 1072), (249, 1072), (249, 1110), (202, 1110)], [(288, 1096.4), (342, 1105.6), (344, 1134), (290, 1130)]]
VENT = [(184, 1012), (178, 1012.6), (168, 1017), (156, 1025), (150.4, 1031.6), (147, 1045), (144, 1070), (142, 1095), (142, 1112), (144.4, 1121),
        (152, 1127), (160, 1130), (166, 1130.6), (176, 1122)]
VENT_OPEN = [(180, 1019.6), (172, 1023), (160.4, 1031), (156.6, 1040), (153.4, 1060), (151, 1090), (150.6, 1104), (153, 1111.6),
             (160, 1117), (180, 1122)]
VENT_SLATS = [1048, 1073, 1098]

# --- side intake ---------------------------------------------------------------------------------------------
INTAKE = [(131, 1270), (134, 1261), (139, 1253.6), (146, 1250), (155, 1249.4), (180, 1252), (220, 1258), (260, 1265.4), (274, 1268.6),
          (283, 1273), (292, 1281), (310, 1302), (330, 1325), (350, 1347), (370, 1369), (390, 1391), (405, 1407), (411.6, 1414.6),
          (400, 1418.6), (380, 1424), (350, 1432), (320, 1440), (290, 1447), (265, 1452), (240, 1454), (220, 1453.4), (190, 1449.6),
          (165, 1445), (154, 1439.6), (145, 1430), (135, 1418), (127, 1408.6), (122.8, 1400), (121.6, 1380), (123, 1340), (125.6, 1310),
          (128.6, 1285)]
FIN = [(163.4, 1264.4), (169, 1264.4), (170.6, 1270), (170.4, 1290), (168.4, 1330), (167, 1370), (166, 1400), (165.6, 1421), (161, 1421),
       (157, 1415), (157, 1395), (158.4, 1350), (161, 1300), (162.6, 1275)]
PLATE_LEFT = [(158.6, 1244), (155.4, 1270), (152.8, 1295), (150.6, 1340), (150, 1380), (149.6, 1410), (150, 1460)]
SIDE_RIBS = [1286, 1331.6, 1373.6]
SIDE_NODES = [[(156, 1385.6 + 23 * k) for k in range(-6, 4)],
              [(228, 1257), (229.6, 1281), (230, 1304.4), (230.2, 1327.8), (230.4, 1351), (230.4, 1374.6), (230.6, 1398), (232.5, 1421),
               (234, 1443.4), (235.6, 1466)],
              [(286, 1267), (288.6, 1290.4), (291.4, 1313.8), (293.4, 1337.4), (295, 1361), (296.6, 1384.4), (298, 1406.8), (300.4, 1429.6),
               (302.6, 1452), (304.8, 1475)],
              [(346, 1276), (348.6, 1299.4), (351.4, 1322.6), (354.4, 1346), (357.6, 1369), (360.6, 1392), (362.6, 1415), (365, 1438),
               (367.4, 1461), (369.8, 1484)],
              [(415, 1284 + 23.2 * k) for k in range(10)]]
FOG = (243.0, 1342.6, 55.0, 49.6)

# --- lower opening and splitter ---------------------------------------------------------------------------------
LIP_LOW = [(236, 1501.8), (250, 1502.4), (270, 1502.2), (290, 1500), (310, 1496), (330, 1490), (350, 1484), (370, 1477), (400, 1467.6),
           (430, 1459.8), (450, 1455.4), (470, 1452), (490, 1449.6), (520, 1448.2), (560, 1447.6), (CX, 1447.4)]
SPLIT_TOP = [(326, 1493.4), (345, 1489), (360, 1487.2), (380, 1486.8), (420, 1488), (470, 1489.6), (550, 1490.4), (CX, 1490.4)]
SPLITTER = [(326, 1493.4), (340, 1501), (369, 1508.6), (372, 1510), (380, 1530), (CX, 1530)]
LOW_POSTS = [(501, 503), (567, 568.6), (633, 634.6), (699, 699.6), (765.4, 765.4)]

LINES = {                                              # for tools/ends_view.py
    "hood line": (HOOD_LINE,), "hood gap": (HOOD_GAP,), "fender seam": (FENDER_SEAM,), "lip seam": (LIP_SEAM,), "tow cover": (TOW,),
}


def half(path, smooth=True):
    """Left half given as a path between two points on the axis -> the whole symmetric shape."""
    pts = smooth_line(path) if smooth else path
    return poly(pts + [(FAR - x, y) for x, y in reversed(pts) if abs(x - CX) > 0.01])


def between(top, low):
    """Full-width band between two left-half lines that end on the axis."""
    return half(smooth_line(top)[::-1] + smooth_line(low), smooth=False)


def down(line, d):
    return [(x, y + d) for x, y in line]


def net(columns, h):
    """Webs of the car's mesh from its crossings: small diamonds of half width h between the
    crossings of a column, joined to the next column by level bars (the cells are the hexagons
    between two columns). Columns run outwards from the middle."""
    lines, tips = [], []
    for col in columns:
        mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(col, col[1:])]
        tips.append(mids)
        for (a, b), (mx, my) in zip(zip(col, col[1:]), mids):
            lines += [[a, (mx - h, my), b], [a, (mx + h, my), b]]
    for one, two in zip(tips, tips[1:]):
        for (ax, ay), (bx, by) in zip(one, two):
            s = 1 if bx > ax else -1
            lines.append([(ax + s * h, ay), (bx - s * h, by)])
    webs = [stroke(ln, MIN_W, smooth=False) for ln in lines]
    joints = [ellipse(x, y, MIN_W / 2, MIN_W / 2, 16) for ln in lines for x, y in ln]
    return unary_union(webs + joints)


def cells(room, webs, least=90.0):
    """The pockets a mesh leaves in a room; hairline ends and scraps are filled."""
    return unary_union(pieces(opened(room.difference(webs), MIN_W), least))


def spec():
    outline = half(SIL)
    cut = outline.difference(outline.buffer(-HOOD_R).buffer(HOOD_R, quad_segs=24))
    outline = outline.difference(unary_union([p for p in pieces(cut, 5.0) if p.bounds[1] < TOP + 1]))
    o = lambda g: g.intersection(outline)              # black floors stop at the silhouette
    both, L, sunk = PX.both, PX.layers, PX.sunk
    out_mm = PX.mm(outline.exterior.coords[:-1])

    # keyring tab as on the reference models, hole at 53% of the height, level with the body
    hole_y = 0.53 * (BOT - TOP)
    tab, tab_hole, fillets = keyring_tab_ref((95.9 - CX) * S, hole_y * S, out_mm)
    black = lambda name, z1, pts, holes=(): {"name": name, "color": "black", "z": [0, z1], "outline": pts,
                                             "holes": list(holes), "tol": 0.004}
    to_px = lambda pts: poly([(x / S + CX, BOT - y / S) for x, y in pts])
    tab_px = unary_union([to_px(tab)] + [to_px(f) for f in fillets])

    # --- panel lines -------------------------------------------------------------------------------------
    seams = both(unary_union([stroke(p, GROOVE_W) for p in (HOOD_LINE, HOOD_GAP, FENDER_SEAM, LIP_SEAM)]))
    seams = seams.union(stroke(TOW, GROOVE_W))          # only on this side of the car
    caps = both(unary_union([stroke(p, GROOVE_W) for p in (HOOD_LINE, FENDER_SEAM)])).difference(outline.buffer(-CAP_IN))
    notch = caps.intersection(tab_px).difference(outline)
    slot = between(SLOT_TOP, SLOT_LOW)
    slot_deep = slot.intersection(between(SLOT_TOP, down(SLOT_TOP, MIN_W)))

    # --- body steps ----------------------------------------------------------------------------------------
    valley = both(poly(smooth_line(CREASE_IN) + smooth_line(CREASE_OUT)[::-1]))
    hood = half([(CX, 900), (100, 900), (177, 1015)] + smooth_line(HOOD_GAP)[1:] + [(CX, 1087)], smooth=False)
    valley = valley.intersection(hood)
    flare = both(poly(smooth_line(FLARE) + smooth_line(FENDER_SEAM)[3:] + [(60, 1180), (60, 975)]))
    band = both(poly(smooth_line(FACET) + [(440, 1190)] + smooth_line(CREST) + [(80, 1177)] + smooth_line(FENDER_SEAM)[::-1][1:-4]))
    intake = closed(INTAKE)
    bevel_side = both(poly(smooth_line(BEVEL_SIDE) + smooth_line(BEVEL_IN) + [(240, 1350), (180, 1440), (165, 1462)]))
    blade = both(poly(smooth_line(BLADE) + smooth_line(LIP_SEAM[:7])[::-1] + [(300, 1420), (160, 1420)]))
    bevel_side = bevel_side.difference(blade)

    # --- grille ----------------------------------------------------------------------------------------------
    bevel = half(FRAME_OUT)
    frame = half(FRAME_IN)
    room = grow(frame, -MIN_W)
    columns = [[(FAR - x, y) for x, y in c] for c in reversed(NODES)] + NODES
    pockets = cells(room, net(columns, 15.4))

    # --- headlight ---------------------------------------------------------------------------------------------
    lamp = closed(LAMP).difference(stroke(HOOD_GAP, GROOVE_W))
    low = lambda x, d=0.0: poly([(x, 1112 + d), (330, 1132 + d), (452, 1082 + d), (480, 1068 + d), (480, 1200), (x, 1200)])
    glass = grow(lamp, -MIN_W)
    gasket = lamp.difference(glass).intersection(low(202, 8).union(poly([(150, 1121), (210, 1127), (210, 1170), (150, 1170)])))
    silver = glass.difference(grow(glass, -MIN_W)).intersection(low(202, 9)).intersection(box(200, 1000, 449, 1200))
    silver = unary_union([silver, stroke(SHELF, MIN_W).intersection(grow(lamp, -MIN_W - 1))])
    marker = closed(MARKER)
    inner = glass.difference(silver)
    silver = opened(grow(grow(silver, 3), -3), 0.9 * MIN_W)   # no crumb where the lines meet, no spike at the tip
    drl = unary_union([poly(p) for p in DRL]).difference(stroke(HOOD_GAP, GROOVE_W)).difference(grow(silver, MIN_W))
    drl = unary_union([rounded(p, 1.2) for p in pieces(opened(drl, MIN_W), 60)])
    under = poly([(202, 1056), (236, 1062), (250, 1079), (262, 1081)] + smooth_line(SHELF) + [(450, 1200), (202, 1200)])
    chamber = opened(inner.intersection(under), MIN_W)
    upper = opened(lamp.difference(gasket).difference(silver).difference(under).intersection(box(190, 1000, 480, 1200)), 0.5 * MIN_W)
    module = unary_union([rounded(poly(m), 8.0) for m in MODULES])
    eyes = unary_union([rounded(grow(poly(m), -MIN_W), 4.0) for m in MODULES])
    vent = closed(VENT).difference(stroke(HOOD_LINE[-3:], GROOVE_W))
    vent_open = closed(VENT_OPEN).difference(lamp)
    vent_slats = unary_union([box(140, y - MIN_W / 2, 180, y + MIN_W / 2) for y in VENT_SLATS]).intersection(vent_open)

    # --- side intake ---------------------------------------------------------------------------------------------
    side = grow(intake, -MIN_W)
    fin = closed(FIN)
    plate_l = smooth_line(PLATE_LEFT)
    plate = poly(plate_l + [(174, 1460)] + [(x + MIN_W, y) for x, y in ((165.6, 1421), (166, 1400), (167, 1370), (168.4, 1330),
                                                                       (170.4, 1290), (170.6, 1262), (170, 1244))])
    channel = opened(side.intersection(poly([(100, 1244)] + [(x + 3, y) for x, y in plate_l] + [(100, 1460)])), MIN_W)
    # ribs run on under the rim and the plate (as high as they are): clipped to the channel they left a cell
    # that the planar builder could not close, and the channel came out filled
    ribs = unary_union([stroke([(126, y - 2.4), (160, y + 2.4)], MIN_W, smooth=False) for y in SIDE_RIBS])
    fog = ellipse(*FOG)
    bowl = ellipse(FOG[0], FOG[1], FOG[2] - 7.6, FOG[3] - 7.6)
    right = side.intersection(poly([(170, 1244), (170, 1460), (460, 1460), (460, 1244)])).difference(grow(fog, MIN_W))
    # cells and channel run on under the plate, which is put back over them: sharing its edge left a hair
    # of zero width between them, and with it an invalid solid
    side_pockets = cells(right.difference(plate.buffer(-4)), net(SIDE_NODES, 12.4), 70.0)
    side_pockets = unary_union([p for p in pieces(side_pockets) if not opened(p.difference(plate), 0.93 * MIN_W).is_empty])

    # --- lower opening and splitter --------------------------------------------------------------------------------
    lower = half(smooth_line(LIP_LOW)[::-1] + [(236, 1540), (CX, 1540)], smooth=False)
    splitter = o(half(smooth_line(SPLIT_TOP)[::-1] + SPLITTER[1:], smooth=False)).intersection(lower)
    gap = between(down(SPLIT_TOP, -MIN_W), SPLIT_TOP).intersection(lower)
    bar_top = down(SPLIT_TOP, -16)
    bar = between(bar_top, down(SPLIT_TOP, -MIN_W + 0.5)).intersection(lower)
    opening = opened(lower.intersection(between([(326, 1400), (CX, 1400)], bar_top)), MIN_W)
    posts = both(unary_union([poly([(a - MIN_W / 2, 1440), (a + MIN_W / 2, 1440), (b + MIN_W / 2, 1480), (b - MIN_W / 2, 1480)])
                              for a, b in LOW_POSTS])).intersection(opening)
    face = splitter.difference(between(SPLIT_TOP, down(SPLIT_TOP, MIN_W)))

    layers = [
        *L("Backing", "black", 0, BASE_TOP, outline),
        black("Keyring tab", 3.4, tab, [tab_hole]),
        *[black("Keyring tab fillet", 3.4, f) for f in fillets],
        *L("Body", BODY, BASE_TOP, 3.4, outline),
        *L("Body step", "void", 3.2, 4.0, o(unary_union([valley, flare, band, blade]))),
        *L("Bevel round the grille", "void", 3.0, 4.0, bevel),
        *L("Bevel round the side intake", "void", 3.0, 4.0, bevel_side),
        # panel lines, before every part they run into
        *L("Panel line end", "void", BASE_TOP, 4.0, caps, min_area=0.5),
        *L("Panel line", "black", 0, 2.5, o(seams)),
        *L("Panel line (gap)", "void", 2.5, 4.0, seams),
        *L("Keyring tab (seam end)", "black", 0, 3.4, notch, min_area=0.5),
        *sunk("Slot under the hood", 2.8, slot),
        *L("Slot under the hood, deep", "void", 2.2, 4.0, slot_deep),
        # headlights and vents
        *sunk("Vent frame", 3.0, both(vent)),
        *L("Vent opening", "void", 1.6, 4.0, both(vent_open)),
        *L("Vent slat", "black", 0, 2.6, both(vent_slats)),
        *sunk("Headlight glass", 3.0, both(lamp)),
        *L("Headlight gasket", "void", 2.5, 4.0, both(gasket)),
        *L("Headlight upper chamber", "void", 2.6, 4.0, both(upper)),
        *L("Headlight chamber", "void", 2.2, 4.0, both(chamber)),
        *L("Headlight outline", "silver", BASE_TOP, 3.0, both(silver)),
        *L("Headlight side marker", "silver", BASE_TOP, 3.0, both(marker)),
        *L("Headlight projector", "silver", BASE_TOP, 2.8, both(module)),
        *L("Headlight light segment", "white", BASE_TOP, 3.0, both(drl)),
        *L("Headlight eye", "void", 0, 4.0, both(eyes)),
        # grille
        *sunk("Grille mesh", 2.6, frame),
        *L("Grille cell", "void", 1.6, 4.0, pockets),
        # side intakes
        *sunk("Side intake mesh", 2.6, both(intake)),
        *L("Side intake channel", "void", 1.6, 4.0, both(channel)),
        *L("Side intake cell", "void", 1.6, 4.0, both(side_pockets)),
        *sunk("Side intake plate", 2.2, both(plate.intersection(side))),
        *L("Side intake rib", "black", 0, 2.2, both(ribs)),
        *L("Side intake fin", "black", 0, 3.0, both(fin)),
        *sunk("Round lamp ring", 3.0, both(fog)),
        *L("Round lamp bowl", "void", 2.2, 4.0, both(bowl)),
        *L("Round lamp bowl, deep", "void", 1.6, 4.0, both(ellipse(231, 1340.4, 26, 26))),
        *L("Round lamp lens", "black", 0, 2.6, both(ellipse(227, 1340.4, 12, 12, 48))),
        # lower opening and splitter
        *sunk("Underbody", 2.2, o(lower)),
        *L("Lower opening", "void", 1.6, 4.0, opening),
        *L("Lower opening post", "black", 0, 2.4, posts),
        *L("Lower opening bar", "black", 0, 2.6, bar),
        *L("Splitter slot", "void", 1.8, 4.0, gap),
        *L("Splitter", "black", 0, 3.4, splitter),
        *L("Splitter face", "void", 3.2, 4.0, face),
    ]
    colors = {"black": [0.02, 0.02, 0.02], BODY: [0.13, 0.14, 0.16], "silver": [0.6, 0.6, 0.6], "white": [0.961, 0.961, 0.961]}
    return {"name": "audi_rs4_b9", "planar": True, "colors": colors, "layers": layers}
