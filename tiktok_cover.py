"""TikTok のグリッド用の表紙(大きい英文)。

    python3 tiktok_cover.py sample 217 218 219   # 見本を並べて out/tiktok_cover/sample.png
    python3 tiktok_cover.py video 219            # 表紙を先頭に足した TikTok 用の動画 → out/tiktok_cover/q219.mp4

eng_navi は今のままでよい(2026-12-16 ユーザー)。差がつく・耳トレは make で作る。
TikTok のグリッドは縦長の真ん中(約3:4)だけ見えるので、英文は真ん中に大きく置く。
Buffer は画像の表紙を渡せない(thumbnailOffset=何ミリ秒目のコマ だけ)ので、動画の先頭に表紙のコマを短く足し、offset=0 にする。
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import render

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "tiktok_cover"
W, H = 1080, 1920
LABEL = {"green": "英検2級でよく出る", "pink": "これ、読める?", "blue": "TOEICでよく出る"}
COVER_SEC = 0.25


def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def cover(q):
    th = render.THEMES[render.theme_name(q["no"])]
    name = render.theme_name(q["no"])
    im = Image.new("RGB", (W, H), th["bg"])
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 70, H], fill=th["bar"])
    text = q.get("text", "").replace("\\n", " ").replace("\n", " ") if "text" in q else q["question"].replace("( )", "(　　)")
    # 3:4 の見える範囲(上下 240px を除く)に収まる一番大きい字
    for size in range(120, 60, -4):
        f = render.font("EBGaramond.ttf", size, 500)
        lines = wrap(d, text, f, W - 70 - 150)
        lh = int(size * 1.35)
        if len(lines) * lh <= 860:
            break
    fl = render.font("NotoSansJP.ttf", 64, 700)
    fn = render.font("CrimsonText-Italic.ttf", 90)
    block = 110 + 60 + len(lines) * lh
    y = (H - block) // 2
    d.text((145, y), f"{q['no']}", font=fn, fill=th["accent"])
    d.text((145 + d.textlength(str(q['no']), font=fn) + 30, y + 18), LABEL[name], font=fl, fill=th["accent"])
    y += 170
    for ln in lines:
        d.text((145, y), ln, font=f, fill=th["ink"])
        y += lh
    return im


def quizzes():
    return {q["no"]: q for q in json.loads((ROOT / "quizzes.json").read_text())}


# ---- 差がつく(seidoku)・耳トレ(mimitore):白い方眼+アカウントの色。英文を白いカードに大きく ----
ACC_COLOR = {"blue": (46, 98, 232), "green": (30, 150, 90), "orange": (226, 116, 28)}
DOCS = {"seidoku": ("seidoku", "seidoku_{:03d}.mp4"), "mimitore": ("mimitore", "listening_{:03d}.mp4")}


def grid_bg():
    im = Image.new("RGB", (W, H), (247, 247, 245))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 72):
        d.line([(x, 0), (x, H)], fill=(230, 230, 228), width=2)
    for y in range(0, H, 72):
        d.line([(0, y), (W, y)], fill=(230, 230, 228), width=2)
    return im


def info(acc, no):
    """(上の小さい見出し, 大きい問いかけ, 英文, 色)"""
    if acc == "seidoku":
        import seidoku_lessons as s
        L = next(x for x in s.LESSONS if x["no"] == no)
        return "この英文、", "訳せる?", L["en"], ACC_COLOR["blue"]
    import listening_reel as r
    q = r.QS[no]
    en = q["dialog"][0][2] if q.get("type") == "dialog" else q["q"][1]  # 会話は最初のひとこと(設問は似たものが多い)
    return q.get("part", "リスニング"), "聞き取れる?", en, ACC_COLOR[q.get("color") or "blue"]


def jpf(size):
    f = render.font("NotoSansJP.ttf", size)
    f.set_variation_by_axes([800])
    return f


def serif(size):
    f = render.font("SourceSerif4.ttf", size)
    try:
        f.set_variation_by_axes([600])
    except Exception:
        pass
    return f


def cover_acc(acc, no):
    sub, big, en, col = info(acc, no)
    im = grid_bg()
    d = ImageDraw.Draw(im)
    d.line([(96, 0), (96, H)], fill=col, width=8)
    cx0, cw = 150, W - 150 - 70           # カード
    pad = 56
    for size in range(96, 50, -4):         # 3:4 の見える範囲(上下約240px を除く)に収まる一番大きい字
        f = serif(size)
        lines = wrap(d, en, f, cw - pad * 2)
        lh = int(size * 1.45)
        card_h = len(lines) * lh + pad * 2
        if 190 + 60 + card_h <= 1380:
            break
    fs, fb = jpf(52), jpf(96)
    total = 70 + 130 + 60 + card_h
    y = (H - total) // 2
    tw = d.textlength(sub, font=fs)
    d.text(((W + 96 - tw) // 2, y), sub, font=fs, fill=(125, 125, 125))
    y += 80
    bw = d.textlength(big, font=fb)
    bx = (W + 96 - bw) // 2
    d.text((bx, y), big, font=fb, fill=(24, 24, 24))
    bb = d.textbbox((bx, y), big, font=fb)
    d.rectangle([bb[0] - 18, bb[1] - 16, bb[2] + 18, bb[3] + 16], outline=col, width=5)
    for px, py in [(bb[0] - 18, bb[1] - 16), (bb[2] + 18, bb[1] - 16), (bb[0] - 18, bb[3] + 16), (bb[2] + 18, bb[3] + 16)]:
        d.rectangle([px - 9, py - 9, px + 9, py + 9], fill="white", outline=col, width=4)
    y = bb[3] + 16 + 70
    d.rounded_rectangle([cx0 + 6, y + 8, cx0 + cw + 6, y + card_h + 8], 28, fill=(225, 225, 222))
    d.rounded_rectangle([cx0, y, cx0 + cw, y + card_h], 28, fill="white")
    ty = y + pad
    for ln in lines:
        d.text((cx0 + pad, ty), ln, font=f, fill=(24, 24, 24))
        ty += lh
    return im


def docs_video(acc, no):
    folder, name = DOCS[acc]
    return ROOT / "docs" / folder / name.format(no)


def tiktok_video(acc, no):
    """TikTok 用(表紙つき)の置き場。投稿したら消す(tiktok_*.py)"""
    return ROOT / "docs" / "tiktok" / f"{acc}_{no:03d}.mp4"


def prepend(png, src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip() or "30"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", str(COVER_SEC), "-framerate", fps, "-i", str(png),
                    "-i", str(src), "-filter_complex",
                    f"[0:v]scale={W}:{H},setsar=1,format=yuv420p[c];[1:v]scale={W}:{H},setsar=1,format=yuv420p[v];"
                    f"anullsrc=r=44100:cl=stereo,atrim=0:{COVER_SEC}[s];[1:a]aresample=44100[a];"
                    "[c][s][v][a]concat=n=2:v=1:a=1[ov][oa]",
                    "-map", "[ov]", "-map", "[oa]", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)], check=True)
    return dst


def make_acc(acc, no):
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"{acc}_{no:03d}_cover.png"
    cover_acc(acc, no).save(png)
    return prepend(png, docs_video(acc, no), tiktok_video(acc, no))


def video_path(no):
    for p in (ROOT / "docs" / "videos" / f"q{no}.mp4", ROOT / "out" / "eng_navi" / f"q{no}.mp4"):
        if p.exists():
            return p
    raise FileNotFoundError(no)


def make_video(no):
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"q{no}_cover.png"
    cover(quizzes()[no]).save(png)
    return prepend(png, video_path(no), OUT / f"q{no}.mp4")


def sheet(ims, path):
    s = Image.new("RGB", (W * len(ims) + 20 * (len(ims) - 1), H), (40, 40, 40))
    for i, im in enumerate(ims):
        s.paste(im, (i * (W + 20), 0))
    s.resize((s.width // 3, H // 3)).save(path)
    print(path)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "sample":            # eng_navi(今は使っていない)
        qs = quizzes()
        sheet([cover(qs[int(n)]) for n in args], OUT / "sample.png")
    elif cmd == "video":
        for n in args:
            print(make_video(int(n)))
    elif cmd == "sample-acc":      # tiktok_cover.py sample-acc seidoku:53 mimitore:52 ...
        sheet([cover_acc(a.split(":")[0], int(a.split(":")[1])) for a in args], OUT / "sample_acc.png")
    elif cmd == "make":            # tiktok_cover.py make seidoku 53 78  → docs/tiktok/ に表紙つきの動画
        acc, a = args[0], int(args[1])
        b = int(args[2]) if len(args) > 2 else a
        for n in range(a, b + 1):
            if docs_video(acc, n).exists():
                print(make_acc(acc, n))
            else:
                print(f"なし: {docs_video(acc, n)}")
