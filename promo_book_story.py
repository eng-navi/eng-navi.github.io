"""本の紹介ストーリー(静止画+かすかな動き・約10秒)。リンクスタンプを置く場所を、親指の届く下の方に空ける。

    .venv-tts/bin/python promo_book_story.py reading_kyohon ideas     # 3案の静止画 → out/promo/story_<key>_{A,B,C}.png
    .venv-tts/bin/python promo_book_story.py reading_kyohon A         # 選んだ案を10秒の動画に → out/promo/story_<key>_A.mp4

- リンクの場所:LINK_BOX(y 1300〜1480)。上に「ここをタップ」と下向きの矢印。スタンプはユーザーが手で置く
- 上 250px・下 300px はインスタの表示とかぶるので、文字を置かない
- 表紙は assets/books/<key>.png
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from grammar_reel import jp, serif

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "promo"
W, H, FPS = 1080, 1920, 30
BLUE, RED, MINT, INK, GREY = (46, 98, 232), (222, 76, 64), (22, 163, 148), (24, 24, 24), (120, 124, 134)
LINK_BOX = (190, 1300, 890, 1480)

BOOKS = {
    "reading_kyohon": dict(
        title="英語リーディング教本",
        A=("単語はわかるのに", "英文が読めない", "その理由がわかった1冊"),
        B=("あとは", "単語力の勝負", "と思えた1冊"),
        C=[("フィーリング読み", "読めない理由が わからない"), ("型で読む", "つまずいた場所が わかる")],
        tap="くわしいレビューはここ",
        D=dict(  # ブックスタグラム風(本人のインタビューから・正直に)
            tl=["単語はわかるのに", "英文が読めない人へ"], tl_u="読めない",
            tr=["4周した", "1冊"],
            rm=["読む「型」が", "身につく"],
            lm=["長い主語でも", "動詞を", "見失わない"],
            rb=["正直:", "日本語の説明", "かなり多め"],
            vibe=("the vibe:", "あとは単語力の勝負"),
        ),
    ),
}


def cover(key, w, angle=0):
    im = Image.open(ROOT / "assets" / "books" / f"{key}.png").convert("RGBA")
    im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
    lay = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 80))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (52, 58))
    lay.alpha_composite(im, (40, 40))
    return lay.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else lay


def put(base, lay, cx, cy):
    base.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def ctext(d, y, s, f, fill):
    d.text((W / 2, y), s, font=f, fill=fill, anchor="mm")


def link_area(d, tap, col, bob=0.0):
    """リンクスタンプの場所:上に「〜はここ」と矢印、枠はうすい点線(スタンプを置くと隠れる)"""
    x0, y0, x1, y1 = LINK_BOX
    ctext(d, y0 - 120 + bob, tap, jp(46), col)
    for i in range(2):
        yy = y0 - 70 + i * 28 + bob
        d.polygon([(W / 2 - 34, yy), (W / 2 + 34, yy), (W / 2, yy + 26)], fill=col)
    for x in range(x0, x1, 28):
        d.line([(x, y0), (x + 14, y0)], fill=col + (110,), width=4); d.line([(x, y1), (x + 14, y1)], fill=col + (110,), width=4)
    for y in range(y0, y1, 28):
        d.line([(x0, y), (x0, y + 14)], fill=col + (110,), width=4); d.line([(x1, y), (x1, y + 14)], fill=col + (110,), width=4)


def grid_bg(c=(247, 247, 245), line=(230, 230, 228)):
    im = Image.new("RGBA", (W, H), c + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 72): d.line([(x, 0), (x, H)], fill=line, width=2)
    for y in range(0, H, 72): d.line([(0, y), (W, y)], fill=line, width=2)
    return im


def idea_A(key, B, t=0.0):
    """リールとそろえた白い方眼:問いかけ → 表紙 → リンク"""
    im = grid_bg(); d = ImageDraw.Draw(im)
    a, b, c = B["A"]
    ctext(d, 330, a, jp(64), INK)
    ctext(d, 440, b, jp(100), RED)
    ctext(d, 550, c, jp(56), INK)
    put(im, cover(key, 320), W / 2, 860 + 6 * math.sin(t * 2))
    link_area(d, B["tap"], BLUE, 8 * math.sin(t * 4))
    return im


def idea_B(key, B, t=0.0):
    """表紙の黄色に合わせた、ひとことの引用:大きな「単語力の勝負」+ななめの表紙"""
    im = Image.new("RGBA", (W, H), (255, 236, 92, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 18):  # うすい横線(ノート風)
        d.line([(0, y), (W, y)], fill=(245, 222, 70), width=2)
    a, b, c = B["B"]
    d.text((110, 250), "“", font=serif(200, 700), fill=INK)
    ctext(d, 420, a, jp(64), INK)
    ctext(d, 530, b, jp(120), INK)
    d.line([(170, 610), (910, 610)], fill=(255, 255, 255), width=14)
    ctext(d, 670, c, jp(58), INK)
    put(im, cover(key, 260, angle=-6), W / 2 + 10, 905 + 6 * math.sin(t * 2))
    link_area(d, B["tap"], INK, 8 * math.sin(t * 4))
    return im


def idea_C(key, B, t=0.0):
    """前と後の比べ:フィーリング読み × → 型で読む ○、小さな表紙"""
    im = grid_bg(); d = ImageDraw.Draw(im)
    (h1, s1), (h2, s2) = B["C"]
    for i, (h, s, col, mark, bg) in enumerate([(h1, s1, GREY, "×", (240, 240, 242)), (h2, s2, BLUE, "○", (232, 239, 255))]):
        y = 270 + i * 260
        d.rounded_rectangle([100, y, W - 100, y + 210], 30, fill=bg, outline=col, width=5)
        d.text((150, y + 60), f"{mark} {h}", font=jp(56), fill=col)
        d.text((150, y + 128), s, font=jp(44, bold=False), fill=INK)
    d.polygon([(W / 2 - 30, 492), (W / 2 + 30, 492), (W / 2, 522)], fill=BLUE)
    put(im, cover(key, 210), W / 2, 960 + 5 * math.sin(t * 2))
    link_area(d, B["tap"], BLUE, 8 * math.sin(t * 4))
    return im


# ---------- D:ブックスタグラム風(暗い部屋に差しこむ光+iPad で Kindle 風+手書きのメモ) ----------
from grammar_reel import font as _font
HW_JP = lambda s: _font("KleeOne-SemiBold.ttf", s)
HW_EN = lambda s: _font("Kalam-Bold.ttf", s)
CREAM, YEL, PINK = (246, 236, 220), (250, 206, 92), (240, 168, 188)


def room(t=0.0):
    import numpy as np
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    base = np.stack([34 + 26 * y + 8 * x, 26 + 18 * y + 4 * x, 24 + 12 * y + 0 * x], -1).repeat(1, 0)
    im = Image.fromarray(np.broadcast_to(base, (H, W, 3)).astype("uint8")).convert("RGBA")
    m = Image.new("L", (W, H), 0); g = ImageDraw.Draw(m)
    sh = 30 * math.sin(t * 0.6)  # 光がゆっくり動く
    for x0, w in [(-200, 260), (260, 120), (520, 300)]:
        g.polygon([(x0 + sh, 0), (x0 + w + sh, 0), (x0 + w + 700 + sh, H), (x0 + 700 + sh, H)], fill=95)
    light = Image.new("RGBA", (W, H), (255, 196, 140, 255)); light.putalpha(m.filter(ImageFilter.GaussianBlur(28)))
    im.alpha_composite(light)
    noise = Image.effect_noise((W, H), 28).convert("RGBA"); noise.putalpha(18)
    im.alpha_composite(noise)
    return im, m


def ipad(key, sw=470):
    cov = Image.open(ROOT / "assets" / "books" / f"{key}.png").convert("RGBA")
    ch = int(sw * cov.height / cov.width)
    top, bot, bz = 54, 54, 28
    scr = Image.new("RGBA", (sw + 60, ch + top + bot), (250, 248, 243, 255)); g = ImageDraw.Draw(scr)
    g.text((scr.width / 2, top / 2), "英語リーディング教本", font=jp(20, bold=False), fill=(120, 120, 120), anchor="mm")
    scr.alpha_composite(cov.resize((sw, ch), Image.LANCZOS), (30, top))
    g.text((30, scr.height - bot / 2), "Kindle", font=HW_EN(22), fill=(150, 150, 150), anchor="lm")
    g.text((scr.width - 30, scr.height - bot / 2), "100%", font=jp(20, bold=False), fill=(150, 150, 150), anchor="rm")
    dev = Image.new("RGBA", (scr.width + bz * 2, scr.height + bz * 2), (0, 0, 0, 0)); gd = ImageDraw.Draw(dev)
    gd.rounded_rectangle([0, 0, dev.width - 1, dev.height - 1], 54, fill=(26, 26, 28, 255), outline=(70, 70, 74, 255), width=3)
    mk = Image.new("L", scr.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], 18, fill=255)
    dev.paste(scr, (bz, bz), mk)
    out = Image.new("RGBA", (dev.width + 120, dev.height + 120), (0, 0, 0, 0))
    shd = Image.new("RGBA", dev.size, (0, 0, 0, 150))
    shm = Image.new("L", dev.size, 0); ImageDraw.Draw(shm).rounded_rectangle([0, 0, dev.width - 1, dev.height - 1], 54, fill=255)
    out.paste(shd, (80, 90), shm); out = out.filter(ImageFilter.GaussianBlur(22))
    out.alpha_composite(dev, (60, 60))
    return out.rotate(-4, resample=Image.BICUBIC, expand=True)


def hw(d, x, y, lines, size=40, col=CREAM, anchor="la", under=None, lh=1.35):
    f = HW_JP(size)
    for i, ln in enumerate(lines):
        yy = y + i * size * lh
        d.text((x, yy), ln, font=f, fill=col, anchor=anchor)
        if under and under in ln:
            w0 = f.getlength(ln[:ln.index(under)]); w1 = f.getlength(under)
            lx = x - (f.getlength(ln) / 2 if anchor[0] == "m" else 0)
            d.line([(lx + w0, yy + size * 1.3), (lx + w0 + w1, yy + size * 1.26)], fill=YEL, width=6)


def curly(d, a, b, col=CREAM, loop=True):
    """手書き風の矢印(途中にくるっと1回転)"""
    (x0, y0), (x1, y1) = a, b
    pts = []
    for i in range(41):
        k = i / 40
        x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k
        if loop and 0.35 < k < 0.65:
            ang = (k - 0.35) / 0.3 * 2 * math.pi
            x += 26 * math.sin(ang); y -= 26 * (1 - math.cos(ang))
        pts.append((x, y))
    d.line(pts, fill=col, width=4, joint="curve")
    ang = math.atan2(y1 - pts[-4][1], x1 - pts[-4][0])
    for s_ in (-0.5, 0.5):
        d.line([(x1, y1), (x1 - 26 * math.cos(ang + s_), y1 - 26 * math.sin(ang + s_))], fill=col, width=4)


def star(d, cx, cy, r, col=YEL, fill=False):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45; a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, outline=col, fill=col if fill else None, width=3)


def heart(d, cx, cy, r, col=PINK):
    d.line([(cx, cy + r), (cx - r, cy - r * 0.1)], fill=col, width=3)
    d.line([(cx, cy + r), (cx + r, cy - r * 0.1)], fill=col, width=3)
    d.arc([cx - r, cy - r * 0.9, cx, cy + r * 0.2], 160, 360, fill=col, width=3)
    d.arc([cx, cy - r * 0.9, cx + r, cy + r * 0.2], 180, 20, fill=col, width=3)


def idea_D(key, B, t=0.0):
    D = B["D"]
    im, beam = room(t)
    dev = ipad(key, sw=380)
    bob = 4 * math.sin(t * 1.5)
    im.alpha_composite(dev, (int(W / 2 - dev.width / 2 + 20), int(790 - dev.height / 2 + bob)))
    over = Image.new("RGBA", (W, H), (255, 214, 170, 255)); over.putalpha(beam.filter(ImageFilter.GaussianBlur(30)).point(lambda v: v // 5))
    im.alpha_composite(over)
    d = ImageDraw.Draw(im)
    hw(d, 60, 250, D["tl"], 42, under=D["tl_u"])
    curly(d, (330, 370), (380, 455))
    d.ellipse([770, 270, 1020, 400], outline=PINK, width=4)
    hw(d, 895, 290, D["tr"], 40, anchor="ma")
    heart(d, 1010, 275, 16)
    hw(d, 835, 560, D["rm"], 36)
    curly(d, (880, 660), (820, 730), loop=False)
    hw(d, 36, 560, D["lm"], 34)
    curly(d, (120, 730), (250, 800), loop=False)
    hw(d, 845, 900, D["rb"], 32)
    d.line([(845, 942), (920, 940)], fill=YEL, width=5)
    star(d, 990, 470, 16, fill=True); star(d, 70, 470, 14); star(d, 1000, 1110, 14)
    # the vibe(点線の枠)
    v0, v1 = D["vibe"]
    x0, y0, x1, y1 = 30, 900, 262, 1080
    for x in range(x0, x1, 22): d.line([(x, y0), (x + 11, y0)], fill=PINK, width=3); d.line([(x, y1), (x + 11, y1)], fill=PINK, width=3)
    for y in range(y0, y1, 22): d.line([(x0, y), (x0, y + 11)], fill=PINK, width=3); d.line([(x1, y), (x1, y + 11)], fill=PINK, width=3)
    d.text((x0 + 18, y0 + 12), v0, font=HW_EN(32), fill=PINK)
    a_, b_ = v1.split("単語力")[0], "単語力" + v1.split("単語力")[1]
    d.text((x0 + 18, y0 + 62), a_, font=HW_JP(32), fill=CREAM)
    d.text((x0 + 18, y0 + 108), b_, font=HW_JP(32), fill=CREAM)
    # リンクの場所(LINK_BOX は空ける)
    hw(d, W / 2, 1232, ["↓ くわしいレビューはここ ↓"], 38, col=YEL, anchor="ma")
    return im


# ---------- E:実物の机の写真(StockSnap CC0「Wood Desk」)に iPad を置いた平置き+白い手書き+すりガラスのリンク枠 ----------
PHOTO = ROOT / "assets" / "photos" / "stocksnap_WQATBNFYHI_wood_desk.jpg"  # CC0。キャプションに Photo: StockSnap
HW_EN2 = lambda s: _font("Caveat.ttf", s)
WHITE = (250, 246, 238)


def desk():
    ph = Image.open(PHOTO).convert("RGB").rotate(90, expand=True)  # 真上から撮った写真なので縦にしても自然
    r = max(W / ph.width, H / ph.height)
    ph = ph.resize((int(ph.width * r), int(ph.height * r)), Image.LANCZOS)
    ph = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H))
    ph = ph.filter(ImageFilter.GaussianBlur(2.2))  # 引きのばしの粗さを、浅い被写界深度に見せる
    import numpy as np
    a = np.asarray(ph).astype("float32")
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)  # 周辺を暗く
    a = a * np.clip(v, 0.35, 1)[..., None] * np.array([0.78, 0.72, 0.66])  # 少し暗く・あたたかく
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGBA")


def glass_panel(im, box, t=0.0):
    """リンクスタンプを置く場所:すりガラス+白い縁+ピンクと青のにじむ光(ここだけ背景を変えて目立たせる)"""
    x0, y0, x1, y1 = box
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    p = 0.75 + 0.25 * math.sin(t * 3)
    g.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], 50, outline=(255, 140, 190, int(255 * p)), width=26)
    g.rounded_rectangle([x0 + 40, y1 - 8, x1 - 40, y1 + 20], 20, fill=(120, 170, 255, int(170 * p)))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    crop = im.crop(box).filter(ImageFilter.GaussianBlur(18))
    frost = Image.new("RGBA", crop.size, (255, 255, 255, 120)); crop.alpha_composite(frost)
    mk = Image.new("L", crop.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, crop.width - 1, crop.height - 1], 40, fill=255)
    im.paste(crop, (x0, y0), mk)
    ImageDraw.Draw(im).rounded_rectangle(box, 40, outline=(255, 255, 255, 200), width=3)


def idea_E(key, B, t=0.0):
    D = B["D"]
    im = desk()
    dev = ipad(key, sw=390)
    im.alpha_composite(dev, (int(W / 2 - dev.width / 2 + 10), int(800 - dev.height / 2)))
    d = ImageDraw.Draw(im)
    # 上:BOOK REVIEW
    f = HW_EN2(46); ttl = "B O O K   R E V I E W"
    d.text((W / 2, 262), ttl, font=f, fill=WHITE, anchor="mm")
    d.line([(W / 2 - 120, 306), (W / 2 - 24, 306)], fill=WHITE, width=2); d.line([(W / 2 + 24, 306), (W / 2 + 120, 306)], fill=WHITE, width=2)
    heart(d, W / 2, 304, 10, col=WHITE)
    hw(d, 50, 350, D["tl"], 40, col=WHITE, under=D["tl_u"])
    curly(d, (420, 470), (380, 535), col=WHITE, loop=False)
    d.ellipse([790, 350, 1040, 470], outline=WHITE, width=3)
    hw(d, 915, 364, D["tr"], 38, col=WHITE, anchor="ma")
    hw(d, 845, 600, D["rm"], 36, col=WHITE)
    curly(d, (880, 700), (815, 760), col=WHITE, loop=False)
    hw(d, 36, 620, D["lm"], 34, col=WHITE)
    curly(d, (110, 790), (240, 850), col=WHITE, loop=False)
    hw(d, 850, 930, D["rb"], 32, col=WHITE)
    d.line([(850, 972), (925, 970)], fill=YEL, width=5)
    v0, v1 = D["vibe"]
    x0, y0, x1, y1 = 30, 960, 262, 1140
    for x in range(x0, x1, 22): d.line([(x, y0), (x + 11, y0)], fill=WHITE, width=3); d.line([(x, y1), (x + 11, y1)], fill=WHITE, width=3)
    for y in range(y0, y1, 22): d.line([(x0, y), (x0, y + 11)], fill=WHITE, width=3); d.line([(x1, y), (x1, y + 11)], fill=WHITE, width=3)
    d.text((x0 + 18, y0 + 8), v0, font=HW_EN2(40), fill=WHITE)
    a_, b_ = v1.split("単語力")[0], "単語力" + v1.split("単語力")[1]
    d.text((x0 + 18, y0 + 64), a_, font=HW_JP(32), fill=WHITE)
    d.text((x0 + 18, y0 + 110), b_, font=HW_JP(32), fill=WHITE)
    for (cx, cy, r) in [(960, 520, 22), (1000, 1150, 16), (90, 540, 14)]:  # きらきら(4本線)
        for k in range(4):
            r = r if k % 2 == 0 else r * 0.55
            a = k * math.pi / 4
            d.line([(cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], fill=WHITE, width=3)
    # リンクの場所:すりガラスの枠(ここにスタンプを置く)
    hw(d, W / 2, 1230, ["くわしいレビューは ここから"], 40, col=WHITE, anchor="ma")
    glass_panel(im, LINK_BOX, t)
    return im


# ---------- F(方眼)/G(黄色):手書き感・手作り感(マーカーの字・丸い線・マスキングテープ・シール風の白い縁) ----------
YUSEI = lambda s: ImageFont_truetype(ROOT / "assets" / "fonts" / "YuseiMagic-Regular.ttf", s)
CAV = lambda s: _font("Caveat.ttf", s)
NAVY, HL_Y, HL_P, HL_B = (38, 46, 84), (255, 214, 64), (255, 150, 180), (120, 170, 255)


def ImageFont_truetype(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(path), size)


def paper(kind, t=0.0):
    import numpy as np
    if kind == "yellow":
        c, line = (255, 230, 112), (246, 214, 84)
    else:
        c, line = (250, 247, 240), (222, 228, 238)
    im = Image.new("RGBA", (W, H), c + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=line, width=2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=line, width=2)
    n = Image.effect_noise((W, H), 40).convert("RGBA"); n.putalpha(14)  # 紙のざらつき
    im.alpha_composite(n)
    return im


def smooth(pts, n=12):
    """Catmull-Rom で点をなめらかにつなぐ"""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


def pen(d, pts, col=NAVY, w=5):
    """丸いペン先で描く(つなぎ目も丸く)"""
    pts = smooth(pts)
    d.line(pts, fill=col, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col)


def doodle_arrow(d, pts, col=NAVY, w=5):
    pen(d, pts, col, w)
    sp = smooth(pts); (x1, y1), (x0, y0) = sp[-1], sp[-6]
    a = math.atan2(y1 - y0, x1 - x0)
    for s_ in (-0.55, 0.55):
        q = (x1 - 30 * math.cos(a + s_), y1 - 30 * math.sin(a + s_))
        pen(d, [q, ((q[0] + x1) / 2 + 3, (q[1] + y1) / 2 - 3), (x1, y1)], col, w)


def doodle_heart(d, cx, cy, r, col=HL_P, fill=False, w=4):
    pts = [(cx + r * 16 * math.sin(u) ** 3 / 16, cy - r * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16)
           for u in [i * 2 * math.pi / 40 for i in range(41)]]
    if fill: d.polygon(pts, fill=col)
    d.line(pts, fill=col, width=w, joint="curve")


def sparkle(d, cx, cy, r, col=NAVY):
    pts = [(cx + r * math.copysign(abs(math.cos(u)) ** 3, math.cos(u)), cy + r * math.copysign(abs(math.sin(u)) ** 3, math.sin(u)))
           for u in [i * 2 * math.pi / 48 for i in range(48)]]
    d.polygon(pts, fill=col)


def note(im, x, y, lines, size=40, col=NAVY, angle=0.0, hl=None, hl_col=HL_Y, lh=1.32, font=None):
    """手書きのメモ(少し傾けて貼る)。hl の語には蛍光ペン"""
    f = (font or YUSEI)(size)
    wmax = max(f.getlength(l) for l in lines)
    lay = Image.new("RGBA", (int(wmax + 60), int(size * lh * len(lines) + 50)), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for i, ln in enumerate(lines):
        yy = 20 + i * size * lh
        if hl and hl in ln:
            x0 = 30 + f.getlength(ln[:ln.index(hl)]); x1 = x0 + f.getlength(hl)
            g.polygon([(x0 - 6, yy + size * 0.62), (x1 + 8, yy + size * 0.55), (x1 + 4, yy + size * 1.12), (x0 - 4, yy + size * 1.16)], fill=hl_col + (150,))
        g.text((30, yy), ln, font=f, fill=col + (255,))
    lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y)))


def tape(im, cx, cy, w, h, angle, col=(255, 182, 193)):
    lay = Image.new("RGBA", (w, h), col + (170,)); g = ImageDraw.Draw(lay)
    for x in range(0, w, 14): g.line([(x, 0), (x + 8, h)], fill=(255, 255, 255, 50), width=3)
    m = Image.new("L", (w, h), 255); gm = ImageDraw.Draw(m)
    for y in range(0, h, 8):  # 両はしをギザギザに
        gm.polygon([(0, y), (5, y + 4), (0, y + 8)], fill=0); gm.polygon([(w, y), (w - 5, y + 4), (w, y + 8)], fill=0)
    lay.putalpha(Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(m), __import__("numpy").asarray(lay.split()[3]))))
    lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def ipad_plain(key, sw=420, angle=-5):
    """画面いっぱいに表紙だけ(文字は入れない)+シール風の白い縁+影"""
    cov = Image.open(ROOT / "assets" / "books" / f"{key}.png").convert("RGBA")
    ch = int(sw * cov.height / cov.width); bz = 22
    dev = Image.new("RGBA", (sw + bz * 2, ch + bz * 2), (0, 0, 0, 0)); g = ImageDraw.Draw(dev)
    g.rounded_rectangle([0, 0, dev.width - 1, dev.height - 1], 40, fill=(24, 24, 26, 255))
    mk = Image.new("L", (sw, ch), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, sw - 1, ch - 1], 14, fill=255)
    dev.paste(cov.resize((sw, ch), Image.LANCZOS), (bz, bz), mk)
    pad = 70
    out = Image.new("RGBA", (dev.width + pad * 2, dev.height + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0); a.paste(dev.split()[3], (pad, pad))
    sticker = a.filter(ImageFilter.MaxFilter(25))  # 白い縁(シール風)
    sh = Image.new("RGBA", out.size, (60, 50, 40, 0)); sh.putalpha(sticker.point(lambda v: v * 70 // 255))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (14, 22))
    wh = Image.new("RGBA", out.size, (255, 255, 255, 0)); wh.putalpha(sticker)
    out.alpha_composite(wh)
    out.alpha_composite(dev, (pad, pad))
    return out.rotate(angle, resample=Image.BICUBIC, expand=True)


def link_tag(im, d, t, col_fill, col_line):
    """リンクの場所:手書きの丸い枠+中をパステルで塗る+角にマスキングテープ(ここにスタンプを置く)"""
    x0, y0, x1, y1 = LINK_BOX
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.rounded_rectangle([x0, y0, x1, y1], 46, fill=col_fill + (235,))
    im.alpha_composite(lay)
    r = 46
    for k, off in enumerate([(0, 0), (4, -3)]):  # 2回なぞった手書きの線
        ox, oy = off
        pts = [(x0 + r + ox, y0 + oy), (x1 - r + ox, y0 + 2 + oy), (x1 + ox, y0 + r + oy), (x1 - 2 + ox, y1 - r + oy), (x1 - r + ox, y1 + oy),
               (x0 + r + ox, y1 - 2 + oy), (x0 + ox, y1 - r + oy), (x0 + 2 + ox, y0 + r + oy), (x0 + r + 10 + ox, y0 + oy)]
        pen(d, pts, col_line, 4 if k == 0 else 3)
    tape(im, x0 + 30, y0 + 6, 130, 40, 30)
    tape(im, x1 - 30, y1 - 6, 130, 40, 30, col=(170, 205, 255))


def idea_F(key, B, t=0.0, kind="grid"):
    D = B["D"]
    im = paper(kind); d = ImageDraw.Draw(im)
    # タイトル(手書き+蛍光ペン)
    note(im, W / 2, 228, [B["title"]], 76, NAVY, angle=-2, hl=B["title"], hl_col=(HL_Y if kind != "yellow" else (255, 255, 255)))
    note(im, W / 2 + 160, 335, ["by 薬袋善郎"], 34, (110, 110, 130), angle=-2)
    dev = ipad_plain(key, 400, -5)
    bob = 5 * math.sin(t * 1.6)
    im.alpha_composite(dev, (int(W / 2 - dev.width / 2 + 10), int(850 - dev.height / 2 + bob)))
    d = ImageDraw.Draw(im)
    note(im, 165, 430, D["tl"], 34, angle=4, hl="読めない", hl_col=HL_P)
    doodle_arrow(d, [(230, 540), (270, 585), (318, 600)])
    # 吹き出し「4周した!」
    d.ellipse([800, 410, 1040, 540], fill=(255, 255, 255), outline=NAVY, width=4)
    pen(d, [(850, 528), (828, 575), (880, 535)], NAVY, 4)
    note(im, 905, 436, ["4周した!"], 40, NAVY, angle=-6)
    doodle_heart(d, 1030, 410, 18, HL_P, fill=True)
    note(im, 950, 640, D["rm"], 34, angle=-5, hl="型", hl_col=HL_B)
    doodle_arrow(d, [(905, 760), (870, 800), (820, 805)])
    note(im, 145, 700, D["lm"], 32, angle=3)
    doodle_arrow(d, [(140, 860), (190, 905), (255, 900)])
    note(im, 950, 920, D["rb"], 30, angle=4, hl="多め", hl_col=HL_Y)
    # the vibe:マスキングテープで貼ったメモ
    v0, v1 = D["vibe"]
    card = Image.new("RGBA", (260, 190), (255, 255, 255, 255)); gc = ImageDraw.Draw(card)
    for y in range(40, 190, 34): gc.line([(14, y), (246, y)], fill=(225, 232, 245), width=2)
    gc.text((18, 4), v0, font=CAV(42), fill=HL_P[:3] + (255,))
    gc.text((18, 64), v1[:3], font=YUSEI(32), fill=NAVY + (255,))
    gc.text((18, 110), v1[3:], font=YUSEI(32), fill=NAVY + (255,))
    card = card.rotate(-4, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.split()[3].point(lambda v: v // 5))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (32, 1012)); im.alpha_composite(card, (24, 1000))
    tape(im, 150, 1004, 120, 36, -8, col=(255, 214, 120))
    d = ImageDraw.Draw(im)
    for (x, y, r, c) in [(120, 640, 18, NAVY), (1010, 1110, 22, HL_B), (60, 400, 12, NAVY), (990, 330, 14, NAVY), (760, 1180, 12, HL_P)]:
        sparkle(d, x, y, r, c)
    doodle_heart(d, 300, 1180, 14, HL_P, w=4)
    # リンクの場所
    note(im, W / 2 - 20, 1196, ["くわしいレビューは ここ"], 40, NAVY, angle=-2, hl="ここ", hl_col=HL_Y if kind != "yellow" else (255, 255, 255))
    doodle_arrow(d, [(W / 2 + 230, 1210), (W / 2 + 268, 1250), (W / 2 + 240, 1292)])
    link_tag(im, ImageDraw.Draw(im), t, (255, 255, 255) if kind == "yellow" else (255, 243, 196), NAVY)
    return im


def idea_G(key, B, t=0.0):
    return idea_F(key, B, t, kind="yellow")


IDEAS = {"A": idea_A, "B": idea_B, "C": idea_C, "D": idea_D, "E": idea_E, "F": idea_F, "G": idea_G}


def video(key, which, sec=10):
    B = BOOKS[key]
    out = OUT / f"story_{key}_{which}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(sec), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
           "-c:a", "aac", "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(sec * FPS):
        p.stdin.write(IDEAS[which](key, B, i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print(out)


if __name__ == "__main__":
    key, mode = sys.argv[1], sys.argv[2]
    OUT.mkdir(parents=True, exist_ok=True)
    if mode == "ideas":
        for k, fn in IDEAS.items():
            fn(key, BOOKS[key]).convert("RGB").save(OUT / f"story_{key}_{k}.png"); print(OUT / f"story_{key}_{k}.png")
    else:
        video(key, mode)
