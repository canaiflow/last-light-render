import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from specs import SPECS, EXPRS

OUT = "/content/assets"
os.makedirs(OUT, exist_ok=True)
SS = 2
INK = (42, 34, 54, 255)


def hx(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mixc(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def lighten(h, t=0.35):
    return "#%02x%02x%02x" % mixc(hx(h), (255, 255, 255), t)


def darken(h, t=0.35):
    return "#%02x%02x%02x" % mixc(hx(h), (24, 12, 36), t)


def draw_face(path, iris, skin, expr):
    if expr in ("blink", "grin", "love", "cry", "determined", "sleepy"):
        return draw_face_new(path, iris, skin, expr)
    W, H = 512 * SS, 384 * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    exs = (W * 0.29, W * 0.71)
    ey = H * 0.46
    rx, ry = W * 0.082, H * 0.205
    lw = max(2, int(W * 0.017))

    def open_eye(cx):
        d.ellipse([cx - rx, ey - ry, cx + rx, ey + ry], fill=INK)
        d.ellipse([cx - rx * .84, ey - ry * .76, cx + rx * .84, ey + ry * .94], fill=hx(iris))
        d.ellipse([cx - rx * .62, ey - ry * .18, cx + rx * .62, ey + ry * .88], fill=hx(lighten(iris, .45)))
        d.ellipse([cx - rx * .40, ey - ry * .30, cx + rx * .40, ey + ry * .42], fill=INK)
        d.ellipse([cx - rx * .64, ey - ry * .68, cx - rx * .04, ey - ry * .10], fill=(255, 255, 255, 255))
        d.ellipse([cx + rx * .18, ey + ry * .34, cx + rx * .52, ey + ry * .68], fill=(255, 255, 255, 235))

    for cx in exs:
        if expr in ("neutral", "worried", "sad"):
            open_eye(cx)
        elif expr == "happy":
            d.arc([cx - rx, ey - ry * .35, cx + rx, ey + ry * .80], 205, 335, fill=INK, width=lw * 2)
        elif expr == "shock":
            d.ellipse([cx - rx * 1.05, ey - ry * 1.02, cx + rx * 1.05, ey + ry * 1.02], fill=(255, 255, 255, 255), outline=INK, width=lw)
            d.ellipse([cx - rx * .34, ey - ry * .34, cx + rx * .34, ey + ry * .34], fill=INK)
        elif expr == "smug":
            open_eye(cx)
            d.rectangle([cx - rx * 1.2, ey - ry * 1.2, cx + rx * 1.2, ey - ry * .12], fill=hx(skin))
            d.line([cx - rx, ey - ry * .12, cx + rx, ey - ry * .12], fill=INK, width=lw)

    if expr in ("worried", "sad", "shock", "smug"):
        for cx in exs:
            inner_right = cx < W / 2
            y = ey - ry * 1.4
            dy = {"worried": 0.034, "sad": 0.045, "shock": 0.0, "smug": -0.02}[expr] * H
            x0, x1 = cx - rx * 1.05, cx + rx * 1.05
            if expr == "shock":
                pts = [(x0, y - H * .02), (x1, y - H * .02)]
            elif inner_right:
                pts = [(x0, y + dy), (x1, y - dy)]
            else:
                pts = [(x0, y - dy), (x1, y + dy)]
            d.line(pts, fill=INK, width=int(lw * 1.4))

    mx, my = W * 0.5, H * 0.73
    if expr == "neutral":
        d.arc([mx - W * .05, my - H * .045, mx + W * .05, my + H * .045], 20, 160, fill=INK, width=lw)
    elif expr == "happy":
        d.pieslice([mx - W * .07, my - H * .075, mx + W * .07, my + H * .075], 0, 180, fill=INK)
        d.ellipse([mx - W * .035, my + H * .015, mx + W * .035, my + H * .062], fill=hx("#ff8fa3"))
    elif expr == "worried":
        pts = [(mx + (i - 5) * W * .011, my + math.sin(i * 1.5) * H * .011) for i in range(11)]
        d.line(pts, fill=INK, width=lw, joint="curve")
    elif expr == "shock":
        d.ellipse([mx - W * .024, my - H * .03, mx + W * .024, my + H * .05], fill=INK)
    elif expr == "sad":
        d.arc([mx - W * .045, my - H * .005, mx + W * .045, my + H * .085], 200, 340, fill=INK, width=lw)
        tx = exs[1] + rx * .8
        ty = ey + ry * .9
        d.polygon([(tx, ty - H * .05), (tx - W * .018, ty + H * .01), (tx + W * .018, ty + H * .01)], fill=(150, 215, 255, 235))
        d.ellipse([tx - W * .018, ty - H * .008, tx + W * .018, ty + H * .03], fill=(150, 215, 255, 235))
    elif expr == "smug":
        d.arc([mx - W * .07, my - H * .06, mx + W * .05, my + H * .04], 10, 150, fill=INK, width=lw)
        d.polygon([(mx + W * .02, my + H * .012), (mx + W * .045, my + H * .012), (mx + W * .034, my + H * .045)], fill=(255, 255, 255, 255))

    bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bl)
    for cx in exs:
        bd.ellipse([cx - W * .075, H * .66, cx + W * .075, H * .77], fill=(255, 120, 150, 150))
    bl = bl.filter(ImageFilter.GaussianBlur(W * .008))
    im = Image.alpha_composite(bl, im)
    im.resize((512, 384), Image.LANCZOS).save(path)


def draw_wing(path, kind, base, edge, spot, ae, seed, size=640):
    rnd = random.Random(seed)
    W = H = size * SS
    root = (0.02 * W, 0.5 * H)
    if kind == "fw":
        phi, rx, ry, lob, sc = -24.0, 0.48 * W, 0.25 * W, 7, 0.0
    else:
        phi, rx, ry, lob, sc = 24.0, 0.41 * W, 0.27 * W, 9, 0.04
    pr = math.radians(phi)
    cx = root[0] + rx * math.cos(pr)
    cy = root[1] + rx * math.sin(pr)
    pts = []
    for i in range(720):
        th = math.radians(i / 2.0)
        r = 1 + sc * math.sin(lob * th)
        x = rx * math.cos(th) * r
        y = ry * math.sin(th) * r
        pts.append((cx + x * math.cos(pr) - y * math.sin(pr), cy + x * math.sin(pr) + y * math.cos(pr)))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2 * SS))
    m = np.asarray(mask, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt((xx - root[0]) ** 2 + (yy - root[1]) ** 2) / (2 * rx)
    t = np.clip(dist, 0, 1) ** 1.3
    b = np.array(hx(base)[:3], np.float32)
    e = np.array(hx(edge)[:3], np.float32)
    rgb = b[None, None, :] * (1 - t[..., None]) + e[None, None, :] * t[..., None]
    glow = np.clip(1 - dist * 2.4, 0, 1)[..., None]
    rgb = rgb + (255 - rgb) * glow * 0.35
    inner = np.asarray(mask.filter(ImageFilter.GaussianBlur(14 * SS)), np.float32) / 255.0
    rim = np.clip((m - inner) * 2.2, 0, 1)[..., None]
    rgb = rgb * (1 - rim * 0.30) + e[None, None, :] * rim * 0.30
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    vc = hx(lighten(base, .55), 80)
    for k in range(-4, 5):
        ang = pr + math.radians(k * 8.5)
        od.line([root, (root[0] + math.cos(ang) * 2 * rx * .92, root[1] + math.sin(ang) * 2 * rx * .92)], fill=vc, width=2 * SS)
    for _ in range(60):
        a = pr + math.radians(rnd.uniform(-30, 30))
        rr = rnd.uniform(.25, .9) * 2 * rx
        px, py = root[0] + math.cos(a) * rr, root[1] + math.sin(a) * rr
        q = rnd.uniform(2, 5) * SS
        od.ellipse([px - q, py - q, px + q, py + q], fill=hx(lighten(base, .7), 150))
    if spot:
        px = root[0] + math.cos(pr) * 2 * rx * .58
        py = root[1] + math.sin(pr) * 2 * rx * .58
        R = 0.085 * W
        od.ellipse([px - R, py - R, px + R, py + R], fill=hx(darken(edge, .45)))
        od.ellipse([px - R * .78, py - R * .78, px + R * .78, py + R * .78], fill=hx("#FFF2C4"))
        od.ellipse([px - R * .58, py - R * .58, px + R * .58, py + R * .58], fill=hx(spot))
        od.ellipse([px - R * .30, py - R * .30, px + R * .30, py + R * .30], fill=hx("#1B1530"))
        od.ellipse([px - R * .24, py - R * .36, px - R * .02, py - R * .12], fill=(255, 255, 255, 230))
    img = Image.alpha_composite(img, ov)
    a = m * (1 - ae * np.clip((t - 0.5) / 0.5, 0, 1) ** 1.2)
    img.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    img.resize((size, size), Image.LANCZOS).save(path)


def draw_feather(path, color):
    W, H = 128 * SS, 512 * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = W // 2
    n = 22
    d.line([(cx, H), (cx, int(H * .03))], fill=hx(darken(color, .2)), width=int(W * .09))
    for i in range(n):
        y = H * (0.96 - 0.90 * i / n)
        L = W * 0.47 * (math.sin(math.pi * (i + 1) / (n + 1)) ** 0.7)
        c = hx(color) if i % 2 else hx(lighten(color, .35))
        for s in (-1, 1):
            d.line([(cx, y), (cx + s * L, y - H * .02)], fill=c, width=max(3, int(W * .06)))
    im = im.filter(ImageFilter.GaussianBlur(0.6 * SS))
    im.resize((128, 512), Image.LANCZOS).save(path)


def draw_moon(path):
    S = 256 * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([S * .15, S * .15, S * .85, S * .85], fill=hx("#F5EBC8"))
    d.ellipse([S * .33, S * .08, S * .98, S * .73], fill=(0, 0, 0, 0))
    for (px, py, q) in ((.78, .30, .07), (.88, .55, .045)):
        cx, cy, r = S * px, S * py, S * q
        d.polygon([(cx, cy - r), (cx + r * .3, cy - r * .3), (cx + r, cy), (cx + r * .3, cy + r * .3),
                   (cx, cy + r), (cx - r * .3, cy + r * .3), (cx - r, cy), (cx - r * .3, cy - r * .3)], fill=hx("#F5EBC8"))
    im.resize((256, 256), Image.LANCZOS).save(path)


def draw_face_new(path, iris, skin, expr):
    W, H = 512 * SS, 384 * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    exs = (W * 0.29, W * 0.71)
    ey = H * 0.46
    rx, ry = W * 0.082, H * 0.205
    lw = max(2, int(W * 0.017))
    mx, my = W * 0.5, H * 0.73

    def open_eye(cx, k=1.0):
        d.ellipse([cx - rx, ey - ry * k, cx + rx, ey + ry * k], fill=INK)
        d.ellipse([cx - rx * .84, ey - ry * .76 * k, cx + rx * .84, ey + ry * .94 * k], fill=hx(iris))
        d.ellipse([cx - rx * .62, ey - ry * .18 * k, cx + rx * .62, ey + ry * .88 * k], fill=hx(lighten(iris, .45)))
        d.ellipse([cx - rx * .40, ey - ry * .30 * k, cx + rx * .40, ey + ry * .42 * k], fill=INK)
        d.ellipse([cx - rx * .64, ey - ry * .68 * k, cx - rx * .04, ey - ry * .10 * k], fill=(255, 255, 255, 255))
        d.ellipse([cx + rx * .18, ey + ry * .34 * k, cx + rx * .52, ey + ry * .68 * k], fill=(255, 255, 255, 235))

    def heart(cx, cy, s, c):
        pts = []
        for i in range(90):
            a = 2 * math.pi * i / 90
            pts.append((cx + s * math.sin(a) ** 3, cy - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16))
        d.polygon(pts, fill=c)

    def brows(dy, inner_down=False):
        for cx in exs:
            inner_right = cx < W / 2
            y = ey - ry * 1.4
            x0, x1 = cx - rx * 1.05, cx + rx * 1.05
            s = -dy if inner_down else dy
            pts = [(x0, y + s), (x1, y - s)] if inner_right else [(x0, y - s), (x1, y + s)]
            d.line(pts, fill=INK, width=int(lw * 1.4))

    if expr == "blink":
        for cx in exs:
            d.arc([cx - rx, ey - ry * .9, cx + rx, ey + ry * .2], 20, 160, fill=INK, width=lw * 2)
        d.arc([mx - W * .05, my - H * .045, mx + W * .05, my + H * .045], 20, 160, fill=INK, width=lw)
    elif expr == "grin":
        for cx in exs:
            open_eye(cx)
        d.pieslice([mx - W * .09, my - H * .09, mx + W * .09, my + H * .08], 0, 180, fill=INK)
        d.ellipse([mx - W * .045, my + H * .01, mx + W * .045, my + H * .07], fill=hx("#ff8fa3"))
    elif expr == "love":
        for cx in exs:
            heart(cx, ey, rx * 1.25, hx("#FF5C8A"))
            d.ellipse([cx - rx * .7, ey - ry * .75, cx - rx * .25, ey - ry * .35], fill=(255, 255, 255, 230))
        d.pieslice([mx - W * .07, my - H * .075, mx + W * .07, my + H * .075], 0, 180, fill=INK)
        d.ellipse([mx - W * .035, my + H * .015, mx + W * .035, my + H * .062], fill=hx("#ff8fa3"))
    elif expr == "cry":
        for cx in exs:
            open_eye(cx)
            d.polygon([(cx - rx * .7, ey + ry * .8), (cx + rx * .7, ey + ry * .8), (cx + rx * .9, H * .97), (cx - rx * .9, H * .97)], fill=(150, 215, 255, 200))
        brows(0.045 * H, inner_down=False)
        d.arc([mx - W * .05, my - H * .005, mx + W * .05, my + H * .09], 200, 340, fill=INK, width=lw)
    elif expr == "determined":
        for cx in exs:
            open_eye(cx, 0.85)
        brows(0.04 * H, inner_down=True)
        d.line([(mx - W * .04, my + H * .01), (mx + W * .04, my + H * .01)], fill=INK, width=lw)
    elif expr == "sleepy":
        for cx in exs:
            open_eye(cx)
            d.rectangle([cx - rx * 1.2, ey - ry * 1.2, cx + rx * 1.2, ey + ry * .1], fill=hx(skin))
            d.line([cx - rx, ey + ry * .1, cx + rx, ey + ry * .1], fill=INK, width=lw)
        d.ellipse([mx - W * .02, my - H * .02, mx + W * .02, my + H * .04], fill=INK)

    bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bl)
    for cx in exs:
        bd.ellipse([cx - W * .075, H * .66, cx + W * .075, H * .77], fill=(255, 120, 150, 150))
    bl = bl.filter(ImageFilter.GaussianBlur(W * .008))
    im = Image.alpha_composite(bl, im)
    im.resize((512, 384), Image.LANCZOS).save(path)


if __name__ == "__main__":
    for name, sp in SPECS.items():
        for ex in EXPRS:
            draw_face(f"{OUT}/{name}_face_{ex}.png", sp["iris"], sp["skin"], ex)
        for kind in ("fw", "hw"):
            w = sp[kind]
            draw_wing(f"{OUT}/{name}_{kind}.png", kind, w["base"], w["edge"], w["spot"], w["ae"], w["seed"])
        draw_feather(f"{OUT}/{name}_ant.png", sp["ant"])
    draw_moon(f"{OUT}/moon.png")
    print("assets ok", len(os.listdir(OUT)), flush=True)
