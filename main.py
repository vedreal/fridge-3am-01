#!/usr/bin/env python3
"""The Fridge at 3 A.M.: a cheese DJ throws a shelf party while the milk
stands guard and the clock reads 3:00.

Stdlib only (the kit does not guarantee PIL): a bytearray canvas, hand-rolled
raster shapes, a tiny 5x7 bitmap font, and a zlib+struct PNG encoder.
Writes /output/entry.png, 1024x1024, well under the 1 MiB gate.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            cx = min(max(x, x0 + r), x1 - r - 1)
            cy = min(max(y, y0 + r), y1 - r - 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, thick, color, alpha=1.0):
    for y in range(max(0, cy - r - thick), min(H, cy + r + thick + 1)):
        for x in range(max(0, cx - r - thick), min(W, cx + r + thick + 1)):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r + thick:
                blend(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if y1 != y2 and min(y1, y2) <= y < max(y1, y2):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def line(x1, y1, x2, y2, thick, color, alpha=1.0):
    steps = max(1, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t), thick, color, alpha)


def arc(cx, cy, r, a0, a1, thick, color):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), thick, color)


FONT = {
    "3": ["01110", "10001", "00001", "00110", "00001", "10001", "01110"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00110", "00110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, color):
    cx = x
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, color)
        cx += 6 * scale
    return cx - x


def face(cx, cy, eye_dx, eye_r, dark=(30, 25, 40), smile_r=16, happy=True):
    circle(cx - eye_dx, cy, eye_r, dark)
    circle(cx + eye_dx, cy, eye_r, dark)
    circle(cx - eye_dx + eye_r // 3, cy - eye_r // 3, max(2, eye_r // 3), (255, 255, 255))
    circle(cx + eye_dx + eye_r // 3, cy - eye_r // 3, max(2, eye_r // 3), (255, 255, 255))
    if happy:
        arc(cx, cy + 6, smile_r, math.radians(25), math.radians(155), 4, dark)
    else:
        line(cx - smile_r // 2, cy + smile_r, cx + smile_r // 2, cy + smile_r, 4, dark)


def music_note(x, y, s, color):
    ellipse(x, y, 12 * s // 2, 9 * s // 2, color)
    line(x + 5 * s, y, x + 5 * s, y - 34 * s // 2, 3, color)
    polygon([(x + 5 * s, y - 17 * s), (x + 17 * s, y - 12 * s),
             (x + 17 * s, y - 4 * s), (x + 5 * s, y - 9 * s)], color)


def draw():
    # Dark kitchen: vertical gradient wall, floor band.
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1, (int(16 + 10 * t), int(18 + 8 * t), int(46 - 14 * t)))
    rect(0, 900, W, H, (24, 20, 44))
    # Faint wall tiles.
    for gx in range(0, W, 128):
        rect(gx, 0, gx + 2, 900, (40, 44, 84), 0.35)
    for gy in range(0, 900, 128):
        rect(0, gy, W, gy + 2, (40, 44, 84), 0.35)

    # Window with moon, top left.
    rrect(52, 56, 196, 216, 14, (70, 60, 110))
    rrect(64, 68, 184, 204, 10, (18, 24, 66))
    circle(146, 108, 26, (250, 240, 190))
    circle(134, 100, 22, (18, 24, 66))
    for sx, sy in [(88, 92), (104, 150), (168, 168), (84, 182)]:
        circle(sx, sy, 3, (255, 255, 220))

    # Glow spilling from the fridge onto the floor.
    ellipse(512, 948, 360, 52, (140, 220, 235), 0.28)
    ellipse(512, 948, 240, 34, (190, 245, 250), 0.30)

    # Fridge body and glowing interior.
    rrect(226, 96, 798, 944, 36, (168, 196, 214))
    rrect(226, 96, 798, 944, 36, (120, 160, 190), 0.0)
    for y in range(128, 912):
        t = (y - 128) / 784
        rect(258, y, 766, y + 1,
             (int(214 - 40 * t), int(246 - 30 * t), int(248 - 26 * t)))
    rrect(258, 128, 766, 912, 24, (255, 255, 255), 0.0)
    # Interior side shading.
    rect(258, 128, 282, 912, (150, 205, 225), 0.55)
    rect(742, 128, 766, 912, (150, 205, 225), 0.55)
    # Open door edge on the right with bottle shelves.
    polygon([(798, 130), (872, 196), (872, 878), (798, 912)], (140, 178, 202))
    polygon([(812, 210), (856, 240), (856, 850), (812, 872)], (196, 232, 242))
    for by, bc in [(300, (230, 90, 90)), (470, (250, 180, 60)), (640, (110, 200, 130))]:
        rrect(820, by, 850, by + 92, 8, bc)
        rect(828, by - 18, 842, by + 2, bc)
    # Handle.
    rrect(768, 420, 784, 620, 8, (90, 120, 150))

    # Shelves.
    for sy in (352, 656, 884):
        rect(266, sy, 758, sy + 14, (170, 220, 235))
        rect(266, sy + 14, 758, sy + 20, (130, 190, 215))

    # String lights across the top of the interior.
    bulb_colors = [(255, 120, 140), (255, 200, 80), (120, 230, 160),
                   (120, 190, 255), (210, 140, 255)]
    for i in range(11):
        bx = 300 + i * 43
        by = 168 + int(26 * math.sin(i / 10 * math.pi))
        if i:
            line(bx - 43, 168 + int(26 * math.sin((i - 1) / 10 * math.pi)), bx, by,
                 2, (90, 110, 140))
        circle(bx, by + 10, 13, bulb_colors[i % 5], 0.35)
        circle(bx, by + 10, 7, bulb_colors[i % 5])

    # Top shelf: milk carton guard (left) with sunglasses and flashlight.
    polygon([(312, 352), (312, 256), (346, 222), (380, 256), (380, 352)], (250, 250, 248))
    polygon([(312, 256), (346, 222), (380, 256)], (90, 150, 230))
    rect(312, 316, 380, 352, (90, 150, 230))
    rect(312, 256, 380, 264, (90, 150, 230))
    rrect(322, 262, 344, 282, 6, (25, 25, 40))
    rrect(350, 262, 372, 282, 6, (25, 25, 40))
    line(344, 270, 350, 270, 3, (25, 25, 40))
    ellipse(326, 292, 9, 7, (60, 60, 80), 0.85)   # cow spot: it is milk
    line(334, 300, 358, 300, 4, (25, 25, 40))
    line(380, 318, 412, 300, 7, (250, 250, 248))
    polygon([(420, 292), (466, 270), (466, 326), (420, 310)], (255, 226, 120), 0.55)
    rrect(404, 290, 424, 312, 4, (60, 60, 80))
    # Sleeping egg carton (right) with Zzz dots.
    rrect(612, 296, 742, 352, 12, (232, 214, 190))
    for ex in (640, 678, 714):
        ellipse(ex, 300, 20, 16, (252, 248, 238))
    arc(660, 322, 12, math.radians(20), math.radians(160), 3, (120, 100, 80))
    arc(706, 322, 12, math.radians(20), math.radians(160), 3, (120, 100, 80))
    for divx in (659, 696):
        rect(divx, 306, divx + 3, 348, (205, 185, 155))
    for zx, zy, zr in [(736, 262, 5), (752, 240, 7), (772, 214, 9)]:
        circle(zx, zy, zr, (150, 190, 240), 0.8)

    # Disco ball above the DJ, with light beams.
    line(512, 366, 512, 378, 3, (120, 130, 160))
    polygon([(512, 430), (316, 656), (478, 656)], (255, 120, 185), 0.28)
    polygon([(512, 430), (546, 656), (708, 656)], (90, 200, 255), 0.28)
    circle(512, 424, 50, (215, 224, 242))
    for dy in (-36, -18, 0, 18, 36):
        wdt = int(math.sqrt(max(0, 50 ** 2 - dy ** 2))) - 3
        rect(512 - wdt, 424 + dy - 1, 512 + wdt, 424 + dy + 2, (145, 162, 205))
    for dx in (-36, -18, 0, 18, 36):
        hgt = int(math.sqrt(max(0, 50 ** 2 - dx ** 2))) - 3
        rect(512 + dx - 1, 424 - hgt, 512 + dx + 2, 424 + hgt, (145, 162, 205))
    ring(512, 424, 49, 2, (145, 162, 205))
    for sx, sy in [(440, 398), (590, 408), (578, 478), (448, 474)]:
        line(sx - 10, sy, sx + 10, sy, 3, (255, 255, 255))
        line(sx, sy - 10, sx, sy + 10, 3, (255, 255, 255))

    # Cheese wedge DJ behind the booth.
    polygon([(512, 492), (398, 616), (626, 616)], (255, 196, 64))
    for hx, hy, hr in [(472, 576, 16), (552, 590, 13), (452, 602, 10)]:
        circle(hx, hy, hr, (232, 158, 44))
    # Headphones: band plus ear pads.
    arc(512, 562, 76, math.radians(185), math.radians(355), 9, (40, 36, 70))
    rrect(422, 538, 454, 598, 12, (40, 36, 70))
    rrect(570, 538, 602, 598, 12, (40, 36, 70))
    circle(438, 568, 10, (255, 110, 150))
    circle(586, 568, 10, (255, 110, 150))
    # Cool sunglasses and grin.
    rrect(462, 550, 504, 578, 9, (25, 25, 40))
    rrect(520, 550, 562, 578, 9, (25, 25, 40))
    line(504, 560, 520, 560, 5, (25, 25, 40))
    arc(512, 586, 22, math.radians(25), math.radians(155), 5, (90, 55, 20))
    # Arms reaching to the decks.
    line(448, 596, 398, 640, 10, (245, 180, 55))
    line(576, 596, 626, 640, 10, (245, 180, 55))
    circle(396, 642, 13, (255, 210, 110))
    circle(628, 642, 13, (255, 210, 110))

    # DJ booth with two turntables.
    rrect(356, 616, 668, 700, 14, (52, 42, 96))
    rect(356, 616, 668, 634, (255, 110, 150))
    for tx in (430, 594):
        circle(tx, 658, 34, (28, 24, 54))
        ring(tx, 658, 24, 3, (150, 160, 200))
        circle(tx, 658, 8, (255, 200, 80))
    rect(492, 640, 532, 676, (28, 24, 54))
    for i, mc in enumerate([(255, 110, 150), (120, 230, 160), (255, 200, 80)]):
        rect(498 + i * 12, 646, 506 + i * 12, 670, mc)

    # Music notes floating from the booth.
    music_note(322, 520, 2, (255, 110, 150))
    music_note(688, 500, 2, (120, 190, 255))
    music_note(652, 586, 1, (255, 200, 80))
    music_note(356, 446, 1, (150, 230, 170))

    # Disco light pools on the dance floor.
    for lx, lc in [(356, (255, 120, 185)), (484, (90, 200, 255)),
                   (600, (255, 200, 80)), (712, (150, 230, 170))]:
        ellipse(lx, 892, 72, 16, lc, 0.35)

    # Dance floor shelf: pickle, egg, carrot, cake with a bite, tomato.
    # Pickle dancing, arms up.
    ellipse(356, 786, 44, 92, (84, 176, 92))
    ellipse(340, 786, 18, 80, (110, 205, 118), 0.7)
    for bx, by in [(338, 736), (372, 764), (344, 824), (374, 848)]:
        circle(bx, by, 6, (64, 150, 76))
    line(322, 748, 272, 676, 9, (84, 176, 92))
    line(390, 748, 440, 676, 9, (84, 176, 92))
    circle(270, 672, 12, (110, 205, 118))
    circle(442, 672, 12, (110, 205, 118))
    face(356, 756, 17, 7, smile_r=18)
    ellipse(322, 776, 10, 7, (255, 150, 160), 0.8)
    ellipse(390, 776, 10, 7, (255, 150, 160), 0.8)
    line(340, 876, 322, 896, 8, (64, 150, 76))
    line(372, 876, 392, 896, 8, (64, 150, 76))

    # Fried egg dancer.
    ellipse(478, 826, 56, 44, (252, 250, 244))
    ellipse(452, 800, 30, 24, (252, 250, 244))
    circle(484, 820, 27, (255, 178, 44))
    face(484, 812, 11, 5, smile_r=12)
    line(436, 820, 402, 776, 7, (252, 250, 244))
    line(530, 814, 562, 772, 7, (252, 250, 244))

    # Carrot dancer, tilted, leafy hair.
    polygon([(592, 884), (556, 724), (632, 716)], (248, 128, 48))
    for lx, ly in [(566, 700), (592, 684), (618, 698)]:
        ellipse(lx, ly, 12, 26, (84, 190, 100))
    line(570, 790, 604, 786, 5, (214, 96, 32))
    line(580, 834, 606, 832, 5, (214, 96, 32))
    face(594, 758, 14, 6, smile_r=15)
    line(562, 800, 518, 756, 8, (248, 128, 48))
    line(626, 796, 666, 752, 8, (248, 128, 48))

    # Cake slice with a bite taken out, pretending innocence.
    polygon([(668, 884), (668, 756), (762, 812), (762, 884)], (252, 214, 226))
    polygon([(668, 756), (762, 812), (762, 838), (668, 784)], (255, 140, 175))
    rect(668, 820, 762, 836, (255, 170, 195))
    circle(740, 782, 20, (188, 227, 232))   # the bite, interior-coloured
    circle(724, 798, 12, (188, 227, 232))
    circle(700, 742, 17, (220, 50, 80))     # cherry
    line(700, 728, 714, 706, 4, (90, 60, 40))
    face(706, 806, 14, 6, smile_r=13, happy=False)
    line(672, 848, 640, 812, 8, (252, 214, 226))

    # Wall clock reading 3:00, drawn last so the door never clips it.
    circle(904, 128, 72, (240, 238, 230))
    ring(904, 128, 72, 7, (90, 70, 130))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        circle(int(904 + 56 * math.cos(a)), int(128 + 56 * math.sin(a)), 4, (90, 70, 130))
    line(904, 128, 904, 84, 6, (30, 25, 50))          # minute hand up
    line(904, 128, 942, 128, 7, (200, 60, 80))        # hour hand at 3
    circle(904, 128, 9, (30, 25, 50))

    # Caption under the fridge.
    label = "3 A.M. CLUB"
    scale = 6
    width = len(label) * 6 * scale - scale
    text((W - width) // 2, 962, label, scale, (250, 240, 190))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024, f"PNG is {len(png)} bytes, gate is 1 MiB"
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print(f"wrote /output/entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
