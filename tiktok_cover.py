"""TikTok のグリッド用の表紙(大きい英文)。

    python3 tiktok_cover.py sample 217 218 219   # 見本を並べて out/tiktok_cover/sample.png
    python3 tiktok_cover.py video 219            # 表紙を先頭に足した TikTok 用の動画 → out/tiktok_cover/q219.mp4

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


def video_path(no):
    for p in (ROOT / "docs" / "videos" / f"q{no}.mp4", ROOT / "out" / "eng_navi" / f"q{no}.mp4"):
        if p.exists():
            return p
    raise FileNotFoundError(no)


def make_video(no):
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"q{no}_cover.png"
    cover(quizzes()[no]).save(png)
    src, dst = video_path(no), OUT / f"q{no}.mp4"
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip() or "30"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", str(COVER_SEC), "-framerate", fps, "-i", str(png),
                    "-i", str(src), "-filter_complex",
                    f"[0:v]scale={W}:{H},setsar=1,format=yuv420p[c];[1:v]scale={W}:{H},setsar=1,format=yuv420p[v];"
                    f"anullsrc=r=44100:cl=stereo,atrim=0:{COVER_SEC}[s];[1:a]aresample=44100[a];"
                    "[c][s][v][a]concat=n=2:v=1:a=1[ov][oa]",
                    "-map", "[ov]", "-map", "[oa]", "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-movflags", "+faststart",
                    str(dst)], check=True)
    return dst


if __name__ == "__main__":
    cmd, nos = sys.argv[1], [int(x) for x in sys.argv[2:]]
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "sample":
        qs = quizzes()
        ims = [cover(qs[n]) for n in nos]
        s = Image.new("RGB", (W * len(ims) + 20 * (len(ims) - 1), H), (40, 40, 40))
        for i, im in enumerate(ims):
            s.paste(im, (i * (W + 20), 0))
        s.resize((s.width // 3, H // 3)).save(OUT / "sample.png")
        print(OUT / "sample.png")
    elif cmd == "video":
        for n in nos:
            print(make_video(n))
