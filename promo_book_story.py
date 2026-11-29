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


IDEAS = {"A": idea_A, "B": idea_B, "C": idea_C, "D": idea_D, "E": idea_E}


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
