"""YouTube 長い動画のサムネ・新しい案(2026-12-13 ユーザー:今の黒×スモークがダサい・同じ人が続く)。

    python3 thumb_styles.py    # out/yt_compile/thumb_ideas/ に 案D・E・F の見本を書き出す

案D 雑誌風:クリームの紙・明朝の特大見出し・英字のイタリック・人物は丸い枠
案E 図解チラ見せ:紺のグラデ・動画と同じ図解(英文+S/V の札・ミントの括弧)を白いカードで・人物なし
案F ポップ:黄色地・太い黒文字にマーカー・写真は角丸の枠(切り抜かない)・数字の丸バッジ
人物は yt_thumb.pick() で使った回数が少ない人から選ぶ。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import yt_thumb as yt

ROOT = Path(__file__).parent
F = ROOT / "fonts"
W, H = 1280, 720


def font(name, s): return ImageFont.truetype(str(F / name), s)
def mincho(s): return font("ShipporiMinchoB1-ExtraBold.ttf", s)
def play(s): return font("PlayfairDisplay-Italic.ttf", s)
def serif(s): return font("SourceSerif4.ttf", s)
jp, dela, anton = yt.jp, yt.dela, yt.anton


def fit(d, text, f, size, maxw, minsize=40):
    while d.textlength(text, font=f(size)) > maxw and size > minsize: size -= 4
    return f(size), size


def photo_box(name, w, h, flip=False):
    """切り抜かずに枠に合わせて切る(顔が上 1/3 に来るように)"""
    im = Image.open(yt.P / f"{name}.jpg").convert("RGB")
    if flip: im = ImageOps.mirror(im)
    m = Image.open(yt.P / f"{name}_mask.png").convert("L").resize(im.size)
    bb = m.point(lambda v: 255 if v > 110 else 0).getbbox() or (0, 0, im.width, im.height)
    r = max(w / im.width, h / im.height) * 1.15
    im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    cx = (bb[0] + bb[2]) / 2 * r
    top = bb[1] * r
    x = int(min(max(cx - w / 2, 0), im.width - w)); y = int(min(max(top - h * 0.08, 0), im.height - h))
    return im.crop((x, y, x + w, y + h)).convert("RGBA")


def rounded(im, rad):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], rad, fill=255)
    im.putalpha(m); return im


def shadow(a, im, xy, blur=24, alpha=90, off=(0, 14)):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: v * alpha // 255))
    pad = blur * 3; L = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); L.alpha_composite(sh, (pad, pad))
    a.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur)), (xy[0] - pad + off[0], xy[1] - pad + off[1]))


# ---------- 案D 雑誌風 ----------
def style_d(big, sub, n, unit, en, person, out):
    INK, CREAM, ACC = (28, 30, 38), (244, 239, 229), (196, 84, 52)
    a = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(a)
    # 右:丸い写真+細い円
    name, flip = person
    R = 520
    p = photo_box(name, R, R, flip); m = Image.new("L", (R, R), 0); ImageDraw.Draw(m).ellipse([0, 0, R - 1, R - 1], fill=255); p.putalpha(m)
    cx, cy = 960, 380
    d.ellipse([cx - R // 2 - 22, cy - R // 2 - 22, cx + R // 2 + 22, cy + R // 2 + 22], outline=INK, width=2)
    a.alpha_composite(p, (cx - R // 2, cy - R // 2))
    d = ImageDraw.Draw(a)
    # 左上:号数のような小さい英字と細い線
    d.text((70, 60), "ENGLISH READING  ·  VOL.01", font=serif(24), fill=INK)
    d.line([(70, 100), (640, 100)], fill=INK, width=2)
    f, s = fit(d, big, mincho, 190, 600)
    d.text((62, 120), big, font=f, fill=INK)
    y = 120 + s + 60
    d.text((70, y), en, font=play(46), fill=ACC)
    y += 80
    f2, _ = fit(d, sub, lambda z: jp(z, 700), 44, 580)
    d.text((70, y), sub, font=f2, fill=INK)
    # 左下:数字
    d.line([(70, 560), (640, 560)], fill=INK, width=2)
    d.text((66, 570), n, font=anton(100), fill=ACC)
    d.text((80 + d.textlength(n, font=anton(100)), 600), unit, font=jp(52, 800), fill=INK)
    a.convert("RGB").save(out, quality=92); return out


# ---------- 案E 図解チラ見せ(人物なし) ----------
def style_e(big, sub, n, unit, en, person, out, demo=None):
    NAVY1, NAVY2, MINT, BLUE = (16, 32, 74), (34, 70, 150), (84, 220, 186), (70, 140, 255)
    a = Image.new("RGBA", (W, H)); px = a.load()
    for yy in range(H):
        for xx in range(0, W):
            k = (xx / W * 0.6 + yy / H * 0.4)
            px[xx, yy] = tuple(int(NAVY1[i] + (NAVY2[i] - NAVY1[i]) * k) for i in range(3)) + (255,)
    d = ImageDraw.Draw(a)
    # 方眼をうっすら
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for x in range(0, W, 48): gd.line([(x, 0), (x, H)], fill=(255, 255, 255, 16))
    for y in range(0, H, 48): gd.line([(0, y), (W, y)], fill=(255, 255, 255, 16))
    a.alpha_composite(g); d = ImageDraw.Draw(a)
    # 上:見出し
    f, s = fit(d, big, dela, 150, 760)
    d.text((70, 50), big, font=f, fill=(255, 255, 255))
    d.text((70 + d.textlength(big, font=f) + 30, 50 + s - 90), sub, font=jp(56, 900), fill=MINT)
    # 下:白いカードに図解(動画の画面と同じ発想)
    demo = demo or [("[", None), ("What worried the coach", "S"), ("]", None), (" was", "V"), (" silence.", None)]
    CW = 900
    card = Image.new("RGBA", (CW, 250), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([0, 0, CW - 1, 249], 28, fill=(255, 255, 255))
    sz = 64
    while cd.textlength("".join(t for t, _ in demo), font=serif(sz)) > CW - 100: sz -= 2
    x, yb = 50, 60; fs = serif(sz)
    for txt, lab in demo:
        col = (84, 200, 170) if txt in "[]()" else (20, 22, 30)
        cd.text((x, yb), txt, font=fs, fill=col)
        w = cd.textlength(txt, font=fs)
        if lab:
            x0 = x + (cd.textlength(" ", font=fs) if txt.startswith(" ") else 0)
            cd.line([(x0, yb + 86), (x + w, yb + 86)], fill=BLUE, width=6)
            lw = 64; lx = (x0 + x + w) / 2 - lw / 2
            cd.rounded_rectangle([lx, yb + 100, lx + lw, yb + 150], 10, fill=BLUE)
            cd.text((lx + lw / 2, yb + 125), lab, font=anton(40), fill=(255, 255, 255), anchor="mm")
        x += w
    shadow(a, card, (70, 330), blur=30, alpha=120)
    a.alpha_composite(card, (70, 330))
    d = ImageDraw.Draw(a)
    # 右下:数字の丸
    cx, cy, r = 1110, 455, 105
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MINT)
    d.text((cx, cy - 18), n, font=anton(110), fill=NAVY1, anchor="mm")
    d.text((cx, cy + 60), "構文", font=jp(34, 900), fill=NAVY1, anchor="mm")
    d.text((70, 620), en, font=play(40), fill=(200, 215, 255))
    a.convert("RGB").save(out, quality=92); return out


# ---------- 案F ポップ ----------
def style_f(big, sub, n, unit, en, person, out):
    YEL, INK, BLUE = (255, 214, 64), (20, 20, 24), (40, 90, 230)
    a = Image.new("RGBA", (W, H), YEL + (255,)); d = ImageDraw.Draw(a)
    name, flip = person
    p = rounded(photo_box(name, 470, 620, flip), 36)
    shadow(a, p, (770, 50), blur=20, alpha=80)
    d.rounded_rectangle([786, 66, 786 + 470, 66 + 620], 36, fill=INK)  # ずらした黒い影=ポップな枠
    a.alpha_composite(p, (770, 50)); d = ImageDraw.Draw(a)
    f, s = fit(d, big, dela, 200, 680)
    # マーカー(白)を見出しの下半分に
    tw = d.textlength(big, font=f)
    d.rectangle([60, 70 + s * 0.62, 60 + tw + 20, 70 + s * 1.12], fill=(255, 255, 255))
    d.text((70, 60), big, font=f, fill=INK)
    y = 60 + s + 60
    f2, s2 = fit(d, sub, lambda z: jp(z, 900), 60, 660)
    d.text((70, y), sub, font=f2, fill=INK)
    # 数字のバッジ(青い丸)
    cx, cy, r = 190, 560, 110
    d.ellipse([cx - r + 8, cy - r + 8, cx + r + 8, cy + r + 8], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLUE)
    d.text((cx, cy), n, font=anton(130), fill=(255, 255, 255), anchor="mm")
    d.text((330, 525), unit.replace("の", "の\n", 1) if len(unit) > 7 else unit, font=jp(54, 900), fill=INK, spacing=8)
    a.convert("RGB").save(out, quality=92); return out


if __name__ == "__main__":
    o = yt.OUT / "thumb_ideas"; o.mkdir(exist_ok=True)
    args = ("英文解釈", "総まとめ 図解で解説", "30", "の構文を攻略", "30 patterns, visually explained")
    print(style_d(*args, yt.PEOPLE[3], o / "seidoku_total_案D_雑誌風.jpg"))
    print(style_e(*args, None, o / "seidoku_total_案E_図解.jpg"))
    print(style_f(*args, yt.PEOPLE[0], o / "seidoku_total_案F_ポップ.jpg"))
