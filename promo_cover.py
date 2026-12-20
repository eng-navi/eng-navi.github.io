"""紹介リールのカバー画像(リールのタブで目を止める専用の1枚・2026-12-20)。

    python3 promo_cover.py qq        # → out/promo/cover_qq_A.jpg / _B / _C(案の見比べ用)
大事な文字は縦の中央(y 360〜1560)に置く(プロフィールのリールのタブは上下が切れるため)。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import grammar_reel as gr
import seidoku_reel as sr
import promo_parts as pp
import promo_qq as pq

W, H = 1080, 1920
OUT = Path(__file__).parent / "out" / "promo"
RED = (222, 48, 48)


def ctext(g, y, s, size, fill=sr.INK, bold=True):
    g.text((W / 2, y), s, font=gr.jp(size, bold=bold), fill=fill, anchor="mm")


def tag(g, y, s, size=40, bg=sr.BLUE, fg=(255, 255, 255)):
    f = gr.jp(size); w = gr.text_w(f, s) + 70
    g.rounded_rectangle([W / 2 - w / 2, y - size * 0.85, W / 2 + w / 2, y + size * 0.85], int(size * 0.85), fill=bg)
    g.text((W / 2, y), s, font=f, fill=fg, anchor="mm")


def pr(im):
    pp.pr_tag(im, x=1020, y=380)


def qq():
    proof = pp.proof_layer([(pq.PROOF / "total_hours.png", (480, 285, 1070, 445))], width=760)
    books = pp.proof_layer([(pq.PROOF / "progress_books.png", (560, 1180, 1700, 1590))], width=760)
    outs = {}
    # A:数字(証拠)で止める
    im = sr.background(None); g = ImageDraw.Draw(im)
    tag(g, 470, "TOEIC 850点を取るまでに")
    ctext(g, 620, "英語の100本ノック", 92)
    ctext(g, 780, "653レッスン", 150, fill=RED)
    im.paste(proof, (W // 2 - proof.width // 2, 900), proof)
    ctext(g, 1180, "1日4コマ・約半年", 56)
    ctext(g, 1300, "やってよかった。でも", 50, fill=(90, 90, 95), bold=False)
    ctext(g, 1380, "合わない人もいます", 50, fill=(90, 90, 95), bold=False)
    pr(im); outs["A"] = im
    # B:悩みで止める
    im = sr.background(None); g = ImageDraw.Draw(im)
    ctext(g, 520, "文法は解けるのに", 80)
    ctext(g, 640, "英語が口から", 104, fill=sr.BLUE)
    ctext(g, 770, "出てこない人へ", 104, fill=sr.BLUE)
    im.paste(books, (W // 2 - books.width // 2, 880), books)
    tag(g, 1330, "私がやった 653レッスンの話", size=46, bg=RED)
    pr(im); outs["B"] = im
    # C:ビフォーアフター
    im = sr.background(None); g = ImageDraw.Draw(im)
    ctext(g, 480, "TOEIC", 70, fill=(90, 90, 95))
    ctext(g, 640, "700台 → 850", 140, fill=RED)
    ctext(g, 790, "やったのは、これだけ", 72)
    im.paste(proof, (W // 2 - proof.width // 2, 880), proof)
    tag(g, 1210, "英語の100本ノック(カラン)", size=46)
    ctext(g, 1350, "合う人・合わない人も正直に", 44, fill=(90, 90, 95), bold=False)
    pr(im); outs["C"] = im
    OUT.mkdir(parents=True, exist_ok=True)
    for k, im in outs.items():
        im.save(OUT / f"cover_qq_{k}.jpg", quality=92)
    return outs


FONTS = Path(__file__).parent / "assets" / "fonts"


def serif(size, italic=False):
    from PIL import ImageFont
    f = ImageFont.truetype(str(FONTS / ("EBGaramond-Italic%5Bwght%5D.ttf" if italic else "EBGaramond%5Bwght%5D.ttf")), size)
    try: f.set_variation_by_axes([600])
    except Exception: pass
    return f


def shadow_paste(im, lay, x, y, angle=-4):
    """影つきで少し傾けて置く(写真をデスクに置いた感じ)"""
    from PIL import ImageFilter
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (lay.width + 80, lay.height + 80), (0, 0, 0, 0))
    a = lay.split()[3].point(lambda v: 90 if v else 0)
    sh.paste((0, 0, 0, 255), (40, 52), a)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.paste(sh, (x - 40, y - 40), sh)
    im.paste(lay, (x, y), lay)


def spaced(g, xy, s, f, fill, gap=10, anchor_center=True):
    w = sum(g.textlength(c, font=f) for c in s) + gap * (len(s) - 1)
    x = xy[0] - w / 2 if anchor_center else xy[0]
    for c in s:
        g.text((x, xy[1]), c, font=f, fill=fill, anchor="lm"); x += g.textlength(c, font=f) + gap


def qq2():
    """おしゃれ版(12/20 本人「ダサい・850超えで」):D=紺×金、E=クリーム×黒の雑誌風"""
    proof = pp.proof_layer([(pq.PROOF / "total_hours.png", (480, 285, 1070, 445))], width=700)
    outs = {}
    for k, (bg, ink, sub, acc) in {"D": ((16, 27, 58), (255, 255, 255), (170, 180, 205), (232, 190, 110)),
                                   "E": ((246, 241, 232), (22, 22, 22), (110, 105, 98), (200, 70, 50))}.items():
        im = Image.new("RGB", (W, H), bg); g = ImageDraw.Draw(im)
        spaced(g, (W / 2, 420), "MY ENGLISH ROUTINE", serif(34), sub, gap=8)
        g.line([(W / 2 - 60, 470), (W / 2 + 60, 470)], fill=acc, width=3)
        spaced(g, (W / 2, 560), "TOEIC", serif(64), ink, gap=18)
        f = serif(330)
        nw = g.textlength("850", font=f); pw = gr.text_w(gr.jp(70), "超え")
        x0 = W / 2 - (nw + 20 + pw) / 2
        g.text((x0, 760), "850", font=f, fill=acc, anchor="lm")
        g.text((x0 + nw + 20, 840), "超え", font=gr.jp(70), fill=ink, anchor="lm")
        g.text((W / 2, 1000), "1日4コマ × 約半年", font=gr.jp(54), fill=ink, anchor="mm")
        g.text((W / 2, 1075), "653 lessons", font=serif(52, italic=True), fill=sub, anchor="mm")
        shadow_paste(im, proof, W // 2 - 360, 1150)
        g = ImageDraw.Draw(im)
        g.text((W / 2, 1520), "やってよかった、英語の100本ノック", font=gr.jp(44, bold=False), fill=ink, anchor="mm")
        f30 = gr.jp(26); g.rounded_rectangle([960, 380, 1030, 420], 10, outline=sub, width=2)
        g.text((995, 400), "PR", font=f30, fill=sub, anchor="mm")
        outs[k] = im
        im.save(OUT / f"cover_qq_{k}.jpg", quality=93)
    return outs




def hl_icons():
    """ハイライト「やってよかった」のカバー(遠目でもわかる記号1つ+無地。カバー D の紺×金にそろえる)。丸く切り抜かれる中央 約700px に収める"""
    from PIL import ImageFont
    NAVY, GOLD, WHITE = (16, 27, 58), (232, 190, 110), (255, 255, 255)
    out = {}
    def base(bg):
        return Image.new("RGB", (W, H), bg)
    # 1:紺に金のチェック(やった!)
    im = base(NAVY); g = ImageDraw.Draw(im)
    g.ellipse([W / 2 - 300, H / 2 - 300, W / 2 + 300, H / 2 + 300], outline=GOLD, width=34)
    g.line([(W / 2 - 160, H / 2 + 10), (W / 2 - 40, H / 2 + 140), (W / 2 + 180, H / 2 - 130)], fill=GOLD, width=70, joint="curve")
    out["check"] = im
    # 2:金に紺の星(おすすめ)
    im = base(GOLD); g = ImageDraw.Draw(im)
    import math
    pts = [(W / 2 + r * math.cos(math.radians(-90 + 36 * i)), H / 2 + 20 + r * math.sin(math.radians(-90 + 36 * i)))
           for i, r in zip(range(10), [330, 140] * 5)]
    g.polygon(pts, fill=NAVY)
    out["star"] = im
    # 3:紺に金の親指(グッド)
    im = base(NAVY); g = ImageDraw.Draw(im)
    cx, cy = W / 2 + 20, H / 2 + 20
    g.rounded_rectangle([cx - 260, cy - 60, cx - 150, cy + 250], 30, fill=GOLD)          # 手首
    g.rounded_rectangle([cx - 120, cy - 80, cx + 200, cy + 250], 70, fill=GOLD)          # こぶし
    g.polygon([(cx - 110, cy - 40), (cx - 30, cy - 330), (cx + 60, cy - 300), (cx + 40, cy - 40)], fill=GOLD)  # 親指
    g.ellipse([cx - 40, cy - 370, cx + 70, cy - 260], fill=GOLD)
    for k in range(3):
        g.line([(cx - 60, cy + 20 + k * 75), (cx + 190, cy + 20 + k * 75)], fill=NAVY, width=10)
    out["thumb"] = im
    for k, im in out.items():
        im.save(OUT / f"hl_yatte_{k}.jpg", quality=93)
    return out


def hl_icons2():
    """ハイライト「やってよかった」2回目(12/20 本人「ダサい。かっこよく、文言に合う形」):紺×金・カバー D とそろえる"""
    import math
    from PIL import ImageFilter
    NAVY, GOLD, GOLD2 = (16, 27, 58), (232, 190, 110), (196, 150, 72)
    cx, cy = W / 2, H / 2
    out = {}

    def draw_laurel(im, r=330, col=GOLD):
        """月桂樹の輪:下から上へ伸びる枝に、外・内の葉を交互に"""
        g = ImageDraw.Draw(im)
        for side in (-1, 1):
            pts = [(cx + r * math.cos(math.radians(90 + side * d)), cy + r * math.sin(math.radians(90 + side * d))) for d in range(20, 150, 2)]
            g.line(pts, fill=col, width=10)
            for n, d in enumerate(range(30, 150, 13)):
                th = math.radians(90 + side * d)
                x, y = cx + r * math.cos(th), cy + r * math.sin(th)
                tx, ty = -side * math.sin(th), side * math.cos(th)   # 上へ進む向き
                base_ang = math.degrees(math.atan2(-ty, tx))
                for k, tilt in enumerate((35, -35)):
                    L = 120 - d * 0.35
                    leaf = Image.new("RGBA", (int(L), 46), (0, 0, 0, 0))
                    ImageDraw.Draw(leaf).ellipse([0, 0, int(L) - 1, 45], fill=col + (255,))
                    big = Image.new("RGBA", (int(L) * 2, int(L) * 2), (0, 0, 0, 0))
                    big.paste(leaf, (int(L), int(L) - 23), leaf)   # 葉の付け根を中心に
                    lf = big.rotate(base_ang + tilt, resample=Image.BICUBIC)
                    im.paste(lf, (int(x - lf.width / 2), int(y - lf.height / 2)), lf)

    # 1:月桂樹+Good(よかった)
    im = Image.new("RGB", (W, H), NAVY)
    draw_laurel(im)
    g = ImageDraw.Draw(im)
    g.text((cx, cy - 10), "Good", font=serif(190, italic=True), fill=GOLD, anchor="mm")
    out["laurel_good"] = im
    # 2:月桂樹+チェック(やった)
    im = Image.new("RGB", (W, H), NAVY)
    draw_laurel(im)
    g = ImageDraw.Draw(im)
    g.line([(cx - 130, cy + 5), (cx - 30, cy + 110), (cx + 150, cy - 110)], fill=GOLD, width=58, joint="curve")
    out["laurel_check"] = im
    # 3:金のメダル(ふちの細い二重線+Best)
    im = Image.new("RGB", (W, H), NAVY); g = ImageDraw.Draw(im)
    g.ellipse([cx - 300, cy - 300, cx + 300, cy + 300], fill=GOLD)
    g.ellipse([cx - 265, cy - 265, cx + 265, cy + 265], outline=NAVY, width=6)
    g.text((cx, cy - 40), "My", font=serif(110, italic=True), fill=NAVY, anchor="mm")
    g.text((cx, cy + 80), "Best", font=serif(150), fill=NAVY, anchor="mm")
    out["medal"] = im
    for k, im in out.items():
        im.save(OUT / f"hl_yatte_{k}.jpg", quality=93)
    return out


def qq_story():
    """ハイライト「やってよかった」に置くストーリー(リンクスタンプは本人が手動で y≈1400 の空きに貼る)。カバー D と同じ紺×金"""
    NAVY, GOLD, WHITE, SUB = (16, 27, 58), (232, 190, 110), (255, 255, 255), (170, 180, 205)
    im = Image.new("RGB", (W, H), NAVY); g = ImageDraw.Draw(im)
    spaced(g, (W / 2, 260), "MY ENGLISH ROUTINE", serif(34), SUB, gap=8)
    g.line([(W / 2 - 60, 310), (W / 2 + 60, 310)], fill=GOLD, width=3)
    g.text((W / 2, 420), "やってよかった、", font=gr.jp(64), fill=WHITE, anchor="mm")
    g.text((W / 2, 510), "英語の100本ノック", font=gr.jp(80), fill=GOLD, anchor="mm")
    g.text((W / 2, 610), "QQ English(カランメソッド)", font=gr.jp(44, bold=False), fill=SUB, anchor="mm")
    proof = pp.proof_layer([(pq.PROOF / "total_hours.png", (480, 285, 1070, 445))], width=640)
    shadow_paste(im, proof, W // 2 - 330, 690)
    g = ImageDraw.Draw(im)
    g.text((W / 2, 960), "1日4コマ × 約半年 で TOEIC 850超え", font=gr.jp(44), fill=WHITE, anchor="mm")
    # 今だけの札
    f1, f2 = gr.jp(58), gr.jp(30, bold=False)
    g.rounded_rectangle([110, 1050, W - 110, 1230], 36, fill=(222, 48, 48))
    g.text((W / 2, 1120), "今だけ 初月999円+無料体験", font=f1, fill=WHITE, anchor="mm")
    g.text((W / 2, 1192), "全プラン・新規入会・条件あり(12/20時点)", font=f2, fill=(255, 230, 230), anchor="mm")
    # リンクスタンプを貼る場所
    g.rounded_rectangle([240, 1320, W - 240, 1480], 30, outline=GOLD, width=4)
    g.text((W / 2, 1400), "ここにリンク", font=gr.jp(40, bold=False), fill=GOLD, anchor="mm")
    g.text((W / 2, 1560), "合う人:基礎はある社会人の学び直し", font=gr.jp(36, bold=False), fill=SUB, anchor="mm")
    g.text((W / 2, 1615), "合わない人:自由な会話を楽しみたい人", font=gr.jp(36, bold=False), fill=SUB, anchor="mm")
    g.rounded_rectangle([960, 230, 1030, 270], 10, outline=SUB, width=2)
    g.text((995, 250), "PR", font=gr.jp(26), fill=SUB, anchor="mm")
    im.save(OUT / "story_qq_yatte.jpg", quality=93)
    return im


def qq_story2():
    """ストーリー2回目(12/20 本人「文字が詰まっていてダサい。画像を入れて、パッと見でわかるように」):文字は4かたまりだけ・余白多め"""
    NAVY, GOLD, WHITE, SUB, CREAM, INK, RED = (16, 27, 58), (232, 190, 110), (255, 255, 255), (150, 160, 190), (246, 241, 232), (22, 22, 22), (210, 60, 48)
    proof = pp.proof_layer([(pq.PROOF / "total_hours.png", (480, 285, 1070, 445))], width=760)
    books = pp.proof_layer([(pq.PROOF / "progress_books.png", (560, 1180, 1700, 1590))], width=700)
    outs = {}

    def pill(g, y, text, bg, fg, size=50):
        f = gr.jp(size); w = gr.text_w(f, text) + 110
        g.rounded_rectangle([W / 2 - w / 2, y - 55, W / 2 + w / 2, y + 55], 55, fill=bg)
        g.text((W / 2, y), text, font=f, fill=fg, anchor="mm")
        g.text((W / 2, y + 100), "QQ English|カランメソッド(12/20時点)", font=gr.jp(30, bold=False), fill=(150, 150, 160), anchor="mm")

    def link_slot(g, y, col):
        """リンクスタンプを置く帯(12/20 本人:「LINK」の字はいらない。背景を目立たせて、スタンプを置きやすく)"""
        g.rectangle([0, y - 110, W, y + 110], fill=col)
        for k in range(3):  # 下向きの小さな矢印(帯の上)
            yy = y - 190 + k * 22
            g.line([(W / 2 - 22, yy), (W / 2, yy + 18), (W / 2 + 22, yy)], fill=col, width=5)

    def pr(g, col):
        g.text((1000, 170), "PR", font=serif(34), fill=col, anchor="mm")

    # S1:紺のミニマル(大きな 850 が主役)
    im = Image.new("RGB", (W, H), NAVY); g = ImageDraw.Draw(im)
    spaced(g, (W / 2, 300), "TOEIC SCORE", serif(36), SUB, gap=10)
    g.text((W / 2, 560), "850+", font=serif(380), fill=GOLD, anchor="mm")
    g.text((W / 2, 790), "やってよかった、英語の100本ノック", font=gr.jp(46, bold=False), fill=WHITE, anchor="mm")
    shadow_paste(im, proof, W // 2 - 390, 900, angle=-3)
    g = ImageDraw.Draw(im)
    pill(g, 1330, "今だけ 初月999円+無料体験", RED, WHITE)
    link_slot(g, 1730, GOLD); pr(g, SUB)
    outs["S1"] = im
    # S2:クリームの雑誌風(本物の画面を大きく)
    im = Image.new("RGB", (W, H), CREAM); g = ImageDraw.Draw(im)
    g.text((W / 2, 330), "Good.", font=serif(200, italic=True), fill=INK, anchor="mm")
    g.text((W / 2, 500), "やってよかった、英語の100本ノック", font=gr.jp(46, bold=False), fill=INK, anchor="mm")
    g.line([(W / 2 - 50, 570), (W / 2 + 50, 570)], fill=RED, width=3)
    shadow_paste(im, books, W // 2 - 370, 640, angle=2)
    shadow_paste(im, proof, W // 2 - 380, 1010, angle=-3)
    g = ImageDraw.Draw(im)
    pill(g, 1380, "今だけ 初月999円+無料体験", RED, WHITE)
    link_slot(g, 1730, NAVY); pr(g, (110, 105, 98))
    outs["S2"] = im
    # S3:上下2色(上=結果、下=証拠とお得)
    im = Image.new("RGB", (W, H), CREAM); g = ImageDraw.Draw(im)
    g.rectangle([0, 0, W, 900], fill=NAVY)
    spaced(g, (W / 2, 330), "TOEIC", serif(60), WHITE, gap=18)
    g.text((W / 2, 560), "850+", font=serif(300), fill=GOLD, anchor="mm")
    g.text((W / 2, 780), "1日4コマ × 約半年", font=gr.jp(48), fill=WHITE, anchor="mm")
    shadow_paste(im, proof, W // 2 - 390, 830, angle=-3)
    g = ImageDraw.Draw(im)
    g.text((W / 2, 1200), "やってよかった、英語の100本ノック", font=gr.jp(46, bold=False), fill=INK, anchor="mm")
    pill(g, 1360, "今だけ 初月999円+無料体験", RED, WHITE)
    link_slot(g, 1730, NAVY); pr(g, SUB)
    outs["S3"] = im
    for k, im in outs.items():
        im.save(OUT / f"story_qq_{k}.jpg", quality=93)
    return outs


if __name__ == "__main__":
    {"qq": qq, "qq2": qq2, "hl": hl_icons, "hl2": hl_icons2, "story": qq_story, "story2": qq_story2}[sys.argv[1]]()
