"""Toyota Highlander (XU70, 2020) front, body dark grey.

Photo: reference/toyota_highlander_2020_front.jpg (1598x2000 px, straight on, soft studio light).
Coordinates are photo pixels of the left half (the car's right side); the right half is its mirror
image round x = 799 (both sides agree to a pixel). The car is 1309 px wide = 62.5 mm, so a pixel is
0.048 mm. The keychain runs from the hood, cut 2 mm above the headlights, to the bottom of the
underbody panel; mirrors, windscreen and tyres (they show beside the lower bumper) are left off.

- Body 3.4. Steps 3.2: hood beside the raised middle, the dish in the hood's middle, the cheek under the
  headlight, and the scoop round the fog lamp that runs on as a ledge across the bumper; 3.0: the
  shaded pocket right round the fog lamp unit.
- Grooves 0.40 mm (black floor 2.5): hood line, seam from the lamp's inner tip to the grille, fender
  seams out to the side, the two tow hook covers, and the gap all round the grille's chrome.
- Headlights: black 3.0, chamber 2.4, chrome strip, two light guides, projector ring round a see-through
  eye, reflector band; amber side marker and lower reflector.
- Grille: chrome wing 3.8/3.6 with the blank badge oval 3.3 in it, surround 3.6/3.4, floor 2.0. The
  mesh is the car's own: every blade (3.0) was measured, the fine ribs between them (0.07 mm on the
  car) are 0.31 mm wide and lower (2.5).
- Lower bumper in black: intake with slats and posts, bar with its crest, slot, skirt, underbody.
The lamp chrome and the fog lamps are parts of their own, so they can be given another filament.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from keychain.parts import BASE_TOP, keyring_tab_ref  # noqa: E402
from keychain.shapes import (Scale, closed, ellipse, grow, grow_round, opened, pieces, poly,  # noqa: E402
                             rounded, smooth_line, stroke)

CX, BOT = 799.0, 1476.0         # symmetry axis and lowest point (px)
S = 62.5 / 1309.0               # mm per photo pixel
TOP = 845.0                     # where the hood is cut off (px)
GROOVE_W = 0.40 / S
MIN_W = 0.32 / S                # thinnest rib, wall or gap (6.7 px)
CAP_IN = 0.6
BODY = "body_dark_grey"
PX = Scale(CX, BOT, S)
FAR = 2 * CX

# --- outline: from the bottom centre round the left side to the top centre ------------------------
SIL = [(CX, 1468.5), (757, 1469), (752, 1467), (743, 1467), (736, 1471), (704, 1471), (700, 1468.2), (684, 1468.4),
       (675, 1469.5), (619, 1469.5), (614, 1467), (598, 1467), (590, 1472), (515, 1471.4), (508, 1467.4), (503, 1467.4),
       (497, 1471.4), (470, 1469.6), (465, 1476), (419, 1476), (300, 1476), (225, 1476), (212, 1474.6), (205, 1470),
       (201, 1462), (197.5, 1450), (195, 1441), (183, 1436.5), (175, 1432.4), (168.4, 1427), (164.4, 1420), (162.6, 1411),
       (162.6, 1400), (165.4, 1393.4), (171.3, 1389.2), (169.8, 1380), (167.4, 1370), (165.2, 1360), (164, 1350),
       (162.5, 1335), (160, 1318), (157.2, 1300), (154.6, 1280), (152.4, 1262), (150.8, 1248), (148.5, 1220), (146.7, 1190),
       (145, 1150), (144.5, 1122), (145, 1100), (146, 1080), (147, 1060), (148, 1036), (149.2, 1014), (150.3, 1000),
       (153.3, 980), (156, 970), (160, 960), (165.2, 950), (177.3, 930), (190.2, 910), (203.7, 892), (213, 882),
       (221.5, 872.4), (229, 864.4), (237, 857.4), (246, 851), (254, 847.2), (266, 845), (CX, 845)]

# --- hood and body -----------------------------------------------------------------------------------
HOOD_LINE = [(342, 937), (354, 930.6), (366, 927.4), (380, 926.8), (400, 927), (424, 927.2), (440, 926), (452, 924), (470, 919.2),
             (482, 916), (492, 914.2), (510, 913.6), (550, 912.4), (600, 911.2), (700, 909), (CX + 1, 908.4)]
NOSE_SEAM = [(441, 958.6), (450, 958.8), (460, 959.2), (474, 959.6)]
FENDER_SEAM = [(214, 974), (208, 977.4), (193, 985), (175, 998.4), (160, 1011.6), (150, 1022), (146, 1026.6),
               (136, 1038)]
RIDGE = [(438, 845), (452, 862), (468, 881), (480, 897), (490, 911), (503, 926), (520, 946), (526, 956)]
HOOD_DISH = [(699, 845), (706, 853), (715, 864), (726, 875), (738, 883), (752, 886.6), (CX, 887)]
CHEEK = [(200, 1021), (240, 1028), (300, 1039), (350, 1047.4), (378, 1052), (389, 1057), (393, 1066), (390, 1077),
         (380, 1087), (362, 1092.4), (330, 1093.6), (280, 1095), (245, 1097.4), (222, 1103), (206, 1111.4), (196, 1118),
         (189, 1106), (186.6, 1088), (188, 1064), (192.6, 1040)]
# crisp folds round the scoop: up from the bumper ledge round the fog lamp and back along its top edge
SCOOP_LOW = [(CX, 1247), (600, 1247), (470, 1246.6), (420, 1246.4), (400, 1247), (370, 1251.6), (345, 1261.6), (320, 1277),
             (290, 1295), (260, 1313), (235, 1326), (215, 1334), (200, 1336), (187, 1333.6), (181, 1324), (178, 1300),
             (177, 1250), (180, 1192), (184.6, 1164), (191, 1146), (200, 1130), (214, 1116), (232, 1108.4), (260, 1104.4),
             (300, 1102), (350, 1101), (374, 1102.6), (383, 1107)]
SCOOP_TOP = [(378, 1114), (364, 1121), (346, 1127), (326, 1133), (326.4, 1146), (328, 1165), (327, 1180), (326, 1191),
             (340, 1198.6), (360, 1204), (400, 1211.6), (440, 1215), (480, 1217.4), (600, 1221), (700, 1222), (CX, 1222)]
POCKET = [(196, 1290), (196, 1250), (199, 1190), (206, 1162), (205.6, 1147), (211, 1134), (221, 1125), (235, 1118),
          (250, 1115), (280, 1112.6), (330, 1111), (358, 1110.6), (352, 1116), (325, 1122.6), (315, 1131), (316, 1142),
          (318.6, 1155), (319.6, 1175), (318.4, 1190), (316, 1205), (309, 1221), (290, 1238), (260, 1255), (230, 1275),
          (205, 1297), (191, 1309)]
TOW = [(413, 1240), (413.4, 1226), (417, 1218.6), (425, 1215.2), (444, 1215), (460, 1216.4), (468, 1219.6), (472.4, 1227),
       (473, 1241), (472.4, 1258), (469, 1265.6), (461, 1269.4), (443, 1270), (425, 1269.4), (417, 1265.6), (413.6, 1258)]

# --- headlight -------------------------------------------------------------------------------------------
LAMP = [(222, 860), (229.4, 866), (230, 873), (233.6, 880), (240, 886.4), (250, 892.6), (262, 898.4), (280, 905), (300, 911),
        (320, 917), (340, 923), (352, 926), (370, 932.4), (390, 938.4), (410, 944), (430, 949.4), (440, 952.4), (447.6, 957),
        (440, 964), (430, 972.6), (420, 981.6), (410, 990), (400, 997.4), (390, 1005), (380, 1011), (370, 1014.6),
        (360, 1015.4), (350, 1014.6), (320, 1010.6), (290, 1006), (260, 1001), (240, 996.4), (225, 991.6), (215, 987),
        (210.4, 982.6), (208, 976), (207, 960), (206.6, 930), (207, 912), (208.4, 899), (207, 890), (200, 880)]
STRIP = [(240, 900.4), (254, 906), (270, 912), (300, 922.4), (330, 932.6), (360, 942), (390, 950.8), (420, 958.6),
         (431, 961.4)]
GUIDE_1 = [(240, 900), (241.6, 912), (246, 930), (252, 948), (262, 970.2), (294, 974.6), (321, 958)]
GUIDE_2 = [(324.4, 944.6), (332, 959), (342.6, 976.6), (348, 978.6), (355, 979), (383, 962)]
BAND = [(223, 973.6), (240, 978.6), (262, 984), (300, 990.6), (338, 995.4), (350, 996.4), (360, 995), (374, 987.6),
        (392, 975.6), (408, 965.6)]
EYE = (283, 945.2)
MARKER = [(216, 906), (222.6, 905.6), (226.4, 922), (232, 942), (240.6, 970.4), (242, 980), (228, 976.6), (223.4, 962),
          (220, 940), (217, 922)]
REFLECTOR = [(363, 996), (376, 989), (394, 977.4), (410, 967), (421, 971), (410, 982.4), (394, 994.6), (379, 1004.4),
             (369, 1006)]

# --- grille ------------------------------------------------------------------------------------------------
TRIM_TOP = [(CX, 948), (740, 948.2), (650, 949.6), (600, 951), (550, 952), (526, 952.4), (517, 954), (509, 959),
            (502, 965.4)]
WING_TOP = [(500, 965.2), (470, 961.6)]
WING_TIP = [(470, 965), (472.6, 970), (477, 974.4), (484, 977.6)]
WING_LOW = [(486, 978), (500, 980.4), (550, 985), (600, 990.4), (650, 995), (680, 998.4), (698, 1002.4), (712, 1009.4), (722, 1017.4),
            (732, 1026.8), (742, 1036.4), (752, 1043.6), (762, 1048.4), (775, 1050.8), (CX, 1051.4)]
WING_SPLIT = [(476, 968), (500, 971.4), (550, 976.4), (600, 981), (650, 985), (700, 989.4), (725, 992.8), (742, 993.6)]
SLOT = [(520, 965), (530, 960.4), (560, 959.6), (600, 959), (700, 956.6), (756, 956), (744, 967), (728, 976),
        (715, 978), (700, 977), (650, 975), (600, 973), (550, 970), (520, 968)]
BADGE = (799.0, 1002.0, 60.5, 41.6)
RIM_OUT = [(486, 979), (470, 995), (450, 1017), (430, 1045), (415, 1072), (406.4, 1095), (403.4, 1114), (405, 1131), (412, 1148),
           (422, 1162), (435, 1172.6), (450, 1178.8), (480, 1182), (550, 1185.6), (620, 1187.6), (700, 1188.6), (CX, 1189)]
RIM_IN = [(CX, 1170.6), (700, 1170), (620, 1169.4), (550, 1167.6), (500, 1165.4), (470, 1163.4), (453, 1161.4), (444, 1157.6),
          (436, 1151.6), (428, 1142), (421.6, 1129), (419.6, 1116), (421, 1105), (428, 1089), (438, 1070), (450, 1048),
          (465, 1025), (480, 1004), (494, 987), (506, 974)]
# blades of the mesh, column by column (px corners)
BLADES = [
    [(426, 1100.4), (455, 1101.8), (470, 1109.4), (426, 1108)], [(434, 1138.4), (472, 1140.4), (484, 1146.6), (440, 1145)],
    [(464, 1047), (476.6, 1036.4), (484, 1038), (504, 1050.4), (490, 1050)],
    [(458, 1077), (495, 1080.4), (517, 1091.4), (470, 1090)], [(474, 1118.4), (512, 1121.4), (530, 1129.4), (488, 1128)],
    [(494, 984), (541, 990), (556, 1003), (498, 1000)], [(490, 1023), (544, 1028.6), (564, 1040.4), (507, 1036.6)],
    [(506, 1066.6), (560, 1070.4), (576, 1080), (520, 1077.4)], [(521, 1106.4), (570, 1110), (587, 1117), (537, 1115.4)],
    [(540, 1144.2), (582, 1145.8), (598, 1153.4), (549, 1152.4)],
    [(553, 1006), (624, 1014.6), (648, 1028.4), (572, 1021)], [(567, 1048), (632, 1054), (655, 1065), (583, 1061.4)],
    [(577, 1087), (641, 1092.6), (665, 1101.4), (595, 1099.4)], [(591, 1125), (652, 1128.4), (672, 1135.6), (610, 1134)],
    [(632, 999.6), (690, 1006), (717, 1018.6), (656, 1011.4)], [(643, 1039.6), (721, 1047), (741, 1055.6), (660, 1050.4)],
    [(651, 1078.6), (721, 1082), (746, 1090), (672, 1089)], [(664, 1113.6), (731, 1117.6), (751, 1124.4), (680, 1123)],
    [(674, 1148), (735, 1150.6), (755, 1157), (695, 1155.4)],
    [(731, 1061.4), (CX, 1065), (CX, 1074.6), (760, 1074), (750, 1070)],
    [(740, 1096.6), (CX, 1097.8), (CX, 1106.8), (762, 1106.4)], [(744, 1131), (CX, 1132.2), (CX, 1140.4), (768, 1140)],
]
# thin ribs between the blades: hexagon outlines, each running into the corner of the next blade
RIBS = [
    [(430, 1086.4), (470, 1089)], [(433, 1112), (441, 1124), (488, 1127.4)], [(441, 1124), (434, 1132)],
    [(440, 1058), (490, 1062.4), (499, 1051)], [(471, 1090), (464, 1100.4), (506, 1103.4), (512, 1091)],
    [(489, 1128), (482, 1139), (520, 1142), (527, 1129)],
    [(494, 1000), (503, 1014), (572, 1020.6)], [(503, 1014), (489, 1023)],
    [(512, 1040), (521, 1054.4), (583, 1060.4)], [(521, 1054.4), (505, 1066)],
    [(523, 1080), (535, 1094), (595, 1098.4)], [(535, 1094), (522, 1105)],
    [(540, 1118), (550, 1131), (610, 1134.4)], [(550, 1131), (540, 1144)],
    [(572, 1021), (558, 1030), (626, 1036.4), (641, 1028)], [(583, 1062), (570, 1070.6), (634, 1075.4), (649, 1065)],
    [(596, 1099), (586, 1108.6), (645, 1112.4), (659, 1101)], [(611, 1134), (599, 1145), (656, 1147.4), (666, 1136)],
    [(657, 1013), (664, 1030.6), (745, 1038.4)], [(664, 1030.6), (647, 1040)],
    [(662, 1050), (674, 1067), (756, 1072.6)], [(674, 1067), (655, 1078)],
    [(673, 1089), (684, 1103), (762, 1106)], [(684, 1103), (666, 1114)],
    [(682, 1123), (693, 1136.6), (767, 1139.6)], [(693, 1136.6), (678, 1148)],
    [(758, 1073), (744, 1082.4), (CX, 1085.6)], [(763, 1106), (747, 1115.2), (CX, 1118)], [(768, 1140), (756, 1149.4), (CX, 1151.4)],
]
CAMERA = (789, 1070, 809, 1100)                        # its housing joins the two blades

# --- fog lamps -------------------------------------------------------------------------------------------------
FOG = [(194, 1288.6), (189.4, 1284.4), (187.4, 1276), (187, 1262), (187.4, 1245), (189, 1225), (191.4, 1200), (195, 1178),
       (200, 1160), (206, 1148), (214, 1138.4), (224, 1131.6), (236, 1127.6), (255, 1125.6), (275, 1125.4), (288, 1127),
       (295, 1130.6), (299, 1137), (302, 1150), (305, 1168), (306, 1178), (303.4, 1187.6), (297, 1196), (285, 1206.6),
       (265, 1224.6), (245, 1242.6), (225, 1260.6), (207, 1278), (200, 1286)]
FOG_VENT = [(212, 1187.6), (300, 1190), (300, 1290), (190, 1290), (204, 1262), (206, 1240), (208.4, 1210)]
FOG_SLATS = [1207.6, 1231.6]
FOG_LENS = (231.6, 1147.6, 283.4, 1178)
FOG_CORE = (250, 1140, 271, 1190)

# --- lower bumper ---------------------------------------------------------------------------------------------
WING_EDGE = [(150, 1380), (171, 1389), (180, 1394.6), (190, 1399.4), (200, 1402.6), (215, 1405.4), (230, 1407.2), (240, 1407.4)]
LOW_TOP = [(240, 1407.4), (250, 1396), (270, 1376), (290, 1358), (310, 1342.4), (330, 1327.4), (350, 1314), (370, 1303.4),
           (390, 1295.6), (410, 1291), (430, 1288.6), (450, 1287.8), (600, 1288), (CX, 1288)]
BAR_TOP = [(240, 1408.6), (256, 1406.4), (270, 1402), (285, 1397), (300, 1389.4), (310, 1384), (325, 1375), (340, 1366.8), (355, 1358.6),
           (370, 1354), (385, 1352), (400, 1351.8), (CX, 1352)]
BAR_CREST = [(171, 1397), (190, 1407), (215, 1412.8), (240, 1414.6), (256, 1412.6), (270, 1408.4), (285, 1403.4), (300, 1395.6), (320, 1384.4), (340, 1373.8),
             (355, 1367.4), (370, 1364), (385, 1362.6), (400, 1362), (CX, 1362)]
BAR_LOW = [(195, 1441), (210, 1445), (225, 1448.4), (240, 1449.8), (258, 1449.6), (266, 1442), (280, 1428.4), (290, 1419.4), (300, 1411.4), (310, 1403.8), (320, 1397), (330, 1391),
           (340, 1386.4), (350, 1382.4), (365, 1378), (385, 1374.6), (400, 1373.6), (CX, 1373.4)]
SKIRT_TOP = [(268, 1452), (274, 1443), (281, 1436), (290, 1428.4), (300, 1420.8), (310, 1413.2), (320, 1406.6), (330, 1401),
             (340, 1396.6), (350, 1393.4), (365, 1390.6), (385, 1389), (400, 1388.6), (CX, 1388.6)]
SKIRT_CREASE = [(268, 1441), (300, 1438.6), (350, 1436), (400, 1434), (500, 1433.2), (CX, 1433)]
LOW_SLATS = [[(340, 1316), (400, 1317), (CX + 1, 1318.4)], [(320, 1333), (400, 1334), (600, 1335.4), (CX + 1, 1336)],
             [(290, 1350.6), (364, 1351)], [(270, 1367.4), (345, 1367.4)], [(250, 1384.2), (320, 1384.2)]]
LOW_POSTS = [494, 595, 695, 799]
DEEP = 521                                             # the intake is shallower outside this line
LINER = [(219, 1440), (223, 1452), (230, 1462), (238, 1468.4), (300, 1469), (318, 1469), (300, 1450), (286, 1440)]
UNDER = [(284, 1449), (320, 1450), (331, 1470), (439, 1470), (446, 1444), (CX + 1, 1444), (CX + 1, 1500), (190, 1500),
         (190, 1449)]
TONGUES = [(538, 1444, 577, 1461), (691, 1444, 732, 1461)]

LINES = {                                              # for tools/ends_view.py
    "hood line": (HOOD_LINE,), "nose seam": (NOSE_SEAM,), "fender seam": (FENDER_SEAM,),
}


def half(path, smooth=True):
    """Left half given as a path between two points on the axis -> the whole symmetric shape."""
    pts = smooth_line(path) if smooth else path
    return poly(pts + [(FAR - x, y) for x, y in reversed(pts) if abs(x - CX) > 0.01])


def between(top, low):
    """Full-width band between two left-half lines that end on the axis."""
    return half(smooth_line(top)[::-1] + smooth_line(low), smooth=False)


def under(line, bottom=1600):
    return between(line, [(line[0][0], bottom), (CX, bottom)])


def filled(g, w):
    """g with every gap narrower than w px closed."""
    return grow(grow(g, w / 2), -w / 2).union(g)


def spec():
    outline = half(SIL)
    o = lambda g: g.intersection(outline)              # black floors stop at the silhouette
    both, L, sunk = PX.both, PX.layers, PX.sunk
    out_mm = PX.mm(outline.exterior.coords[:-1])

    # keyring tab as on the reference models, hole at 51% of the height, level with the body
    hole_y = 0.51 * (BOT - TOP)
    tab, tab_hole, fillets = keyring_tab_ref((144.6 - CX) * S, hole_y * S, out_mm)
    black = lambda name, z1, pts, holes=(): {"name": name, "color": "black", "z": [0, z1], "outline": pts,
                                             "holes": list(holes), "tol": 0.004}
    to_px = lambda pts: poly([(x / S + CX, BOT - y / S) for x, y in pts])
    tab_px = unary_union([to_px(tab)] + [to_px(f) for f in fillets])

    # --- grille outlines (the groove round the chrome belongs to the panel lines) -------------------------
    badge = ellipse(*BADGE, 160)
    wing = half([(CX, 953), (780, 953.2), (765, 954.6), (752, 958.6), (740, 966.4), (726, 974.4), (715, 976), (700, 975.6),
                 (650, 973.6), (600, 971), (550, 967.6)] + WING_TOP + WING_TIP + WING_LOW)
    upper = half(smooth_line(TRIM_TOP) + [(502, 975), (CX, 975)], smooth=False)
    slot = both(opened(closed(SLOT).difference(wing), 0.7 * MIN_W))
    trim = upper.difference(slot).difference(wing)
    thin = trim.intersection(box(753, 940, FAR - 753, 975))
    wing, trim = wing.union(thin.buffer(0.05)), trim.difference(thin)   # too narrow for a step of its own
    rim_out = half(smooth_line(RIM_OUT)[::-1] + [(500, 976), (CX, 976)], smooth=False)
    rim_in = half(smooth_line(RIM_IN) + [(CX, 974)], smooth=False)
    chrome_all = unary_union([wing, upper, rim_out])
    channel = grow(chrome_all, MIN_W)
    rim = rim_out.difference(rim_in).difference(grow(wing, MIN_W)).difference(upper)
    rim = unary_union(pieces(rim, 200))
    rim_edge = rim.difference(grow(rim_out, -MIN_W))
    lower_face = opened(wing.intersection(under(WING_SPLIT[:-1] + [(742, 993.6), (CX, 993.6)])), MIN_W)
    inner = rim_in.difference(grow(wing, 0.0))

    blades = both(unary_union([opened(poly(b), MIN_W * 0.75) for b in BLADES]))
    ribs = both(unary_union([stroke(r, MIN_W, smooth=False) for r in RIBS]))
    camera = box(*CAMERA)
    frame = inner.difference(grow(inner, -MIN_W))
    near = 0.85 * MIN_W                                # what counts as a crumb or a hairline gap
    net = filled(unary_union([blades, ribs, camera, frame]).intersection(inner), near).intersection(inner)
    floor = inner.difference(net)
    net = net.union(floor.difference(opened(floor, near)).buffer(0.05))
    blades = blades.intersection(grow(inner, -MIN_W))
    low = net.difference(blades)                       # crumbs of rib along a blade go
    net = net.difference(unary_union(pieces(low.difference(grow(opened(low, near), 0.3)), 6)))

    # --- panel lines ------------------------------------------------------------------------------------------
    tow = closed(TOW)
    ring = grow(tow, GROOVE_W / 2).difference(grow(tow, -GROOVE_W / 2))
    seams = both(unary_union([stroke(p, GROOVE_W) for p in (HOOD_LINE, NOSE_SEAM, FENDER_SEAM)] + [ring])).union(channel)
    caps = both(stroke(FENDER_SEAM, GROOVE_W)).difference(outline.buffer(-CAP_IN))
    notch = caps.intersection(tab_px).difference(outline)

    # --- body steps ----------------------------------------------------------------------------------------------
    hood_side = both(poly([(150, 820), (438, 820)] + smooth_line(RIDGE) + [(526, 966), (150, 966)]))
    hood_side = hood_side.intersection(half([(CX, 800), (222, 800), (222, 900), (300, 935), (448, 956), (500, 964), (CX, 964)], smooth=False))
    dish = half([(CX, 820), (699, 820)] + smooth_line(HOOD_DISH), smooth=False)
    scoop = half(smooth_line(SCOOP_LOW) + smooth_line(SCOOP_TOP), smooth=False)
    pocket = both(closed(POCKET))
    cheek = both(closed(CHEEK))

    # --- headlight ------------------------------------------------------------------------------------------------
    lamp = closed(LAMP).intersection(outline.buffer(3))
    strip = stroke(STRIP, MIN_W)
    guides = unary_union([strip, stroke(GUIDE_1[:5], MIN_W).union(stroke(GUIDE_1[4:], MIN_W, smooth=False)),
                          ellipse(262, 970.2, MIN_W / 2, MIN_W / 2, 24), stroke(GUIDE_2, MIN_W)])
    guides = guides.intersection(poly([(200, 1100), (200, 897), (238, 897)] + [(x, y - MIN_W / 2) for x, y in smooth_line(STRIP)]
                                      + [(500, 975), (500, 1100)]))
    eye = ellipse(*EYE, 11, 11, 64)
    eye_ring = ellipse(*EYE, 11 + MIN_W, 11 + MIN_W, 64)
    dot = ellipse(353, 959.6, 7.8, 7.8, 48)
    band = stroke(BAND, MIN_W + 0.6)
    marker = closed(MARKER)
    reflector = closed(REFLECTOR)
    above = both(lamp.intersection(poly([(236, 860)] + [(238, 897)] + [(x, y - MIN_W / 2) for x, y in smooth_line(STRIP)]
                                        + [(440, 962), (470, 957), (470, 860)])))
    chamber = poly(smooth_line(GUIDE_1[:5]) + [(262, 970.2), (258, 983)] + [p for p in smooth_line(BAND) if p[0] > 259] + smooth_line(STRIP)[::-1])
    solid = unary_union([guides, band, eye_ring, dot])
    chamber = opened(chamber.difference(solid), MIN_W).union(solid.intersection(chamber))
    groove_low = lamp.difference(grow(lamp, -MIN_W)).intersection(
        poly([(200, 978), (300, 985), (366, 1000), (446, 940), (470, 950), (470, 1100), (200, 1100)]))

    # --- fog lamp ---------------------------------------------------------------------------------------------------
    fog = closed(FOG)
    fog_line = fog.difference(grow(fog, -MIN_W))
    vent = opened(poly(FOG_VENT).intersection(grow(fog, -2 * MIN_W - 0.4)), MIN_W)
    fog_slats = unary_union([box(180, y - MIN_W / 2, 310, y + MIN_W / 2) for y in FOG_SLATS]).intersection(vent)
    lens = rounded(box(*FOG_LENS), 8)
    core = box(*FOG_CORE).intersection(lens)

    # --- lower bumper ------------------------------------------------------------------------------------------------
    lower = o(half([(CX, 1288)] + smooth_line(LOW_TOP)[::-1][1:] + smooth_line(WING_EDGE)[::-1][1:]
                   + [(150, 1500), (CX, 1500)], smooth=False))
    intake = between(LOW_TOP, BAR_TOP)
    bar = o(between([(150, 1380), (165, 1386)] + WING_EDGE[1:-1] + BAR_TOP, [(150, 1380), (150, 1440)] + BAR_LOW))
    bar_top = bar.difference(under([(150, 1386)] + BAR_CREST))
    slats = both(unary_union([stroke(p, MIN_W) for p in LOW_SLATS])).intersection(intake)
    opening = opened(intake.difference(both(stroke(LOW_TOP, 2.7 * MIN_W))).difference(slats), 1.15 * MIN_W)
    opening = unary_union(pieces(opening.intersection(box(264, 1200, FAR - 264, 1500)), 110))
    posts = both(unary_union([box(x - MIN_W / 2, 1290, x + MIN_W / 2, 1390) for x in LOW_POSTS]))
    channel_low = between(BAR_LOW[4:], SKIRT_TOP)
    deep = box(DEEP, 1280, FAR - DEEP, 1400)
    skirt = under(SKIRT_TOP)
    skirt_lip = skirt.intersection(both(stroke(SKIRT_TOP[:-1] + [(CX + 1, 1388.6)], 2 * MIN_W)))
    below = skirt.intersection(under(SKIRT_CREASE))
    corner = lower.difference(bar).difference(skirt).difference(intake).difference(channel_low).intersection(box(0, 1436, FAR, 1500))
    liner = both(closed(LINER))
    base = both(poly(UNDER))
    tongues = both(unary_union([box(*b) for b in TONGUES]))

    layers = [
        *L("Backing", "black", 0, BASE_TOP, outline),
        black("Keyring tab", 3.4, tab, [tab_hole]),
        *[black("Keyring tab fillet", 3.4, f) for f in fillets],
        *L("Body", BODY, BASE_TOP, 3.4, outline),
        *L("Body step", "void", 3.2, 4.0, o(unary_union([hood_side, dish, scoop, cheek]))),
        *L("Fog lamp pocket", "void", 3.0, 4.0, pocket),
        # panel lines, before every part they run into
        *L("Panel line end", "void", BASE_TOP, 4.0, caps, min_area=0.5),
        *L("Panel line", "black", 0, 2.5, o(seams)),
        *L("Panel line (gap)", "void", 2.5, 4.0, seams),
        *L("Keyring tab (seam end)", "black", 0, 3.4, notch, min_area=0.5),
        # headlights
        *sunk("Headlight housing", 3.0, o(both(lamp))),
        *L("Headlight gap", "void", 2.6, 4.0, unary_union([above, both(groove_low)])),
        *L("Headlight chamber", "void", 2.4, 4.0, both(chamber)),
        *L("Headlight marker", "orange", BASE_TOP, 3.0, both(unary_union([marker, reflector]))),
        *L("Headlight reflector band", "headlight_chrome", BASE_TOP, 3.0, both(band)),
        *L("Headlight light guide", "headlight_chrome", BASE_TOP, 3.2, both(guides)),
        *L("Headlight projector", "headlight_chrome", BASE_TOP, 3.0, both(eye_ring.union(dot))),
        *L("Headlight eye", "void", 0, 4.0, both(eye)),
        # grille
        *sunk("Grille floor", 2.0, inner),
        *L("Grille rib", "black", 0, 2.5, net),
        *L("Grille camera", "black", 0, 2.8, camera),
        *L("Grille blade", "black", 0, 3.0, blades),
        *sunk("Grille slot", 2.2, slot),
        *L("Grille surround", "chrome", BASE_TOP, 3.6, rim),
        *L("Grille surround edge", "void", 3.4, 4.0, rim_edge),
        *L("Grille trim", "chrome", BASE_TOP, 3.6, trim),
        *L("Grille wing", "chrome", BASE_TOP, 3.8, wing),
        *L("Grille wing lower face", "void", 3.6, 4.0, lower_face),
        *sunk("Badge", 3.3, badge, tol=0.002),
        # fog lamps
        *sunk("Fog lamp line", 2.6, both(fog)),
        *L("Fog lamp unit", "black", 0, 3.0, both(grow(fog, -MIN_W))),
        *L("Fog lamp vent", "void", 2.0, 4.0, both(vent)),
        *L("Fog lamp slat", "black", 0, 2.8, both(fog_slats)),
        *L("Fog lamp", "fog_chrome", 2.0, 3.0, both(lens)),
        *L("Fog lamp core", "fog_chrome", 2.0, 3.2, both(core)),
        # lower bumper
        *sunk("Lower bumper", 2.4, lower),
        *L("Corner under the bar", "black", 0, 2.6, corner),
        *L("Wheel arch liner", "black", 0, 2.8, liner.intersection(corner)),
        *L("Intake frame", "black", 0, 2.8, grow(intake, 1.5).intersection(lower)),
        *L("Bumper edge", "black", 0, 3.0, lower.intersection(both(stroke(WING_EDGE, 11).union(box(236, 1402, 264, 1412))))),
        *L("Intake frame end", "black", 0, 3.0, intake.difference(box(270, 1200, FAR - 270, 1500))),
        *L("Intake opening", "void", 2.0, 4.0, opening),
        *L("Intake opening, deep", "void", BASE_TOP, 4.0, opening.intersection(deep)),
        *L("Intake post", "black", 0, 2.4, posts.intersection(opening)),
        *L("Slot under the bar", "void", 2.4, 4.0, channel_low),
        *L("Slot under the bar, deep", "void", BASE_TOP, 4.0, channel_low.intersection(deep)),
        *L("Slot post", "black", 0, 2.4, posts.intersection(channel_low)),
        *L("Skirt", "black", 0, 3.4, o(skirt)),
        *L("Skirt lip", "void", 3.2, 4.0, skirt_lip),
        *L("Under the skirt's crease", "void", 3.0, 4.0, below),
        *L("Underbody", "void", 2.8, 4.0, base.intersection(skirt)),
        *L("Underbody edge", "void", 2.6, 4.0, both(box(150, 1469, 467, 1490))),
        *L("Underbody rib", "black", 0, 3.0, tongues),
        *L("Bumper bar", "black", 0, 3.4, bar),
        *L("Bumper bar top", "void", 3.0, 4.0, bar_top),
    ]
    silver = [0.957, 0.957, 0.957]
    colors = {"black": [0.02, 0.02, 0.02], BODY: [0.271, 0.271, 0.271], "chrome": silver, "headlight_chrome": silver,
              "fog_chrome": silver, "orange": [0.867, 0.486, 0.059]}
    return {"name": "toyota_highlander_2020", "planar": True, "colors": colors, "layers": layers}
