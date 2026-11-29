"""本の紹介リール(文字だけ・顔なし・声なし・BGMあり)。差がつく英文読解の見た目(白い方眼・青・ミント)。

    python3 promo_review.py reading_kyohon      # → out/promo_review/<key>.mp4 と cover.png

- 構成は reference/review_style/Dfy7R7xT_n9 にならう:「ここから60秒で」→ ①〜⑥を左の縦線でつなぎ、丸が下りる
- 表紙は assets/books/<key>.png(本人がくれた表紙のスクショ。引用の範囲で使ってよい・2026-11-29 ユーザー)
- 図解は note_images.py の PNG を使い回す(先に `python3 note_images.py <key>`)
- 中身は本人のインタビュー(NOTE.md)から。作った体験は書かない
- 本ごとに BOOKS に足す
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from grammar_reel import jp, serif

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "promo_review"
W, H, FPS = 1080, 1920, 30
BLUE, INK, MINT, GREY, RED = (46, 98, 232), (24, 24, 24), (22, 163, 148), (120, 124, 134), (214, 64, 64)
LIGHT = (240, 244, 251)
RAIL_X = 92

BOOKS = {
    "reading_kyohon": dict(
        bgm="jasmine.mp3", bgm_at=25.0,
        credit="Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)",
        hook=("単語はわかるのに", "英文が読めない", "理由"),
        steps=[
            dict(head=("長い主語で", "動詞", "を見失う"), img="out/note/reading_kyohon/1_svoc.png", sec=6.5),
            dict(head=("フィーリング読みだと", "理由", "がわからない"),
                 lines=["読める日と、読めない日がある", "でも、なぜ読めないのか", "自分でもわからない"], sec=5.0),
            dict(head=("読む「型」をくれた", "1冊", ""), cover=True,
                 under="薬袋善郎『基本文法から学ぶ 英語リーディング教本』", sec=5.5),
            dict(head=("私の", "使い方", ""),
                 lines=["1周目は 約1か月", "4周して、全部で 2〜3か月", "わからない文は AI に", "「リー教の型で解説して」"], sec=6.0),
            dict(head=("正直に言うと", "好き嫌い", "が分かれる"),
                 lines=["日本語の説明が、とても多い", "細かい説明が苦手だと", "眠くなるかも", "合う人には、ぐっと効く"], sec=6.0),
            dict(head=("読めない", "原因", "がわかる"), img="out/note/reading_kyohon/2_before_after.png", sec=6.0),
            dict(head=("使ったあとの", "変化", ""),
                 lines=["評論文なら", "わからない文が ほぼゼロに", "あとは", "単語力の勝負"], big=[1, 3], sec=5.5),
        ],
        cta=("くわしいレビューは", "プロフィールのリンクから", "保存して、あとで見返してね"),
    ),
}


def grid():
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 54):
        d.line([(x, 0), (x, H)], fill=(236, 239, 245), width=2)
    for y in range(0, H, 54):
        d.line([(0, y), (W, y)], fill=(236, 239, 245), width=2)
    return im


def selhead(d, y, pre, key, post, size=72, x0=None):
    """1行目 pre(グレー)/2行目 key(青の選択枠)+post"""
    f1, f2 = jp(size - 22), jp(size)
    x0 = x0 or 150
    if pre:
        d.text((x0, y), pre, font=f1, fill=GREY)
        y += size + 6
    kw = d.textlength(key, font=f2)
    d.rectangle([x0 - 6, y - 4, x0 + kw + 10, y + size * 1.32], outline=BLUE, width=5)
    for cx, cy in [(x0 - 6, y - 4), (x0 + kw + 10, y - 4), (x0 - 6, y + size * 1.32), (x0 + kw + 10, y + size * 1.32)]:
        d.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 255, 255), outline=BLUE, width=4)
    d.text((x0 + 2, y), key, font=f2, fill=BLUE)
    d.text((x0 + kw + 22, y), post, font=f2, fill=INK)
    return y + size * 1.6


def rail(d, n, total, active):
    """左の縦線と ①〜⑥ の丸。active の丸だけ青く大きく"""
    top, bot = 330, 1560
    d.line([(RAIL_X, top), (RAIL_X, bot)], fill=(205, 214, 232), width=6)
    for i in range(total):
        y = top + (bot - top) * i / max(total - 1, 1)
        if i == active:
            d.ellipse([RAIL_X - 34, y - 34, RAIL_X + 34, y + 34], fill=BLUE)
            d.text((RAIL_X, y), str(i + 1), font=jp(36), fill=(255, 255, 255), anchor="mm")
        else:
            d.ellipse([RAIL_X - 14, y - 14, RAIL_X + 14, y + 14], fill=(255, 255, 255), outline=(190, 200, 222), width=5)


def card(d, box, fill=(255, 255, 255), line=(220, 224, 232)):
    d.rounded_rectangle(box, 30, fill=fill, outline=line, width=4)


def paste_fit(im, src, box):
    s = Image.open(src).convert("RGB")
    box = [int(v) for v in box]
    bw, bh = box[2] - box[0], box[3] - box[1]
    r = min(bw / s.width, bh / s.height)
    s = s.resize((int(s.width * r), int(s.height * r)), Image.LANCZOS)
    im.paste(s, (box[0] + (bw - s.width) // 2, box[1] + (bh - s.height) // 2))
    return box[1] + (bh - s.height) // 2 + s.height


def scene_hook(B, key):
    im = grid(); d = ImageDraw.Draw(im)
    pre, k, post = B["hook"]
    d.text((W / 2, 520), pre, font=jp(64), fill=GREY, anchor="mm")
    f = jp(104)
    kw = d.textlength(k, font=f)
    x0 = (W - kw) / 2
    d.rectangle([x0 - 10, 600, x0 + kw + 10, 600 + 150], outline=BLUE, width=6)
    d.text((W / 2, 675), k, font=f, fill=BLUE, anchor="mm")
    d.text((W / 2, 830), post, font=jp(80), fill=INK, anchor="mm")
    cov = ROOT / "assets" / "books" / f"{key}.png"
    paste_fit(im, cov, (340, 960, 740, 1500))
    d.rounded_rectangle([290, 1560, 790, 1660], 50, fill=BLUE)
    d.text((W / 2, 1610), "ここから60秒で", font=jp(48), fill=(255, 255, 255), anchor="mm")
    return im


def scene_step(B, key, i):
    s = B["steps"][i]
    im = grid(); d = ImageDraw.Draw(im)
    rail(d, i, len(B["steps"]), i)
    if s.get("img"):
        ch = 900
    elif s.get("cover"):
        ch = 980
    else:
        ch = 120 + 150 * len(s["lines"])
    y = selhead(d, max(300, (H - (250 + 40 + ch)) / 2 - 60), *s["head"])
    y += 40
    if s.get("img"):
        card(d, [150, y, W - 50, y + 900])
        paste_fit(im, ROOT / s["img"], (170, y + 20, W - 70, y + 880))
    elif s.get("cover"):
        bottom = paste_fit(im, ROOT / "assets" / "books" / f"{key}.png", (260, y, 980, y + 860))
        f = jp(34, False)
        txt = s["under"]
        # 長いときは『 で改行
        parts = [txt[:txt.index("『")], txt[txt.index("『"):]] if "『" in txt else [txt]
        for j, p in enumerate(parts):
            d.text(((W + 100) / 2, bottom + 60 + j * 56), p, font=f, fill=INK, anchor="mm")
    else:
        card(d, [150, y, W - 50, y + ch], fill=LIGHT, line=(205, 214, 232))
        yy = y + 70
        for j, t in enumerate(s["lines"]):
            big = j in s.get("big", [])
            f = jp(60 if big else 56, bold=big)
            d.text((200, yy), t, font=f, fill=BLUE if big else INK)
            yy += 150
    return im


def scene_cta(B, key):
    im = grid(); d = ImageDraw.Draw(im)
    a, b, c = B["cta"]
    paste_fit(im, ROOT / "assets" / "books" / f"{key}.png", (380, 360, 700, 820))
    d.text((W / 2, 960), a, font=jp(56), fill=INK, anchor="mm")
    f = jp(60)
    bw = d.textlength(b, font=f) + 80
    d.rounded_rectangle([(W - bw) / 2, 1040, (W + bw) / 2, 1160], 60, fill=BLUE)
    d.text((W / 2, 1100), b, font=f, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1290), c, font=jp(44, False), fill=GREY, anchor="mm")
    return im


def frames(img, sec, first=False):
    """ぼかしからふわっと出る → 静止 → ぼけて上へ消える"""
    n = int(sec * FPS)
    white = Image.new("RGB", (W, H), (255, 255, 255))
    for k in range(n):
        t = k / FPS
        if t < 0.4 and not first:
            p = t / 0.4
            f = img.filter(ImageFilter.GaussianBlur(14 * (1 - p)))
            yield Image.blend(white, f, p)
        elif t > sec - 0.35:
            p = (t - (sec - 0.35)) / 0.35
            f = img.filter(ImageFilter.GaussianBlur(14 * p))
            g = white.copy(); g.paste(f, (0, -int(80 * p))); f = g  # 上へ消える(下は白で埋める)
            yield Image.blend(f, white, p)
        else:
            yield img


def build(key):
    B = BOOKS[key]
    OUT.mkdir(parents=True, exist_ok=True)
    scenes = [(scene_hook(B, key), 3.2)] + [(scene_step(B, key, i), s["sec"]) for i, s in enumerate(B["steps"])] + [(scene_cta(B, key), 4.0)]
    scenes[0][0].save(OUT / f"{key}_cover.png")
    total = sum(s for _, s in scenes)
    out = OUT / f"{key}.mp4"
    bgm = ROOT / "assets" / "bgm" / B["bgm"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", str(B["bgm_at"]), "-t", f"{total:.2f}", "-i", str(bgm),
           "-filter_complex", f"[1:a]volume=0.55,afade=t=in:d=0.6,afade=t=out:st={total - 1.2:.2f}:d=1.2,alimiter=limit=0.9[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
           "-shortest", "-movflags", "+faststart", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, (img, sec) in enumerate(scenes):
        for fr in frames(img, sec, first=(i == 0)):
            p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    build(sys.argv[1])
