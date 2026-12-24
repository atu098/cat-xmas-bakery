# Draft notes
# Subject first: one very large orange tabby fills the centre, so the cat
# reads instantly even as a thumbnail in a side-by-side comparison.
# The secret is told three ways: a moonlit snowy window says it is night,
# the cat holds one paw to its mouth in a shush, and its wide eyes stare
# straight at the viewer as if it has just been caught in the act.
# The other paw is raised high with a tray of mince pies, which makes the
# cat look in charge rather than merely sitting among cakes.
# A tilted chef hat, green apron and red scarf give it a baker's uniform.
# The brick oven glows on the right with loaves inside, so the bakery is
# clearly working, not closed and cold.
# Shelves on the left carry jars and a gingerbread house; the counter in
# front is dusted with flour, paw prints, dough and a rolling pin.
# A wreath, two swags of coloured string lights, garland and a small
# Christmas tree supply the holiday warmth without stealing focus.
# Palette: deep teal night wall against amber oven light and orange fur,
# with red and green accents kept small and repeated for rhythm.
# Everything is drawn with plain shapes at twice final size and averaged
# down, which softens edges and gives a storybook illustration feel.
# No lettering anywhere: the shush paw and the moon carry the joke.
# A tiny mouse in a paper hat peeks from the flour sack as a quiet extra.

import math
import os
import struct
import zlib

W = 1000
H = 1000
SS = 2
CW = W * SS
CH = H * SS
canvas = bytearray(CW * CH * 3)


def blend_px(x, y, color, alpha=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if alpha >= 1.0:
            canvas[i] = color[0]
            canvas[i + 1] = color[1]
            canvas[i + 2] = color[2]
        elif alpha > 0.0:
            canvas[i] = int(canvas[i] * (1 - alpha) + color[0] * alpha)
            canvas[i + 1] = int(canvas[i + 1] * (1 - alpha) + color[1] * alpha)
            canvas[i + 2] = int(canvas[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x, y, w, h, color, alpha=1.0):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS), int((y + h) * SS)
    x0, x1 = max(0, x0), min(CW, x1)
    if x1 <= x0:
        return
    if alpha >= 1.0:
        row = bytes(color) * (x1 - x0)
        for yy in range(max(0, y0), min(CH, y1)):
            start = (yy * CW + x0) * 3
            canvas[start:start + len(row)] = row
    else:
        for yy in range(max(0, y0), min(CH, y1)):
            for xx in range(x0, x1):
                blend_px(xx, yy, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    x0 = int((cx - rx) * SS)
    x1 = int((cx + rx) * SS)
    y0 = int((cy - ry) * SS)
    y1 = int((cy + ry) * SS)
    for yy in range(max(0, y0), min(CH, y1 + 1)):
        dy = (yy / SS - cy) / ry
        if abs(dy) > 1:
            continue
        span = rx * math.sqrt(max(0.0, 1 - dy * dy))
        xa = max(0, int((cx - span) * SS))
        xb = min(CW - 1, int((cx + span) * SS))
        if xb < xa:
            continue
        if alpha >= 1.0:
            start = (yy * CW + xa) * 3
            canvas[start:start + (xb - xa + 1) * 3] = \
                bytes(color) * (xb - xa + 1)
        else:
            for xx in range(xa, xb + 1):
                blend_px(xx, yy, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
    n = len(points)
    for yy in range(max(0, y0), min(CH, y1 + 1)):
        y = yy / SS
        nodes = []
        for i in range(n):
            x1, yy1 = points[i]
            x2, yy2 = points[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                nodes.append(x1 + (y - yy1) / (yy2 - yy1) * (x2 - x1))
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            xa = int(nodes[k] * SS)
            xb = int(nodes[k + 1] * SS)
            for xx in range(max(0, xa), min(CW, xb + 1)):
                blend_px(xx, yy, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0],
             points[i + 1][1], width, color, alpha)


def rounded_rect(x, y, w, h, r, color, alpha=1.0):
    rect(x + r, y, w - 2 * r, h, color, alpha)
    rect(x, y + r, w, h - 2 * r, color, alpha)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, color, alpha)


def glow(cx, cy, r, color, strength=0.10):
    for i in range(6, 0, -1):
        circle(cx, cy, r * i / 6, color, strength)


# ---------- palette ----------
TEAL_D = (24, 52, 54)
TEAL = (34, 74, 72)
TEAL_L = (52, 102, 96)
CREAM = (252, 240, 214)
FLOUR = (255, 250, 238)
WOOD_D = (92, 52, 30)
WOOD = (138, 82, 44)
WOOD_L = (184, 122, 68)
RED = (178, 44, 40)
RED_L = (214, 74, 58)
GREEN = (38, 106, 62)
GREEN_L = (74, 152, 88)
GOLD = (240, 184, 72)
AMBER = (255, 166, 66)
ORANGE = (238, 140, 52)
ORANGE_L = (252, 178, 96)
ORANGE_D = (196, 96, 32)
PINK = (244, 150, 150)
BROWN = (110, 64, 34)
DARK = (42, 28, 22)
NIGHT = (26, 42, 78)
NIGHT_L = (52, 78, 128)

# ---------- background wall and floor ----------
for yy in range(CH):
    t = yy / CH
    if t < 0.78:
        c = tuple(int(TEAL[i] + (TEAL_D[i] - TEAL[i]) * t / 0.78)
                  for i in range(3))
    else:
        c = WOOD_D
    row = bytes(c) * CW
    canvas[yy * CW * 3:(yy + 1) * CW * 3] = row
# subtle wall planks
for x in range(60, 1000, 92):
    rect(x, 0, 3, 780, TEAL_D, 0.35)
# warm light pooling in the middle
glow(500, 430, 520, (255, 190, 110), 0.045)
glow(830, 520, 300, AMBER, 0.05)

# ---------- snowy arched window, upper left ----------
wx, wy, ww, wh = 58, 92, 238, 330
# frame
rounded_rect(wx - 14, wy - 14, ww + 28, wh + 28, 26, WOOD_D)
circle(wx + ww / 2, wy + 30, ww / 2 + 14, WOOD_D)
circle(wx + ww / 2, wy + 30, ww / 2, NIGHT)
rect(wx, wy + 30, ww, wh - 30, NIGHT)
# night gradient inside
for i in range(46):
    t = i / 46
    c = tuple(int(NIGHT_L[j] + (NIGHT[j] - NIGHT_L[j]) * t) for j in range(3))
    rect(wx + 6, wy + 40 + i * 7, ww - 12, 7, c, 0.55)
# moon and stars
glow(wx + 168, wy + 92, 62, (255, 240, 190), 0.10)
circle(wx + 168, wy + 92, 34, (252, 238, 190))
circle(wx + 152, wy + 82, 30, NIGHT_L, 0.85)
for sx, sy in ((40, 60), (86, 130), (196, 168), (52, 210), (210, 60), (120, 44)):
    circle(wx + sx, wy + sy, 3.2, CREAM)
    line(wx + sx - 8, wy + sy, wx + sx + 8, wy + sy, 2, CREAM, 0.7)
    line(wx + sx, wy + sy - 8, wx + sx, wy + sy + 8, 2, CREAM, 0.7)
# rooftops and snow outside
polygon([(wx, wy + 300), (wx + 70, wy + 252), (wx + 140, wy + 300),
         (wx + 140, wy + 330), (wx, wy + 330)], (18, 30, 58))
polygon([(wx + 110, wy + 312), (wx + 185, wy + 262), (wx + ww, wy + 312),
         (wx + ww, wy + 330), (wx + 110, wy + 330)], (22, 38, 70))
line(wx + 4, wy + 298, wx + 70, wy + 252, 9, FLOUR)
line(wx + 70, wy + 252, wx + 138, wy + 298, 9, FLOUR)
line(wx + 114, wy + 310, wx + 185, wy + 262, 9, FLOUR)
line(wx + 185, wy + 262, wx + ww - 4, wy + 310, 9, FLOUR)
for sx, sy in ((30, 170), (70, 230), (150, 205), (205, 240), (95, 285),
               (180, 140), (45, 120), (225, 190)):
    circle(wx + sx, wy + sy, 4.5, FLOUR, 0.95)
# window cross bars and sill with snow
rect(wx + ww / 2 - 6, wy - 40, 12, wh + 30, WOOD_D)
rect(wx, wy + 168, ww, 12, WOOD_D)
rounded_rect(wx - 26, wy + wh + 8, ww + 52, 24, 10, WOOD)
ellipse(wx + ww / 2, wy + wh + 12, ww / 2 + 18, 13, FLOUR)

# ---------- shelves with jars and gingerbread house, left ----------
def jar(cx, cy, w, h, fill, lid):
    rounded_rect(cx - w / 2, cy - h, w, h, 9, (226, 238, 232), 0.92)
    rounded_rect(cx - w / 2 + 5, cy - h * 0.72, w - 10, h * 0.66, 7, fill)
    rounded_rect(cx - w / 2 - 3, cy - h - 12, w + 6, 15, 6, lid)
    ellipse(cx - w / 5, cy - h * 0.55, 5, h * 0.24, FLOUR, 0.55)


def gingerbread_house(cx, base, s=1.0):
    w, h = 118 * s, 84 * s
    rect(cx - w / 2, base - h, w, h, (146, 86, 42))
    polygon([(cx - w / 2 - 14 * s, base - h), (cx, base - h - 58 * s),
             (cx + w / 2 + 14 * s, base - h)], (116, 62, 32))
    line(cx - w / 2 - 14 * s, base - h, cx, base - h - 58 * s, 10 * s, FLOUR)
    line(cx, base - h - 58 * s, cx + w / 2 + 14 * s, base - h, 10 * s, FLOUR)
    rounded_rect(cx - 17 * s, base - 52 * s, 34 * s, 52 * s, 14 * s, BROWN)
    circle(cx + 9 * s, base - 27 * s, 4 * s, GOLD)
    for dx in (-38, 38):
        rounded_rect(cx + dx * s - 13 * s, base - 66 * s, 26 * s, 26 * s,
                     6 * s, (255, 204, 110))
        line(cx + dx * s, base - 66 * s, cx + dx * s, base - 40 * s, 4 * s, BROWN)
    for dx, c in ((-48, RED_L), (-24, GREEN_L), (0, GOLD), (24, RED_L), (48, GREEN_L)):
        circle(cx + dx * s, base - h + 12 * s, 6 * s, c)


rect(44, 560, 268, 18, WOOD_D)
rect(44, 556, 268, 7, WOOD_L)
jar(96, 556, 52, 76, RED_L, GOLD)
jar(160, 556, 46, 62, (250, 220, 160), RED)
jar(218, 556, 50, 70, GREEN_L, GOLD)
jar(278, 556, 42, 56, (196, 120, 60), GREEN)
rect(44, 692, 268, 18, WOOD_D)
rect(44, 688, 268, 7, WOOD_L)
gingerbread_house(192, 688, 0.92)
jar(272, 688, 44, 60, (252, 240, 214), RED)

# ---------- brick oven, right ----------
ox, oy, ow, oh = 724, 300, 252, 452
rounded_rect(ox, oy, ow, oh, 30, (150, 76, 52))
rounded_rect(ox, oy, ow, 64, 30, (168, 90, 60))
for row in range(7):
    y = oy + 78 + row * 52
    rect(ox + 8, y, ow - 16, 5, (116, 54, 38), 0.8)
    for col in range(4):
        x = ox + 34 + col * 58 + (28 if row % 2 else 0)
        if x < ox + ow - 12:
            rect(x, y - 44, 5, 44, (116, 54, 38), 0.7)
# chimney
rect(ox + 168, oy - 96, 58, 110, (140, 70, 48))
rounded_rect(ox + 158, oy - 112, 78, 24, 8, (116, 54, 38))
ellipse(ox + 197, oy - 116, 44, 12, FLOUR)
for dx, dy, r in ((0, -150, 17), (18, -190, 23), (44, -236, 29)):
    circle(ox + 197 + dx, oy + dy, r, (226, 232, 230), 0.5)
# oven mouth with fire glow
ellipse(ox + ow / 2, oy + 238, 92, 118, (52, 26, 18))
ellipse(ox + ow / 2, oy + 248, 78, 102, (120, 48, 16))
glow(ox + ow / 2, oy + 286, 110, AMBER, 0.13)
ellipse(ox + ow / 2, oy + 318, 66, 34, (255, 140, 44))
ellipse(ox + ow / 2, oy + 322, 44, 24, (255, 196, 84))
for dx, hgt, c in ((-38, 52, (255, 120, 36)), (-12, 74, (255, 170, 60)),
                   (16, 62, (255, 140, 44)), (40, 44, (255, 190, 80))):
    polygon([(ox + ow / 2 + dx - 13, oy + 330), (ox + ow / 2 + dx, oy + 330 - hgt),
             (ox + ow / 2 + dx + 13, oy + 330)], c)
# loaves on the oven shelf inside
for dx in (-46, 0, 46):
    ellipse(ox + ow / 2 + dx, oy + 214, 30, 19, (226, 156, 76))
    line(ox + ow / 2 + dx - 13, oy + 206, ox + ow / 2 + dx - 4, oy + 198, 4, (160, 96, 40))
    line(ox + ow / 2 + dx + 3, oy + 206, ox + ow / 2 + dx + 12, oy + 198, 4, (160, 96, 40))
rect(ox + ow / 2 - 84, oy + 228, 168, 9, DARK)
# mantel garland and stockings
for i in range(13):
    gx = ox + 14 + i * 19
    gy = oy + 66 + math.sin(i / 12 * math.pi) * 20
    circle(gx, gy, 13, GREEN if i % 2 else GREEN_L)
    if i % 3 == 0:
        circle(gx, gy + 8, 5.5, RED_L)
for sx, c in ((ox + 40, RED), (ox + ow - 66, GREEN)):
    rounded_rect(sx, oy + 96, 30, 52, 10, c)
    ellipse(sx + 26, oy + 146, 20, 13, c)
    rounded_rect(sx - 3, oy + 90, 36, 15, 7, FLOUR)

# ---------- wreath above the cat ----------
wcx, wcy = 648, 118
for i in range(26):
    a = i / 26 * math.tau
    r = 66 + (7 if i % 2 else -4)
    circle(wcx + math.cos(a) * r, wcy + math.sin(a) * r, 19,
           GREEN if i % 2 else GREEN_L)
for i in range(12):
    a = i / 12 * math.tau + 0.3
    circle(wcx + math.cos(a) * 66, wcy + math.sin(a) * 66, 7, RED_L)
    circle(wcx + math.cos(a) * 66 - 2, wcy + math.sin(a) * 66 - 2, 2.4, FLOUR)
polygon([(wcx, wcy + 74), (wcx - 38, wcy + 52), (wcx - 34, wcy + 96)], RED)
polygon([(wcx, wcy + 74), (wcx + 38, wcy + 52), (wcx + 34, wcy + 96)], RED)
circle(wcx, wcy + 74, 11, RED_L)

# ---------- string lights ----------
def light_swag(x1, y1, x2, y2, sag, count):
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t + math.sin(t * math.pi) * sag))
    polyline(pts, 3.5, DARK, 0.85)
    bulb_cols = [(255, 196, 84), RED_L, (110, 210, 140), (120, 190, 255),
                 (255, 150, 190)]
    for i in range(count):
        t = (i + 0.5) / count
        bx = x1 + (x2 - x1) * t
        by = y1 + (y2 - y1) * t + math.sin(t * math.pi) * sag
        c = bulb_cols[i % len(bulb_cols)]
        glow(bx, by + 17, 30, c, 0.16)
        rect(bx - 4, by, 8, 10, DARK)
        ellipse(bx, by + 19, 9.5, 12, c)
        ellipse(bx - 3, by + 15, 3, 4.5, FLOUR, 0.85)


light_swag(6, 36, 500, 18, 74, 9)
light_swag(500, 18, 994, 40, 74, 9)

# ---------- small Christmas tree, far right foreground edge ----------
tx, tbase = 952, 800
rect(tx - 14, tbase - 44, 28, 46, BROWN)
for i, (tw, ty) in enumerate(((150, 800), (118, 716), (84, 638))):
    polygon([(tx - tw / 2, ty), (tx + tw / 2, ty), (tx, ty - 128)],
            GREEN if i % 2 == 0 else (32, 92, 54))
for dx, dy, c in ((-42, -70, RED_L), (30, -96, GOLD), (-18, -150, GOLD),
                  (38, -176, RED_L), (0, -216, (120, 190, 255)),
                  (-30, -196, RED_L), (14, -252, GOLD)):
    glow(tx + dx, tbase + dy, 17, c, 0.2)
    circle(tx + dx, tbase + dy, 7, c)
polygon([(tx, tbase - 330), (tx + 9, tbase - 306), (tx + 30, tbase - 304),
         (tx + 14, tbase - 292), (tx + 19, tbase - 270), (tx, tbase - 284),
         (tx - 19, tbase - 270), (tx - 14, tbase - 292), (tx - 30, tbase - 304),
         (tx - 9, tbase - 306)], GOLD)

# ---------- the cat ----------
cx, cy = 498, 452          # head centre
# tail curling out to the right, striped, with a bell
tail_pts = [(600, 700), (682, 690), (724, 622), (706, 548), (650, 522)]
polyline(tail_pts, 46, ORANGE)
polyline(tail_pts, 46, ORANGE)
for px, py in ((694, 668), (722, 604), (692, 542)):
    line(px - 16, py - 14, px + 16, py + 14, 13, ORANGE_D)
circle(648, 520, 17, GOLD)
circle(648, 527, 5, BROWN)
line(636, 514, 660, 514, 4, BROWN)
# body
ellipse(cx, 700, 168, 196, ORANGE)
ellipse(cx, 724, 112, 150, ORANGE_L)
# apron
polygon([(cx - 104, 612), (cx + 104, 612), (cx + 128, 830), (cx - 128, 830)], GREEN)
polygon([(cx - 104, 612), (cx + 104, 612), (cx + 112, 676), (cx - 112, 676)], GREEN_L)
rounded_rect(cx - 52, 716, 104, 76, 14, (30, 88, 50))
line(cx - 52, 740, cx + 52, 740, 5, GREEN_L)
# tiny gingerbread motif on the pocket (no lettering)
circle(cx, 756, 11, (190, 124, 66))
rounded_rect(cx - 9, 764, 18, 24, 8, (190, 124, 66))
circle(cx - 4, 753, 2.2, DARK)
circle(cx + 4, 753, 2.2, DARK)
# apron straps and neck scarf
line(cx - 96, 616, cx - 58, 552, 17, GREEN)
line(cx + 96, 616, cx + 58, 552, 17, GREEN)
ellipse(cx, 568, 104, 34, RED)
ellipse(cx, 556, 104, 30, RED_L)
polygon([(cx + 66, 578), (cx + 112, 578), (cx + 100, 662), (cx + 62, 640)], RED)
line(cx + 68, 646, cx + 100, 658, 6, GOLD)

# raised right arm holding a tray of mince pies
line(cx + 128, 646, cx + 238, 528, 54, ORANGE)
line(cx + 150, 622, cx + 196, 572, 15, ORANGE_D, 0.8)
# tray
ellipse(cx + 262, 500, 104, 22, (196, 204, 208))
ellipse(cx + 262, 494, 104, 20, (228, 234, 236))


def mince_pie(px, py, s=1.0):
    ellipse(px, py, 34 * s, 17 * s, (196, 128, 62))
    ellipse(px, py - 5 * s, 30 * s, 15 * s, (226, 164, 88))
    ellipse(px, py - 8 * s, 17 * s, 8.5 * s, (122, 62, 40))
    for dx in (-9, 0, 9):
        circle(px + dx * s, py - 9 * s, 3.4 * s, (84, 40, 30))
    line(px - 14 * s, py - 13 * s, px + 14 * s, py - 4 * s, 5 * s, (240, 196, 120))
    line(px - 14 * s, py - 4 * s, px + 14 * s, py - 13 * s, 5 * s, (240, 196, 120))


mince_pie(cx + 198, 482)
mince_pie(cx + 262, 470, 1.08)
mince_pie(cx + 326, 482)
# paw gripping the tray edge
ellipse(cx + 244, 516, 30, 22, ORANGE)
for dx in (-14, 0, 14):
    line(cx + 244 + dx, 502, cx + 244 + dx, 518, 4, ORANGE_D)

# left arm bent up to the mouth: the shush
line(cx - 132, 656, cx - 196, 566, 54, ORANGE)
line(cx - 196, 566, cx - 92, 508, 48, ORANGE)
ellipse(cx - 76, 500, 34, 40, ORANGE_L)
for dx in (-16, 0, 16):
    line(cx - 76 + dx, 472, cx - 76 + dx, 496, 4.5, ORANGE_D)
ellipse(cx - 76, 516, 15, 11, PINK, 0.9)

# ears
polygon([(cx - 128, cy - 74), (cx - 158, cy - 196), (cx - 48, cy - 138)], ORANGE)
polygon([(cx + 128, cy - 74), (cx + 158, cy - 196), (cx + 48, cy - 138)], ORANGE)
polygon([(cx - 120, cy - 96), (cx - 138, cy - 172), (cx - 70, cy - 128)], PINK)
polygon([(cx + 120, cy - 96), (cx + 138, cy - 172), (cx + 70, cy - 128)], PINK)
# head
ellipse(cx, cy, 152, 138, ORANGE)
ellipse(cx - 52, cy + 62, 74, 56, ORANGE_L)
ellipse(cx + 52, cy + 62, 74, 56, ORANGE_L)
ellipse(cx, cy + 86, 62, 44, (254, 220, 178))
# forehead and cheek stripes
for dx, ln in ((-52, 40), (-18, 52), (18, 52), (52, 40)):
    line(cx + dx, cy - 128, cx + dx * 0.82, cy - 128 + ln, 13, ORANGE_D)
for side in (-1, 1):
    line(cx + side * 146, cy + 6, cx + side * 112, cy + 16, 11, ORANGE_D)
    line(cx + side * 142, cy + 44, cx + side * 110, cy + 50, 11, ORANGE_D)
# wide caught-in-the-act eyes, pupils glancing at the viewer
for side in (-1, 1):
    ellipse(cx + side * 58, cy - 18, 34, 40, FLOUR)
    ellipse(cx + side * 58, cy - 16, 21, 27, (64, 132, 74))
    ellipse(cx + side * 58, cy - 16, 10, 20, (24, 26, 24))
    circle(cx + side * 58 - 8, cy - 30, 7, FLOUR)
    circle(cx + side * 58 + 7, cy - 4, 3.6, FLOUR)
    # raised brows
    polyline([(cx + side * 26, cy - 76), (cx + side * 58, cy - 88),
              (cx + side * 92, cy - 74)], 9, ORANGE_D)
# nose and small round surprised mouth
polygon([(cx - 17, cy + 44), (cx + 17, cy + 44), (cx, cy + 64)], (214, 92, 96))
ellipse(cx + 26, cy + 88, 15, 19, (120, 52, 44))
ellipse(cx + 26, cy + 96, 9, 9, PINK)
# whiskers, one dusted with flour
for side in (-1, 1):
    for dy, tilt in ((-6, -16), (12, 2), (30, 20)):
        line(cx + side * 78, cy + 48 + dy, cx + side * 196, cy + 48 + dy + tilt,
             4, FLOUR, 0.92)
# flour smudge on one cheek
ellipse(cx - 108, cy + 58, 30, 18, FLOUR, 0.75)
circle(cx - 84, cy + 44, 11, FLOUR, 0.7)
# the shush paw, redrawn in front of the cheek so the secret reads clearly:
# one toe pressed upright beside the mouth, pad facing the viewer
line(cx - 150, cy + 118, cx - 72, cy + 70, 44, ORANGE)
ellipse(cx - 60, cy + 56, 35, 42, ORANGE_L)
ellipse(cx - 60, cy + 56, 35, 42, ORANGE, 0.25)
for dx in (-18, 0, 18):
    line(cx - 60 + dx, cy + 24, cx - 60 + dx, cy + 50, 4.5, ORANGE_D)
ellipse(cx - 60, cy + 72, 16, 12, PINK, 0.95)
for dx, dy in ((-22, 48), (22, 48), (-12, 38), (12, 38)):
    ellipse(cx - 60 + dx, cy + dy, 7, 9, PINK, 0.9)

# tilted chef hat
hat_pts = [(cx - 108, cy - 118), (cx + 96, cy - 142), (cx + 104, cy - 196),
           (cx - 100, cy - 172)]
polygon(hat_pts, FLOUR)
for hx, hy, hr in ((-86, -196, 52), (-30, -224, 62), (34, -230, 64),
                   (88, -208, 50), (2, -196, 58)):
    circle(cx + hx, cy + hy, hr, FLOUR)
    circle(cx + hx - hr * 0.35, cy + hy - hr * 0.3, hr * 0.42, (255, 255, 252))
polyline([(cx - 104, cy - 150), (cx + 100, cy - 174)], 7, (222, 214, 196))
# holly sprig tucked in the hat band
for dx, dy in ((-14, 0), (14, -6), (0, 10)):
    ellipse(cx + 92 + dx, cy - 168 + dy, 17, 9, GREEN_L)
circle(cx + 92, cy - 164, 8, RED_L)
circle(cx + 104, cy - 156, 6.5, RED_L)

# ---------- counter ----------
rect(0, 812, 1000, 188, WOOD)
rect(0, 812, 1000, 20, WOOD_L)
rect(0, 832, 1000, 8, WOOD_D)
for x in range(70, 1000, 128):
    rect(x, 844, 5, 156, WOOD_D, 0.55)
for y in (896, 950):
    rect(0, y, 1000, 5, WOOD_D, 0.45)
# garland swag along the counter front
for i in range(34):
    gx = 18 + i * 29
    gy = 856 + math.sin(i / 33 * math.pi * 3) * 16
    circle(gx, gy, 12, GREEN if i % 2 else GREEN_L)
    if i % 4 == 1:
        circle(gx, gy + 9, 5.5, RED_L)
    if i % 4 == 3:
        glow(gx, gy + 4, 15, GOLD, 0.22)
        circle(gx, gy + 4, 4.6, GOLD)
# flour dust and paw prints on the counter top
ellipse(300, 820, 190, 17, FLOUR, 0.85)
ellipse(640, 822, 170, 15, FLOUR, 0.7)
ellipse(120, 824, 90, 12, FLOUR, 0.8)


def paw_print(px, py, s=1.0, alpha=0.95):
    ellipse(px, py, 13 * s, 10 * s, FLOUR, alpha)
    for dx, dy in ((-15, -11), (-5, -16), (6, -16), (16, -10)):
        ellipse(px + dx * s, py + dy * s, 5.2 * s, 7 * s, FLOUR, alpha)


paw_print(196, 822, 0.9)
paw_print(268, 830, 0.8)
paw_print(716, 824, 0.85)
paw_print(470, 828, 0.75, 0.8)

# rolling pin and dough, left of centre
ellipse(258, 798, 92, 26, (250, 232, 196))
ellipse(258, 792, 92, 24, (254, 242, 216))
line(176, 776, 340, 776, 34, WOOD_L)
line(176, 776, 340, 776, 12, (206, 152, 96))
line(146, 776, 182, 776, 17, WOOD_D)
line(334, 776, 370, 776, 17, WOOD_D)
# star cookie cutters in the dough
for dx in (-44, 6, 52):
    circle(258 + dx, 794, 13, (190, 196, 200))
    circle(258 + dx, 794, 9, (254, 242, 216))

# gingerbread people cooling on a tray, centre-left
def gingerbread_person(px, py, s=1.0):
    c = (166, 102, 52)
    circle(px, py - 34 * s, 15 * s, c)
    rounded_rect(px - 13 * s, py - 22 * s, 26 * s, 36 * s, 11 * s, c)
    line(px - 12 * s, py - 14 * s, px - 32 * s, py + 2 * s, 13 * s, c)
    line(px + 12 * s, py - 14 * s, px + 32 * s, py + 2 * s, 13 * s, c)
    line(px - 7 * s, py + 12 * s, px - 14 * s, py + 36 * s, 14 * s, c)
    line(px + 7 * s, py + 12 * s, px + 14 * s, py + 36 * s, 14 * s, c)
    circle(px - 5 * s, py - 37 * s, 2.6 * s, FLOUR)
    circle(px + 5 * s, py - 37 * s, 2.6 * s, FLOUR)
    polyline([(px - 6 * s, py - 29 * s), (px, py - 25 * s),
              (px + 6 * s, py - 29 * s)], 3.4 * s, FLOUR)
    circle(px, py - 8 * s, 4 * s, RED_L)
    circle(px, py + 4 * s, 4 * s, GREEN_L)


rounded_rect(386, 786, 196, 30, 12, (176, 184, 188))
rounded_rect(386, 782, 196, 14, 7, (206, 214, 218))
gingerbread_person(428, 766, 0.92)
gingerbread_person(486, 760, 1.0)
gingerbread_person(542, 766, 0.92)

# tiered cake stand with a Christmas cake, right of centre
line(676, 812, 676, 742, 13, GOLD)
ellipse(676, 816, 52, 11, GOLD)
ellipse(676, 744, 96, 18, (232, 236, 238))
ellipse(676, 738, 96, 16, FLOUR)
rounded_rect(600, 668, 152, 72, 16, (250, 238, 216))
rounded_rect(600, 668, 152, 30, 16, FLOUR)
for dx in (-58, -30, 0, 30, 58):
    ellipse(676 + dx, 700, 11, 17, FLOUR)
    circle(676 + dx, 660, 10, RED_L)
    circle(676 + dx - 3, 656, 3.2, FLOUR)
for dx in (-44, -15, 15, 44):
    ellipse(676 + dx, 652, 14, 8, GREEN_L)
# candle glow beside the cake
glow(806, 724, 66, (255, 196, 100), 0.16)
rounded_rect(794, 722, 25, 74, 8, RED)
rounded_rect(794, 722, 25, 16, 8, FLOUR)
ellipse(806, 704, 10, 19, (255, 176, 64))
ellipse(806, 708, 5.5, 11, (255, 226, 140))
ellipse(806, 800, 34, 9, GOLD)

# flour sack with the mouse assistant, far left
polygon([(52, 812), (66, 700), (150, 700), (166, 812)], (232, 216, 184))
polygon([(66, 700), (150, 700), (142, 664), (76, 664)], (244, 232, 202))
ellipse(109, 668, 42, 14, FLOUR)
paw_print(108, 756, 1.15, 0.55)
# mouse peeking out, wearing a paper hat
ellipse(109, 640, 27, 24, (168, 164, 172))
circle(86, 618, 14, (168, 164, 172))
circle(132, 618, 14, (168, 164, 172))
circle(86, 618, 8, PINK)
circle(132, 618, 8, PINK)
polygon([(84, 622), (134, 622), (109, 574)], FLOUR)
circle(98, 640, 4.6, DARK)
circle(120, 640, 4.6, DARK)
ellipse(109, 654, 6, 4.6, (214, 110, 116))
line(84, 652, 58, 646, 2.6, FLOUR, 0.9)
line(134, 652, 160, 646, 2.6, FLOUR, 0.9)
ellipse(84, 668, 11, 8, PINK)
ellipse(134, 668, 11, 8, PINK)

# hanging blank sign with a paw emblem, upper right of the window
line(356, 44, 356, 96, 5, DARK)
line(452, 44, 452, 96, 5, DARK)
rounded_rect(338, 94, 132, 84, 14, WOOD_D)
rounded_rect(348, 104, 112, 64, 10, (250, 238, 210))
ellipse(404, 144, 19, 15, BROWN)
for dx, dy in ((-24, -16), (-8, -24), (9, -24), (25, -15)):
    ellipse(404 + dx, 144 + dy, 7.5, 10, BROWN)

# soft vignette to settle the corners
for i in range(26):
    a = 0.028
    rect(0, i * 2, 1000, 2, (10, 18, 20), a * (1 - i / 26))
    rect(0, 998 - i * 2, 1000, 2, (10, 14, 12), a * (1 - i / 26))
    rect(i * 2, 0, 2, 1000, (10, 18, 20), a * (1 - i / 26))
    rect(998 - i * 2, 0, 2, 1000, (10, 18, 20), a * (1 - i / 26))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (y * SS) * CW * 3
        row1 = (y * SS + 1) * CW * 3
        for x in range(W):
            i0 = row0 + x * SS * 3
            i1 = row1 + x * SS * 3
            for ch in range(3):
                total = (canvas[i0 + ch] + canvas[i0 + 3 + ch] +
                         canvas[i1 + ch] + canvas[i1 + 3 + ch])
                raw.append(total // 4)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
