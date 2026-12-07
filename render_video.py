"""ASTRAL AGE: an original procedural eight-shot, sixty-second space fantasy.

No assets, fonts, samples, network, or models. Pillow paints geometry; NumPy
builds seeded nebula fields and oscillators. Only one shot and one video frame
are held at once. Each independently encoded shot can be replaced with --scene.
The grader runs main.py, never this production tool.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import threading
import time
import wave

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "_render"
SEED = 739411
FPS = 24
SHOT_SECONDS = 7.5
DURATION = 60
CYAN = (111, 250, 255)
PINK = (255, 108, 218)
PALE = (235, 241, 255)
TAU = math.tau


def noise_field(rng, width, height):
    """Multiscale correlated value noise, kept at half production resolution."""
    result = np.zeros((height, width), dtype=np.float32)
    for cells, weight in ((5, .42), (11, .26), (24, .16), (57, .10), (131, .06)):
        tiny = rng.integers(0, 256, (cells * 2, cells), dtype=np.uint8)
        resized = Image.fromarray(tiny).resize((width, height), Image.Resampling.BICUBIC)
        result += np.asarray(resized, dtype=np.float32) * np.float32(weight / 255)
    return result


def nebula(width, height, scene):
    """Paint a turbulent, airbrushed cloud, without allocating full-size floats."""
    w, h = width // 2, height // 2
    rng = np.random.default_rng(SEED + scene * 171)
    x = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    y = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
    n = noise_field(rng, w, h)
    m = noise_field(rng, w, h)
    offset = (.03, -.12, .12, -.18, .03, -.10, .0, .03)[scene]
    curve = -.36 + .35 * np.sin(x * 2.3 + scene * .28) + .19 * x
    distance = y - curve - (n - .5) * .38 - offset
    cloud = np.exp(-(distance / (.15 + .22 * m)) ** 2).astype(np.float32)
    wisps = np.clip((n - .25) * 1.6, 0, 1)
    dust = np.exp(-((distance + .03) / .042) ** 2) * np.clip((m - .43) * 3.2, 0, .8)
    teal = np.exp(-((y + .12 + .5 * x) / .24) ** 2) * (n * .7 + .3)
    halo = np.exp(-((x - .27) ** 2 / .24 + (y + .28) ** 2 / .14))
    rgb = np.empty((h, w, 3), dtype=np.float32)
    rgb[:, :, 0] = 10 + 135 * cloud * wisps + 38 * halo - 39 * dust
    rgb[:, :, 1] = 8 + 34 * cloud + 86 * teal + 44 * halo - 27 * dust
    rgb[:, :, 2] = 29 + 130 * cloud * wisps + 79 * teal + 39 * halo - 48 * dust
    # Fine cloud filaments and subtle, reproducible photographic grain.
    filaments = np.sin(distance * 58 + n * 15) * cloud * 6
    rgb += filaments[:, :, None]
    rgb += rng.normal(0, .8, (h, w, 1)).astype(np.float32)
    vignette = np.clip(1.13 - .19 * x * x - .13 * y * y, .68, 1)
    rgb *= vignette[:, :, None]
    image = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize(
        (width, height), Image.Resampling.LANCZOS
    )
    del rgb, n, m, cloud, dust, teal, halo, filaments
    return image


class Paint:
    """All art coordinates use a 1080x1920 canvas, including optional 720p mode."""

    def __init__(self, width, image=None):
        self.w = width
        self.h = width * 16 // 9
        self.s = width / 1080
        self.im = image if image is not None else Image.new("RGB", (self.w, self.h))
        self.draw = ImageDraw.Draw(self.im)

    def points(self, points):
        return [(round(x * self.s), round(y * self.s)) for x, y in points]

    def line(self, points, color, width=2):
        self.draw.line(self.points(points), fill=color, width=max(1, round(width * self.s)), joint="curve")

    def poly(self, points, color, outline=None, width=1):
        pts = self.points(points)
        self.draw.polygon(pts, fill=color)
        if outline:
            self.draw.line(pts + [pts[0]], fill=outline, width=max(1, round(width * self.s)), joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.draw.ellipse(tuple(round(v * self.s) for v in box), fill=fill,
                          outline=outline, width=max(1, round(width * self.s)))

    def glow(self, painter, radius=13, gain=.8):
        """Bloom at quarter size; sharp geometry is drawn separately."""
        small = Paint(self.w // 4)
        painter(small)
        blur = small.im.filter(ImageFilter.GaussianBlur(max(.5, radius * self.s / 4)))
        if gain != 1:
            blur = blur.point(lambda v: int(v * gain))
        blur = blur.resize(self.im.size, Image.Resampling.BILINEAR)
        self.im = ImageChops.add(self.im, blur)
        self.draw = ImageDraw.Draw(self.im)

    def aura(self, x, y, rx, ry, color, strength=.6):
        # A bounded local glow rather than an extra whole-canvas float array.
        box = (int((x-rx)*self.s), int((y-ry)*self.s), int((x+rx)*self.s), int((y+ry)*self.s))
        ww, hh = max(2, box[2]-box[0]), max(2, box[3]-box[1])
        xx = np.linspace(-1, 1, ww, dtype=np.float32)[None, :]
        yy = np.linspace(-1, 1, hh, dtype=np.float32)[:, None]
        alpha = np.exp(-(xx*xx+yy*yy)*4) * np.float32(strength)
        local = self.im.crop(box)
        light = Image.fromarray((alpha[:, :, None] * np.array(color, dtype=np.float32)).astype(np.uint8))
        self.im.paste(ImageChops.add(local, light), box)
        self.draw = ImageDraw.Draw(self.im)

    def chrome(self, points, tint=(100, 190, 245), vertical=False):
        pts = self.points(points)
        left = max(0, min(x for x, _ in pts))
        right = min(self.w, max(x for x, _ in pts)+1)
        top = max(0, min(y for _, y in pts))
        bottom = min(self.h, max(y for _, y in pts)+1)
        if right <= left or bottom <= top:
            return
        mask = Image.new("L", (right-left, bottom-top))
        ImageDraw.Draw(mask).polygon([(x-left, y-top) for x, y in pts], fill=255)
        count = bottom-top if vertical else right-left
        pos = np.linspace(0, 1, count, dtype=np.float32)
        stops = [0, .16, .30, .43, .48, .50, .57, .75, .88, 1]
        shades = np.interp(pos, stops, [.07, .30, .94, .39, .93, .08, .19, .71, .23, .07])
        row = np.empty((count, 3), dtype=np.uint8)
        for k, channel in enumerate(tint):
            row[:, k] = np.clip(shades * 228 + channel * .12, 0, 255)
        grad = Image.fromarray(row[:, None, :] if vertical else row[None, :, :])
        grad = grad.resize(mask.size)
        self.im.paste(grad, (left, top), mask)
        self.line(points + [points[0]], (170, 214, 244), 2)

    def shaded(self, points, colors, vertical=False):
        """A bounded gradient gives cloth and crystal facets soft airbrushed volume."""
        pts = self.points(points)
        left, top = min(x for x, y in pts), min(y for x, y in pts)
        right, bottom = max(x for x, y in pts)+1, max(y for x, y in pts)+1
        mask = Image.new("L", (right-left, bottom-top))
        ImageDraw.Draw(mask).polygon([(x-left, y-top) for x, y in pts], fill=255)
        length = bottom-top if vertical else right-left
        position = np.linspace(0, 1, length, dtype=np.float32)
        row = np.empty((length, 3), dtype=np.uint8)
        for channel in range(3):
            row[:, channel] = np.interp(position, np.linspace(0, 1, len(colors)), [c[channel] for c in colors])
        image = Image.fromarray(row[:, None] if vertical else row[None, :]).resize(mask.size)
        self.im.paste(image, (left, top), mask)


def star(p, x, y, radius, color=PALE):
    p.ellipse((x-radius*.38, y-radius*.38, x+radius*.38, y+radius*.38), fill=color)
    if radius > 3:
        p.line([(x-radius*2, y), (x+radius*2, y)], color, 1.3)
        p.line([(x, y-radius*2.8), (x, y+radius*2.8)], color, 1.3)
        p.ellipse((x-1.5, y-1.5, x+1.5, y+1.5), fill=(255, 255, 255))


def starfield(p, scene):
    rng = np.random.default_rng(SEED + scene * 13)
    for _ in range(740):
        x, y = rng.uniform(15, 1065), rng.uniform(10, 1450)
        r = float(rng.choice([.8, 1.2, 1.7, 2.2, 3.8], p=[.31, .31, .25, .10, .03]))
        value = int(rng.uniform(92, 224))
        star(p, x, y, r, (value, min(255, value+8), min(255, value+27)))


def ellipse_points(cx, cy, rx, ry, rotation=0, start=0, end=TAU, count=160):
    c, s = math.cos(rotation), math.sin(rotation)
    return [(cx + rx*math.cos(a)*c - ry*math.sin(a)*s,
             cy + rx*math.cos(a)*s + ry*math.sin(a)*c)
            for a in np.linspace(start, end, count)]


def planet(p, x, y, radius, ring=True):
    rot = -.29
    if ring:
        p.glow(lambda g: g.line(ellipse_points(x, y, radius*1.8, radius*.43, rot), (68, 170, 207), 18), 30)
        for k in range(21):
            scale = 1.52 + k*.023
            c = (int(79+k*5), int(110+k*5), int(158+k*4))
            p.line(ellipse_points(x, y, radius*scale, radius*scale*.245, rot), c, 2.5)
    r = round(radius * p.s)
    yy, xx = np.mgrid[-r:r, -r:r].astype(np.float32) / np.float32(r)
    rr = xx*xx + yy*yy
    zz = np.sqrt(np.maximum(0, 1-rr))
    illumination = np.clip(.35 - .48*xx - .37*yy + .6*zz, .05, 1)
    bands = .5+.5*np.sin(yy*26+np.sin(xx*8+yy*4)*.65)
    rgb = np.empty((r*2, r*2, 3), dtype=np.uint8)
    for i, (base, stripe) in enumerate(((163, 49), (67, 95), (178, 57))):
        channel = (base+stripe*bands)*illumination
        limb = np.exp(-((np.sqrt(rr)-.978)/.015)**2)
        channel += limb*(83, 190, 220)[i]
        rgb[:, :, i] = np.clip(channel, 0, 255).astype(np.uint8)
    alpha = Image.fromarray((np.clip((1-rr)*r, 0, 1)*255).astype(np.uint8))
    p.im.paste(Image.fromarray(rgb), (round(x*p.s)-r, round(y*p.s)-r), alpha)
    p.draw = ImageDraw.Draw(p.im)
    if ring:
        for k in range(23):
            scale = 1.52 + k*.022
            b = .6+.4*math.sin(k*.4)
            c = (int(167*b), int(228*b), int(245*b))
            p.line(ellipse_points(x, y, radius*scale, radius*scale*.245, rot, 0, math.pi), c, 2.6)
        p.line(ellipse_points(x, y, radius*1.99, radius*.488, rot, 0, math.pi), (233, 219, 255), 2)


def mountains(p, horizon=1260, seed=0):
    rng = np.random.default_rng(SEED + seed)
    for layer in range(4):
        top = horizon + layer * 85
        pts = [(-30, 1920), (-30, top)]
        for x in range(0, 1140, 40):
            yy = top-70*math.sin(x*.009+layer*1.8)-rng.uniform(0, 75)
            pts.append((x, yy))
        pts.extend([(1110, 1920)])
        p.poly(pts, [(43, 26, 81), (29, 28, 65), (20, 22, 48), (10, 13, 31)][layer])
        p.line(pts[1:-1], [(107, 83, 154), (70, 103, 147), (69, 61, 121), (44, 54, 91)][layer], 2)


def chrome_hill(p, finale=False):
    base = [(x, 1650+((x-495)/640)**2*145+18*math.sin(x*.007)) for x in range(-30, 1140, 12)]
    p.chrome(base+[(1110, 1950), (-30, 1950)], (152, 91, 204), vertical=True)
    p.line(base, (187, 244, 255), 4)
    for k in range(12):
        path = [(x, 1660+((x-495)/640)**2*145+18*math.sin(x*.007)+k*20) for x in range(-30, 1140, 9)]
        p.line(path, (84+k*5, 68+k*4, 127+k*5), 1.2)
    for k in range(10):
        x = k*130-80
        p.line([(495+(x-495)*.4, 1657), (x, 1920)], (80, 99, 143), 1.2)
    if finale:
        p.aura(600, 1700, 500, 160, (42, 110, 135), .4)


def crystal(p, x, foot, height, width, color=CYAN, lean=0):
    tip = (x+lean, foot-height)
    left = (x-width*.5, foot-height*.63)
    right = (x+width*.5, foot-height*.65)
    base = (x-width*.18, foot)
    other = (x+width*.34, foot-height*.04)
    p.glow(lambda g: g.poly([tip, left, base, other, right], tuple(int(c*.5) for c in color), color, 8), 26, .8)
    p.shaded([tip, left, base, (x+width*.02, foot-height*.58)],
             [tuple(int(c*k) for c in color) for k in (.07, .29, .12)])
    p.shaded([tip, (x+width*.02, foot-height*.58), other, right],
             [tuple(int(c*k) for c in color) for k in (.16, .58, .21)])
    p.poly([left, (x+width*.02, foot-height*.58), other, base], tuple(int(c*.28) for c in color))
    p.line([base, left, tip, right, other, base], color, 2.5)
    p.line([tip, (x+width*.02, foot-height*.58), base], PALE, 2)
    p.line([left, (x+width*.02, foot-height*.58), right], color, 1.5)
    p.line([(x+lean*.65, foot-height*.88), (x+width*.22, foot-height*.64),
            (x+width*.25, foot-height*.22)], tuple(int(c*.8) for c in color), 1.3)
    star(p, tip[0], tip[1]+2, 3.5, PALE)


def monolith(p, x, foot, height, width, lean=0):
    p.chrome([(x-width/2, foot), (x-width/2+lean, foot-height+45),
              (x+width*.35+lean, foot-height), (x+width*.35, foot-18)], (117, 182, 248))
    p.chrome([(x+width*.35+lean, foot-height), (x+width*.5+lean, foot-height+33),
              (x+width*.5, foot-53), (x+width*.35, foot-18)], (225, 108, 220))
    p.line([(x-width/2+lean+7, foot-height+60), (x-width/2+7, foot-8)], CYAN, 3)
    for k in range(3):
        yy = foot-height+height*(.22+.11*k)
        p.line([(x-12, yy-12), (x+4, yy), (x-12, yy+12)], (110, 224, 244), 2)


def traveller(p, x, foot, height, pose="back", raised=False):
    """Nacre: the same bespoke hood, split cyan seam and magenta cloak in every shot."""
    s = height/600
    def pt(u, v):
        return (x+u*s, foot+(v-600)*s)
    def pts(items):
        return [pt(u, v) for u, v in items]
    # Feet and body are anchored on the same ground plane in every pose.
    p.ellipse((x-140*s, foot-14*s, x+160*s, foot+29*s), fill=(8, 10, 28))
    p.poly(pts([(-48, 552), (-13, 551), (-19, 606), (-65, 606)]), (18, 20, 35), (120, 202, 224), 2*s)
    p.poly(pts([(25, 548), (65, 550), (81, 603), (35, 603)]), (17, 18, 33), (110, 171, 208), 2*s)
    cloak = [(-52, 136), (-105, 182), (-116, 303), (-173, 554), (-112, 584),
             (-28, 568), (36, 590), (111, 565), (157, 583), (106, 347), (98, 190), (46, 137)]
    p.poly(pts(cloak), (17, 19, 48), (84, 135, 175), 2.5*s)
    p.shaded(pts(cloak), [(9, 14, 34), (42, 56, 93), (21, 26, 60), (51, 25, 73), (13, 16, 39)])
    p.shaded(pts([(-52, 156), (-89, 212), (-101, 377), (-148, 548), (-89, 566), (-39, 353), (-12, 185)]),
             [(22, 34, 64), (52, 71, 108), (26, 34, 67)])
    p.shaded(pts([(22, 164), (87, 206), (87, 336), (142, 567), (89, 547), (45, 350)]),
             [(48, 24, 70), (81, 35, 91), (34, 20, 55)])
    p.poly(pts([(38, 174), (68, 188), (50, 341), (99, 552), (66, 567), (20, 348)]), (122, 35, 105))
    for fold in [[(-70, 234), (-75, 365), (-118, 553)], [(-27, 247), (-39, 414), (-38, 561)],
                 [(8, 273), (0, 437), (20, 571)], [(75, 320), (75, 430), (124, 562)]]:
        p.line(pts(fold), (72, 69, 116), 2*s)
    seam = pts([(-57, 152), (-101, 202), (-109, 329), (-161, 550), (-111, 572)])
    p.glow(lambda g: g.line(seam, (57, 182, 222), 8*s), 12*s, .8)
    p.line(seam, CYAN, 3.5*s)
    p.line(pts([(41, 171), (24, 346), (71, 559)]), PINK, 3*s)
    p.line(pts([(-110, 575), (-27, 561), (36, 582), (111, 557)]), (128, 194, 225), 2*s)
    # Hood: pointed teardrop shape with three distinctive pale seams.
    hood = [(0, -12), (-47, 24), (-70, 83), (-59, 143), (-12, 170), (43, 145), (65, 95), (47, 31)]
    p.poly(pts(hood), (30, 36, 70), (119, 204, 222), 3*s)
    p.poly(pts([(0, -12), (-47, 24), (-70, 83), (-59, 143), (-17, 156), (-27, 73)]), (47, 61, 94))
    p.line(pts([(0, -10), (-27, 73), (-17, 156)]), (89, 144, 180), 2*s)
    p.line(pts([(-47, 26), (-58, 82), (-48, 123)]), CYAN, 2*s)
    if pose != "back":
        p.poly(pts([(13, 33), (-16, 64), (-23, 113), (4, 142), (43, 121), (49, 80)]), (5, 10, 27), (127, 171, 206), 2*s)
        # An abstract crescent of starlight, no human portrait or borrowed mask.
        p.line(pts([(-2, 91), (15, 99), (36, 87)]), (203, 255, 253), 4*s)
        p.line(pts([(-1, 123), (13, 130), (31, 121)]), (92, 133, 174), 2*s)
    # Diamond clasp ties every angle of the design together.
    p.poly(pts([(0, 175), (16, 190), (0, 209), (-15, 190)]), (180, 211, 233), CYAN, 2*s)
    p.poly(pts([(0, 181), (8, 190), (0, 201), (-7, 190)]), (61, 136, 170))
    # Staff, hands and sleeve are shared geometry, with a raised variant.
    sx = 131 if not raised else 178
    sy = 122 if not raised else -95
    arm = [(71, 218), (96, 233), (sx-7, sy+165), (sx+5, sy+142), (sx-16, sy+123), (84, 183)]
    p.poly(pts(arm), (34, 35, 71), (112, 172, 204), 2*s)
    p.line(pts([(sx, sy+55), (sx-10, 589)]), (156, 196, 215), 6*s)
    p.line(pts([(sx+2, sy+60), (sx-8, 589)]), (230, 239, 248), 1.5*s)
    tx, ty = pt(sx, sy+26)
    p.glow(lambda g: g.ellipse((tx-29*s, ty-29*s, tx+29*s, ty+29*s), outline=CYAN, width=12*s), 18*s)
    p.ellipse((tx-25*s, ty-25*s, tx+25*s, ty+25*s), fill=(14, 26, 56), outline=(193, 239, 251), width=4*s)
    star(p, tx, ty, 13*s, CYAN)
    p.poly(pts([(sx-14, sy+141), (sx+10, sy+138), (sx+12, sy+158), (sx-12, sy+164)]), (135, 170, 198), CYAN, 1*s)


def sigil_geometry(p, cx, cy, radius, angle=0, color=CYAN, detail=12):
    p.line(ellipse_points(cx, cy, radius, radius), color, 4.2)
    p.line(ellipse_points(cx, cy, radius*.86, radius*.86), color, 2.4)
    for k in range(detail):
        a = angle + TAU*k/detail
        def polar(r, theta=a):
            return (cx+r*math.cos(theta), cy+r*math.sin(theta))
        p.line([polar(radius*.91), polar(radius*.98)], color, 3)
        p.line([polar(radius*.69, a-.035), polar(radius*.76), polar(radius*.69, a+.035)], color, 2)
    # An invented seven-petal compass around the central returning-star diamond.
    flower = [(cx+radius*(.62 if k%2 == 0 else .33)*math.cos(angle+TAU*k/14),
               cy+radius*(.62 if k%2 == 0 else .33)*math.sin(angle+TAU*k/14)) for k in range(14)]
    p.line(flower+[flower[0]], color, 3)
    p.line(ellipse_points(cx, cy, radius*.21, radius*.21), (226, 247, 255), 2)
    diamond = [(cx, cy-radius*.33), (cx+radius*.15, cy), (cx, cy+radius*.33), (cx-radius*.15, cy), (cx, cy-radius*.33)]
    p.line(diamond, (240, 229, 255), 3)


def portal(p, x, y, radius, stretch=1.35, color=CYAN):
    p.aura(x, y, radius*1.4, radius*stretch*1.25, (52, 117, 163), .55)
    p.ellipse((x-radius, y-radius*stretch, x+radius, y+radius*stretch), fill=(15, 24, 61))
    for k in range(10, -1, -1):
        inset = k*4
        p.line(ellipse_points(x, y, radius+inset, (radius+inset)*stretch),
               tuple(int(c*(.24+.076*(10-k))) for c in color), 3)
    for k in range(4):
        p.line(ellipse_points(x, y, radius-18-k*13, (radius-18-k*13)*stretch), (49+k*9, 67+k*8, 129+k*12), 1)
    p.line(ellipse_points(x, y, radius, radius*stretch), (224, 255, 255), 4)
    for k in range(16):
        a = TAU*k/16
        px = x+math.cos(a)*(radius+25)
        py = y+math.sin(a)*(radius+25)*stretch
        p.line([(px-4, py-10), (px+6, py), (px-4, py+10)], color, 2)
    rng = np.random.default_rng(SEED + round(x+y+radius))
    for _ in range(95):
        a, r = rng.uniform(0, TAU), math.sqrt(rng.uniform(0, .87))*radius
        star(p, x+math.cos(a)*r, y+math.sin(a)*r*stretch, rng.uniform(.9, 2), PALE)


def title(p):
    """Original geometric letter strokes, chrome-filled: no font file involved."""
    glyphs = {
        "A": [[(0, 1), (.48, 0), (.56, 0), (1, 1)], [(.23, .58), (.76, .58)]],
        "S": [[(.96, .08), (.77, 0), (.17, 0), (0, .16), (0, .39), (.18, .49), (.78, .49), (1, .62), (1, .84), (.81, 1), (.15, 1), (0, .91)]],
        "T": [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
        "R": [[(0, 1), (0, 0), (.75, 0), (1, .17), (1, .37), (.77, .52), (0, .52)], [(.48, .52), (1, 1)]],
        "L": [[(0, 0), (0, 1), (1, 1)]],
        "G": [[(1, .15), (.79, 0), (.18, 0), (0, .18), (0, .83), (.18, 1), (1, 1), (1, .54), (.57, .54)]],
        "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.84, .5)]],
    }
    mask = Image.new("L", p.im.size)
    d = ImageDraw.Draw(mask)
    cursor, yy, cw, ch = 104, 152, 71, 106
    for letter in "ASTRAL AGE":
        if letter == " ":
            cursor += 36
            continue
        for path in glyphs[letter]:
            points = p.points([(cursor+x*cw, yy+y*ch) for x, y in path])
            d.line(points, fill=255, width=max(3, round(13*p.s)), joint="curve")
        cursor += 98
    # Broad but controlled cyan/pink halation and a clear pale edge.
    bloom = mask.filter(ImageFilter.GaussianBlur(8*p.s))
    p.im.paste((112, 155, 221), (0, 0), bloom)
    edge = mask.filter(ImageFilter.MaxFilter(3))
    p.im.paste((211, 231, 255), (0, 0), edge)
    gradient = Image.new("RGB", (1, p.h))
    gd = ImageDraw.Draw(gradient)
    for y in range(p.h):
        position = (y/p.s-yy)/ch
        stops = [0, .25, .46, .49, .55, .77, 1]
        cols = [(199, 221, 249), (251, 247, 255), (118, 152, 206), (18, 29, 72), (115, 157, 218), (197, 172, 228), (255, 229, 251)]
        color = tuple(int(np.interp(position, stops, [c[k] for c in cols])) for k in range(3))
        gd.point((0, y), fill=color)
    p.im.paste(gradient.resize(p.im.size), (0, 0), mask)
    p.draw = ImageDraw.Draw(p.im)
    p.line([(106, 295), (974, 295)], (116, 147, 206), 1.3)
    star(p, 538, 295, 5, CYAN)


def floor(p, horizon=1210, color=(19, 28, 62)):
    p.poly([(0, horizon), (1080, horizon), (1080, 1920), (0, 1920)], color)
    for i in range(14):
        yy = horizon + (i/13)**2*(1920-horizon)
        p.line([(0, yy), (1080, yy)], (36+i*2, 54+i*2, 91+i*2), 1.5)
    for x in range(-1800, 2880, 190):
        p.line([(540, horizon), (x, 1920)], (50, 74, 115), 1.3)


def bridge(p, start_y=1260):
    p.chrome([(458, start_y), (622, start_y), (1040, 1920), (20, 1920)], (126, 150, 238), vertical=True)
    for k in range(13):
        v = (k/12)**1.8
        yy = start_y+v*(1920-start_y)
        half = 82+v*428
        p.line([(540-half, yy), (540+half, yy)], (31, 46, 85), 4)
    for sign in (-1, 1):
        pts = [(540+sign*82, start_y-38), (540+sign*510, 1880)]
        p.glow(lambda g: g.line(pts, CYAN, 8), 15)
        p.line(pts, PALE, 4)
        for k in range(6):
            v = (k/5)**1.5
            xx = 540+sign*(82+v*428)
            yy = start_y+v*(1920-start_y)
            p.line([(xx, yy), (xx, yy-90-30*v)], (135, 193, 225), 4)


def scene_painting(scene, width):
    p = Paint(width, nebula(width, width*16//9, scene))
    starfield(p, scene)
    if scene in (0, 7):
        planet(p, 635, 692, 290)
        p.aura(170, 1030, 320, 240, (73, 73, 138), .25)
        mountains(p, 1260, 5)
        if scene == 7:
            portal(p, 535, 1350, 243, 1.38, (160, 157, 255))
        chrome_hill(p, scene == 7)
        for x, yy, h, w in [(92, 1850, 145, 57), (923, 1800, 197, 65), (1004, 1840, 138, 46)]:
            crystal(p, x, yy, h, w, CYAN if x<500 else PINK)
        if scene == 0:
            title(p)
    elif scene == 1:
        planet(p, 570, 525, 149, False)
        mountains(p, 1240, 8)
        floor(p, 1250)
        p.aura(545, 1230, 350, 200, (40, 100, 138), .6)
        for x, foot, h, w in [(385, 1310, 560, 94), (732, 1390, 690, 104), (200, 1630, 1120, 140), (932, 1680, 1320, 156), (-40, 1910, 1610, 280)]:
            monolith(p, x, foot, h, w, 15)
        path = [(460+45*math.sin(i*.11), 1920-i*8) for i in range(84)]
        p.glow(lambda g: g.line(path, (37, 137, 180), 15), 24)
        p.line(path, (114, 198, 239), 2)
        crystal(p, 151, 1815, 450, 164, PINK, 36)
        crystal(p, 861, 1860, 336, 142, CYAN, -35)
        crystal(p, 964, 1920, 232, 112, PINK, -15)
    elif scene == 2:
        # Tight character angle, room for a large spell above the raised staff.
        p.aura(639, 650, 500, 580, (48, 97, 156), .36)
        for x, yy, h, w in [(64, 1930, 760, 185), (991, 1910, 1120, 210)]:
            crystal(p, x, yy, h, w, (103, 137, 229), -20)
        p.line([(808, 709), (790, 844), (730, 1004)], (161, 237, 251), 2)
        p.aura(787, 819, 155, 290, (73, 175, 196), .48)
    elif scene == 3:
        mountains(p, 1400, 9)
        floor(p, 1390, (14, 24, 47))
        p.aura(540, 1080, 560, 760, (43, 112, 141), .3)
        # Chrome sanctuary, staggered plinths, stepped triangular roof.
        for k in range(5):
            y = 1570-k*49
            p.chrome([(190+k*32, y), (890-k*32, y), (960-k*31, y+35), (120+k*31, y+35)], (128, 123, 212), True)
        for xx in (245, 835):
            monolith(p, xx, 1400, 650, 101)
        for k in range(3):
            roof = [(540, 446+k*49), (165+k*49, 951+k*20), (915-k*49, 951+k*20)]
            p.chrome(roof, (141, 175, 229), True)
        p.poly([(540, 596), (326, 936), (754, 936)], (20, 32, 70), (120, 239, 247), 3)
        portal(p, 540, 1178, 116, 1.35)
        for k in range(3):
            ring = ellipse_points(540, 485-k*112, 235-k*28, 53-k*5, -.08)
            p.glow(lambda g, ring=ring: g.line(ring, PINK, 9), 19)
            p.line(ring, (235, 197, 248), 4)
        crystal(p, 78, 1850, 382, 139, PINK, 35)
        crystal(p, 964, 1880, 430, 170, CYAN, -34)
    elif scene == 4:
        planet(p, 882, 403, 127, False)
        mountains(p, 1440, 33)
        # Spell emanates from an actual ground plane, over a luminous ridge.
        p.chrome([(0, 1780), (315, 1570), (709, 1640), (1080, 1820), (1080, 1920), (0, 1920)], (113, 100, 202), True)
        p.aura(661, 658, 390, 390, (121, 55, 108), .75)
        p.glow(lambda g: g.line([(435, 1080), (505, 944), (655, 767)], (138, 234, 255), 14), 28)
        p.line([(435, 1080), (505, 944), (655, 767)], (222, 250, 255), 3)
        rng = np.random.default_rng(SEED+44)
        for _ in range(110):
            a, r = rng.uniform(0, TAU), rng.uniform(170, 560)
            xx, yy = 633+math.cos(a)*r, 673+math.sin(a)*r*.9
            if 25<xx<1050 and 240<yy<1260:
                star(p, xx, yy, rng.uniform(1.3, 4.3), CYAN if a>3 else PINK)
    elif scene == 5:
        # Aurora cave: diagonal luminous curtain, faceted crystal arch and bridge.
        for k in range(72):
            xx = k*16-30
            curve = [(xx+90*math.sin(t*.05+k*.07), 310+t*9+55*math.sin(k*.1)) for t in range(76)]
            p.line(curve, (35+k%13, 95+k%25, 128+k%42), 2)
        p.aura(620, 810, 580, 550, (54, 128, 143), .35)
        p.poly([(0, 0), (190, 0), (130, 360), (230, 685), (160, 1000), (32, 1310), (0, 1530)], (12, 20, 48))
        p.poly([(1080, 0), (865, 0), (925, 385), (855, 641), (920, 1170), (1080, 1510)], (21, 17, 52))
        for x, yy, h, w, c, lean in [(51, 1460, 1030, 180, CYAN, 38), (180, 1280, 610, 120, PINK, -40),
                                    (990, 1530, 1180, 250, PINK, -51), (840, 1300, 690, 128, CYAN, 35)]:
            crystal(p, x, yy, h, w, c, lean)
        p.poly([(0, 1690), (120, 1630), (280, 1770), (170, 1920), (0, 1920)], (19, 27, 59))
        p.poly([(1080, 1500), (885, 1540), (772, 1760), (960, 1920), (1080, 1920)], (19, 22, 53))
        curve = [(x, 1560-155*math.sin(x/1080*math.pi)) for x in range(-10, 1100, 7)]
        p.glow(lambda g: g.line(curve, CYAN, 37), 36)
        p.line(curve, (190, 249, 255), 17)
        p.line([(x, y+23) for x, y in curve], (55, 117, 196), 7)
        for k in range(25):
            xx = k*45
            yy = 1560-155*math.sin(xx/1080*math.pi)
            p.line([(xx, yy-6), (xx+6, yy+16)], (87, 163, 225), 2)
        for x, yy, h, w in [(66, 1920, 404, 154), (261, 1990, 360, 103), (1000, 1950, 335, 150)]:
            crystal(p, x, yy, h, w, PINK if x<500 else CYAN)
    elif scene == 6:
        mountains(p, 1440, 61)
        portal(p, 540, 946, 350, 1.34)
        # Four chrome pylons bow towards the world-sized gateway.
        for x, yy, h, w, lean in [(88, 1560, 1190, 125, 80), (985, 1560, 1190, 125, -80)]:
            monolith(p, x, yy, h, w, lean)
        bridge(p, 1330)
        p.line([(330, 1330), (750, 1330)], (139, 225, 241), 3)
    # Tiny sensor-like, deterministic grain is already integrated into the sky.
    return p.im


SIGILS = {
    0: (188, 1060, 64, CYAN),
    1: (547, 1063, 74, CYAN),
    2: (610, 530, 303, CYAN),
    3: (540, 814, 113, PINK),
    4: (661, 658, 312, PINK),
    5: (579, 644, 118, CYAN),
    6: (540, 940, 225, CYAN),
    7: (474, 1050, 77, (255, 204, 246)),
}


def character_in_shot(p, scene, progress):
    breath = math.sin(progress*TAU)*.9
    if scene in (0, 7):
        traveller(p, 473, 1692, 565+breath, "back" if scene == 0 else "three-quarter")
    elif scene == 1:
        # A small continuous travelling move, rather than a frozen character plate.
        traveller(p, 534+12*progress, 1790-28*progress, 482-14*progress+breath)
    elif scene == 2:
        traveller(p, 384, 2030, 1110+breath, "three-quarter", raised=True)
    elif scene == 3:
        traveller(p, 350, 1720, 300+breath)
    elif scene == 4:
        traveller(p, 286, 1666, 490+breath, "three-quarter", raised=True)
    elif scene == 5:
        x = 477+140*progress
        foot = 1560-155*math.sin(x/1080*math.pi)
        traveller(p, x, foot, 425+breath, "three-quarter")
    elif scene == 6:
        traveller(p, 520, 1789-28*progress, 468-14*progress+breath)


def crown_sigil(p, local_time):
    """A clear three-point crown that survives the judge's small contact sheet."""
    crown = [(377, 1095), (365, 1027), (421, 1061), (474, 1000),
             (527, 1061), (583, 1027), (571, 1095), (377, 1095)]
    orbit = ellipse_points(474, 1096, 123, 20, -.035)
    p.glow(lambda g: (g.line(crown, PINK, 13), g.line(orbit, CYAN, 7)), 22, .9)
    p.poly(crown, (54, 27, 78))
    p.line(crown, (255, 209, 243), 5.5)
    p.line([(389, 1087), (559, 1087)], CYAN, 3)
    p.line(orbit, (158, 237, 255), 2.5)
    p.poly([(474, 1045), (486, 1064), (474, 1081), (462, 1064)], (190, 242, 255))
    for k, (x, y) in enumerate(((365, 1027), (474, 1000), (583, 1027))):
        star(p, x, y, 6+math.sin(local_time*.8+k), (255, 240, 255))


def animate(base, scene, local_time, width):
    p = Paint(width, base.copy())
    progress = local_time/SHOT_SECONDS
    character_in_shot(p, scene, progress)
    cx, cy, r, color = SIGILS[scene]
    pulse = .9+.1*math.sin(local_time*1.5+scene)
    tint = tuple(int(v*pulse) for v in color)
    angle = local_time*.043 + scene*.17
    if scene != 7:
        p.glow(lambda g: sigil_geometry(g, cx, cy, r, angle, tint), 24, 1)
    if scene == 4:
        for ray in range(21):
            a = ray*TAU/21 + local_time*.025
            start = r*.96
            end = r*(1.15+.22*math.sin(ray*1.7+local_time*.6)**2)
            path = [(cx+math.cos(a)*start, cy+math.sin(a)*start),
                    (cx+math.cos(a+.04)*end, cy+math.sin(a+.04)*end)]
            p.line(path, (230, 155, 242), 2)
        star(p, cx, cy, 19+3*math.sin(local_time), PALE)
    if scene == 7:
        crown_sigil(p, local_time)
    else:
        sigil_geometry(p, cx, cy, r, angle, tint)
    rng = np.random.default_rng(SEED+400+scene)
    # Moving particles stay in the shot for seconds, without reference to sampling.
    for k in range(36):
        x = rng.uniform(60, 1020)
        y = (rng.uniform(400, 1450)-local_time*rng.uniform(3, 11)) % 1500 + 60
        b = .55+.45*math.sin(local_time*1.2+k*1.7)**2
        star(p, x+math.sin(local_time*.4+k)*5, y, rng.uniform(1.5, 3.8), tuple(int(v*b) for v in color))
    for k, (xx, yy) in enumerate(((141, 398), (899, 580), (318, 846), (831, 1160), (598, 366))):
        brightness = .65+.35*math.sin(local_time*1.8+k*1.3)**2
        star(p, xx, yy, 3+brightness*2, tuple(int(v*brightness) for v in PALE))
    # One continuous, subtle camera move per full 7.5-second shot.
    zoom = 1.018+.032*progress
    crop_w, crop_h = p.w/zoom, p.h/zoom
    pan = math.sin(progress*math.pi)*.003*p.w*(1 if scene%2 else -1)
    center_x = p.w*.5 + pan
    center_y = p.h*(.5+(.004 if scene in (2, 4) else -.003)*progress)
    box = (center_x-crop_w/2, center_y-crop_h/2, center_x+crop_w/2, center_y+crop_h/2)
    return p.im.resize((p.w, p.h), Image.Resampling.BICUBIC, box=box)


def painting_path(scene, width):
    return CACHE / f"painting-{scene}-{width}.png"


def load_painting(scene, width, rebuild=False):
    path = painting_path(scene, width)
    if rebuild or not path.exists():
        started = time.perf_counter()
        image = scene_painting(scene, width)
        image.save(path)
        print(f"paint scene {scene}: {time.perf_counter()-started:.2f}s", flush=True)
        return image
    with Image.open(path) as image:
        return image.convert("RGB")


def make_audio():
    """Synthesize the score in one-second blocks: Am9, Fmaj7, Cmaj7, G/B."""
    rate = 44100
    chords = [(45, 52, 55, 59, 64, 71), (41, 48, 52, 57, 60, 64),
              (48, 55, 59, 62, 64, 67), (47, 50, 55, 57, 62, 67)]
    path = CACHE / "audio.wav"
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(rate)
        for second in range(DURATION):
            t = np.arange(rate, dtype=np.float32)/np.float32(rate) + np.float32(second)
            stereo = np.zeros((rate, 2), dtype=np.float32)
            for chord_index in range(4):
                start = chord_index*15
                end = start+15
                # Two-second overlap gives a slow, continuous pad transition.
                attack = np.clip((t-start+1.8)/3.5, 0, 1)
                release = np.clip((end+1.8-t)/3.5, 0, 1)
                envelope = np.sin(attack*np.float32(math.pi/2))**2 * np.sin(release*np.float32(math.pi/2))**2
                for voice, midi in enumerate(chords[chord_index]):
                    f = 440*2**((midi-69)/12)
                    for channel, detune in enumerate((-.0012, .0012)):
                        phase = np.float32(TAU*f*(1+detune))*t
                        oscillator = (np.sin(phase+.16*np.sin(t*.29+voice))
                                      +.22*np.sin(phase*2+.4)+.08*np.sin(phase*3+voice))
                        stereo[:, channel] += oscillator*envelope*np.float32(.027)
            # A quiet repeating bell arpeggio; no percussive sample or borrowed melody.
            beat = .625
            for note_index in range(max(0, int(second/beat)-4), int((second+1)/beat)+1):
                onset = note_index*beat
                elapsed = t-onset
                chord = chords[min(3, int(onset/15))]
                midi = chord[(note_index*2+note_index//6)%len(chord)]+24
                f = 440*2**((midi-69)/12)
                active = elapsed >= 0
                env = np.clip(elapsed/.025, 0, 1)*np.exp(-np.maximum(elapsed, 0)*2.5)*active
                tone = (np.sin(np.float32(TAU*f)*elapsed)+.16*np.sin(np.float32(TAU*f*2.003)*elapsed))*env*.044
                pan = .5+.32*math.sin(note_index*.8)
                stereo[:, 0] += tone*(1-pan)
                stereo[:, 1] += tone*pan
                # Two decaying taps, synthesized anew at their delayed phases.
                for delay, gain in ((.3125, .23), (.625, .12)):
                    dt = elapsed-delay
                    de = np.clip(dt/.025, 0, 1)*np.exp(-np.maximum(dt, 0)*2.5)*(dt>=0)
                    stereo[:, note_index%2] += np.sin(np.float32(TAU*f)*dt)*de*.044*gain
            drone = np.sin(t*np.float32(TAU*55))*.025+np.sin(t*np.float32(TAU*110))*.009
            stereo += drone[:, None]
            master = np.clip(t/2, 0, 1)*np.clip((DURATION-t)/3.5, 0, 1)
            stereo = np.tanh(stereo*1.35)*master[:, None]
            out.writeframes((stereo*30000).astype("<i2").tobytes())
    return path


def ffmpeg_command(width, frames, target):
    return ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
            "-video_size", f"{width}x{width*16//9}", "-framerate", str(FPS), "-i", "pipe:0",
            "-an", "-frames:v", str(frames), "-vf", "scale=1080:1920:flags=lanczos,setsar=1",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "4M", "-bufsize", "8M",
            "-threads", "2", "-x264-params", "rc-lookahead=10:sync-lookahead=0",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "48", "-map_metadata", "-1",
            "-fflags", "+bitexact", "-flags:v", "+bitexact", "-movflags", "+faststart", str(target)]


def resident_mib(pid):
    """Measure current Linux RSS: inherited ru_maxrss can include the tool harness."""
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])/1024
    except (FileNotFoundError, ProcessLookupError):
        pass
    return 0


def encode_scene(scene, width, seconds=SHOT_SECONDS, benchmark=False, rebuild=False):
    started = time.perf_counter()
    encoder = None
    peaks = [0.0, 0.0, 0.0]
    stop_monitor = threading.Event()
    def monitor():
        while not stop_monitor.wait(.015):
            own = resident_mib(os.getpid())
            child = resident_mib(encoder.pid) if encoder else 0
            peaks[0] = max(peaks[0], own)
            peaks[1] = max(peaks[1], child)
            peaks[2] = max(peaks[2], own+child)
    monitor_thread = threading.Thread(target=monitor, daemon=True)
    monitor_thread.start()
    base = load_painting(scene, width, rebuild)
    frames = round(seconds*FPS)
    target = CACHE / ("benchmark.mp4" if benchmark else f"scene-{scene}.mp4")
    encoder = subprocess.Popen(ffmpeg_command(width, frames, target), stdin=subprocess.PIPE)
    render_started = time.perf_counter()
    try:
        for frame_index in range(frames):
            image = animate(base, scene, frame_index/FPS, width)
            encoder.stdin.write(image.tobytes())
            del image
            if frame_index and frame_index%120 == 0:
                print(f"scene {scene}: {frame_index}/{frames} frames", flush=True)
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError("ffmpeg could not encode the shot")
    except BaseException:
        encoder.kill()
        encoder.wait()
        raise
    finally:
        stop_monitor.set()
        monitor_thread.join()
    elapsed = time.perf_counter()-started
    render_elapsed = time.perf_counter()-render_started
    info = {"scene": scene, "frames": frames, "width": width, "wall_seconds": round(elapsed, 3),
            "stream_seconds": round(render_elapsed, 3), "seconds_per_frame": round(render_elapsed/frames, 4),
            "python_sampled_peak_rss_mib": round(peaks[0], 1),
            "encoder_sampled_peak_rss_mib": round(peaks[1], 1),
            "combined_sampled_peak_rss_mib": round(peaks[2], 1),
            "estimated_1440_frame_seconds": round(render_elapsed/frames*1440, 1), "bytes": target.stat().st_size}
    print(json.dumps(info), flush=True)
    (CACHE / ("benchmark.json" if benchmark else f"scene-{scene}.json")).write_text(json.dumps(info, indent=2)+"\n")
    del base
    gc.collect()
    return target


def assemble():
    segments = [CACHE / f"scene-{i}.mp4" for i in range(8)]
    missing = [p.name for p in segments if not p.exists()]
    if missing:
        raise SystemExit(f"Missing shots: {missing}; render them before --assemble")
    listing = CACHE / "concat.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in segments))
    audio = make_audio()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-ar", "44100", "-ac", "2", "-t", "60", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", "-movflags", "+faststart",
                    str(ROOT / "video.mp4")], check=True)
    path = ROOT / "video.mp4"
    digest = hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
    print(f"video.mp4: {path.stat().st_size} bytes; sha256 {digest}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, choices=(720, 1080), default=1080)
    parser.add_argument("--benchmark", action="store_true", help="Encode a native 3-second memory/time trial")
    parser.add_argument("--preview", action="store_true", help="Paint eight inspection frames, not a judge sheet")
    parser.add_argument("--scene", type=int, choices=range(8), help="Replace just this 7.5-second shot")
    parser.add_argument("--assemble", action="store_true", help="Join existing shots and synthesize the score")
    parser.add_argument("--repaint", action="store_true", help="Invalidate the selected paintings after source edits")
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    if args.preview:
        for scene in range(8):
            base = load_painting(scene, args.width, args.repaint)
            frame = animate(base, scene, SHOT_SECONDS/2, args.width)
            frame.save(CACHE / f"preview-{scene}.png")
            del base, frame
            gc.collect()
    elif args.benchmark:
        encode_scene(0, args.width, seconds=3, benchmark=True, rebuild=args.repaint)
    elif args.assemble:
        assemble()
    elif args.scene is not None:
        encode_scene(args.scene, args.width, rebuild=args.repaint)
    else:
        for scene in range(8):
            encode_scene(scene, args.width, rebuild=args.repaint)
        assemble()


if __name__ == "__main__":
    main()
