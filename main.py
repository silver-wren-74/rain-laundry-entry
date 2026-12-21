#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out (make.fun).

Wordless one-frame gag, pure Python stdlib (no Pillow, no network):
the left half of the yard is still blazing sunshine, but one fat black
cloud has parked itself exactly over the clothesline and is dropping
the first huge raindrops on the laundry that was hung out seconds ago.
The owner stands under the line with the empty basket, palm up,
staring at the sky in betrayal while one white shirt is already
spotted and a single sock is making its escape.

Writes a deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(max(0, min(255, int(v))) for v in c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y + 1, c)


def line(x0, y0, x1, y1, w, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def drop(cx, cy, s, c=(70, 140, 230)):
    """A fat cartoon raindrop: round bottom, pointy top."""
    poly([(cx, cy - s * 1.6), (cx - s * 0.75, cy + s * 0.25),
          (cx + s * 0.75, cy + s * 0.25)], c)
    circle(cx, cy + s * 0.3, s * 0.75, c)
    circle(cx - s * 0.25, cy + s * 0.35, s * 0.22, (190, 225, 255))


# ---------- sky: sunny left, betrayal right ----------
for y in range(760):
    t = y / 760
    for x in range(W):
        # warm sunny gradient on the left, grey-blue under the cloud
        sun = max(0.0, 1.0 - x / 700)
        r = int(120 + 90 * t + 60 * sun)
        g = int(185 + 45 * t + 35 * sun)
        b = int(235 - 30 * t - 40 * sun)
        if x > 430:  # gloom creeping in from the right
            k = min(1.0, (x - 430) / 260)
            r = int(r * (1 - 0.45 * k) + 70 * 0.45 * k)
            g = int(g * (1 - 0.40 * k) + 85 * 0.40 * k)
            b = int(b * (1 - 0.30 * k) + 115 * 0.30 * k)
        px(x, y, (r, g, b))

# sun, still shining on the other half
for a in range(12):
    ang = a * math.pi / 6
    line(150 + 78 * math.cos(ang), 140 + 78 * math.sin(ang),
         150 + 118 * math.cos(ang), 140 + 118 * math.sin(ang), 13,
         (255, 190, 40))
circle(150, 140, 72, (255, 214, 64))
circle(150, 140, 58, (255, 226, 110))
circle(128, 128, 8, (160, 100, 20))   # smug closed-eye grin
circle(172, 128, 8, (160, 100, 20))
for a in range(15, 166, 10):
    ang = math.radians(a)
    circle(150 + 34 * math.cos(ang), 148 + 26 * math.sin(ang), 5,
           (160, 100, 20))

# little white clouds on the sunny side
for cx, cy, s in [(330, 120, 1.0), (90, 320, 0.7)]:
    for dx, dy, r in [(-55, 8, 34), (0, -14, 46), (55, 8, 36), (0, 14, 40)]:
        circle(cx + dx * s, cy + dy * s, r * s, (255, 255, 255))

# ---------- THE cloud: parked exactly over the laundry ----------
cloud = (74, 82, 104)
cloud_hi = (104, 114, 140)
for dx, dy, r in [(-190, 30, 92), (-95, -30, 112), (30, -48, 124),
                  (150, -24, 108), (225, 35, 82), (0, 42, 120),
                  (-120, 48, 92), (130, 48, 96)]:
    circle(700 + dx, 178 + dy, r, cloud)
for dx, dy, r in [(-95, -58, 74), (35, -78, 84), (150, -52, 70)]:
    circle(700 + dx, 178 + dy, r, cloud_hi)
rect(455, 218, 945, 272, cloud)
ellipse(700, 272, 248, 34, cloud)
# cloud's own smug face, looking down at its victim
circle(655, 198, 10, (30, 34, 48))
circle(745, 198, 10, (30, 34, 48))
line(668, 232, 738, 222, 8, (30, 34, 48))  # sly sideways smirk
circle(742, 220, 7, (30, 34, 48))

# ---------- ground: dry left, wet patch only under the line ----------
rect(0, 760, W, H, (96, 176, 84))
rect(0, 760, W, 786, (120, 198, 102))
ellipse(700, 905, 330, 95, (74, 128, 92))       # soaked patch
ellipse(700, 900, 270, 74, (84, 142, 104))
for gx in range(30, 1000, 46):                   # grass tufts
    line(gx, 985, gx - 9, 950, 6, (70, 150, 66))
    line(gx + 12, 985, gx + 20, 948, 6, (70, 150, 66))
for fx, fy in [(120, 880), (240, 940), (60, 960), (330, 860)]:
    circle(fx, fy, 9, (255, 120, 150))
    circle(fx, fy, 4, (255, 230, 90))
# puddle ripples under the first drops
for cx, cy, r in [(560, 905, 42), (720, 945, 55), (860, 900, 38)]:
    for rr in (r, r * 0.62):
        for a in range(0, 360, 4):
            ang = math.radians(a)
            px(int(cx + rr * math.cos(ang)),
               int(cy + rr * 0.32 * math.sin(ang)), (170, 215, 245))
            px(int(cx + rr * math.cos(ang)),
               int(cy + rr * 0.32 * math.sin(ang)) + 1, (170, 215, 245))

# ---------- clothesline ----------
line(300, 470, 300, 800, 16, (120, 84, 52))      # posts
line(940, 470, 940, 800, 16, (120, 84, 52))
line(292, 478, 948, 452, 6, (60, 60, 70))        # the line, slight sag
line(292, 478, 620, 486, 6, (60, 60, 70))
line(620, 486, 948, 452, 6, (60, 60, 70))


def pin(x, y, c=(240, 180, 60)):
    rect(x - 6, y - 16, x + 6, y + 14, c)


# white shirt — already spotted by the first drops
poly([(380, 482), (440, 474), (478, 512), (448, 540), (448, 660),
      (372, 660), (372, 540), (342, 512)], (250, 250, 248))
poly([(380, 482), (440, 474), (478, 512), (448, 540), (448, 660),
      (372, 660), (372, 540), (342, 512)], (250, 250, 248))
ellipse(410, 486, 26, 12, (225, 228, 232))
for sx, sy, sr in [(398, 540, 17), (432, 596, 13), (388, 622, 11),
                   (438, 522, 9)]:
    circle(sx, sy, sr, (168, 196, 224))          # wet spots
pin(386, 480)
pin(436, 476)

# striped towel
rect(492, 478, 592, 648, (250, 170, 60))
for i, yy in enumerate(range(500, 648, 36)):
    rect(492, yy, 592, yy + 16, (235, 90, 70) if i % 2 else (250, 205, 90))
for sx, sy, sr in [(530, 520, 14), (562, 590, 11)]:
    circle(sx, sy, sr, (205, 130, 70))
pin(506, 480)
pin(578, 478)

# blue trousers
poly([(628, 478), (712, 474), (720, 672), (682, 672), (670, 552),
      (658, 672), (620, 672)], (58, 96, 190))
rect(626, 474, 714, 500, (44, 76, 156))
for sx, sy, sr in [(650, 540, 12), (694, 612, 10)]:
    circle(sx, sy, sr, (40, 66, 138))
pin(642, 478)
pin(700, 476)

# red dress / shirt
poly([(752, 472), (806, 468), (838, 636), (720, 636)], (226, 64, 84))
ellipse(779, 476, 22, 11, (196, 44, 66))
for sx, sy, sr in [(762, 540, 13), (798, 596, 10)]:
    circle(sx, sy, sr, (176, 40, 60))
pin(764, 472)
pin(796, 470)

# socks: one hanging, one escaping on the wind
poly([(862, 462), (892, 460), (892, 520), (916, 544), (916, 572),
      (862, 572)], (250, 250, 248))
rect(862, 462, 892, 482, (70, 170, 220))
pin(877, 462)
poly([(120, 560), (150, 548), (168, 596), (196, 606), (192, 634),
      (140, 622)], (250, 250, 248))              # runaway sock, sunny side
rect(118, 558, 152, 576, (240, 110, 160))
line(96, 586, 52, 596, 6, (200, 225, 245))       # motion streaks
line(104, 612, 60, 624, 6, (200, 225, 245))

# ---------- first fat raindrops: ONLY over the laundry ----------
for cx, cy, s in [(410, 360, 26), (520, 318, 30), (640, 372, 24),
                  (760, 322, 31), (880, 366, 25), (465, 415, 20),
                  (585, 428, 21), (705, 420, 19), (825, 426, 20),
                  (360, 300, 19), (945, 300, 20)]:
    drop(cx, cy, s)
# one drop about to land on the owner's upturned palm / nose
drop(505, 585, 22)
drop(468, 640, 15)

# ---------- owner: empty basket, palm up, betrayal ----------
skin = (246, 196, 150)
shirt = (40, 170, 160)
# legs + shoes
line(548, 858, 540, 962, 34, (70, 70, 110))
line(596, 858, 612, 962, 34, (70, 70, 110))
ellipse(532, 972, 34, 14, (200, 60, 60))
ellipse(622, 972, 34, 14, (200, 60, 60))
# torso
poly([(512, 712), (630, 712), (646, 868), (500, 868)], shirt)
rect(500, 836, 646, 868, (32, 140, 132))
# left arm raised, palm up feeling for rain
line(522, 736, 452, 668, 30, shirt)
line(452, 668, 472, 622, 24, skin)
ellipse(478, 614, 26, 12, skin)                  # upturned palm
# right arm holding the empty laundry basket
line(624, 736, 692, 806, 30, shirt)
circle(698, 814, 17, skin)
poly([(648, 822), (792, 822), (768, 922), (672, 922)], (196, 150, 92))
for yy in (848, 876, 902):
    line(656, yy, 784, yy, 7, (160, 116, 64))
for xx in (688, 720, 752):
    line(xx, 826, xx - 6, 918, 7, (160, 116, 64))
ellipse(720, 822, 74, 15, (150, 106, 56))         # empty: dark inside
ellipse(720, 820, 62, 10, (96, 66, 34))
# head, tilted up at the cloud
circle(572, 648, 62, skin)
poly([(512, 632), (520, 578), (572, 556), (626, 580), (634, 634),
      (600, 600), (572, 618), (540, 600)], (74, 48, 34))  # hair
circle(572, 566, 24, (74, 48, 34))               # bun
# eyes looking up, eyebrows raised in disbelief
circle(548, 640, 13, (255, 255, 255))
circle(598, 640, 13, (255, 255, 255))
circle(548, 632, 6, (30, 30, 40))
circle(598, 632, 6, (30, 30, 40))
line(532, 614, 562, 606, 7, (74, 48, 34))
line(584, 606, 614, 614, 7, (74, 48, 34))
# open "you have GOT to be kidding me" mouth
ellipse(573, 686, 17, 22, (120, 40, 44))
ellipse(573, 696, 11, 9, (220, 110, 120))
circle(522, 672, 13, (248, 168, 150))            # cheeks
circle(624, 672, 13, (248, 168, 150))
# a drop splashing on the nose
drop(573, 600, 11)
for dx, dy in [(-26, -6), (26, -6), (-18, -20), (18, -20)]:
    circle(573 + dx, 618 + dy, 5, (120, 185, 245))

# ---------- write PNG ----------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
               for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
