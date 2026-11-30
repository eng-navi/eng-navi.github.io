"""商材紹介リール(PROMO.md の型①体験談)— スピーク。白い方眼 / 青コラージュの2種類 × リール用 / ストーリー用。

    python3 promo_speak.py            # → out/promo/speak_{white,blue}_{reel,story}.mp4

最初の1〜2秒:1コマ目から文字が出ている+ドンと出る動き+効果音。600分のカウントアップ、変化3つはチェック音つきでポンと出す。
最後(リール):プロフィール画面の見本で、ハイライト「180円おためし」を丸と指でさす。ストーリー:下のリンクスタンプの空きを矢印でさす。
画面の画像は note の体験記の自分のスクショ(assets/promo/speak/)。お得情報は recommend.js の SALES(確認日つき)。
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import grammar_reel as gr
gr.JA_TEMPO = 1.6  # 紹介リールは少し速く(2026-11-29 ユーザー:離脱されるので)。解説系は 1.45 のまま
_BLUE_BG = gr.background  # seidoku_reel を読み込むと背景が白い方眼に上書きされるので、先に取っておく
import seidoku_reel as sr  # 声(Otani・日本語1.45倍)と tts・selbox

ROOT = Path(__file__).parent
A = ROOT / "assets" / "promo" / "speak"
OUT = ROOT / "out" / "promo"
W, H, FPS = 1080, 1920, 30
SR_ = 44100

TH = {
    "white": dict(ink=(24, 24, 24), sub=(24, 24, 24), acc=(46, 98, 232), acc2=(46, 98, 232), card=(255, 255, 255), pale=(232, 239, 255),
                  red=(222, 76, 64), emph=(46, 98, 232)),
    "blue": dict(ink=(255, 255, 255), sub=(255, 255, 255), acc=(124, 252, 90), acc2=(236, 230, 214), card=(255, 255, 255), pale=(236, 230, 214),
                 red=(255, 92, 72), emph=(124, 252, 90)),
}


def bg(theme):
    if theme == "white":
        im = Image.new("RGB", (W, H), (247, 247, 245)); d = ImageDraw.Draw(im)
        for x in range(0, W, 72): d.line([(x, 0), (x, H)], fill=(230, 230, 228), width=2)
        for y in range(0, H, 72): d.line([(0, y), (W, y)], fill=(230, 230, 228), width=2)
        return im.convert("RGBA")
    return _BLUE_BG("blue").convert("RGBA")


def pop(base, lay, cx, cy, t, d=0.0, dur=0.28, angle=0, shake=0):
    """ドンと出る(大きめ → 戻る)+ぼかし"""
    if t < d: return
    k = (t - d) / dur
    s = 1.0 if k >= 1 else (1.35 - 0.35 * gr.back(k))
    if k < 1: lay = lay.filter(ImageFilter.GaussianBlur(max(0, (1 - k) * 6)))
    dx = shake * math.sin((t - d) * 60) * max(0, 1 - (t - d) / 0.25)
    gr.paste_rot(base, lay, cx + dx, cy, angle, alpha=min(1, 0.4 + k), scale=s)


def text_lay(s, f, fill, stroke=0, sf=(0, 0, 0)):
    w = int(f.getlength(s)) + 40 + stroke * 2; h = int(f.size * 1.5)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((w / 2, h / 2), s, font=f, fill=fill + (255,), anchor="mm", stroke_width=stroke, stroke_fill=sf + (255,))
    return lay


def phone(img, w=520, r=46):
    """スマホの枠に入れたスクショ"""
    im = Image.open(A / img).convert("RGB")
    h = int(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    lay = Image.new("RGBA", (w + 36, h + 36), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.rounded_rectangle([0, 0, w + 35, h + 35], r + 14, fill=(20, 20, 24, 255))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    lay.paste(im, (18, 18), m)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: v // 3))
    out = Image.new("RGBA", (lay.width + 60, lay.height + 60), (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (40, 50)); out.alpha_composite(lay, (30, 30))
    return out


def rise(base, lay, cx, cy, t, d=0.0, dur=0.4):
    if t < d: return
    k = gr.ease((t - d) / dur)
    if k < 1: lay = lay.filter(ImageFilter.GaussianBlur((1 - k) * 8)); lay.putalpha(lay.split()[3].point(lambda v: int(v * k)))
    base.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2 + (1 - k) * 160)))


def pr_tag(base, T):
    g = ImageDraw.Draw(base)
    g.rounded_rectangle([W - 150, 120, W - 50, 170], 12, fill=(150, 150, 150, 230))
    g.text((W - 100, 145), "PR", font=gr.jp(30), fill=(255, 255, 255), anchor="mm")


def subtitle(base, T, t, items, y=1620):
    """ひとことずつポンと出る字幕。*語* は強調色"""
    import re
    ph = []
    for st, text, d in items:
        ps = [x for x in re.split(r"(?<=[、。?])", text) if x.strip()]
        n = sum(len(x.replace("*", "")) for x in ps); acc = st
        for x in ps: ph.append((acc, x)); acc += d * len(x.replace("*", "")) / n
    cur = [p for p in ph if p[0] <= t]
    if not cur: return
    t0, s = cur[-1]; s = s.rstrip("、。")
    f = gr.jp(56)
    segs = [(x, i % 2 == 1) for i, x in enumerate(s.split("*")) if x]
    w = int(sum(f.getlength(a) for a, _ in segs)) + 60
    lay = Image.new("RGBA", (w, 100), (0, 0, 0, 0)); g = ImageDraw.Draw(lay); x = 30
    blue = T is TH["blue"]
    for a, em in segs:
        g.text((x, 12), a, font=f, fill=(T["emph"] if em else T["sub"]) + (255,), stroke_width=4 if blue else 0, stroke_fill=(20, 30, 120, 255))
        x += f.getlength(a)
    k = gr.back(min(1, (t - t0) / 0.22))
    gr.paste_rot(base, lay, W / 2, y, 0, scale=0.85 + 0.15 * k)


# ---------- 場面 ----------
def s_hook(b, T, t, D):
    f = gr.jp(104)
    pop(b, text_lay("英語、知ってるのに", f, T["ink"]), W / 2, 700, t, -0.05, shake=14)
    pop(b, text_lay("口から出ない?", gr.jp(140), T["acc"] if T is TH["blue"] else T["red"]), W / 2, 880, t, 0.25, angle=-2, shake=18)
    # 吹き出し「……」
    g = ImageDraw.Draw(b)
    if t > 0.5:
        k = gr.back(min(1, (t - 0.5) / 0.3)); r = 90 * k
        g.ellipse([W / 2 - r * 1.6, 1150 - r, W / 2 + r * 1.6, 1150 + r], fill=T["card"])
        g.polygon([(W / 2 - 40 * k, 1150 + r * 0.8), (W / 2 - 90 * k, 1150 + r * 1.5), (W / 2 + 10 * k, 1150 + r * 0.9)], fill=T["card"])
        for i in range(3):
            if t > 0.6 + i * 0.12: g.ellipse([W / 2 - 70 + i * 60 - 12, 1138, W / 2 - 70 + i * 60 + 12, 1162], fill=(150, 150, 150))


def s_count(b, T, t, D):
    rise(b, phone("profile.png", 470), 740, 1000, t, 0.1)
    n = int(603 * gr.ease(min(1, max(0, (t - 0.3) / 1.4))))
    pop(b, text_lay(f"{n}", gr.font("Anton-Regular.ttf", 230), T["acc"] if T is TH["blue"] else T["acc"]), 280, 720, t, 0.2)
    pop(b, text_lay("分", gr.jp(90), T["ink"]), 280, 880, t, 0.3)
    pop(b, text_lay("使ってみた", gr.jp(70), T["ink"]), 280, 990, t, 0.5)


CHG = ["英語で返すまでが 速くなった", "正しく判定される回数が 増えた", "映画の英語に 耳が反応する"]


def s_change(b, T, t, D, times):
    pop(b, text_lay("変わったこと 3つ", gr.jp(90), T["ink"]), W / 2, 470, t, 0.0)
    for i, (s, tt) in enumerate(zip(CHG, times)):
        if t < tt: continue
        lay = Image.new("RGBA", (920, 170), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        g.rounded_rectangle([0, 0, 919, 169], 30, fill=T["card"] + (255,))
        g.ellipse([30, 40, 120, 130], fill=(T["acc"] if T is TH["white"] else (40, 170, 60)) + (255,))
        g.line([(52, 86), (72, 106), (100, 62)], fill=(255, 255, 255, 255), width=12, joint="curve")
        a, bb = s.split(" ")
        g.text((150, 30), a, font=gr.jp(44, bold=False), fill=(90, 90, 90, 255))
        g.text((150, 82), bb, font=gr.jp(56), fill=(24, 24, 24, 255))
        pop(b, lay, W / 2, 700 + i * 210, t, tt, dur=0.25)


def s_use(b, T, t, D):
    rise(b, phone("lesson.png", 430), 330, 1010, t, 0.05)
    for i, (s, d0) in enumerate([("昼休みに 目を閉じて", 0.4), ("散歩しながら", 1.4), ("机に向かわなくても続いた", 2.4)]):
        lay = text_lay(s, gr.jp(50), (24, 24, 24))
        box = Image.new("RGBA", (lay.width + 40, lay.height + 20), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle([0, 0, box.width - 1, box.height - 1], 24, fill=T["pale"] + (255,))
        box.alpha_composite(lay, (20, 10))
        pop(b, box.rotate(-3 + i * 3, expand=True, resample=Image.BICUBIC), 780, 720 + i * 230, t, d0)


def s_bad(b, T, t, D):
    tape = text_lay("正直な欠点", gr.jp(80), (255, 255, 255))
    bx = Image.new("RGBA", (tape.width + 60, tape.height + 20), (0, 0, 0, 0))
    ImageDraw.Draw(bx).rectangle([0, 0, bx.width, bx.height], fill=T["red"] + (255,)); bx.alpha_composite(tape, (30, 10))
    pop(b, bx.rotate(-4, expand=True, resample=Image.BICUBIC), W / 2, 560, t, 0.0, shake=10)
    pop(b, text_lay("文法を理屈から", gr.jp(76), T["ink"]), W / 2, 820, t, 0.6)
    pop(b, text_lay("学ぶ教材ではない", gr.jp(76), T["ink"]), W / 2, 930, t, 0.8)
    if t > 1.8:
        lay = Image.new("RGBA", (860, 200), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        g.rounded_rectangle([0, 0, 859, 199], 30, fill=T["card"] + (255,))
        g.text((430, 100), "→ 文法書を1冊、横に置こう", font=gr.jp(54), fill=(24, 24, 24, 255), anchor="mm")
        pop(b, lay, W / 2, 1180, t, 1.8)


def s_fit(b, T, t, D):
    pop(b, text_lay("こんな人に合う", gr.jp(70, bold=False), T["ink"]), W / 2, 640, t, 0.0)
    pop(b, text_lay("勉強してきたのに", gr.jp(84), T["ink"]), W / 2, 820, t, 0.2)
    pop(b, text_lay("話す量が足りない人", gr.jp(100), T["acc"] if T is TH["blue"] else T["acc"]), W / 2, 960, t, 0.4, shake=10)


def s_offer(b, T, t, D, deal_date):
    pop(b, text_lay("いまなら 1ヶ月", gr.jp(80), T["ink"]), W / 2, 620, t, 0.0)
    if t > 0.3:
        k = (t - 0.3) / 0.25
        lay = Image.new("RGBA", (820, 380), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        g.ellipse([0, 0, 819, 379], fill=(255, 214, 0, 255))
        g.text((410, 190), "180円", font=gr.font("DelaGothicOne-Regular.ttf", 190), fill=(222, 60, 48, 255), anchor="mm")
        s = 1.0 if k >= 1 else 1.8 - 0.8 * gr.ease(k)  # スタンプのようにドン
        gr.paste_rot(b, lay, W / 2, 900, -6, scale=s)
    pop(b, text_lay("で おためし使い放題", gr.jp(70), T["ink"]), W / 2, 1180, t, 0.6)
    pop(b, text_lay(f"({deal_date}時点・お試し後は自動更新。終了24時間前まで解約OK)", gr.jp(30, bold=False), (140, 140, 140) if T is TH["white"] else (220, 220, 230)),
        W / 2, 1290, t, 0.8)


def profile_mock(T, ring_k, tap_k, label="180円おためし", cover_img=None, account="eng_navi"):
    """プロフィール画面の見本(ハイライトの場所を教える)。本物の画面ではなく見本の絵"""
    w, h = 900, 760
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=(255, 255, 255, 255), outline=(220, 220, 220, 255), width=3)
    g.ellipse([50, 50, 210, 210], fill=(46, 98, 232, 255)); g.text((130, 130), "eng", font=gr.jp(48), fill=(255, 255, 255, 255), anchor="mm")
    for i, (n, l) in enumerate([("1234", "投稿"), ("5000", "フォロワー"), ("100", "フォロー中")]):
        g.text((330 + i * 190, 105), n, font=gr.jp(40), fill=(24, 24, 24, 255), anchor="mm")
        g.text((330 + i * 190, 155), l, font=gr.jp(26, bold=False), fill=(110, 110, 110, 255), anchor="mm")
    g.text((50, 250), account, font=gr.jp(36), fill=(24, 24, 24, 255))
    g.rounded_rectangle([50, 310, 600, 330], 10, fill=(225, 225, 225, 255)); g.rounded_rectangle([50, 350, 480, 370], 10, fill=(225, 225, 225, 255))
    # ハイライトの丸(1つ目がスピーク)
    cover = (cover_img or Image.open(ROOT / "out" / "highlights" / "speak_A_白青.jpg").convert("RGB").crop((0, 420, 1080, 1500))).resize((130, 130))
    m = Image.new("L", (130, 130), 0); ImageDraw.Draw(m).ellipse([0, 0, 129, 129], fill=255)
    xs = [130, 330, 530, 730]
    for i, x in enumerate(xs):
        g.ellipse([x - 75, 440, x + 75, 590], outline=(200, 200, 200, 255), width=3)
        if i == 0: lay.paste(cover, (x - 65, 450), m)
        else: g.ellipse([x - 65, 450, x + 65, 580], fill=(236, 236, 236, 255))
        g.text((x, 625), label if i == 0 else ["英検", "TOEIC", "おすすめ"][i - 1], font=gr.jp(26 if i == 0 else 26, bold=i == 0),
               fill=(24, 24, 24, 255) if i == 0 else (120, 120, 120, 255), anchor="mm")
    # 赤い丸(描かれていく)
    if ring_k > 0:
        pts = [(xs[0] + 110 * math.cos(-1.8 + a / 60 * 2.1 * math.pi), 530 + 115 * math.sin(-1.8 + a / 60 * 2.1 * math.pi)) for a in range(int(60 * ring_k) + 1)]
        if len(pts) > 1: g.line(pts, fill=(222, 60, 48, 255), width=12, joint="curve")
    return lay, (xs[0], 515)


def s_cta(b, T, t, D):
    pop(b, text_lay("体験記とおためしは", gr.jp(66), T["ink"]), W / 2, 430, t, 0.0)
    pop(b, text_lay("ハイライト「180円おためし」へ", gr.jp(66), T["acc"] if T is TH["blue"] else T["acc"]), W / 2, 540, t, 0.2)
    lay, (hx, hy) = profile_mock(T, max(0, min(1, (t - 0.9) / 0.6)), 0)
    rise(b, lay, W / 2, 1050, t, 0.3)
    if t > 1.6:  # 指でタップ
        g = ImageDraw.Draw(b)
        ox, oy = W / 2 - 450 + hx, 1050 - 380 + hy
        bob = 18 * math.sin((t - 1.6) * 8)
        fx, fy = ox + 60, oy + 90 + bob
        g.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=(255, 220, 190), outline=(60, 60, 60), width=5)
        g.rounded_rectangle([fx - 22, fy + 20, fx + 22, fy + 150], 20, fill=(255, 220, 190), outline=(60, 60, 60), width=5)
        if (t - 1.6) % 0.8 < 0.25:  # タップの波紋
            r = 60 + 200 * ((t - 1.6) % 0.8)
            g.ellipse([ox - r, oy - r, ox + r, oy + r], outline=(222, 60, 48), width=6)
    pop(b, text_lay("プロフィールのいちばん左の丸", gr.jp(46, bold=False), T["ink"]), W / 2, 1500, t, 1.2)


def s_story_cta(b, T, t, D):
    pop(b, text_lay("1ヶ月180円で", gr.jp(80), T["ink"]), W / 2, 560, t, 0.0)
    pop(b, text_lay("試してみる", gr.jp(110), T["acc"]), W / 2, 700, t, 0.2, shake=10)
    g = ImageDraw.Draw(b)
    if t > 0.5:  # 下のリンクスタンプの場所(空けておく)をさす矢印
        bob = 20 * math.sin((t - 0.5) * 7)
        for i in range(3):
            y0 = 900 + i * 70 + bob
            g.polygon([(W / 2 - 60, y0), (W / 2 + 60, y0), (W / 2, y0 + 50)], fill=T["acc"])
    # 1250〜1450 はリンクスタンプを置くために空けておく


# ---------- 台本 ----------
REEL = [
    ("hook", 1.9, "英語、知ってるのに、*口から出ない*?"),
    ("count", 0, "AI英会話アプリ、スピークを、*600分*使ってみました。"),
    ("change", 0, "変わったことは3つ。ひとつ、英語で*返すまでが速く*なった。ふたつ、*正しく判定される*回数が増えた。みっつ、映画の英語に、*耳が反応する*ようになった。"),
    ("use", 0, "使うのは、昼休みに*目を閉じて*。散歩しながら。机に向かわなくても、*続きました*。"),
    ("bad", 0, "ただし、正直な欠点も。文法を、*理屈から学ぶ*教材ではありません。文法書を一冊、横に置くのがおすすめです。"),
    ("fit", 0, "勉強してきたのに、*話す量が足りない*人には、かなりおすすめです。"),
    ("offer", 0, "いまなら、*1ヶ月180円*で、試せます。"),
    ("cta", 0, "体験記と、おためしのリンクは、プロフィールの*ハイライト*、180円おためし、にまとめています。"),
]
STORY = [
    ("hook", 1.9, "英語、知ってるのに、*口から出ない*?"),
    ("count", 0, "AI英会話アプリを、*600分*使ったら、英語で返すのが*速く*なりました。"),
    ("offer", 0, "いまなら、*1ヶ月180円*で、試せます。"),
    ("scta", 0, "この下の*リンク*から、試せます。"),
]


def sfx_track(events, total):
    """効果音:pop / whoosh / tick / ding / stamp"""
    n = int(total * SR_) + SR_; out = np.zeros(n, np.float32)
    rng = np.random.default_rng(1)
    for kind, t0 in events:
        i0 = int(t0 * SR_)
        if kind == "whoosh":
            L = int(0.35 * SR_); x = rng.standard_normal(L).astype(np.float32)
            env = np.sin(np.linspace(0, np.pi, L)) ** 2
            k = np.exp(-np.linspace(3, 0.5, L)); y = np.convolve(x, np.ones(12) / 12, "same") * env * k * 0.18
        elif kind == "pop":
            L = int(0.12 * SR_); tt = np.arange(L) / SR_; y = 0.35 * np.sin(2 * np.pi * (700 - 2000 * tt) * tt) * np.exp(-40 * tt)
        elif kind == "tick":
            L = int(0.03 * SR_); tt = np.arange(L) / SR_; y = 0.12 * np.sin(2 * np.pi * 2200 * tt) * np.exp(-150 * tt)
        elif kind == "ding":
            L = int(0.5 * SR_); tt = np.arange(L) / SR_; y = 0.22 * (np.sin(2 * np.pi * 1320 * tt) + 0.5 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-7 * tt)
        else:  # stamp
            L = int(0.25 * SR_); tt = np.arange(L) / SR_; y = 0.5 * np.sin(2 * np.pi * (140 - 200 * tt) * tt) * np.exp(-18 * tt)
        y = y[: max(0, n - i0)]; out[i0:i0 + len(y)] += y
    return out


def build(theme, kind):
    T = TH[theme]
    import yt_cta
    deal = yt_cta.deals().get("speak", "")
    deal_date = deal.split("(")[1].split("時点")[0] if "(" in deal else ""
    script = REEL if kind == "reel" else STORY
    scenes, sfx, acc = [], [], 0.0
    for key, minD, say in script:
        d = sr.dur("ja", say)
        D = max(minD, 0.12 + d + 0.15)  # 場面の間を詰める
        if key == "cta": D = max(D, 4.6)  # 丸と指の動きを見せる時間は残す
        st = acc
        if key == "hook": sfx += [("whoosh", st), ("pop", st + 0.02), ("pop", st + 0.27)]
        elif key == "count": sfx += [("whoosh", st)] + [("tick", st + 0.3 + i * 0.07) for i in range(20)] + [("ding", st + 1.7)]
        elif key == "offer": sfx += [("whoosh", st), ("stamp", st + 0.3)]
        else: sfx.append(("whoosh", st))
        times = None
        if key == "change":
            # 「ひとつ」「ふたつ」「みっつ」に合わせてポン
            n = len(say.replace("*", "")); pos = [say.replace("*", "").index(w) for w in ("ひとつ", "ふたつ", "みっつ")]
            times = [0.15 + d * p / n for p in pos]
            sfx += [("ding", st + x) for x in times]
        fn = {"hook": s_hook, "count": s_count, "use": s_use, "bad": s_bad, "fit": s_fit, "cta": s_cta, "scta": s_story_cta}.get(key)
        if key == "change": fn = (lambda b, T, t, D, times=times: s_change(b, T, t, D, times))
        if key == "offer": fn = (lambda b, T, t, D: s_offer(b, T, t, D, deal_date))
        scenes.append((st, D, fn, [(0.12, say, d)], say)); acc += D
    return T, scenes, sfx, acc


# ストーリーの配置:中身は 0.72 倍で上に(およそ y 230〜1030)。y 1100〜1450(真ん中より少し下)はリンクスタンプ用にずっと空ける。字幕は y 1730
STORY_SCALE, STORY_TOP = 0.72, -60


def render(theme, kind):
    T, scenes, sfx, total = build(theme, kind)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"speak_{theme}_{kind}{'_draft' if gr.DRAFT else ''}.mp4"
    wav = OUT / f"_sfx_{theme}_{kind}.wav"
    import wave
    y = (np.clip(sfx_track(sfx, total), -1, 1) * 32767).astype(np.int16)
    with wave.open(str(wav), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_); w.writeframes(y.tobytes())
    clips = []
    for st, D, fn, subs, say in scenes:
        mp3, d = gr.tts("ja", say); clips.append((st + 0.12, mp3))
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
    base = bg(theme)
    for fi in range(int(total * FPS)):
        tg = fi / FPS
        st, D, fn, subs, say = [s for s in scenes if s[0] <= tg][-1]
        t = tg - st
        fr = base.copy()
        ko = max(0.0, (t - (D - 0.22)) / 0.22)
        if ko > 0:  # 切り替え:ぼけて上へ
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(lay, T, t, D)
            if kind == "story":  # ストーリーは切り替え中も縮めて上に(リンクスタンプの場所にかからないように)
                sm = lay.resize((int(W * STORY_SCALE), int(H * STORY_SCALE)), Image.LANCZOS)
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(sm, (int((W - sm.width) / 2), max(0, STORY_TOP)))
            k = gr.ease(ko); lay = lay.filter(ImageFilter.GaussianBlur(10 * k)); lay.putalpha(lay.split()[3].point(lambda v: int(v * (1 - k))))
            fr.alpha_composite(lay.crop((0, int(60 * k), W, H)), (0, 0))
        elif kind == "story":
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(lay, T, t, D)
            sm = lay.resize((int(W * STORY_SCALE), int(H * STORY_SCALE)), Image.LANCZOS)
            fr.alpha_composite(sm, (int((W - sm.width) / 2), STORY_TOP))
            subtitle(fr, T, t, subs, y=1730)
        else:
            fn(fr, T, t, D)
            subtitle(fr, T, t, subs, y=1620)
        pr_tag(fr, T)
        fr.convert("RGB").save(p.stdin, "JPEG", quality=92)
    p.stdin.close(); p.wait(); wav.unlink()
    (out.with_suffix(".voice.json")).write_text(json.dumps(gr.MANIFEST, ensure_ascii=False, indent=1)); gr.MANIFEST.clear()
    print(out, f"{total:.1f}s")
    return out


if __name__ == "__main__":
    for theme in sys.argv[1:2] or ["white", "blue"]:
        for kind in ["reel", "story"]:
            out = render(theme, kind)
            r = subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                               capture_output=True, text=True).stdout.strip()
            print(r)
