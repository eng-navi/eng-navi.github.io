"""本の紹介リール(スピークの紹介リール promo_speak.py と同じ作り)— 声つき・英文の読み上げ・最初の約2秒で音ハメのフック。

    python3 promo_book.py reading_kyohon      # → out/promo/book_<key>.mp4(+読みチェック)

- 日本語=Otani(1.6倍)、英文=Liam(seidoku と同じ)。字幕はひとことずつポン、*語* は青
- フック:曲の盛り上がり(drop)に合わせて大きな一言がドンと出る(BGM を drop-0.3 秒から始め、0.3 秒で出す)
- 表紙は assets/books/<key>.png(本人のスクショ。引用の範囲で使ってよい)
- 中身は本人のインタビュー(NOTE.md)から。作った体験は書かない。本ごとに BOOKS に足す
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import promo_speak as ps  # gr.JA_TEMPO=1.6・seidoku の声もここで読み込まれる
from promo_speak import gr, sr, pop, rise, text_lay, subtitle, pr_tag, sfx_track, bg, TH

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "promo"
W, H, FPS, SR_ = 1080, 1920, 30, 44100
T = TH["white"]
BLUE, RED, MINT, GREY, INK = (46, 98, 232), (222, 76, 64), (22, 163, 148), (130, 134, 144), (24, 24, 24)
gr.YOMI.update({"リー教": "りーきょう", "4周": "よんしゅう", "評論文": "ひょうろんぶん", "2〜3か月": "にさんかげつ"})

BOOKS = {
    "reading_kyohon": dict(
        lines=["The way the old man next door", "talks to his plants every morning", "makes me smile."],
        en="The way the old man next door talks to his plants every morning makes me smile.",
        ja_tr="となりのおじいさんが毎朝植物に話しかける様子を見ると、つい笑顔になる。",
        script=[
            ("hook", [("ja", "単語はわかるのに、*英文が読めない*?")]),
            ("read", [("ja", "この英文、読めますか?"), ("m", None)]),
            ("verb", [("ja", "*トークス*は、動詞じゃありません。本当の動詞は、*メイクス*。ここまで全部が、長い主語です。")]),
            ("cause", [("ja", "フィーリングで読むと、*動詞を見失う*。しかも、なぜ読めないのか、*自分でわからない*。")]),
            ("book", [("ja", "その*読む型*をくれたのが、この一冊。基本文法から学ぶ、*英語リーディング教本*。")]),
            ("use", [("ja", "私は*4周*して、全部で2〜3か月。わからない文は、AIに、*リー教の型*で解説して、と聞いています。")]),
            ("bad", [("ja", "正直、*好き嫌い*は分かれます。日本語の説明が、とても多い。細かいのが苦手だと、*眠くなる*かも。")]),
            ("after", [("ja", "でも、合う人には、ぐっと効きます。評論文なら、読めない文は、*ほぼゼロ*に。あとは、*単語力*の勝負です。")]),
            ("cta", [("ja", "くわしいレビューは、プロフィールの*ハイライト*、*英文が読める本*、にまとめています。")]),
        ],
    ),
}


def cover(key, w):
    im = Image.open(ROOT / "assets" / "books" / f"{key}.png").convert("RGB")
    im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
    lay = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", (im.width, im.height), (0, 0, 0, 90))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (40, 44))
    lay.paste(im, (30, 30))
    return lay


def sentence(B, t, marks):
    """英文のカード。marks:{"strike":秒, "bracket":秒, "verb":秒}(その秒から出る)"""
    f = gr.serif(54)
    lay = Image.new("RGBA", (960, 560), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.rounded_rectangle([0, 0, 959, 559], 34, fill=(255, 255, 255, 255), outline=(220, 224, 232, 255), width=4)
    xs = {}
    y = 70
    for i, ln in enumerate(B["lines"]):
        x = 80
        for w in ln.split(" "):
            col = INK
            if w == "talks" and t >= marks.get("strike", 99): col = (170, 170, 176)
            if w == "makes" and t >= marks.get("verb", 99): col = BLUE
            g.text((x, y), w, font=f, fill=col + (255,))
            tw = f.getlength(w); xs[(i, w)] = (x, x + tw, y)
            x += tw + f.getlength(" ")
        y += 160
    if t >= marks.get("strike", 99):
        x0, x1, yy = xs[(1, "talks")]; k = min(1, (t - marks["strike"]) / 0.2)
        g.line([(x0 - 4, yy + 40), (x0 - 4 + (x1 - x0 + 8) * k, yy + 40)], fill=RED + (255,), width=7)
    if t >= marks.get("bracket", 99):
        fb = gr.serif(76, 500)
        x0, _, y0 = xs[(0, "The")]; _, x1, y1 = xs[(1, "morning")]
        g.text((x0 - 40, y0 - 8), "(", font=fb, fill=MINT + (255,)); g.text((x1 + 6, y1 - 8), ")", font=fb, fill=MINT + (255,))
        g.rounded_rectangle([340, y1 + 82, 620, y1 + 128], 23, fill=BLUE + (255,))
        g.text((480, y1 + 105), "S(長い主語)", font=gr.jp(28), fill=(255, 255, 255, 255), anchor="mm")
    if t >= marks.get("verb", 99):
        x0, x1, yy = xs[(2, "makes")]
        g.line([(x0, yy + 76), (x1, yy + 76)], fill=BLUE + (255,), width=6)
        g.ellipse([(x0 + x1) / 2 - 26, yy + 90, (x0 + x1) / 2 + 26, yy + 142], fill=BLUE + (255,))
        g.text(((x0 + x1) / 2, yy + 116), "V", font=gr.jp(30), fill=(255, 255, 255, 255), anchor="mm")
    return lay


def tag(b, n, text):
    """左上の「01 〜」札(seidoku の雰囲気)"""
    g = ImageDraw.Draw(b)
    g.rounded_rectangle([60, 200, 60 + 90 + gr.jp(40).getlength(text) + 40, 270], 14, fill=BLUE)
    g.text((80, 235), f"{n:02d}", font=gr.font("Anton-Regular.ttf", 44), fill=(255, 255, 255), anchor="lm")
    g.text((160, 235), text, font=gr.jp(40), fill=(255, 255, 255), anchor="lm")


# ---------- 場面(b に描く。t は場面の中の秒、S は場面の情報) ----------
def s_hook(b, t, S):
    pop(b, text_lay("単語はわかるのに", gr.jp(96), INK), W / 2, 640, t, -0.05, shake=10)
    pop(b, text_lay("英文が読めない?", gr.jp(132), RED), W / 2, 820, t, 0.3, angle=-2, shake=18)  # 0.3 秒=曲の盛り上がり
    rise(b, S["cov"](360), W / 2, 1260, t, 0.55)


def s_read(b, t, S):
    tag(b, 1, "この英文、読める?")
    rise(b, sentence(S["B"], t, {}), W / 2, 900, t, 0.0)


def s_verb(b, t, S):
    tag(b, 2, "本当の動詞は?")
    m = S["marks"]
    b.alpha_composite(sentence(S["B"], t, m), (60, 620))
    if t >= m["strike"]:
        pop(b, text_lay("× これじゃない", gr.jp(44), RED), 300, 560, t, m["strike"])
    if t >= m["verb"]:
        pop(b, text_lay("これが動詞!", gr.jp(52), BLUE), 300, 1290, t, m["verb"])


def s_cause(b, t, S):
    tag(b, 3, "フィーリング読みだと")
    pop(b, text_lay("動詞を見失う", gr.jp(100), RED), W / 2, 760, t, 0.1, shake=10)
    pop(b, text_lay("なぜ読めないか", gr.jp(84), INK), W / 2, 1000, t, S["at"][0])
    pop(b, text_lay("自分でわからない", gr.jp(84), INK), W / 2, 1120, t, S["at"][0] + 0.15)


def s_book(b, t, S):
    tag(b, 4, "読む「型」をくれた1冊")
    rise(b, S["cov"](560), W / 2, 960, t, 0.05)


def s_use(b, t, S):
    tag(b, 5, "私の使い方")
    n = 1 + int(3 * gr.ease(min(1, max(0, (t - 0.2) / 0.8))))
    pop(b, text_lay(f"{n}", gr.font("Anton-Regular.ttf", 280), BLUE), 330, 720, t, 0.1)
    pop(b, text_lay("周", gr.jp(110), INK), 500, 760, t, 0.2)
    pop(b, text_lay("2〜3か月", gr.jp(80), INK), 800, 740, t, 0.5)
    pop(b, text_lay("わからない文は AI に", gr.jp(60), INK), W / 2, 1060, t, S["at"][0])
    pop(b, text_lay("「リー教の型で解説して」", gr.jp(64), BLUE), W / 2, 1170, t, S["at"][0] + 0.2)


def s_bad(b, t, S):
    tag(b, 6, "正直に言うと")
    pop(b, text_lay("好き嫌いが分かれる", gr.jp(92), INK), W / 2, 640, t, 0.05, shake=8)
    for i, (txt, d) in enumerate([("△ 日本語の説明が、とても多い", S["at"][0]), ("△ 細かいのが苦手だと、眠くなるかも", S["at"][1])]):
        if t >= d:
            lay = Image.new("RGBA", (940, 130), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
            g.rounded_rectangle([0, 0, 939, 129], 26, fill=(253, 246, 238, 255), outline=(200, 120, 40, 255), width=4)
            g.text((40, 65), txt, font=gr.jp(46, bold=False), fill=INK + (255,), anchor="lm")
            rise(b, lay, W / 2, 900 + i * 180, t, d)


def s_after(b, t, S):
    tag(b, 7, "使ったあとの変化")
    pop(b, text_lay("評論文なら", gr.jp(70), INK), W / 2, 640, t, S["at"][0] - 0.2)
    pop(b, text_lay("読めない文は ほぼゼロ", gr.jp(88), BLUE), W / 2, 780, t, S["at"][0], shake=10)
    pop(b, text_lay("あとは", gr.jp(70), INK), W / 2, 1000, t, S["at"][1] - 0.15)
    pop(b, text_lay("単語力の勝負", gr.jp(120), RED), W / 2, 1150, t, S["at"][1], angle=-2, shake=14)


HL = "英文が読める本"  # 各アカウントのハイライトの名前(2026-11-30 ユーザー)
ACCOUNT = "seidoku.lab"


def hl_badge(b):
    """本の場面から最後まで、右上に小さく「ハイライト〜にまとめています」(しょっちゅう案内する)"""
    g = ImageDraw.Draw(b); f = gr.jp(30); txt = f"ハイライト「{HL}」にまとめています"
    w = f.getlength(txt) + 50
    g.rounded_rectangle([W - 60 - w, 1470, W - 60, 1530], 30, fill=(255, 255, 255), outline=BLUE, width=3)
    g.text((W - 60 - w / 2, 1500), txt, font=f, fill=BLUE, anchor="mm")


def s_cta(b, t, S):
    pop(b, text_lay("くわしいレビューは", gr.jp(62), INK), W / 2, 380, t, 0.0)
    pop(b, text_lay(f"ハイライト「{HL}」へ", gr.jp(66), BLUE), W / 2, 480, t, 0.2, shake=8)
    cov = Image.open(ROOT / "assets" / "books" / f"{S['key']}.png").convert("RGB")
    cov = cov.crop((0, 0, cov.width, cov.width))  # 表紙の上の正方形(ハイライトの丸に入れる)
    lay, (hx, hy) = ps.profile_mock(T, max(0, min(1, (t - 0.9) / 0.6)), 0, label=HL, cover_img=cov, account=ACCOUNT)
    rise(b, lay, W / 2, 1000, t, 0.3)
    if t > 1.6:  # 指でタップ(スピークの紹介リールと同じ)
        g = ImageDraw.Draw(b)
        ox, oy = W / 2 - 450 + hx, 1000 - 380 + hy
        bob = 18 * math.sin((t - 1.6) * 8)
        fx, fy = ox + 125, oy + 20 + bob  # 指は丸の右に(ハイライトの名前を隠さない)
        g.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=(255, 220, 190), outline=(60, 60, 60), width=5)
        g.rounded_rectangle([fx - 22, fy + 20, fx + 22, fy + 150], 20, fill=(255, 220, 190), outline=(60, 60, 60), width=5)
        if (t - 1.6) % 0.8 < 0.25:
            r = 60 + 200 * ((t - 1.6) % 0.8)
            g.ellipse([ox - r, oy - r, ox + r, oy + r], outline=(222, 60, 48), width=6)
    pop(b, text_lay("プロフィールのいちばん左の丸をタップ", gr.jp(44, bold=False), INK), W / 2, 1450, t, 1.2)


FN = dict(hook=s_hook, read=s_read, verb=s_verb, cause=s_cause, book=s_book, use=s_use, bad=s_bad, after=s_after, cta=s_cta)


def at_words(say, d, words):
    """台本の中の語が読まれる秒(字数の比で)"""
    plain = say.replace("*", "")
    return [0.12 + d * plain.index(w) / len(plain) for w in words]


def build(key):
    B = BOOKS[key]
    scenes, sfx, acc = [], [], 0.0
    for name, clips in B["script"]:
        st = acc
        seq, subs, x = [], [], 0.12
        for kind, text in clips:
            text = B["en"] if text is None else text
            d = sr.dur(kind, text)
            seq.append((st + x, kind, text))
            if kind == "ja":
                subs.append((x, text, d))
            x += d + (0.35 if kind != "ja" else 0.15)
        D = x + 0.1
        S = dict(key=key, B=B, cov=lambda w, key=key: cover(key, w), at=[0.6, 1.4])
        ja = [c for c in clips if c[0] == "ja"][0][1]
        dj = sr.dur("ja", ja)
        if name == "verb":
            a = at_words(ja, dj, ["トークス", "メイクス", "ここまで"])
            S["marks"] = dict(strike=a[0] + 0.2, verb=a[1] + 0.2, bracket=a[2] + 0.2)
            sfx += [("stamp", st + a[0] + 0.2), ("ding", st + a[1] + 0.2), ("pop", st + a[2] + 0.2)]
        elif name == "cause": S["at"] = at_words(ja, dj, ["しかも"])
        elif name == "use": S["at"] = at_words(ja, dj, ["わからない"]); sfx += [("tick", st + 0.2 + i * 0.25) for i in range(4)]
        elif name == "bad": S["at"] = at_words(ja, dj, ["日本語", "細かい"]); sfx += [("pop", st + v) for v in S["at"]]
        elif name == "after": S["at"] = at_words(ja, dj, ["読めない", "単語力"]); sfx += [("ding", st + S["at"][0]), ("stamp", st + S["at"][1])]
        if name == "hook":
            D = max(D, 2.2); sfx += [("whoosh", st), ("pop", st + 0.0), ("stamp", st + 0.3)]
        elif name == "cta":
            D = max(D, 4.6); sfx += [("whoosh", st), ("pop", st + 0.2), ("ding", st + 1.6)]
        else:
            sfx.append(("whoosh", st))
        scenes.append(dict(st=st, D=D, fn=FN[name], S=S, subs=subs, seq=seq, name=name))
        acc += D
    return scenes, sfx, acc


def render(key, account=None):
    global ACCOUNT
    ACCOUNT = account or ACCOUNT
    scenes, sfx, total = build(key)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"book_{key}_{ACCOUNT.replace('.', '_')}{'_draft' if gr.DRAFT else ''}.mp4"
    wav = OUT / f"_sfx_book_{key}.wav"
    import wave
    y = (np.clip(sfx_track(sfx, total), -1, 1) * 32767).astype(np.int16)
    with wave.open(str(wav), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_); w.writeframes(y.tobytes())
    clips = []
    for sc in scenes:
        for t0, kind, text in sc["seq"]:
            mp3, _ = gr.tts(kind, text); clips.append((t0, mp3))
    tr = gr.TRACKS[1]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-i", str(wav),
           "-ss", f"{max(0, tr['drop'] - 0.3):.2f}", "-i", str(ROOT / "assets" / "bgm" / tr["file"])]
    fc = f"[2:a]volume=0.10,afade=t=out:st={total - 1}:d=1[m];"; mix = "[1:a][m]"
    for i, (t0, mp3) in enumerate(clips):
        cmd += ["-i", str(mp3)]
        fc += f"[{3 + i}:a]loudnorm=I=-16:TP=-2:LRA=7,aresample=44100,adelay={int(t0 * 1000)}:all=1[v{i}];"; mix += f"[v{i}]"
    fc += f"{mix}amix=inputs={2 + len(clips)}:normalize=0,alimiter=limit=0.92[a]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", f"{total}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "19", "-c:a", "aac", "-b:a", "160k", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    base = bg("white")
    for fi in range(int(total * FPS)):
        tg = fi / FPS
        sc = [s for s in scenes if s["st"] <= tg][-1]
        t, D = tg - sc["st"], sc["D"]
        fr = base.copy()
        ko = max(0.0, (t - (D - 0.22)) / 0.22)
        if ko > 0:  # 切り替え:ぼけて上へ
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sc["fn"](lay, t, sc["S"])
            k = gr.ease(ko); lay = lay.filter(ImageFilter.GaussianBlur(10 * k)); lay.putalpha(lay.split()[3].point(lambda v: int(v * (1 - k))))
            fr.alpha_composite(lay.crop((0, int(60 * k), W, H)), (0, 0))
        else:
            sc["fn"](fr, t, sc["S"])
            if sc["name"] in ("book", "use", "bad", "after"):
                hl_badge(fr)
            subtitle(fr, T, t, sc["subs"], y=1620)
        pr_tag(fr, T)
        if fi == int(0.9 * FPS):
            fr.convert("RGB").save(out.with_name(out.stem + "_cover.png"))
        fr.convert("RGB").save(p.stdin, "JPEG", quality=92)
    p.stdin.close(); p.wait(); wav.unlink()
    out.with_suffix(".voice.json").write_text(json.dumps(gr.MANIFEST, ensure_ascii=False, indent=1)); gr.MANIFEST.clear()
    print(out, f"{total:.1f}s")
    return out


if __name__ == "__main__":
    # アカウントごとにプロフィールの見本の名前を変えて書き出す:promo_book.py reading_kyohon seidoku.lab yasashii.dokkai …
    for acc in (sys.argv[2:] or [ACCOUNT]):
        out = render(sys.argv[1], acc)
        r = subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                           capture_output=True, text=True).stdout.strip()
        print(r)
