#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

A tiny procedural rasterizer (stdlib only) that paints a wordless
western-duel scene and writes it as a PNG. No text is drawn in the image.
"""

import math
import os
import struct
import zlib

W, H = 1024, 768


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * w * h)

    def set(self, x, y, color, alpha=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 255:
                self.px[i:i + 3] = bytes(color)
            elif alpha > 0:
                a = alpha / 255.0
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - a) + color[k] * a)

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring(self, cx, cy, rx, ry, thick, color, alpha=255):
        for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
            for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
                d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
                if abs(d - 1.0) * min(rx, ry) <= thick:
                    self.set(x, y, color, alpha)

    def polygon(self, pts, color, alpha=255):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    self.set(x, y, color, alpha)

    def line(self, x0, y0, x1, y1, thick, color, alpha=255):
        dist = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        for s in range(dist + 1):
            t = s / dist
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        thick / 2.0, color, alpha)

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)


# palette -- warm western living room
WALL = (238, 205, 160)
WALL_D = (222, 182, 128)
FLOOR = (166, 110, 66)
FLOOR_D = (140, 88, 50)
RUG = (168, 62, 52)
RUG_D = (128, 42, 40)
CREAM = (246, 231, 199)
INK = (43, 32, 28)
TEAL = (38, 110, 116)
TEAL_D = (24, 76, 84)
TEAL_L = (92, 168, 170)
ORANGE = (232, 126, 44)
SOCK = (240, 236, 226)
SOCK_D = (205, 198, 182)
RED = (190, 48, 44)
BROWN = (110, 70, 40)
BROWN_D = (78, 48, 28)
GOLD = (238, 186, 74)
DUST = (226, 205, 170)


def cowboy_hat(c, cx, cy, scale, tilt=0):
    # brim
    c.ellipse(cx, cy, 78 * scale, 20 * scale, BROWN_D)
    c.ellipse(cx, cy - 4 * scale, 78 * scale, 20 * scale, BROWN)
    # crown
    c.polygon([(cx - 44 * scale, cy - 2 * scale),
               (cx - 36 * scale, cy - 52 * scale + tilt),
               (cx + 36 * scale, cy - 52 * scale - tilt),
               (cx + 44 * scale, cy - 2 * scale)], BROWN)
    c.ellipse(cx, cy - 52 * scale, 36 * scale, 12 * scale, BROWN)
    # hat band
    c.polygon([(cx - 42 * scale, cy - 16 * scale),
               (cx + 42 * scale, cy - 16 * scale),
               (cx + 44 * scale, cy - 2 * scale),
               (cx - 44 * scale, cy - 2 * scale)], RED)


def draw():
    c = Canvas(W, H, WALL)

    # --- room: wall, wainscot line, wooden floor planks
    c.rect(0, 430, W, H, FLOOR)
    for i, y in enumerate(range(430, H, 42)):
        c.rect(0, y, W, y + 4, FLOOR_D)
        for x in range((i * 173) % 320, W, 320):
            c.rect(x, y, x + 4, y + 42, FLOOR_D)
    c.rect(0, 418, W, 434, WALL_D)
    for x in range(0, W, 128):
        c.rect(x, 300, x + 6, 418, WALL_D, 120)

    # --- window with midday sun, top right; light shaft slanting down-left
    c.rect(742, 56, 952, 286, BROWN_D)
    c.rect(758, 72, 936, 270, (250, 226, 158))
    c.circle(872, 128, 42, GOLD)
    c.circle(872, 128, 30, (252, 214, 110))
    c.rect(840, 72, 854, 270, BROWN_D)
    c.rect(758, 162, 936, 176, BROWN_D)
    c.polygon([(758, 286), (936, 286), (700, 640), (420, 640)], GOLD, 52)

    # --- wall clock striking noon (wordless high-noon cue) + blank picture
    c.circle(512, 128, 66, BROWN_D)
    c.circle(512, 128, 56, CREAM)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        c.circle(512 + 46 * math.sin(a), 128 - 46 * math.cos(a), 4, INK)
    c.line(512, 128, 512, 84, 8, INK)        # minute hand straight up
    c.line(512, 128, 512, 96, 11, INK)       # hour hand straight up: noon
    c.circle(512, 128, 8, RED)
    c.rect(96, 84, 300, 232, BROWN_D)
    c.rect(112, 100, 284, 216, (246, 214, 150))
    c.circle(238, 138, 24, GOLD)             # little painted desert sun
    c.polygon([(112, 216), (176, 158), (232, 216)], (196, 128, 74))
    c.polygon([(196, 216), (248, 172), (284, 216)], (168, 100, 58))
    c.rect(128, 196, 140, 216, (86, 116, 80))  # painted cactus
    c.rect(116, 202, 128, 210, (86, 116, 80))

    # --- sofa silhouette, back left
    c.rect(38, 300, 330, 440, (122, 74, 62))
    c.rect(38, 262, 330, 330, (140, 88, 72))
    c.rect(20, 320, 76, 452, (108, 64, 54))
    c.rect(292, 320, 348, 452, (108, 64, 54))
    c.rect(96, 282, 176, 348, (196, 128, 74))
    c.rect(196, 282, 272, 348, (86, 116, 110))

    # --- rug: big oval with patterned border
    c.ellipse(512, 618, 470, 128, RUG_D)
    c.ellipse(512, 612, 452, 118, RUG)
    c.ring(512, 612, 416, 100, 5, CREAM)
    c.ring(512, 612, 380, 86, 4, GOLD)
    for i in range(17):
        x = 150 + i * 46
        y = 612 + int(72 * math.sin(i * 0.9))
        c.polygon([(x, y - 13), (x + 13, y), (x, y + 13), (x - 13, y)], CREAM, 200)

    # --- long noon shadows stretching toward each other
    c.ellipse(330, 668, 210, 26, INK, 70)
    c.ellipse(716, 668, 170, 24, INK, 70)

    # ================= ROBOT VACUUM (left gunslinger) =================
    vx, vy = 268, 520
    # side brush: bristles splayed like gunslinger fingers, front-right,
    # twitching over its "holster" -- big and clear of the tumbleweed
    for ang in (-0.85, -0.55, -0.25, 0.05, 0.35, 0.65):
        ex = vx + 158 + 72 * math.cos(ang)
        ey = vy + 104 + 62 * math.sin(ang)
        c.line(vx + 140, vy + 100, ex, ey, 8, ORANGE)
        c.circle(ex, ey, 7, GOLD)
    c.circle(vx + 140, vy + 100, 19, INK)
    c.circle(vx + 140, vy + 100, 11, ORANGE)
    # spin-motion arcs around the brush hub
    for r in (34, 48):
        for s in range(14):
            a = -0.9 + s * 0.11
            c.circle(vx + 140 + r * math.cos(a), vy + 100 + r * math.sin(a),
                     3, CREAM, 170)
    # wheels
    c.circle(vx - 92, vy + 118, 30, INK)
    c.circle(vx + 84, vy + 118, 30, INK)
    c.circle(vx - 92, vy + 118, 13, (120, 120, 124))
    c.circle(vx + 84, vy + 118, 13, (120, 120, 124))
    # round body: a flat disc, seen slightly from above/front
    c.ellipse(vx, vy + 78, 166, 66, TEAL_D)          # lower bumper shadow
    c.ellipse(vx, vy + 52, 166, 72, TEAL)            # main shell
    c.ellipse(vx, vy + 18, 150, 62, TEAL_L)          # top lid
    c.ring(vx, vy + 18, 118, 46, 4, TEAL)            # lid panel seam
    c.ellipse(vx - 52, vy - 8, 58, 20, (170, 218, 216), 150)  # sheen
    c.ring(vx, vy + 52, 166, 72, 5, TEAL_D)
    # front bumper band hugging the disc edge, facing the sock
    for s in range(22):
        a = -0.55 + s * 0.05
        c.circle(vx + 160 * math.cos(a), vy + 56 + 67 * math.sin(a), 11, INK)
    # two squinting sensor eyes on the bumper, locked on the sock
    c.ellipse(vx + 128, vy + 34, 14, 7, RED)
    c.ellipse(vx + 146, vy + 58, 13, 7, RED)
    c.circle(vx + 132, vy + 32, 3, (255, 190, 170))
    c.line(vx + 104, vy + 14, vx + 148, vy + 28, 9, INK)   # angry brow plate
    # lidar turret + power button
    c.ellipse(vx - 78, vy - 30, 38, 20, TEAL_D)
    c.ellipse(vx - 78, vy - 38, 38, 18, TEAL)
    c.circle(vx - 78, vy - 42, 8, RED)
    c.circle(vx + 44, vy - 6, 13, CREAM)
    c.ring(vx + 44, vy - 6, 7, 7, 3, TEAL_D)
    # cowboy hat sitting squarely on the lid, brim shading the sensors
    cowboy_hat(c, vx + 6, vy - 40, 1.05, tilt=6)

    # dust puffs kicked up behind the vacuum
    for (dx, dy, r, a) in [(-176, 108, 30, 150), (-214, 88, 22, 120),
                           (-150, 132, 24, 170), (-238, 122, 16, 100)]:
        c.circle(vx + dx, vy + dy, r, DUST, a)

    # ================= THE STUBBORN SOCK (right) =================
    sx, sy = 772, 636   # sole of the sock
    # body: upright leg, heel bulge left, toe pointing left toward vacuum
    sock_pts = [(sx - 46, sy - 268), (sx + 52, sy - 268), (sx + 58, sy - 120),
                (sx + 62, sy - 46), (sx + 40, sy - 6), (sx - 96, sy - 2),
                (sx - 132, sy - 16), (sx - 128, sy - 52), (sx - 84, sy - 66),
                (sx - 52, sy - 104), (sx - 58, sy - 160)]
    c.polygon([(x + 7, y + 7) for x, y in sock_pts], SOCK_D)   # soft shade edge
    c.polygon(sock_pts, SOCK)
    # crisp outline so the white sock pops against the pale wall
    for i in range(len(sock_pts)):
        x0, y0 = sock_pts[i]
        x1, y1 = sock_pts[(i + 1) % len(sock_pts)]
        c.line(x0, y0, x1, y1, 5, (150, 140, 124))
    # small heel patch tucked at the ankle bend + toe cap hugging the foot
    c.ellipse(sx - 50, sy - 78, 17, 30, SOCK_D)
    c.polygon([(sx - 132, sy - 16), (sx - 128, sy - 52), (sx - 96, sy - 58),
               (sx - 88, sy - 4), (sx - 96, sy - 2)], RED)
    # sheriff star pinned on its chest -- this sock keeps the peace here
    star = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 21 if i % 2 == 0 else 9
        star.append((sx + 8 + r * math.cos(a), sy - 92 + r * math.sin(a)))
    c.polygon(star, GOLD)
    c.circle(sx + 8, sy - 92, 5, ORANGE)
    # one nervous sweat drop: brave, but it knows the vacuum means business
    c.polygon([(sx + 66, sy - 206), (sx + 54, sy - 178), (sx + 78, sy - 178)],
              (110, 180, 220))
    c.circle(sx + 66, sy - 178, 12, (110, 180, 220))
    # cuff stripes at the top
    c.polygon([(sx - 46, sy - 268), (sx + 52, sy - 268),
               (sx + 54, sy - 238), (sx - 47, sy - 238)], RED)
    c.polygon([(sx - 47, sy - 230), (sx + 54, sy - 230),
               (sx + 55, sy - 214), (sx - 48, sy - 214)], TEAL)
    # defiant face: squinting eyes + steep angry brows, staring left
    c.line(sx - 34, sy - 196, sx + 2, sy - 182, 10, INK)
    c.line(sx + 44, sy - 196, sx + 12, sy - 182, 10, INK)
    c.ellipse(sx - 14, sy - 168, 11, 6, INK)
    c.ellipse(sx + 28, sy - 168, 11, 6, INK)
    # gritted mouth
    c.line(sx - 16, sy - 128, sx + 30, sy - 124, 7, INK)
    for gx in range(-8, 30, 12):
        c.line(sx + gx, sy - 132, sx + gx, sy - 118, 4, INK)
    # arms akimbo: bent, hands on hips, utterly unbothered
    c.line(sx - 52, sy - 150, sx - 104, sy - 108, 15, SOCK_D)
    c.line(sx - 104, sy - 108, sx - 62, sy - 74, 15, SOCK_D)
    c.circle(sx - 60, sy - 72, 13, SOCK)
    c.line(sx + 56, sy - 150, sx + 110, sy - 108, 15, SOCK_D)
    c.line(sx + 110, sy - 108, sx + 66, sy - 74, 15, SOCK_D)
    c.circle(sx + 64, sy - 72, 13, SOCK)
    # its own little cowboy hat, tilted cockily
    cowboy_hat(c, sx + 6, sy - 282, 0.82, tilt=-8)
    # dust puff at its toe -- it stamped, it is NOT moving
    for (dx, dy, r, a) in [(-150, -8, 18, 150), (-176, 2, 13, 110), (86, -4, 16, 130)]:
        c.circle(sx + dx, sy + dy, r, DUST, a)

    # --- tense empty middle: tumbleweed + dotted stare-down lines
    tx, ty = 520, 640
    for ang in range(0, 360, 24):
        r1 = 34 + (ang % 48)
        c.line(tx, ty, tx + r1 * math.cos(math.radians(ang)),
               ty + r1 * 0.72 * math.sin(math.radians(ang)), 4, (176, 138, 84))
    c.ring(tx, ty, 40, 30, 4, (150, 112, 64))
    # dotted stare-down line from the vacuum's sensors to the sock's eyes
    for i in range(11):
        t = i / 10.0
        x = 428 + (742 - 428) * t
        y = 556 + (468 - 556) * t
        c.circle(x, y, 4, RED, 170)

    return c


def main():
    canvas = draw()
    try:
        os.makedirs("/output", exist_ok=True)
        canvas.save_png("/output/entry.png")
    except OSError:
        canvas.save_png(os.path.join(os.getcwd(), "entry.png"))


if __name__ == "__main__":
    main()
