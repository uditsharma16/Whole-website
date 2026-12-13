# Regenerates src/client/*-xmas.webp from the plain art. Needs: pip install cairocffi pillow numpy
# Run: python3 scripts/make-christmas-art.py src/client src/client
"""Bake Santa hats (and the Emperor's Santa beard and belt) into Christmas copies of the
archive's character art. Usage: python3 make_art.py <src_dir> <out_dir> [preview_dir]"""
import math, random, sys
import cairocffi as cairo
import numpy as np
from PIL import Image

S = 4  # supersampling


def to_pil(surface):
    w, h = surface.get_width(), surface.get_height()
    buf = np.frombuffer(surface.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32)
    b, g, r, a = buf[..., 0], buf[..., 1], buf[..., 2], buf[..., 3]
    safe = np.where(a > 0, a, 1)
    rgb = np.stack([r * 255 / safe, g * 255 / safe, b * 255 / safe], -1).clip(0, 255)
    out = np.dstack([rgb, a]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def fluff(ctx, pts, rmin, rmax, rnd, light=(1, 1, 1), dark=(.9, .915, .945)):
    for (x, y) in pts:
        r = rnd.uniform(rmin, rmax)
        g = cairo.RadialGradient(x - r * .3, y - r * .35, r * .2, x, y, r * 1.05)
        g.add_color_stop_rgb(0, *light)
        g.add_color_stop_rgb(.6, *[(a + b) / 2 for a, b in zip(light, dark)])
        g.add_color_stop_rgb(1, *[(a * 2 + b) / 3 for a, b in zip(light, dark)])
        ctx.set_source(g)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def santa_hat(ctx, cx, cy, W, rot=0.0, d=1, h=0.72, seed=1):
    """A Santa hat whose brim centre is (cx, cy), brim width W, tilted rot degrees and
    flopping to the right (d=1) or left (d=-1). Coordinates are in final pixels; the context
    is already scaled for supersampling."""
    rnd = random.Random(seed)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(rot))
    ctx.scale(W * d, W)
    lw = 1 / W  # one output pixel in local units

    # Crown --------------------------------------------------------------------------
    A = (-0.44, -0.04)
    top = [(-0.43, -0.55 * h), (-0.2, -1.0 * h), (0.12, -1.0 * h)]
    top2 = [(0.40, -1.0 * h), (0.62, -0.8 * h), (0.74, -0.40 * h)]
    T = top2[2]
    und = [(0.62, -0.60 * h), (0.44, -0.70 * h), (0.30, -0.58 * h)]
    und2 = [(0.40, -0.42 * h), (0.45, -0.22 * h), (0.45, -0.04)]

    def crown_path():
        ctx.move_to(*A)
        ctx.curve_to(*top[0], *top[1], *top[2])
        ctx.curve_to(*top2[0], *top2[1], *top2[2])
        ctx.curve_to(*und[0], *und[1], *und[2])
        ctx.curve_to(*und2[0], *und2[1], *und2[2])
        ctx.close_path()

    crown_path()
    g = cairo.RadialGradient(-0.12, -0.55 * h, 0.02, -0.05, -0.45 * h, 0.75)
    g.add_color_stop_rgb(0, .97, .27, .30)
    g.add_color_stop_rgb(.45, .82, .09, .14)
    g.add_color_stop_rgb(1, .45, .03, .07)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    # Shade under the fold and down the far side.
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*T)
    ctx.curve_to(*und[0], *und[1], *und[2])
    ctx.curve_to(*und2[0], *und2[1], *und2[2])
    for width, alpha in ((0.22, .18), (0.12, .25), (0.05, .3)):
        ctx.set_source_rgba(.25, 0, .03, alpha)
        ctx.set_line_width(width)
        ctx.stroke_preserve()
    ctx.new_path()
    # A soft highlight along the top of the bend.
    ctx.move_to(-0.36, -0.45 * h)
    ctx.curve_to(-0.30, -0.80 * h, -0.05, -0.95 * h, 0.2, -0.93 * h)
    ctx.set_source_rgba(1, .7, .7, .28)
    ctx.set_line_width(0.05)
    ctx.stroke()
    # A crease where the tip folds over.
    ctx.move_to(0.18, -0.86 * h)
    ctx.curve_to(0.28, -0.78 * h, 0.32, -0.68 * h, 0.30, -0.58 * h)
    ctx.set_source_rgba(.3, 0, .04, .45)
    ctx.set_line_width(0.018)
    ctx.stroke()
    ctx.restore()
    crown_path()
    ctx.set_source_rgba(.22, 0, .03, .55)
    ctx.set_line_width(lw * 1.4)
    ctx.stroke()

    # Fur brim -----------------------------------------------------------------------
    def brim_path():
        ctx.move_to(-0.52, -0.07)
        ctx.curve_to(-0.2, -0.17, 0.2, -0.17, 0.52, -0.07)
        ctx.curve_to(0.60, -0.04, 0.60, 0.10, 0.52, 0.12)
        ctx.curve_to(0.2, 0.20, -0.2, 0.20, -0.52, 0.12)
        ctx.curve_to(-0.60, 0.10, -0.60, -0.04, -0.52, -0.07)
        ctx.close_path()

    brim_path()
    g = cairo.LinearGradient(0, -0.16, 0, 0.18)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(1, .80, .83, .88)
    ctx.set_source(g)
    ctx.fill()
    edge = bez((-0.52, -0.07), (-0.2, -0.17), (0.2, -0.17), (0.52, -0.07), 26)
    edge += bez((0.52, 0.12), (0.2, 0.20), (-0.2, 0.20), (-0.52, 0.12), 26)
    edge += [(-0.56, 0.02), (0.56, 0.02), (-0.55, -0.04), (0.55, 0.08)]
    fluff(ctx, edge, 0.028, 0.045, rnd)
    inner = [(rnd.uniform(-0.46, 0.46), rnd.uniform(-0.06, 0.1)) for _ in range(40)]
    fluff(ctx, inner, 0.035, 0.055, rnd, light=(1, 1, 1), dark=(.93, .94, .96))
    # A soft shadow along the bottom of the fur so it reads as a rolled band.
    ctx.move_to(-0.5, 0.11); ctx.curve_to(-0.2, 0.19, 0.2, 0.19, 0.5, 0.11)
    ctx.set_source_rgba(.55, .6, .7, .16); ctx.set_line_width(0.04); ctx.stroke()
    # Pompom ---------------------------------------------------------------------------
    pr = 0.13
    tx, ty = T
    g = cairo.RadialGradient(tx, ty + pr * .3, 0, tx, ty + pr * .3, pr * 1.6)
    g.add_color_stop_rgba(0, 0, 0, 0, .35)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g)
    ctx.arc(tx, ty + pr * .3, pr * 1.6, 0, 2 * math.pi)
    ctx.fill()
    pts = []
    for _ in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        r = pr * math.sqrt(rnd.random()) * .75
        pts.append((tx + math.cos(a) * r, ty + math.sin(a) * r))
    pts.sort(key=lambda p: p[1])
    fluff(ctx, pts, pr * .35, pr * .55, rnd)
    ctx.restore()


def beard(ctx, cx, top, w, h, seed=7):
    """Santa's beard: hangs from y=top, centred on cx, w wide and h long, with a
    curling moustache across the top."""
    rnd = random.Random(seed)
    ctx.save()
    ctx.translate(cx, top)
    ctx.scale(w, h)

    def outline():
        ctx.move_to(-0.42, 0.0)
        ctx.curve_to(-0.56, 0.25, -0.52, 0.55, -0.30, 0.80)
        ctx.curve_to(-0.15, 0.95, -0.05, 1.0, 0.0, 1.0)
        ctx.curve_to(0.05, 1.0, 0.15, 0.95, 0.30, 0.80)
        ctx.curve_to(0.52, 0.55, 0.56, 0.25, 0.42, 0.0)
        ctx.curve_to(0.2, 0.12, -0.2, 0.12, -0.42, 0.0)
        ctx.close_path()

    outline()
    g = cairo.LinearGradient(0, 0, 0, 1)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(1, .80, .83, .89)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    # Fluff around the edge, in pixel space so the curls stay round.
    edge = []
    for seg in (((-0.42, 0.0), (-0.56, 0.25), (-0.52, 0.55), (-0.30, 0.80)),
                ((-0.30, 0.80), (-0.15, 0.95), (-0.05, 1.0), (0.0, 1.0)),
                ((0.0, 1.0), (0.05, 1.0), (0.15, 0.95), (0.30, 0.80)),
                ((0.30, 0.80), (0.52, 0.55), (0.56, 0.25), (0.42, 0.0))):
        edge += bez(*seg, 7)
    pts = [(cx + x * w, top + y * h) for x, y in edge]
    fluff(ctx, pts, w * .04, w * .065, rnd)
    inner = [(cx + rnd.uniform(-0.36, 0.36) * w * (1 - y * .5), top + y * h) for y in [rnd.uniform(0.15, 0.85) for _ in range(55)]]
    fluff(ctx, inner, w * .05, w * .08, rnd, dark=(.93, .94, .96))
    # Strands.
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(14):
        x0 = rnd.uniform(-0.3, 0.3)
        ctx.move_to(cx + x0 * w, top + rnd.uniform(0.2, 0.4) * h)
        ctx.curve_to(cx + (x0 * 1.1) * w, top + .55 * h, cx + x0 * .8 * w, top + .7 * h, cx + x0 * .5 * w, top + rnd.uniform(.78, .92) * h)
        ctx.set_source_rgba(.70, .74, .82, .35)
        ctx.set_line_width(w * .009)
        ctx.stroke()
    # Moustache: two plump lobes curling outward.
    for side in (-1, 1):
        mx = cx + side * w * .2
        my = top + h * .06
        lobe = [(mx + side * w * t * .28, my + math.sin(t * math.pi) * h * .03 - t * t * h * .04) for t in [i / 9 for i in range(10)]]
        fluff(ctx, lobe, w * .055, w * .085, rnd)
        ex, ey = lobe[-1]
        fluff(ctx, [(ex + side * w * .03, ey - h * .03)], w * .045, w * .05, rnd)
    fluff(ctx, [(cx, top + h * .05)], w * .07, w * .08, rnd)


def belt(ctx, x0, x1, y, hgt, buckle_x):
    ctx.save()
    ctx.move_to(x0, y - hgt / 2)
    ctx.curve_to(x0 + (x1 - x0) * .3, y - hgt / 2 + hgt * .5, x0 + (x1 - x0) * .7, y - hgt / 2 + hgt * .5, x1, y - hgt / 2)
    ctx.line_to(x1, y + hgt / 2)
    ctx.curve_to(x0 + (x1 - x0) * .7, y + hgt, x0 + (x1 - x0) * .3, y + hgt, x0, y + hgt / 2)
    ctx.close_path()
    g = cairo.LinearGradient(0, y - hgt / 2, 0, y + hgt)
    g.add_color_stop_rgb(0, .16, .13, .12)
    g.add_color_stop_rgb(.5, .05, .04, .04)
    g.add_color_stop_rgb(1, .02, .02, .02)
    ctx.set_source(g)
    ctx.fill()
    bw, bh = hgt * 1.7, hgt * 1.55
    by = y + hgt * .22
    ctx.rectangle(buckle_x - bw / 2, by - bh / 2, bw, bh)
    g = cairo.LinearGradient(buckle_x - bw / 2, by - bh / 2, buckle_x + bw / 2, by + bh / 2)
    g.add_color_stop_rgb(0, 1, .9, .55)
    g.add_color_stop_rgb(.5, .86, .64, .2)
    g.add_color_stop_rgb(1, .55, .36, .08)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(buckle_x - bw * .3, by - bh * .27, bw * .6, bh * .54)
    ctx.set_source_rgb(.05, .04, .04)
    ctx.fill()
    ctx.restore()


def fur_band(ctx, pts, r, seed):
    rnd = random.Random(seed)
    dense = []
    for (a, b) in zip(pts, pts[1:]):
        n = max(2, int(math.dist(a, b) / (r * .6)))
        dense += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    dense.append(pts[-1])
    fluff(ctx, dense, r * .75, r * 1.05, rnd)
    fluff(ctx, [(x + rnd.uniform(-r * .3, r * .3), y + rnd.uniform(-r * .4, r * .2)) for x, y in dense[::2]], r * .5, r * .75, rnd)


# Where each head is (brim centre, brim width, tilt, which way the tip flops, crown height).
HATS = {
    "emperor": [dict(cx=166, cy=66, W=152, rot=-4, d=1, h=0.42)],
    "maleagant": [dict(cx=206, cy=104, W=190, rot=-6, d=1, h=0.5)],
    "astarion": [dict(cx=232, cy=110, W=206, rot=5, d=-1, h=0.5)],
    "regent": [dict(cx=180, cy=72, W=152, rot=-3, d=1, h=0.44)],
    "voice": [dict(cx=220, cy=104, W=200, rot=-5, d=1, h=0.48)],
    "aegis": [dict(cx=224, cy=95, W=208, rot=4, d=-1, h=0.43)],
    "dhg-idle": [dict(cx=560, cy=274, W=214, rot=-4, d=1, h=0.66)],
    "dhg-saber": [dict(cx=573, cy=274, W=214, rot=-4, d=1, h=0.66)],
}
# The Dark Honor Guard's helmet spike would poke through the hat: clear it above this line.
SPIKES = {"dhg-idle": (540, 590, 205), "dhg-saber": (555, 600, 205)}


def make(name, src_dir):
    base = Image.open(f"{src_dir}/{name}.webp").convert("RGBA")
    if name in SPIKES:
        x0, x1, y1 = SPIKES[name]
        arr = np.array(base)
        arr[:y1, x0:x1, 3] = 0
        base = Image.fromarray(arr)
    w, h = base.size
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S)
    ctx = cairo.Context(surf)
    ctx.scale(S, S)
    if name == "emperor":
        # Santa Azazel: a white fur collar, a belt with a gold buckle, and a beard.
        belt(ctx, 70, 270, 252, 20, 168)
        fur_band(ctx, [(96, 150), (130, 160), (168, 163), (206, 160), (242, 150)], 13, 3)
        beard(ctx, 163, 118, 128, 112)
    for i, hat in enumerate(HATS[name]):
        santa_hat(ctx, seed=hash(name) % 1000 + i, **hat)
    over = to_pil(surf).resize((w, h), Image.LANCZOS)
    print('  overlay top', over.getchannel('A').getbbox()[1])
    out = base.copy()
    out.alpha_composite(over)
    return out


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    prev = sys.argv[3] if len(sys.argv) > 3 else None
    for name in HATS:
        img = make(name, src)
        bbox_top = img.getchannel("A").getbbox()[1]
        img.save(f"{dst}/{name}-xmas.webp", "WEBP", quality=88, method=6)
        if prev:
            bg = Image.new("RGBA", img.size, (24, 18, 26, 255))
            bg.alpha_composite(img)
            bg.convert("RGB").save(f"{prev}/{name}-xmas.png")
        print(name, img.size, "top", bbox_top)
