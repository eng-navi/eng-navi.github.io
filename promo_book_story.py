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


IDEAS = {"A": idea_A, "B": idea_B, "C": idea_C}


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
