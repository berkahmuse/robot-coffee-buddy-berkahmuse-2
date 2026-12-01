#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — deterministic PNG renderer.

Draws one square 1024x1024 PNG of the cutest tiny robot buddy holding a
cup of coffee, with pure Pillow vector drawing. No randomness, no time,
no network: two runs produce byte-identical output.

Competition: u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f
Account: @berkahmuse-2 (wallet EXesNUF7XDNnnP24HCxcSgB1KuXaPXhxEhtxQuDieFpp)

Anchor (drand, quoted before the first write to this repo):
  round 6688928, randomness
  07e79a7f1ebb611cbdb1be7a7875759eddb0222df45c1c15a6f61df14f0bcddf
  (fetched 2026-12-01T04:21Z from https://api.drand.sh/public/latest)
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024
S = 3  # supersample factor; draw at 3072 then downscale for smooth edges
W = SIZE * S

# ---- palette (warm cozy morning) ----
CREAM_TOP = (255, 247, 234)
CREAM_BOT = (255, 227, 188)
GLOW = (255, 233, 184)
BOKEH = (245, 201, 126)
SPARK = (232, 163, 61)
BODY = (255, 197, 61)        # butter-yellow robot
BODY_DARK = (232, 160, 32)   # outline / shading
BELLY = (255, 241, 214)
INK = (51, 38, 26)           # eyes / outlines
SCARF = (228, 87, 46)        # coral scarf
SCARF_DARK = (196, 62, 28)
MUG = (217, 108, 74)         # terracotta mug
MUG_DARK = (178, 78, 48)
COFFEE = (75, 46, 30)
BLUSH = (244, 130, 110)
SHADOW = (122, 74, 30)


def sc(v):
    return int(round(v * S))


def rr(d, box, radius, **kw):
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                        radius=sc(radius), **kw)


def el(d, box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def line(d, pts, width, **kw):
    d.line([(sc(x), sc(y)) for x, y in pts], width=sc(width), **kw)


def arc(d, box, start, end, width, **kw):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
          start, end, width=sc(width), **kw)


def heart(d, cx, cy, r, fill):
    """Small heart centred at (cx, cy), radius r."""
    el(d, (cx - r * 0.62, cy - r * 0.55, cx - r * 0.02, cy + r * 0.05), fill=fill)
    el(d, (cx + r * 0.02, cy - r * 0.55, cx + r * 0.62, cy + r * 0.05), fill=fill)
    poly(d, [(cx - r * 0.62, cy - r * 0.05), (cx + r * 0.62, cy - r * 0.05),
             (cx, cy + r * 0.85)], fill=fill)


def sparkle(d, cx, cy, r, fill):
    """Four-point star sparkle."""
    poly(d, [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
             (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
             (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
             (cx - r * 0.28, cy - r * 0.28)], fill=fill)


def steam_points(x0, y_top, y_bot, amp, phase):
    """Wavy vertical steam column as a list of points."""
    pts = []
    steps = 24
    for i in range(steps + 1):
        t = i / steps
        y = y_bot + (y_top - y_bot) * t
        x = x0 + amp * math.sin(t * math.pi * 2.2 + phase) * (0.4 + 0.6 * t)
        pts.append((x, y))
    return pts


def coffee_bean(d, cx, cy, r, angle_deg):
    """A little coffee bean, rotated by angle_deg."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def rot(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    pts = []
    for i in range(33):
        t = 2 * math.pi * i / 32
        pts.append(rot(r * math.cos(t), r * 0.62 * math.sin(t)))
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=(138, 90, 51))
    # centre crease
    crease = [rot(r * 0.55 * math.sin(2 * math.pi * i / 20),
                  r * 0.5 * math.cos(2 * math.pi * i / 20) * 0.35)
             for i in range(21)]
    d.line([(sc(x), sc(y)) for x, y in crease], fill=(84, 52, 28),
           width=sc(5), joint="curve")


def draw():
    # --- background: vertical gradient (built small, then stretched) ---
    grad = Image.new("RGB", (1, 256))
    gp = grad.load()
    for y in range(256):
        t = y / 255
        gp[0, y] = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                         for i in range(3))
    img = grad.resize((W, W), Image.BICUBIC)
    d = ImageDraw.Draw(img)

    # --- soft warm glow behind the robot ---
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([sc(190), sc(160), sc(834), sc(900)], fill=GLOW + (150,))
    glow = glow.filter(ImageFilter.GaussianBlur(sc(90)))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(img)

    # --- faint bokeh circles ---
    bokeh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for (x, y, r, a) in [(150, 190, 46, 70), (880, 150, 58, 60),
                         (905, 420, 34, 80), (120, 480, 30, 70),
                         (840, 830, 44, 60), (170, 850, 38, 55),
                         (700, 120, 26, 70), (300, 130, 22, 60)]:
        el(bd, (x - r, y - r, x + r, y + r), fill=BOKEH + (a,))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(sc(6)))
    img = Image.alpha_composite(img, bokeh)
    d = ImageDraw.Draw(img)

    # --- sparkles ---
    for (x, y, r) in [(205, 300, 16), (830, 290, 20), (880, 640, 14),
                      (150, 660, 15), (640, 150, 12), (330, 210, 11)]:
        sparkle(d, x, y, r, SPARK + (200,))

    # --- ground shadow (soft) ---
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    el(sd, (330, 872, 700, 928), fill=SHADOW + (70,))
    sh = sh.filter(ImageFilter.GaussianBlur(sc(14)))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)

    # --- coffee beans resting on the ground ---
    coffee_bean(d, 225, 885, 34, -25)
    coffee_bean(d, 800, 895, 30, 30)
    coffee_bean(d, 285, 905, 22, 10)

    # ================= robot =================
    # --- waving left arm (behind body) ---
    line(d, [(398, 640), (345, 560), (322, 500)], 34, fill=BODY_DARK)
    line(d, [(398, 640), (345, 560), (322, 500)], 26, fill=BODY)
    # waving hand: open palm + three fingers
    el(d, (300, 470, 346, 516), fill=BODY, outline=BODY_DARK, width=sc(5))
    for fx in (306, 320, 334):
        line(d, [(fx, 476), (fx - 5, 446)], 11, fill=BODY_DARK)
        line(d, [(fx, 476), (fx - 5, 446)], 6, fill=BODY)

    # --- feet ---
    el(d, (424, 792, 496, 834), fill=BODY, outline=BODY_DARK, width=sc(6))
    el(d, (528, 792, 600, 834), fill=BODY, outline=BODY_DARK, width=sc(6))

    # --- body: one big rounded capsule ---
    rr(d, (378, 300, 646, 812), 96, fill=BODY, outline=BODY_DARK, width=sc(7))

    # --- side ear knobs ---
    el(d, (352, 420, 392, 470), fill=BODY, outline=BODY_DARK, width=sc(6))
    el(d, (632, 420, 672, 470), fill=BODY, outline=BODY_DARK, width=sc(6))
    el(d, (364, 434, 380, 450), fill=BODY_DARK)
    el(d, (644, 434, 660, 450), fill=BODY_DARK)

    # --- antenna with a glowing heart tip ---
    line(d, [(512, 306), (512, 232)], 10, fill=BODY_DARK)
    glow2 = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    g2 = ImageDraw.Draw(glow2)
    el(g2, (512 - 34, 168, 512 + 34, 236), fill=(255, 120, 90, 110))
    glow2 = glow2.filter(ImageFilter.GaussianBlur(sc(10)))
    img = Image.alpha_composite(img, glow2)
    d = ImageDraw.Draw(img)
    heart(d, 512, 202, 30, (235, 84, 60))

    # --- belly panel ---
    rr(d, (428, 664, 596, 782), 34, fill=BELLY, outline=BODY_DARK, width=sc(5))
    heart(d, 512, 724, 22, SCARF)

    # --- face: big glossy eyes ---
    for cx in (456, 568):
        el(d, (cx - 27, 448, cx + 27, 516), fill=INK)
        el(d, (cx - 13, 460, cx + 5, 478), fill=(255, 255, 255))
        el(d, (cx + 8, 486, cx + 18, 496), fill=(255, 255, 255))
    # happy eyebrows
    arc(d, (428, 424, 484, 460), 200, 340, 7, fill=INK)
    arc(d, (540, 424, 596, 460), 200, 340, 7, fill=INK)
    # open smile
    arc(d, (476, 528, 548, 584), 15, 165, 8, fill=INK)
    # rosy cheeks
    blush = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    bld = ImageDraw.Draw(blush)
    el(bld, (398, 524, 446, 552), fill=BLUSH + (150,))
    el(bld, (578, 524, 626, 552), fill=BLUSH + (150,))
    blush = blush.filter(ImageFilter.GaussianBlur(sc(6)))
    img = Image.alpha_composite(img, blush)
    d = ImageDraw.Draw(img)

    # --- cozy knitted scarf ---
    rr(d, (392, 596, 632, 652), 26, fill=SCARF, outline=SCARF_DARK, width=sc(5))
    for x in range(410, 620, 26):
        line(d, [(x, 600), (x, 648)], 4, fill=SCARF_DARK)
    # scarf knot + tail hanging on the right
    el(d, (600, 600, 648, 648), fill=SCARF, outline=SCARF_DARK, width=sc(5))
    poly(d, [(612, 640), (648, 640), (640, 726), (612, 726)],
         fill=SCARF)
    line(d, [(612, 640), (640, 726)], 4, fill=SCARF_DARK)
    line(d, [(648, 640), (640, 726)], 4, fill=SCARF_DARK)
    line(d, [(618, 700), (640, 700)], 4, fill=SCARF_DARK)

    # ================= coffee mug (right hand) =================
    # steam first (behind the mug's top edge, rising above it)
    st = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    std = ImageDraw.Draw(st)
    for (x0, top, bot, amp, ph) in [(726, 470, 596, 16, 0.4),
                                    (762, 452, 596, 18, 2.1),
                                    (796, 478, 596, 14, 4.0)]:
        pts = steam_points(x0, top, bot, amp, ph)
        std.line([(sc(x), sc(y)) for x, y in pts],
                 fill=(122, 90, 60, 120), width=sc(9), joint="curve")
    # tiny heart floating in the steam
    heart(std, 762, 448, 13, (235, 84, 60, 220))
    st = st.filter(ImageFilter.GaussianBlur(sc(2)))
    img = Image.alpha_composite(img, st)
    d = ImageDraw.Draw(img)

    # right arm reaching to the mug
    line(d, [(628, 636), (688, 652), (716, 640)], 34, fill=BODY_DARK)
    line(d, [(628, 636), (688, 652), (716, 640)], 26, fill=BODY)
    # gripping hand
    el(d, (700, 616, 740, 656), fill=BODY, outline=BODY_DARK, width=sc(5))

    # mug handle (behind cup body, ends touching the cup edge)
    arc(d, (764, 612, 828, 692), 300, 60, 14, fill=MUG_DARK)
    # mug cup
    rr(d, (700, 592, 812, 706), 22, fill=MUG, outline=MUG_DARK, width=sc(6))
    # cream band
    rr(d, (700, 636, 812, 668), 12, fill=(255, 241, 214),
       outline=MUG_DARK, width=sc(4))
    # coffee surface + latte heart
    el(d, (708, 592, 804, 616), fill=COFFEE)
    heart(d, 756, 604, 9, (255, 241, 214))

    # --- thin warm frame, like a game icon badge ---
    rr(d, (26, 26, 998, 998), 64, outline=(185, 127, 62, 110), width=sc(6))

    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT_PATH")
    if not out:
        if os.path.isdir("/output"):
            out = "/output/entry.png"
        else:
            out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output", "entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img = draw()
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {size} bytes")
    assert img.size == (SIZE, SIZE), "must be 1024x1024"
    assert size <= 1_048_576, "must be <= 1 MiB"
    return 0


if __name__ == "__main__":
    sys.exit(main())
