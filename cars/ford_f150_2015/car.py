"""Ford F-150 (2015) front, body white.

Base: reference/Ford_F150.stp, the owner's own Inventor model (parts red, logo, vrch, spodok). Kept
from it: the stepped top edge (hood 1.2 mm higher over the grille than over the headlights), white
body on the dark base, black gap over the bumper, hood-fender grooves, see-through headlight eyes, red
tow hooks, the blank blue badge oval and the order of heights (all 0.4 higher, so that the body is level
with a 3.4 keyring tab). Every shape was traced again from the photo and the missing detail added.

Photo: reference/ford_f150_front.jpg (1598x2000 px). Coordinates are photo pixels of the left half
(the truck's right side); the right half is the mirror image round x = 799 (both sides agree to a pixel).
The fenders are 1253 px apart = 63 mm, so a pixel is 0.050 mm.

- Body 3.4, with 3.2 steps: hood beside and in front of the dome, the plane beside the grille and under
  the headlight block, the wheel arch flare and the middle of the bumper.
- Grooves 0.40 mm: hood line, hood-fender lines, fender seams from the headlights out to the side.
- Headlights: black 3.0, chamber 2.2, amber light guide 3.0, white frames round two see-through eyes.
- Grille: frame 3.6, three bars 3.2 with 2.8/3.0 bevels, slats 2.6 at the real pitch (0.7 mm, 0.32 wide),
  floor 2.0. The half-pitch louvres at the outer ends of the mesh are too fine and left out.
- Badge: blue oval and silver ring, a glue-in in a pocket with 0.16 mm clearance, no lettering.
- Bumper: pads 3.6, intake with posts and slats, fog lamps, tow hooks, valance and lip (the base model
  stops above the lip).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shapely import set_precision  # noqa: E402
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from keychain.parts import BASE_TOP, keyring_tab_ref  # noqa: E402
from keychain.shapes import (Scale, closed, ellipse, grow, grow_round, opened, pieces, poly,  # noqa: E402
                             rounded, smooth_line, stroke)

CX, BOT = 799.0, 1626.0         # symmetry axis and lowest point (px)
S = 63.0 / 1253.0               # mm per photo pixel
GROOVE_W = 0.40 / S
MIN_W = 0.32 / S                # thinnest rib, wall or gap (6.4 px)
CLEAR = 0.16 / S                # clearance round the glued-in badge
CAP_IN = 0.6
BODY = "body_white"
PX = Scale(CX, BOT, S)
FAR = 2 * CX

# --- outline: from the bottom centre round the left side to the top centre ------------------------
SIL = [(CX, 1626), (660, 1624), (560, 1621.5), (500, 1619.5), (460, 1617), (420, 1613.5), (380, 1609.5), (330, 1604),
       (298, 1600.5), (289, 1590), (280, 1577), (272, 1562), (267, 1548), (264, 1532), (261, 1517), (255, 1510),
       (242, 1504), (226, 1498), (214, 1491), (207, 1484), (200, 1478.5), (194, 1474.5), (189, 1470), (186, 1464),
       (184, 1452), (182, 1440), (180, 1416), (179, 1392), (178, 1368), (177.3, 1344), (177, 1320), (176, 1296),
       (174.6, 1276), (173, 1248), (172.5, 1224), (172.5, 1200), (173, 1176), (174.3, 1152), (175.6, 1140),
       (177, 1128), (178.6, 1116), (181.6, 1104), (187, 1092), (193, 1080), (198.4, 1068), (203.4, 1056), (208.4, 1044),
       (213, 1032), (216.4, 1020), (218.5, 1008), (222.5, 996), (228.5, 986.5), (237, 981), (250, 979), (440, 979),
       (451, 976), (458, 968), (466, 960), (480, 955), (CX, 955)]

# --- hood and body -----------------------------------------------------------------------------------
HOOD_LINE = [(225.5, 1017), (258, 1018.6), (300, 1020.5), (350, 1023), (400, 1025), (440, 1026.5), (458, 1027.4)]
HOOD_FENDER = [(258, 950), (256.8, 972), (257, 990), (258, 1005), (259, 1019)]
FENDER_SEAM = [(236, 1199.4), (224, 1199), (210, 1198), (195, 1196.2), (181, 1194), (164, 1191.4)]
DOME = [(434, 966), (462, 998), (476, 991.5), (490, 989.5), (520, 988.5), (600, 987), (700, 986), (CX, 985.5)]
FLARE = [(186, 1090), (187, 1104), (184.6, 1116), (183.2, 1128), (182, 1140), (181, 1152), (180.4, 1176),
         (180.4, 1248), (181, 1290)]
# plane beside the grille and under the headlight block, 0.2 lower than the blocks it goes round
PLANE = [(397, 1022), (470, 1022), (470, 1312), (400, 1312), (300, 1306), (200, 1300), (160, 1296), (160, 1259), (182, 1261), (195, 1263.4), (250, 1267.6),
         (320, 1272), (397, 1277), (352, 1228), (352, 1170), (380, 1166.6), (398, 1161.6), (399, 1118),
         (363, 1104), (350, 1098), (350, 1060)]
BUMPER_CORNER = 411                                    # crease between the bumper's middle and its corner
GAP = [(160, 1286), (188, 1290.4), (200, 1293), (240, 1296.5), (300, 1300.4), (360, 1303.4), (400, 1305.5), (425, 1305.5),
       (425, 1313), (415, 1316.4), (405, 1318), (360, 1317), (350, 1315), (300, 1312.6), (240, 1310), (200, 1308),
       (188, 1305.8), (160, 1305)]
GAP_BLOCKS = [(188, 243), (356, 413)]

# --- headlight -------------------------------------------------------------------------------------------
LAMP = [(224.4, 1020.8), (258, 1022.4), (300, 1024.4), (350, 1027), (394, 1029), (385, 1044), (374, 1064), (366.5, 1085),
        (363, 1104.4), (312, 1103.5), (305, 1105.4), (300, 1110), (298, 1118), (298, 1145), (299.5, 1153), (305, 1160),
        (315, 1164.2), (340, 1166.6), (361, 1168.2), (360, 1235.5), (300, 1231.6), (243, 1228), (234, 1223.4),
        (228, 1216), (225.5, 1205), (225.5, 1130), (224.8, 1112), (220.6, 1088), (217.6, 1068), (217.6, 1055),
        (221, 1034)]
GUIDE_IN = [(400, 1042), (372, 1041), (320, 1039), (280, 1037.6), (243, 1037), (239, 1038.8), (237, 1048), (234.8, 1062),
            (234.6, 1074), (238, 1092), (243, 1108), (246, 1120), (247, 1140), (248, 1160), (248.5, 1197), (250, 1204),
            (254, 1208.4), (262, 1210), (300, 1212.6), (380, 1216.8)]
EYES = [(266, 1052.4, 323, 1078.4), (275, 1178.4, 326, 1198.4)]
LAMP_RIBS = [(246, 1053.5, 262, 1060.5), (246, 1070, 262, 1077), (327, 1053.5, 347, 1060.5), (327, 1070, 347, 1077),
             (255, 1180, 271, 1187), (255, 1193.6, 271, 1200.6), (329, 1183, 341.6, 1189.6), (329, 1196.2, 341.6, 1202.8)]

# --- grille ------------------------------------------------------------------------------------------------
GRILLE = [(CX, 998.5), (700, 999), (600, 1000), (520, 1001.5), (484, 1002.6), (474, 1004), (467, 1007), (460, 1013),
          (447, 1031), (432, 1056), (421, 1078), (416.6, 1086), (414, 1095), (412.4, 1110), (411, 1140), (410.5, 1200),
          (410, 1300), (411.4, 1310), (420, 1319), (440, 1321), (470, 1326), (500, 1329.6), (550, 1331), (650, 1332),
          (CX, 1333)]
FRAME_W = 13.0
BAR1_LOW = [(430, 1063), (447, 1064), (480, 1066), (520, 1068), (560, 1068.5), (620, 1069), (627, 1071.4), (636, 1078),
            (641, 1079.6), (CX, 1080)]
BAR1_FACE = [(CX, 1030), (560, 1030), (550, 1033), (540, 1042), (524, 1064), (518, 1090)]
BAR2_TOP = [(420, 1125), (428, 1119), (440, 1111), (480, 1114), (520, 1117), (600, 1118.6), (CX, 1119)]
BAR2_FACE = [(420, 1120), (440, 1121), (480, 1123), (520, 1125.5), (600, 1126.6), (CX, 1128)]
BAR2_LOW = [(420, 1166), (440, 1168), (480, 1170), (520, 1171.5), (600, 1172), (CX, 1172)]
BAR3_TOP = [(420, 1232), (428, 1226), (438, 1216), (480, 1219), (520, 1222), (612, 1223.5), (629, 1212.6), (640, 1212),
            (CX, 1212)]
BAR3_FACE = [(420, 1230), (480, 1233), (520, 1234.6), (618, 1236), (CX, 1236.6)]
BAR3_BAND = [(CX, 1221), (632, 1221), (617, 1236), (617, 1240), (CX, 1240)]
BAR3_LOW = [(420, 1271), (480, 1277), (520, 1279), (600, 1281), (CX, 1282)]
FACET2, FACET3 = 515, 510                              # the bars' outer facets end here
SLATS_UP = [[(440, 1074), (480, 1077), (520, 1079), (600, 1079.8), (645, 1080)],
            [(436, 1088), (480, 1090.4), (520, 1092.4), (640, 1093), (CX + 1, 1093)],
            [(432, 1101.4), (480, 1104.4), (520, 1106), (640, 1107), (CX + 1, 1107.4)]]
SLATS_LOW = [[(430, 1178.6), (480, 1181), (520, 1182.6), (600, 1184), (CX + 1, 1184.6)],
             [(430, 1192.4), (480, 1195), (520, 1197), (600, 1198), (CX + 1, 1198.6)],
             [(430, 1206), (480, 1208.6), (520, 1210.6), (600, 1211.8), (632, 1212)]]
POSTS = [521, 579, 642, 704, 767]
END_UP = [(457, 1060), (450, 1072), (445, 1086), (442, 1100), (441, 1120)]
OPENINGS = [(495, 1272, 619, 1300.6), (644, 1272, 787, 1303)]
BADGE = (799.0, 1148.2, 84.0, 34.0)                    # chrome ring outside: centre, half axes
BADGE_IN = (75.8, 27.0)
SURROUND = (799.0, 1145.6, 93.8, 46.8)
CAMERA = (786.5, 1185, 811.5, 1214)
# plates that close the hairline slots round the camera and between the badge surround and a slat
BADGE_PLATES = [(764, 1180, 834, 1199), (764, 1090, 834, 1112)]

# --- bumper ------------------------------------------------------------------------------------------------
PAD = [(444, 1374), (446, 1367), (451, 1362.8), (459, 1361.5), (540, 1363), (618, 1364.5), (628, 1366), (634.4, 1370.4),
       (637, 1379), (637, 1454), (634.4, 1462), (628, 1466.6), (619, 1467.6), (585, 1467), (577, 1464.6), (568, 1461.6),
       (557, 1460), (458, 1459), (450, 1455.4), (445.4, 1449), (443.6, 1438), (443.4, 1400)]
PAD_FACE = [(462, 1375), (621.6, 1377.4), (621.6, 1480), (462, 1480)]
INTAKE = [(CX, 1365.2), (628, 1364.5), (628, 1469), (CX, 1470.4)]
INTAKE_SLATS = [1388.5, 1403, 1417.3, 1431.5, 1445.4]
INTAKE_POST = (727, 1360, 753, 1465)
FOG = [(236, 1372), (237.4, 1362), (241.4, 1356), (249, 1353.2), (300, 1356), (338, 1357.6), (346.6, 1361), (352, 1368.4),
       (353.6, 1380), (354, 1420), (353, 1435), (349.6, 1442.6), (341, 1446.6), (330, 1446), (300, 1443.6), (271, 1440.4),
       (262, 1437), (254, 1430), (243, 1418.4), (238, 1411.6), (235.7, 1402)]
FOG_FLOOR = [(230, 1416), (326, 1416), (356, 1449), (356, 1460), (230, 1460)]
FOG_BEZEL = (249, 1362, 328, 1416.6)
FOG_LENS = (256, 1368.8, 321, 1409.8)
BUMPER_LOW = [(170, 1476), (200, 1478.6), (220, 1482.4), (250, 1486), (300, 1490.2), (350, 1494.6), (400, 1499), (411, 1500),
              (418, 1502), (452, 1502.6), (470, 1505), (560, 1508), (580, 1508.4), (700, 1509.2), (CX, 1509.6)]
HOOK_POCKET = [(449.6, 1503), (451, 1498.6), (455, 1495), (463, 1492.8), (500, 1492.8), (542, 1494), (554, 1497),
               (564, 1502.6), (572, 1508.6), (572, 1524), (570, 1531), (563, 1533.8), (462, 1533.8), (456, 1531),
               (453, 1523), (451, 1512)]
HOOK_BRACKET = [(466, 1492, 491, 1527.4), (531, 1492, 557, 1527.4)]
HOOK = (473.4, 1510, 549, 1527.4)
LEDGE = [(240, 1510), (262, 1511.4), (300, 1514), (350, 1518), (404, 1523.6), (413, 1527), (421, 1533.4), (430, 1535.4),
         (448, 1535), (458, 1530), (566, 1530), (574, 1536.6), (612, 1538), (619, 1535.4), (627, 1531.4), (658, 1531.4),
         (665, 1535.4), (672, 1538), (717, 1538.4), (724, 1535.4), (732, 1531.4), (762, 1531.4), (769, 1535.4),
         (776, 1538.6), (CX, 1538.6)]
VALANCE_SEAM = [(248, 1525.4), (266, 1528), (300, 1532), (350, 1538), (400, 1543), (450, 1547), (500, 1549.6),
                (600, 1551.6), (700, 1553), (CX + 1, 1554)]
LIP_LINE = [(250, 1558.4), (300, 1560.6), (340, 1563), (380, 1567), (410, 1572), (430, 1581), (445, 1587.6), (470, 1590),
            (520, 1592), (600, 1594.6), (700, 1596.6), (CX, 1597)]
LIP_EDGE = [(370, 1601.8), (420, 1605), (500, 1609.4), (600, 1611.6), (700, 1612.8), (CX, 1613.6)]

LINES = {                                              # for tools/ends_view.py
    "hood line": (HOOD_LINE,), "hood-fender": (HOOD_FENDER,), "fender seam": (FENDER_SEAM,),
}


def half(path, smooth=True):
    """Left half given as a path between two points on the axis -> the whole symmetric shape."""
    pts = smooth_line(path) if smooth else path
    return poly(pts + [(FAR - x, y) for x, y in reversed(pts) if abs(x - CX) > 0.01])


def between(top, low):
    """Full-width band between two left-half lines that end on the axis."""
    return half(smooth_line(top)[::-1] + smooth_line(low), smooth=False)


def under(line, bottom=1700):
    return between(line, [(line[0][0], bottom), (CX, bottom)])


def bars(boxes):
    return unary_union([box(*b) for b in boxes])


def spec():
    outline = half(SIL)
    o = lambda g: g.intersection(outline)              # black floors stop at the silhouette
    both, L, sunk = PX.both, PX.layers, PX.sunk
    out_mm = PX.mm(outline.exterior.coords[:-1])

    # keyring tab at the height it has on the owner's model (53% of the car), level with the body
    hole_y = 0.53 * (BOT - 955)
    tab, tab_hole, fillets = keyring_tab_ref((172.8 - CX) * S, hole_y * S, out_mm)
    black = lambda name, z1, pts, holes=(): {"name": name, "color": "black", "z": [0, z1], "outline": pts,
                                             "holes": list(holes), "tol": 0.004}
    to_px = lambda pts: poly([(x / S + CX, BOT - y / S) for x, y in pts])
    tab_px = unary_union([to_px(tab)] + [to_px(f) for f in fillets])

    # --- panel lines -----------------------------------------------------------------------------------
    seams = both(unary_union([stroke(p, GROOVE_W) for p in (HOOD_LINE, HOOD_FENDER, FENDER_SEAM)]))
    caps = seams.difference(outline.buffer(-CAP_IN))
    notch = caps.intersection(tab_px).difference(outline)
    grille = half(GRILLE)

    # --- body steps: 3.2 ---------------------------------------------------------------------------------
    hood_side = both(poly([(259, 900), (259, 1018.6)] + smooth_line(HOOD_LINE)[8:] + [(CX, 1027), (CX, 900)]))
    dome = half([(CX, 900), (434, 900)] + smooth_line(DOME), smooth=False)
    plane = both(poly(PLANE)).difference(both(poly(smooth_line(HOOD_LINE) + [(458, 900), (225, 900)])))
    flare = both(poly(smooth_line(FLARE) + [(150, 1290), (150, 1090)]))
    middle = box(BUMPER_CORNER, 1310, FAR - BUMPER_CORNER, 1515)
    low = unary_union([hood_side.difference(dome), plane, flare, middle])

    gap = both(poly(smooth_line(GAP[:8]) + smooth_line(GAP[8:])))
    gap_blocks = both(unary_union([box(a, 1280, b, 1325) for a, b in GAP_BLOCKS])).intersection(gap)

    # --- headlight -----------------------------------------------------------------------------------------
    lamp = closed(LAMP)
    chamber = grow(lamp, -MIN_W)
    guide = opened(chamber.difference(closed(GUIDE_IN)), MIN_W)
    guide = max(pieces(guide), key=lambda p: p.area)
    rim = chamber.difference(grow(chamber, -MIN_W)).intersection(
        box(283, 1091, 366, 1181).union(box(346, 1170, 366, 1216))).difference(guide)
    eyes = unary_union([rounded(box(*e), 3) for e in EYES])
    rings = unary_union([rounded(grow(box(*e), MIN_W), 5) for e in EYES])
    dividers = bars([(253.6, 1102.6, 290, 1109), (253.6, 1148, 290, 1154.4)])
    lamp_white = unary_union([rim, rings, dividers, bars(LAMP_RIBS)]).difference(eyes)
    lamp_white = set_precision(lamp_white, 0.01)
    tile = rounded(box(253.6, 1115.4, 279, 1141.6), 1.5)

    # --- grille ---------------------------------------------------------------------------------------------
    inner = grow(grille, -FRAME_W)
    room = grow(inner, -MIN_W)                          # the bars stop 0.32 mm inside the frame, as on the car
    bar1 = half([(CX, 990), (430, 990)] + smooth_line(BAR1_LOW), smooth=False).intersection(room)
    face1 = half(BAR1_FACE + [(CX, 1090)], smooth=False).intersection(bar1)
    bar2 = between(BAR2_TOP, BAR2_LOW).intersection(room)
    face2 = between(BAR2_FACE, BAR2_LOW).intersection(room)
    bar3 = between(BAR3_TOP, BAR3_LOW).intersection(room)
    face3 = between(BAR3_FACE, BAR3_LOW).intersection(room)
    band3 = half(BAR3_BAND, smooth=False)
    mid = lambda x: box(x, 900, FAR - x, 1700)
    zone_up = between(BAR1_LOW, BAR2_TOP[1:]).intersection(room)
    zone_low = between(BAR2_LOW, BAR3_TOP[1:]).intersection(room)
    end_up = stroke(END_UP, MIN_W)
    in_up = poly(smooth_line(END_UP) + [(CX, 1120), (CX, 1060)])
    in_low = box(440, 1160, CX, 1230)
    line_up = unary_union([stroke(p, MIN_W) for p in SLATS_UP])
    line_low = unary_union([stroke(p, MIN_W) for p in SLATS_LOW])
    mesh = unary_union([both(line_up.intersection(in_up).union(end_up)).intersection(zone_up),
                        both(line_low.intersection(in_low).union(box(436.8, 1160, 443.2, 1230))).intersection(zone_low)])
    posts = both(unary_union([box(x - MIN_W / 2, 1060, x + MIN_W / 2, 1230) for x in POSTS]))
    posts = posts.intersection(zone_up.union(zone_low))
    panel = under(BAR3_LOW, 1320).intersection(room)
    openings = both(unary_union([rounded(box(*b), 3) for b in OPENINGS]))
    cx, cy, a, b = BADGE
    badge = ellipse(cx, cy, a, b, 160)
    blue = ellipse(cx, cy, *BADGE_IN, 160)
    surround = ellipse(*SURROUND, 160)
    pocket = grow_round(badge, CLEAR)
    camera = rounded(box(*CAMERA), 3)

    # --- bumper ------------------------------------------------------------------------------------------------
    pad = closed(PAD)
    intake = half(INTAKE, smooth=False)
    pads = both(pad)
    rail = between([(620, 1364), (CX, 1365)], [(620, 1371), (CX, 1371.6)]).intersection(intake)
    slats = unary_union([box(600, y - MIN_W / 2, FAR - 600, y + MIN_W / 2) for y in INTAKE_SLATS]).intersection(intake)
    sill = box(600, 1455, FAR - 600, 1480).intersection(intake)
    lip = box(600, 1463.2, FAR - 600, 1480).intersection(intake)
    fog = closed(FOG)
    lens = rounded(box(*FOG_LENS), 3)
    bulb = ellipse(293, 1385, 9.4, 9.4)
    flutes = bars([(266, 1360, 272.6, 1420), (308, 1360, 314.4, 1420)]).intersection(lens)

    valance = o(under(BUMPER_LOW))
    ledge = o(under(LEDGE, 1552))
    vseam = both(stroke(VALANCE_SEAM, GROOVE_W))
    lower_lip = o(under(VALANCE_SEAM[:-1] + [(CX, 1554)]))
    hook_pocket = both(closed(HOOK_POCKET))
    hook = both(rounded(box(*HOOK), 7.5))

    layers = [
        *L("Backing", "black", 0, BASE_TOP, outline),
        black("Keyring tab", 3.4, tab, [tab_hole]),
        *[black("Keyring tab fillet", 3.4, f) for f in fillets],
        *L("Body", BODY, BASE_TOP, 3.4, outline),
        *L("Body step", "void", 3.2, 4.0, o(low)),
        # panel lines, before every part they run into
        *L("Panel line end", "void", BASE_TOP, 4.0, caps, min_area=0.5),
        *L("Panel line", "black", 0, 2.5, o(seams)),
        *L("Panel line (gap)", "void", 2.5, 4.0, seams),
        *L("Keyring tab (seam end)", "black", 0, 3.4, notch, min_area=0.5),
        *sunk("Gap over the bumper", 2.4, o(gap)),
        *L("Gap block", "black", 0, 2.8, o(gap_blocks)),
        # headlights
        *sunk("Headlight housing", 3.0, both(lamp)),
        *L("Headlight chamber", "void", 2.2, 4.0, both(chamber)),
        *L("Headlight frame", "white", BASE_TOP, 2.8, both(lamp_white)),
        *L("Headlight reflector", "white", BASE_TOP, 2.6, both(tile)),
        *L("Headlight light guide", "orange", BASE_TOP, 3.0, both(guide)),
        *L("Headlight eye", "void", 0, 4.0, both(eyes)),
        # grille
        *L("Grille frame", "black", 0, 3.6, grille),
        *L("Grille (space)", "void", 2.0, 4.0, inner),
        *L("Grille post", "black", 0, 2.4, posts),
        *L("Grille slat", "black", 0, 2.6, mesh),
        *L("Grille lower panel", "black", 0, 2.6, panel),
        *L("Grille lower opening", "void", BASE_TOP, 4.0, openings.intersection(room)),
        *L("Badge plate", "black", 0, 2.6, bars(BADGE_PLATES)),
        *sunk("Camera", 2.8, camera),
        *sunk("Upper bar", 3.0, bar1),
        *L("Upper bar face", "black", 0, 3.2, face1),
        *sunk("Middle bar", 2.8, bar2),
        *L("Middle bar end", "black", 0, 3.0, face2),
        *L("Middle bar face", "black", 0, 3.2, face2.intersection(mid(FACET2))),
        *sunk("Lower bar", 2.8, bar3),
        *L("Lower bar bevel", "black", 0, 3.0, band3.union(face3)),
        *L("Lower bar face", "black", 0, 3.2, face3.intersection(mid(FACET3))),
        *L("Badge surround", "black", 0, 3.4, surround),
        *L("Badge pocket", "void", 2.4, 4.0, pocket, tol=0.002),
        *L("Badge", "blue", 2.4, 3.4, blue, tol=0.002),
        *L("Badge ring", "silver", 2.4, 3.6, badge.difference(blue), tol=0.002),
        # bumper
        *sunk("Bumper intake", 1.6, intake),
        *L("Intake slat", "black", 0, 2.6, slats),
        *L("Intake sill", "black", 0, 2.8, sill),
        *L("Intake sill edge", "black", 0, 3.0, lip.union(rail)),
        *L("Intake post", "black", 0, 3.0, both(box(*INTAKE_POST)).intersection(intake)),
        *sunk("Bumper pad", 3.4, pads),
        *L("Bumper pad face", "black", 0, 3.6, both(poly(PAD_FACE).intersection(pad))),
        *sunk("Fog lamp recess", 2.4, both(fog)),
        *L("Fog lamp recess floor", "black", 0, 2.6, both(poly(FOG_FLOOR).intersection(fog))),
        *L("Fog lamp bezel", "black", 0, 3.0, both(rounded(box(*FOG_BEZEL), 8))),
        *L("Fog lamp (space)", "void", 2.0, 4.0, both(lens)),
        *L("Fog lamp", "white", 2.0, 2.8, both(lens)),
        *L("Fog lamp flute", "void", 2.6, 4.0, both(flutes)),
        *L("Fog lamp bulb", "white", 2.0, 3.0, both(bulb)),
        # valance, lip and tow hooks
        *sunk("Valance", 2.8, valance),
        *L("Valance ledge", "black", 0, 3.0, ledge),
        *sunk("Lip", 3.2, lower_lip),
        *L("Lip below its crease", "void", 3.0, 4.0, under(LIP_LINE).intersection(lower_lip)),
        *L("Lip edge", "void", 2.8, 4.0, under(LIP_EDGE).intersection(lower_lip)),
        *L("Valance seam", "void", 2.4, 4.0, vseam),
        *sunk("Tow hook pocket", 2.0, hook_pocket),
        *L("Tow hook bracket", "black", 0, 2.4, both(bars(HOOK_BRACKET)).intersection(hook_pocket)),
        *L("Tow hook", "red", BASE_TOP, 3.2, hook),
    ]
    colors = {"black": [0.02, 0.02, 0.02], BODY: [0.961, 0.961, 0.961], "white": [0.93, 0.93, 0.93],
              "orange": [0.867, 0.486, 0.059], "red": [0.8, 0.05, 0.05], "blue": [0.004, 0.243, 0.945],
              "silver": [0.6, 0.6, 0.6]}
    return {"name": "ford_f150_2015", "planar": True, "colors": colors, "layers": layers}
