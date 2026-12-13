"""ハイライト「耳ならし洋書」のストーリー画像(Audible・PR)。5案。
下半分にリンクのスタンプを置く枠(ここをタップ)を目立たせる。会社のロゴは使わない。
    python3 story_audible.py   → out/story_audible/1_note.png 〜 5_check.png
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).parent
F = ROOT / "assets" / "fonts"
OUT = ROOT / "out" / "story_audible"
W, H = 1080, 1920
ZONE = (140, 1415, 940, 1570)  # リンクのスタンプを置く場所


def f(name, s):
    return ImageFont.truetype(str(F / name), s)


JPB = lambda s: f("ZenMaruGothic-Black.ttf", s)
JP = lambda s: f("ZenMaruGothic-Bold.ttf", s)
JPM = lambda s: f("ZenMaruGothic-Medium.ttf", s)
HAND = lambda s: f("KleeOne-SemiBold.ttf", s)
SERIF = lambda s: f("Cardo-Italic.ttf", s)


def ctext(g, y, s, font, fill, x=W // 2):
    g.text((x, y), s, font=font, fill=fill, anchor="mm")


def headphones(g, cx, cy, r, col, w=16):
    g.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=col, width=w)
    for sx in (-1, 1):
        g.rounded_rectangle([cx + sx * r - 26, cy - 10, cx + sx * r + 26, cy + 80], 18, fill=col)


def check(g, x, y, col, s=34):
    g.line([(x, y + s * 0.5), (x + s * 0.38, y + s * 0.88), (x + s, y)], fill=col, width=9, joint="curve")


def num(g, x, y, n, bg, fg, r=34):
    g.ellipse([x - r, y - r, x + r, y + r], fill=bg)
    ctext(g, y - 2, str(n), JPB(40), fg, x)


def pr(g, col=(120, 120, 120), bg=None):
    x1, y1 = W - 70, 230
    if bg: g.rounded_rectangle([x1 - 92, y1, x1, y1 + 52], 14, fill=bg)
    g.rounded_rectangle([x1 - 92, y1, x1, y1 + 52], 14, outline=col, width=3)
    ctext(g, y1 + 25, "PR", JP(30), col, x1 - 46)


RED = (214, 40, 40)
DEAL = ("最初の3か月 月額99円", "12/23まで+500円分のAmazonギフトカード特典", "※ 12/13時点・適用条件あり。くわしくはリンク先で")  # Amazon の Audible ページで確認(2026-12-13)


def deal_card(im, y=1085):
    """背中を押す「今だけ」の札(赤い地・白の特大の値段・期限)。2026-12-13 ユーザー:今だけ安いを強く"""
    g = ImageDraw.Draw(im)
    x0, x1, h = 90, W - 90, 250
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y + 14, x1, y + h + 14], 44, fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle([x0, y, x1, y + h], 44, fill=RED)
    # 左上に「今だけ」のスタンプ(白い丸・少し傾ける)
    st = Image.new("RGBA", (190, 190), (0, 0, 0, 0)); sg = ImageDraw.Draw(st)
    sg.ellipse([4, 4, 186, 186], fill=(255, 214, 64), outline=(255, 255, 255), width=8)
    sg.text((95, 95), "今だけ", font=JPB(46), fill=RED, anchor="mm")
    im.alpha_composite(st.rotate(14, resample=Image.BICUBIC), (x0 - 50, y - 58))
    g = ImageDraw.Draw(im)
    big = JPB(92 if JPB(92).getlength(DEAL[0]) < x1 - x0 - 60 else 78)
    ctext(g, y + 105, DEAL[0], big, (255, 255, 255))
    ctext(g, y + 200, DEAL[1], JP(34), (255, 236, 236))


def zone(im, acc, ink, card=(255, 255, 255), lead=None, sub=None):
    """「今だけ」の札 → 下向き矢印 → リンクを置く枠(太い点線+うしろに光)"""
    deal_card(im)
    g = ImageDraw.Draw(im)
    x0, y0, x1, y1 = ZONE
    # 光(ぼかした色の板)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([x0 - 20, y0 - 20, x1 + 20, y1 + 20], 60, fill=RED + (110,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle([x0, y0, x1, y1], 50, fill=card)
    dash = 26
    for x in range(x0 + 50, x1 - 50, dash * 2):
        g.line([(x, y0), (x + dash, y0)], fill=RED, width=6)
        g.line([(x, y1), (x + dash, y1)], fill=RED, width=6)
    for y in range(y0 + 50, y1 - 50, dash * 2):
        g.line([(x0, y), (x0, y + dash)], fill=RED, width=6)
        g.line([(x1, y), (x1, y + dash)], fill=RED, width=6)
    for cx, cy, a in [(x0 + 50, y0 + 50, 180), (x1 - 50, y0 + 50, 270), (x1 - 50, y1 - 50, 0), (x0 + 50, y1 - 50, 90)]:
        g.arc([cx - 50, cy - 50, cx + 50, cy + 50], a, a + 90, fill=RED, width=6)
    ctext(g, (y0 + y1) // 2, "ここをタップ", JPB(58), RED)
    for k, dy in enumerate((0, 26)):
        ax, ay = W // 2, y0 - 46 + dy
        g.line([(ax - 26, ay - 14), (ax, ay + 8), (ax + 26, ay - 14)], fill=RED + ((255,) if k else (150,)), width=8, joint="curve")
    hx, hy = x1 - 40, y1 + 20
    g.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], fill=(255, 222, 196), outline=ink, width=5)
    g.rounded_rectangle([hx - 20, hy + 18, hx + 20, hy + 120], 18, fill=(255, 222, 196), outline=ink, width=5)
    for r in (62, 88):
        g.arc([hx - r, hy - r, hx + r, hy + r], 200, 320, fill=RED, width=5)
    ctext(g, y1 + 160, DEAL[2], JPM(30), ink)


def grid(bg, line, step=54):
    im = Image.new("RGBA", (W, H), bg + (255,))
    g = ImageDraw.Draw(im)
    for x in range(0, W, step): g.line([(x, 0), (x, H)], fill=line, width=2)
    for y in range(0, H, step): g.line([(0, y), (W, y)], fill=line, width=2)
    return im


def v1():  # 方眼ノート × 青(耳トレ・サイトと同じ雰囲気)
    BL, INK = (46, 98, 232), (30, 34, 48)
    im = grid((250, 250, 248), (232, 234, 240)); g = ImageDraw.Draw(im)
    pr(g)
    g.rounded_rectangle([90, 300, 470, 372], 36, fill=BL); ctext(g, 336, "毎日の耳ならし", JP(40), (255, 255, 255), 280)
    g.text((90, 430), "聞き取れないのは", font=JPB(78), fill=INK)
    g.text((90, 530), "慣れ", font=JPB(130), fill=BL); g.text((370, 575), "の問題。", font=JPB(78), fill=INK)
    g.rectangle([90, 690, 360, 706], fill=(196, 236, 222))
    g.text((90, 760), "やさしい洋書を、", font=JP(56), fill=INK)
    g.text((90, 840), "オーディブルで聞こう", font=JP(56), fill=INK)
    headphones(g, 880, 800, 90, BL)
    zone(im, BL, INK)
    return im


def v2():  # 夜の紺 × 金(寝る前の15分)
    NV, GD, WH = (18, 26, 52), (232, 196, 110), (240, 240, 245)
    im = Image.new("RGBA", (W, H), NV + (255,)); g = ImageDraw.Draw(im)
    for i in range(H):  # 上から下へ少し明るく
        c = tuple(int(a + (b - a) * i / H) for a, b in zip(NV, (40, 52, 96)))
        g.line([(0, i), (W, i)], fill=c)
    import random
    random.seed(3)
    for _ in range(70):
        x, y, r = random.randint(0, W), random.randint(0, 1000), random.choice([2, 2, 3, 4])
        if (480 < y < 960 and 80 < x < 1000) or (x > 880 and 200 < y < 300): continue
        g.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 180))
    g.ellipse([760, 300, 940, 480], fill=GD); g.ellipse([810, 270, 990, 450], fill=NV)  # 三日月
    pr(g, (200, 200, 210))
    ctext(g, 560, "Listen before you sleep.", SERIF(64), GD)
    ctext(g, 690, "寝る前の15分は、", JPB(80), WH)
    ctext(g, 800, "英語の本を聞く時間に", JPB(72), WH)
    ctext(g, 920, "やさしい洋書なら、ラジオみたいに聞ける", JPM(38), (200, 204, 220))
    zone(im, GD, WH, card=(30, 40, 78))
    return im


def v3():  # クリーム × セリフ体(研究の言葉)
    CR, INK, RD = (247, 241, 228), (40, 36, 30), (176, 64, 48)
    im = Image.new("RGBA", (W, H), CR + (255,)); g = ImageDraw.Draw(im)
    g.rectangle([60, 180, W - 60, H - 120], outline=(210, 198, 176), width=3)
    pr(g, (150, 130, 110))
    ctext(g, 330, "Input Hypothesis", SERIF(60), RD)
    g.text((110, 360), "“", font=f("Cardo-Bold.ttf", 220), fill=(220, 206, 180))
    ctext(g, 560, "わかる英語を、", JPB(84), INK)
    ctext(g, 670, "たくさん浴びる。", JPB(84), INK)
    g.line([(390, 760), (690, 760)], fill=RD, width=4)
    ctext(g, 820, "南カリフォルニア大学 クラッシェン名誉教授の説", JPM(34), (110, 100, 88))
    ctext(g, 880, "(インプット仮説)を要約", JPM(30), (140, 130, 118))
    ctext(g, 980, "やさしい洋書の朗読は、そのいちばんの近道。", JP(38), INK)
    zone(im, RD, INK, card=(255, 252, 244))
    return im


def v4():  # ミント × 白カード(3ステップ)
    MT, DK, INK = (214, 240, 230), (22, 128, 104), (28, 40, 36)
    im = Image.new("RGBA", (W, H), MT + (255,)); g = ImageDraw.Draw(im)
    g.ellipse([-200, -160, 520, 520], fill=(196, 232, 218)); g.ellipse([700, 820, 1300, 1400], fill=(200, 234, 221))
    pr(g, DK)
    g.text((90, 300), "耳がなれる", font=JPB(96), fill=DK)
    g.text((90, 420), "3ステップ", font=JPB(96), fill=INK)
    steps = [("子ども向けの、やさしい洋書を選ぶ", ), ("通勤・家事の「ついで」に聞く", ), ("1日15分からでOK", )]
    for i, (s,) in enumerate(steps):
        y = 580 + i * 120
        g.rounded_rectangle([90, y, 990, y + 96], 30, fill=(255, 255, 255))
        num(g, 150, y + 48, i + 1, DK, (255, 255, 255), 30)
        g.text((210, y + 48), s, font=JP(44), fill=INK, anchor="lm")
    zone(im, DK, INK, lead="オーディブルで、いまお得に")
    return im


def v5():  # コーラル × チェックリスト(こんな人に)
    PK, CO, INK = (253, 236, 230), (232, 96, 76), (48, 34, 32)
    im = Image.new("RGBA", (W, H), PK + (255,)); g = ImageDraw.Draw(im)
    pr(g, CO)
    ctext(g, 340, "こんな人に", JPB(100), CO)
    items = ["単語は知ってるのに、聞き取れない", "問題集の音声だけだと、あきる", "通勤・家事の時間を、英語にしたい"]
    g.rounded_rectangle([80, 450, 1000, 450 + 110 * 3 + 40], 40, fill=(255, 255, 255))
    for i, s in enumerate(items):
        y = 490 + i * 110
        g.rounded_rectangle([120, y + 10, 170, y + 60], 12, outline=CO, width=5)
        check(g, 128, y + 14, CO, 40)
        g.text((200, y + 36), s, font=JP(42), fill=INK, anchor="lm")
    ctext(g, 940, "→ やさしい洋書を「聞く」のがいちばん", JPB(44), INK)
    zone(im, CO, INK)
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = []
    for i, (fn, name) in enumerate([(v1, "note"), (v2, "night"), (v3, "quote"), (v4, "steps"), (v5, "check")], 1):
        p = OUT / f"{i}_{name}.png"
        fn().convert("RGB").save(p)
        names.append(p)
    # 見比べ用(縮小して横に並べる)
    sm = [Image.open(p).resize((360, 640)) for p in names]
    sheet = Image.new("RGB", (360 * 5 + 40 * 4, 640), (255, 255, 255))
    for i, s in enumerate(sm): sheet.paste(s, (i * 400, 0))
    sheet.save(OUT / "比較.jpg", quality=90)
    print(OUT)
