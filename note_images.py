"""note の記事に入れる図解画像(差がつく英文読解の見た目:白い方眼・青・ミント)。

    python3 note_images.py reading_kyohon   # out/note/<key>/ に PNG を書き出す

記事ごとに IMAGES に足す。部品:grid() 背景/head() 見出し(キーワードは青の枠)/card()/svoc() 英文の図解/compare() 前と後/fit() 合う人・合わない人
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from grammar_reel import jp, serif

ROOT = Path(__file__).parent
W = 1280
BLUE, INK, MINT, GREY = (46, 98, 232), (24, 24, 24), (22, 163, 148), (150, 150, 158)
LIGHT = (240, 244, 251)


def grid(h):
    im = Image.new("RGB", (W, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 40):
        d.line([(x, 0), (x, h)], fill=(236, 239, 245))
    for y in range(0, h, 40):
        d.line([(0, y), (W, y)], fill=(236, 239, 245))
    return im, d


def head(d, y, pre, key, post="", size=56):
    """「pre[key]post」を中央に。key は青の選択枠"""
    f = jp(size)
    ws = [d.textlength(t, font=f) for t in (pre, key, post)]
    x = (W - sum(ws) - 24) / 2
    d.text((x, y), pre, font=f, fill=INK)
    x += ws[0] + 6
    d.rectangle([x - 4, y - 2, x + ws[1] + 14, y + size * 1.3], outline=BLUE, width=4)
    for cx, cy in [(x - 4, y - 2), (x + ws[1] + 14, y - 2), (x - 4, y + size * 1.3), (x + ws[1] + 14, y + size * 1.3)]:
        d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 255, 255), outline=BLUE, width=3)
    d.text((x + 5, y), key, font=f, fill=BLUE)
    d.text((x + ws[1] + 18, y), post, font=f, fill=INK)


def card(d, box, fill=(255, 255, 255), line=(220, 224, 232)):
    d.rounded_rectangle(box, 24, fill=fill, outline=line, width=3)


def pill(d, cx, y, text, bg, fg=(255, 255, 255), size=30):
    f = jp(size)
    w = d.textlength(text, font=f) + 36
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + size + 22], 30, fill=bg)
    d.text((cx, y + (size + 22) / 2), text, font=f, fill=fg, anchor="mm")


def svoc(out, lines, labels, wrong, right, ja, title):
    """lines: [[(語, 役割の記号 or None), ...], ...]。'(' ')' は括弧(ミント)。labels: 記号 → 札の文字"""
    im, d = grid(250 + 190 * len(lines) + 150)
    head(d, 50, *title)
    card(d, [60, 170, W - 60, 220 + 190 * len(lines)])
    f = serif(52)
    pos = {}
    y = 250
    for ln in lines:
        x = 110
        for w, role in ln:
            if w in "()":
                d.text((x, y - 6), w, font=serif(64, 500), fill=MINT)
                x += d.textlength(w, font=serif(64, 500)) + 8
                continue
            col = BLUE if w == right else (GREY if w == wrong else INK)
            d.text((x, y), w, font=f, fill=col)
            tw = d.textlength(w, font=f)
            if role:
                pos.setdefault(role, []).append((x, x + tw, y))
            if w == right:
                d.line([(x, y + 70), (x + tw, y + 70)], fill=BLUE, width=5)
            if w == wrong:
                d.line([(x - 4, y + 36), (x + tw + 4, y + 36)], fill=(214, 64, 64), width=5)
                pill(d, max(x + tw / 2, 200), y - 62, "× これじゃない", (214, 64, 64), size=24)
            x += tw + d.textlength(" ", font=f)
        y += 190
    for role, segs in pos.items():  # 役割ごとに、その語の下に札(S は最後の行のカタマリの中央)
        yy = segs[-1][2]
        x0, x1 = min(s[0] for s in segs if s[2] == yy), segs[-1][1]
        pill(d, (x0 + x1) / 2, yy + 86, labels[role], BLUE if role in ("S", "V") else (90, 120, 200), size=28)
    d.text((W / 2, 290 + 190 * len(lines)), ja, font=jp(32, False), fill=INK, anchor="mm")
    im.save(out)


def compare(out, title, left, right, bottom):
    im, d = grid(780)
    head(d, 50, *title)
    for i, (name, items, col, bg) in enumerate([(*left, GREY, (246, 246, 248)), (*right, BLUE, LIGHT)]):
        x0 = 60 + i * 620
        card(d, [x0, 180, x0 + 540, 620], fill=bg, line=col)
        d.text((x0 + 270, 235), name, font=jp(44), fill=col, anchor="mm")
        yy = 310
        for t in items:
            d.ellipse([x0 + 40, yy + 14, x0 + 56, yy + 30], fill=col)
            d.text((x0 + 76, yy), t, font=jp(32, False), fill=INK)
            yy += 92
    d.polygon([(610, 380), (650, 400), (610, 420)], fill=BLUE)
    pill(d, W / 2, 670, bottom, BLUE, size=34)
    im.save(out)


def fit(out, title, good, bad):
    im, d = grid(1600)
    head(d, 50, *title)
    y = 180
    for mark, name, items, col, bg in [("○", "合う人", good, BLUE, LIGHT), ("△", "合わないかも", bad, (200, 120, 40), (253, 246, 238))]:
        h = 90 + 70 * len(items)
        card(d, [60, y, W - 60, y + h], fill=bg, line=col)
        d.text((110, y + 26), f"{mark} {name}", font=jp(40), fill=col)
        yy = y + 96
        for t in items:
            d.text((140, yy), "・" + t, font=jp(32, False), fill=INK)
            yy += 70
        y += h + 36
    im = im.crop((0, 0, W, y + 20))
    im.save(out)


def reading_kyohon(o):
    svoc(o / "1_svoc.png",
         [[("(", None), ("The", "S"), ("way", "S"), ("the", "S"), ("old", "S"), ("man", "S"), ("next", "S"), ("door", "S")],
          [("talks", "S"), ("to", "S"), ("his", "S"), ("plants", "S"), ("every", "S"), ("morning", "S"), (")", None)],
          [("makes", "V"), ("me", "O"), ("smile.", "C")]],
         {"S": "S(ここまで全部が主語)", "V": "V", "O": "O", "C": "C"}, "talks", "makes",
         "となりのおじいさんが毎朝植物に話しかける様子を見ると、つい笑顔になる。", ("本当の", "動詞", "はどれ?"))
    compare(o / "2_before_after.png", ("フィーリング読み → ", "型で読む", ""),
            ("フィーリング読み", ["単語の意味をつなぐだけ", "読める日と読めない日がある", "読めない理由がわからない"]),
            ("型で読む", ["まず動詞を探す", "カタマリのかかり先を見る", "つまずいた場所がわかる"]),
            "あとは単語力の勝負になる")
    fit(o / "3_fit.png", ("この本が", "合う人", "・合わない人"),
        ["単語はわかるのに、英文の意味がつかめない", "話す・聞くは伸びたのに、読む力が伸びない", "日本語の説明をじっくり読むのが好き", "長文を、根拠を持って読めるようになりたい"],
        ["手軽に、すぐ結果がほしい", "細かい説明が苦手(読んでいて眠くなるかも)", "パラパラと拾い読みしたい"])


IMAGES = {"reading_kyohon": reading_kyohon}

if __name__ == "__main__":
    key = sys.argv[1]
    o = ROOT / "out" / "note" / key
    o.mkdir(parents=True, exist_ok=True)
    IMAGES[key](o)
    print(*sorted(o.glob("*.png")), sep="\n")
