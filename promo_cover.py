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


if __name__ == "__main__":
    {"qq": qq}[sys.argv[1]]()
