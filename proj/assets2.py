import os, math, random, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/content/assets"
WK = "/content/work"
os.makedirs(OUT, exist_ok=True)
os.makedirs(WK, exist_ok=True)
FONTS = {
    "hand": ("PatrickHand.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/patrickhand/PatrickHand-Regular.ttf"),
    "lilita": ("LilitaOne.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/lilitaone/LilitaOne-Regular.ttf"),
}


def font(kind, size):
    fn, url = FONTS[kind]
    p = f"{WK}/{fn}"
    if not os.path.exists(p) or os.path.getsize(p) < 20000:
        import time
        alts = [url, url.replace("raw.githubusercontent.com/google/fonts/main", "github.com/google/fonts/raw/main")]
        for k in range(6):
            try:
                urllib.request.urlretrieve(alts[k % 2], p)
                if os.path.getsize(p) > 20000:
                    break
            except Exception as e:
                print("font download failed", kind, e)
            time.sleep(4)
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default(size=size)


def save(im, name, size=None):
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(f"{OUT}/{name}.png")


def heart_pts(cx, cy, s):
    return [(cx + s * math.sin(a) ** 3, cy - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
            for a in [2 * math.pi * i / 90 for i in range(90)]]


def fit(d, xy, text, kind, size, maxw, **kw):
    s = size
    while True:
        f = font(kind, s)
        bb = d.textbbox((0, 0), text, font=f, stroke_width=kw.get("stroke_width", 0))
        if bb[2] - bb[0] <= maxw or s <= 24:
            break
        s -= 3
    d.text(xy, text, font=f, **kw)


def sprites():
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(heart_pts(S / 2, S * .47, S * .40), fill=(255, 92, 138, 255), outline=(255, 190, 210, 255))
    d.ellipse([S * .22, S * .22, S * .38, S * .34], fill=(255, 255, 255, 200))
    save(im, "sp_heart", (256, 256))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(8):
        r = S * .46 if i % 2 == 0 else S * .10
        a = math.pi / 4 * i - math.pi / 2
        pts.append((S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 226, 120, 255))
    d.ellipse([S * .42, S * .42, S * .58, S * .58], fill=(255, 255, 255, 255))
    save(im, "sp_sparkle", (256, 256))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        r = S * .46 if i % 2 == 0 else S * .20
        a = math.pi / 5 * i - math.pi / 2
        pts.append((S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 244, 190, 255), outline=(255, 214, 90, 255))
    save(im, "sp_star", (256, 256))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([S * .38, S * .08, S * .62, S * .62], 40, fill=(255, 214, 64, 255), outline=(60, 40, 20, 255), width=14)
    d.ellipse([S * .37, S * .70, S * .63, S * .96], fill=(255, 214, 64, 255), outline=(60, 40, 20, 255), width=14)
    save(im, "sp_excl", (256, 256))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font("lilita", 420)
    d.text((S / 2, S / 2), "?", font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=22, stroke_fill=(50, 30, 80, 255))
    save(im, "sp_q", (256, 256))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(16):
        r = S * .48 if i % 2 == 0 else S * .26
        a = math.pi / 8 * i
        pts.append((S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 190, 40, 255), outline=(255, 120, 30, 255))
    d.ellipse([S * .30, S * .30, S * .70, S * .70], fill=(255, 245, 200, 255))
    save(im, "sp_burst", (256, 256))
    im = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((256, 128), "47", font=font("lilita", 230), fill=(255, 226, 77, 255), anchor="mm", stroke_width=16, stroke_fill=(40, 20, 50, 255))
    save(im, "fortyseven")


def bubble():
    im = Image.new("RGBA", (512, 280), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, 500, 212], 60, fill=(255, 255, 255, 255), outline=(50, 30, 80, 255), width=8)
    d.polygon([(110, 205), (170, 205), (95, 268)], fill=(255, 255, 255, 255))
    d.line([(110, 207), (95, 268), (172, 207)], fill=(50, 30, 80, 255), width=8)
    fit(d, (256, 112), "Who are you?", "hand", 88, 400, fill=(50, 30, 80, 255), anchor="mm")
    save(im, "bubble_who")


def sign():
    im = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 252, 124], 16, fill=(122, 82, 52, 255), outline=(70, 44, 28, 255), width=6)
    d.text((128, 64), "MONDAY", font=font("lilita", 52), fill=(255, 240, 210, 255), anchor="mm")
    save(im, "sign_mon")


def paper(w, h, tint=(250, 243, 226)):
    im = Image.new("RGBA", (w, h), tint + (255,))
    d = ImageDraw.Draw(im)
    rnd = random.Random(w + h)
    for _ in range(300):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        d.point((x, y), fill=(225, 214, 190, 255))
    d.rectangle([0, 0, w - 1, h - 1], outline=(210, 196, 166, 255), width=4)
    return im


def notes():
    im = paper(512, 640)
    d = ImageDraw.Draw(im)
    f = font("hand", 74)
    fit(d, (256, 160), "Don't let him", "hand", 84, 430, fill=(40, 40, 90, 255), anchor="mm")
    fit(d, (256, 245), "know this is the", "hand", 84, 430, fill=(40, 40, 90, 255), anchor="mm")
    fit(d, (256, 345), "47th time.", "hand", 110, 410, fill=(190, 50, 70, 255), anchor="mm")
    d.polygon(heart_pts(256, 500, 40), fill=(255, 110, 150, 255))
    d.line([(120, 405), (400, 410)], fill=(190, 50, 70, 255), width=5)
    save(im, "note_main")
    im = paper(200, 260)
    save(im, "paper_small")
    nums = [1, 7, 12, 19, 23, 31, 38, 46]
    for k, n in enumerate(nums):
        im = paper(400, 500, (252, 246, 232))
        lay = Image.new("RGBA", (400, 500), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy = 200, 270
        d.rectangle([cx - 45, cy - 100, cx + 45, cy - 10], fill=(247, 203, 163, 255), outline=(60, 40, 40, 255), width=5)
        d.rectangle([cx - 52, cy - 112, cx + 52, cy - 78], fill=(70, 110, 190, 255))
        d.ellipse([cx - 28, cy - 70, cx - 14, cy - 50], fill=(40, 30, 50, 255))
        d.ellipse([cx + 14, cy - 70, cx + 28, cy - 50], fill=(40, 30, 50, 255))
        d.arc([cx - 14, cy - 42, cx + 14, cy - 24], 20, 160, fill=(40, 30, 50, 255), width=4)
        d.rectangle([cx - 38, cy - 8, cx + 38, cy + 90], fill=(51, 69, 123, 255), outline=(60, 40, 40, 255), width=5)
        d.polygon([(cx - 40, cy), (cx - 120, cy - 50), (cx - 105, cy + 45)], fill=(200, 215, 245, 255), outline=(90, 110, 170, 255))
        d.polygon([(cx + 40, cy), (cx + 120, cy - 50), (cx + 105, cy + 45)], fill=(200, 215, 245, 255), outline=(90, 110, 170, 255))
        d.polygon(heart_pts(cx + 85, cy - 135, 22 + (k % 3) * 3), fill=(255, 110, 150, 255))
        lay = lay.resize((640, 800), Image.LANCZOS).crop((120, 182, 520, 682))
        im.alpha_composite(lay)
        d = ImageDraw.Draw(im)
        d.text((40, 36), f"#{n}", font=font("hand", 60), fill=(190, 50, 70, 255))
        d.text((200, 455), f"Day {n}", font=font("hand", 46), fill=(60, 60, 110, 255), anchor="mm")
        save(im, f"drawing_{k}")


if __name__ == "__main__":
    sprites()
    bubble()
    sign()
    notes()
    print("assets2 ok", len(os.listdir(OUT)), flush=True)
