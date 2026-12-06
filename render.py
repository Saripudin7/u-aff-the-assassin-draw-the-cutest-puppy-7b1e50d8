#!/usr/bin/env python3
"""Render the cutest puppy, drawn entirely with code (Pillow).

Original artwork: a fluffy cream puppy sitting front-facing, floppy
chocolate ears, huge round eyes, pink nose and tongue out, tiny paws,
red collar with a heart tag, on a soft sunny meadow.

Drawn at 2x and downscaled to 1024x1024 for smooth edges.
Run:  python3 render.py   (writes entry.png next to this file)
"""
import math
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
OUT = "entry.png"

img = Image.new("RGB", (W, H), (255, 243, 224))
d = ImageDraw.Draw(img, "RGBA")

# ---------- helpers ----------
def ell(cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=outline, width=width)

def poly(points, fill, outline=None, width=1):
    d.polygon(points, fill=fill, outline=outline)

def rrect(x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline, width=width)

def arc(cx, cy, rx, ry, a0, a1, fill, width):
    d.arc([cx - rx, cy - ry, cx + rx, cy + ry], a0, a1, fill=fill, width=width)

def vgrad(top, bottom):
    """Vertical gradient background."""
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

# ---------- palette ----------
CREAM   = (255, 248, 238)
FUR     = (250, 231, 199)   # light golden fur
FUR_D   = (238, 205, 158)   # fur shading
BROWN   = (141, 85, 36)     # floppy ears
BROWN_D = (110, 63, 24)
BROWN_L = (176, 118, 62)
PINK    = (255, 150, 168)
PINK_D  = (244, 114, 140)
NOSE    = (70, 45, 40)
EYE     = (43, 28, 22)
RED     = (224, 62, 62)
GOLD    = (245, 197, 66)
SKY_T   = (255, 244, 214)
SKY_B   = (255, 214, 170)
GRASS   = (168, 214, 141)
GRASS_D = (140, 196, 116)

# ---------- background ----------
vgrad(SKY_T, SKY_B)

# soft sun glow behind the puppy
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W*0.5-330*S, H*0.5-330*S, W*0.5+330*S, H*0.5+330*S],
           fill=(255, 236, 170, 150))
glow = glow.filter(ImageFilter.GaussianBlur(90))
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# fluffy clouds
for (cx, cy, sc) in [(200, 180, 1.0), (830, 140, 0.8), (880, 300, 0.6), (150, 330, 0.65)]:
    cx, cy = cx*S, cy*S
    for (ox, oy, r) in [(-70, 10, 55), (0, -15, 70), (75, 12, 52), (-25, 18, 58), (30, 20, 55)]:
        ell(cx+ox*sc*S, cy+oy*sc*S, r*sc*S, r*0.8*sc*S, (255, 255, 255, 235))

# floating hearts (small, soft)
def heart(cx, cy, s, fill):
    pts = []
    for i in range(120):
        t = i / 120 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        pts.append((cx + x * s / 16, cy - y * s / 16))
    d.polygon(pts, fill=fill)

heart(140*S, 500*S, 26*S, (255, 170, 185, 200))
heart(905*S, 470*S, 20*S, (255, 170, 185, 200))
heart(880*S, 620*S, 14*S, (255, 190, 200, 200))

# butterfly (top right)
bx, by = 830*S, 210*S
for sgn in (-1, 1):
    ell(bx + sgn*16*S, by - 8*S, 18*S, 12*S, (255, 170, 200, 230))
    ell(bx + sgn*15*S, by + 12*S, 13*S, 9*S, (255, 205, 220, 230))
ell(bx, by, 5*S, 14*S, (90, 60, 50))
arc(bx, by - 22*S, 12*S, 12*S, 200, 340, (90, 60, 50), 3*S)
arc(bx, by - 22*S, 12*S, 12*S, 200, 340, (90, 60, 50), 3*S)

# grass hill at the bottom
poly([(0, 880*S), (W, 860*S), (W, H), (0, H)], GRASS)
ell(W*0.5, 880*S, 700*S, 90*S, GRASS_D)
# little flowers on the grass
for (fx, fy, fc) in [(120, 950, (255, 255, 255)), (905, 940, (255, 220, 130)),
                     (60, 880, (255, 180, 200)), (960, 880, (255, 255, 255)),
                     (330, 985, (255, 220, 130)), (700, 990, (255, 180, 200))]:
    fx, fy = fx*S, fy*S
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        ell(fx + math.cos(a)*9*S, fy + math.sin(a)*9*S, 8*S, 8*S, fc)
    ell(fx, fy, 6*S, 6*S, GOLD)

# soft ground shadow under the puppy
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse([W*0.5-300*S, 905*S, W*0.5+300*S, 985*S], fill=(120, 90, 60, 70))
shadow = shadow.filter(ImageFilter.GaussianBlur(18))
img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- puppy ----------
CX = W // 2

# tail (wagging, right side): smooth curve of overlapping discs
def bez(p0, p1, p2, t):
    return ((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0],
            (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1])
for i in range(41):
    t = i / 40
    px, py = bez((CX+195*S, 830*S), (CX+345*S, 810*S), (CX+335*S, 685*S), t)
    r = (30 - 8*t) * S
    ell(px, py, r, r, FUR_D)
ell(CX+335*S, 680*S, 26*S, 28*S, FUR)
ell(CX+335*S, 680*S, 15*S, 17*S, CREAM)

# body (sitting, pear-shaped)
ell(CX, 800*S, 210*S, 185*S, FUR)
ell(CX, 830*S, 175*S, 130*S, CREAM)          # belly patch
# haunches
ell(CX-195*S, 870*S, 85*S, 70*S, FUR)
ell(CX+195*S, 870*S, 85*S, 70*S, FUR)

# back paws peeking at the sides
ell(CX-225*S, 920*S, 55*S, 30*S, CREAM)
ell(CX+225*S, 920*S, 55*S, 30*S, CREAM)

# front legs + tiny paws
rrect(CX-95*S, 830*S, CX-15*S, 965*S, 40*S, FUR)
rrect(CX+15*S, 830*S, CX+95*S, 965*S, 40*S, FUR)
ell(CX-55*S, 950*S, 52*S, 38*S, CREAM)       # left paw
ell(CX+55*S, 950*S, 52*S, 38*S, CREAM)       # right paw
# toe lines
for tx in (-75, -55, -35):
    d.line([(CX+tx*S, 940*S), (CX+tx*S, 972*S)], fill=FUR_D, width=4*S)
for tx in (35, 55, 75):
    d.line([(CX+tx*S, 940*S), (CX+tx*S, 972*S)], fill=FUR_D, width=4*S)

# red collar with gold heart tag
arc(CX, 700*S, 175*S, 120*S, 15, 165, RED, 26*S)
heart(CX, 800*S, 30*S, GOLD)
ell(CX, 800*S, 6*S, 6*S, (255, 255, 255))

# ---------- head ----------
HY = 470*S
# floppy ears (behind head, hanging down the sides): rounded shapes,
# drawn on their own layer and tilted outward so they flop naturally
def floppy_ear(side):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ed = ImageDraw.Draw(layer)
    ex = CX + side * 205 * S
    ed.ellipse([ex - 72*S, HY - 165*S, ex + 72*S, HY + 195*S], fill=BROWN)
    ed.ellipse([ex - 48*S, HY - 130*S, ex + 48*S, HY + 155*S], fill=BROWN_L)
    ed.ellipse([ex - 26*S, HY - 95*S, ex + 26*S, HY + 110*S], fill=(196, 138, 80))
    return layer.rotate(-side * 14, center=(CX + side * 190 * S, HY - 140 * S),
                        resample=Image.BICUBIC)
for side in (-1, 1):
    img.paste(Image.alpha_composite(img.convert("RGBA"), floppy_ear(side)).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# head + forehead patch
ell(CX, HY, 235*S, 215*S, FUR)
ell(CX, HY-95*S, 130*S, 95*S, FUR_D)         # golden forehead patch
ell(CX, HY-60*S, 60*S, 45*S, CREAM)          # white blaze

# muzzle (two cheek bumps + chin)
ell(CX-85*S, HY+95*S, 95*S, 70*S, CREAM)
ell(CX+85*S, HY+95*S, 95*S, 70*S, CREAM)
ell(CX, HY+125*S, 80*S, 55*S, CREAM)

# blush
ell(CX-165*S, HY+75*S, 34*S, 22*S, (255, 150, 165, 170))
ell(CX+165*S, HY+75*S, 34*S, 22*S, (255, 150, 165, 170))

# ---------- eyes: huge, round, glossy ----------
for ex in (CX-105*S, CX+105*S):
    ey = HY-30*S
    ell(ex, ey, 52*S, 58*S, EYE)                       # eyeball
    ell(ex, ey, 40*S, 46*S, (58, 38, 28))              # iris
    ell(ex, ey, 22*S, 26*S, (20, 12, 10))              # pupil
    ell(ex-16*S, ey-20*S, 14*S, 16*S, (255, 255, 255)) # big highlight
    ell(ex+14*S, ey+16*S, 6*S, 7*S, (255, 255, 255, 220))  # small highlight
    # upper lash line
    arc(ex, ey-6*S, 54*S, 56*S, 200, 340, BROWN_D, 6*S)

# eyebrows (tiny happy arcs)
arc(CX-105*S, HY-108*S, 42*S, 30*S, 200, 340, BROWN_D, 7*S)
arc(CX+105*S, HY-108*S, 42*S, 30*S, 200, 340, BROWN_D, 7*S)

# ---------- nose, mouth, tongue ----------
# nose: soft rounded triangle
poly([(CX-42*S, HY+62*S), (CX+42*S, HY+62*S), (CX, HY+108*S)], NOSE)
ell(CX, HY+68*S, 42*S, 18*S, NOSE)
ell(CX-18*S, HY+66*S, 10*S, 6*S, (255, 255, 255, 160))  # nose shine
# philtrum + mouth
d.line([(CX, HY+106*S), (CX, HY+128*S)], fill=NOSE, width=6*S)
arc(CX-38*S, HY+118*S, 38*S, 30*S, 15, 165, NOSE, 6*S)
arc(CX+38*S, HY+118*S, 38*S, 30*S, 15, 165, NOSE, 6*S)
# tongue sticking out, happy
rrect(CX-30*S, HY+128*S, CX+30*S, HY+200*S, 28*S, PINK)
d.line([(CX, HY+150*S), (CX, HY+192*S)], fill=PINK_D, width=5*S)
arc(CX, HY+200*S, 30*S, 14*S, 0, 180, PINK_D, 5*S)

# ---------- finishing touches ----------
# sparkles
def sparkle(cx, cy, s, fill=(255, 255, 255, 230)):
    poly([(cx, cy-s), (cx+s*0.28, cy-s*0.28), (cx+s, cy), (cx+s*0.28, cy+s*0.28),
          (cx, cy+s), (cx-s*0.28, cy+s*0.28), (cx-s, cy), (cx-s*0.28, cy-s*0.28)], fill)
sparkle(300*S, 250*S, 18*S)
sparkle(740*S, 300*S, 14*S)
sparkle(250*S, 620*S, 12*S)
sparkle(790*S, 640*S, 16*S)

# a bone on the grass (right)
bx, by = 800*S, 930*S
for (ox, oy) in [(-38, -14), (-38, 14), (38, -14), (38, 14)]:
    ell(bx+ox*S, by+oy*S, 20*S, 20*S, (255, 255, 255))
rrect(bx-45*S, by-14*S, bx+45*S, by+14*S, 14*S, (255, 255, 255))

# soft vignette
vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.ellipse([-W*0.18, -H*0.18, W*1.18, H*1.18], outline=(255, 220, 180, 60), width=90)
vig = vig.filter(ImageFilter.GaussianBlur(60))
img.paste(Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB"), (0, 0))

# ---------- downscale + save ----------
img = img.resize((1024, 1024), Image.LANCZOS)
img.save(OUT, "PNG", optimize=True)
print("saved", OUT)
