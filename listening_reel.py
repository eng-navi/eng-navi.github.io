"""リスニング専門アカウント(テスト):差がつく英文読解の見た目で、TOEIC Part 2(応答問題)。

    python3 listening_reel.py 1     # → out/listening/listening_001.mp4

流れ:問いかけ(日本語)→ 音声だけ(問いかけ+(A)(B)(C)。字幕なし・読み上げ中の目印・ゲージ)→ 正解 → ポイント → ワナ → 「スクリプトと和訳はコメント欄に」
解説は「日本語の声 → 英語の部分はネイティブの声 → 日本語の声」と切りかえる(英語がカタカナ読みにならないように)。
英文はすべてオリジナル(本は Part ごとの出題パターンの参考だけ)。
"""
import math
import subprocess
import sys
import types
from pathlib import Path

from PIL import Image, ImageDraw

import seidoku_reel as sr
import grammar_reel as gr

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "listening"
W = gr.W
BLUE, INK, GRAY, LIGHT = sr.BLUE, sr.INK, sr.GRAY, (232, 239, 255)

# 話者(国・男女を回す)。m = Liam(US)、uk_f = Alice(UK)
gr.VOICE.update({"uk_f": "Xb7hH8MSUJpSbSDYk0k2", "uk_m": "onwK4e9ZLuTAKqWW03F9", "au_m": "IKne3meq5aSn9XLyUdCD"})
gr.SPEED.update({"uk_f": 0.95, "uk_m": 0.95, "au_m": 0.95})
gr.MODEL.update({"uk_f": "eleven_multilingual_v2", "uk_m": "eleven_multilingual_v2", "au_m": "eleven_multilingual_v2"})
gr.SPEAK_Y, gr.GAUGE_SCENE = sr.PILL_Y, 1
gr.DUCK_EN = True  # 英語の音声のあいだは BGM を下げる(リスニングに集中できるように)

FLAG = {"m": "🇺🇸", "f": "🇺🇸", "uk_f": "🇬🇧", "uk_m": "🇬🇧"}

QS = {
    1: dict(
        part="TOEIC Part 2|応答問題",
        q=("m", "Why hasn't the new printer been installed yet?"),
        opts=[("It prints in color.", "カラーで印刷できます。"),
              ("The technician is coming this afternoon.", "技術者が今日の午後に来ます。"),
              ("Yes, I installed the app.", "はい、アプリを入れました。")],
        ans=1, ov="uk_f",
        q_ja_rows=["新しいプリンターは、", "なぜまだ設置されていないのですか。"],
        ja_say="技術者が、今日の午後に来ます。",
        point=[("ja", "質問は、"), ("m", "Why"), ("ja", "。でも正解は、理由の言葉を使わずに、"),
               ("uk_f", "The technician is coming this afternoon."), ("ja", "と、*事情だけ*を伝えています。")],
        point_head=("Why の答えに", "*Because がない*"),
        trap=[("ja", "まず、エーの選択肢。"), ("m", "printer"), ("ja", "と、"), ("m", "prints"), ("ja", "の、*似た音*のひっかけ。シーは、"),
              ("m", "Why"), ("ja", "の質問に、"), ("m", "Yes"), ("ja", "で答えているので、*ばつ*。")],
        trap_head=("(A)(C) は", "*ひっかけ*"),
        # 応用問題:同じ発想(疑問詞に、その答えの言葉で答えない)・場面と話者を変える。答えはコメント欄
        app=dict(q=("au_m", "When will the shipment from Osaka arrive?"), ov="f",
                 opts=["It was shipped by air.", "The supplier hasn't confirmed yet.", "Yes, it arrived safely."], ans=1),
    ),
}


def text_of(parts):
    """字幕用:日本語はそのまま、英語は英字で。英語はひとことずつ区切って出す(長いと切れるため)"""
    out = ""
    for k, x in parts:
        if k == "gap": continue
        out += (x.rstrip(".?") + "、") if k != "ja" else x.replace("エー", "(A) ").replace("ビー", "(B) ").replace("シー", "(C) ")
    return out


def phrase_sub(base, t, text, total, y=1560):
    """字幕:ひとこと(、。?まで)ずつ、そのひとことだけを出す(英語が長くても切れないよう2行まで折り返す)。*語* は青"""
    import re
    ps = [x for x in re.split(r"(?<=[、。?])", text) if x.strip()]
    n = sum(len(p.replace("*", "")) for p in ps); acc, cur, t0 = 0.08, ps[-1], 0
    for p in ps:
        if t < acc + total * len(p.replace("*", "")) / n: cur, t0 = p, acc; break
        acc += total * len(p.replace("*", "")) / n
    f = gr.jp(46)
    plain = cur.replace("*", "").rstrip("、")
    words, lines, line = re.findall(r"[A-Za-z0-9'’]+[.,?!]?\s*|\s+|.", plain), [], ""
    for w_ in words:
        if f.getlength(line + w_) > 880 and line.strip():
            lines.append(line.strip()); line = w_.lstrip()
        else:
            line += w_
    lines.append(line.strip())
    em = "*" in cur
    lay = Image.new("RGBA", (W, 80 * len(lines) + 20), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for i, ln in enumerate(lines):
        g.text((W / 2 + 20, 40 + 80 * i), ln, font=f, fill=(BLUE if em else INK) + (255,), anchor="mm")
    sr.appear(base, lay, 0, y - 40, t, t0, dur=0.25, rise=10)


def say_dur(parts):
    return sum(sr.dur(k, x) + 0.08 for k, x in parts)


def headphones(g, cx, cy, s, col):
    g.arc([cx - s, cy - s, cx + s, cy + s], 200, 340, fill=col, width=int(s * 0.16))
    for sx in (-1, 1):
        g.rounded_rectangle([cx + sx * s * 0.95 - s * 0.22, cy - s * 0.05, cx + sx * s * 0.95 + s * 0.22, cy + s * 0.7], s * 0.12, fill=col)


def listen_card(base, t, chips_on, y=640, d=0.1):
    """音声だけで解く画面:ヘッドホン+(A)(B)(C)のチップ(読まれているものが光る)"""
    lay, g = sr._card(sr.CARD_W, 560, None)
    headphones(g, sr.CARD_W / 2 + 20, 190, 90, BLUE + (255,))
    g.text((sr.CARD_W / 2 + 20, 330), "音声だけで、解いてみよう", font=gr.jp(44), fill=INK + (255,), anchor="mm")
    for i, L in enumerate("ABC"):
        cx = sr.CARD_W / 2 + 20 + (i - 1) * 250
        on = chips_on[i]
        g.rounded_rectangle([cx - 100, 410, cx + 100, 510], 50, fill=(BLUE if on else (244, 244, 247)) + (255,),
                            outline=(BLUE if on else (225, 225, 230)) + (255,), width=3)
        g.text((cx, 460), f"({L})", font=gr.serif(54, 700), fill=((255, 255, 255) if on else (170, 170, 175)) + (255,), anchor="mm")
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)


def script_card(base, t, Q, y=620, d=0.1, show_ans=True, hl=None):
    """スクリプト:問いかけ+(A)(B)(C)。正解は青、ほかは灰色"""
    fq, fo = gr.serif(46, 700), gr.serif(42, 600)
    qlines = sr._wrap(Q["q"][1], 28) if hasattr(sr, "_wrap") else [Q["q"][1]]
    import textwrap
    qlines = textwrap.wrap(Q["q"][1], 30)
    olines = [textwrap.wrap(f"({'ABC'[i]}) {o}", 32) for i, (o, _) in enumerate(Q["opts"])]
    h = 110 + 66 * len(qlines) + 40 + sum(30 + 60 * len(o) for o in olines) + 20
    lay, g = sr._card(sr.CARD_W, h, "スクリプト")
    yy = 100
    for ln in qlines:
        g.text((64, yy), ln, font=fq, fill=INK + (255,)); yy += 66
    yy += 30
    for i, ls in enumerate(olines):
        ok = show_ans and i == Q["ans"]
        bh = 20 + 60 * len(ls)
        g.rounded_rectangle([50, yy, sr.CARD_W - 10, yy + bh], 16, fill=(LIGHT if ok else sr.CH_BG) + (255,),
                            outline=(BLUE if ok else sr.CH_LINE) + (255,), width=3 if ok else 2)
        for j, ln in enumerate(ls):
            col = BLUE if ok else ((150, 150, 155) if show_ans else INK)
            g.text((76, yy + 12 + 60 * j), ln, font=fo, fill=col + (255,))
        yy += bh + 14
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)
    return y + h + 40


def build(L):
    Q = QS[L["no"]]
    S = []
    sr.scene(S, lambda bb, t: (sr.hook(bb, t, "1回で、", "聞き取れる?")), [], default=gr.HOOK)
    # 1:問いかけ(日本語)→ 音声だけ
    qk, qtext = Q["q"]
    ov = Q["ov"]
    parts1 = [("ja", "この英語、1回で聞き取れる?いちばん自然な応答を、選んでね。"), ("gap", "0.4"), (qk, qtext), ("gap", "0.6")]
    marks = []
    for i, (o, _) in enumerate(Q["opts"]):
        marks.append(0.08 + say_dur(parts1))
        parts1 += [(ov, f"{'ABC'[i]}. {o}"), ("gap", "0.5")]
    parts1 += [("ja", "どれが正解?解くなら、ここで止めてね。")]

    def listen(bb, t):
        sr.headline(bb, t, Q["part"], "*聞き取れる?*")
        listen_card(bb, t, [marks[i] <= t < (marks[i + 1] if i < 2 else marks[2] + sr.dur(ov, Q["opts"][2][0]) + 0.6) for i in range(3)])
        sr.subtitle(bb, t, "この英語、1回で聞き取れる?いちばん自然な応答を、選んでね。", sr.dur("ja", parts1[0][1]))
    sr.scene(S, listen, parts1, ("00", "音声"))
    # 2:正解
    a = Q["opts"][Q["ans"]][0]
    p2 = [("ja", f"正解は、{'エービーシー'[Q['ans'] * 2:Q['ans'] * 2 + 2] if False else ['エー', 'ビー', 'シー'][Q['ans']]}。"), (ov, a), ("ja", Q["ja_say"])]

    def answer(bb, t):
        sr.headline(bb, t, "正解は", f"*({'ABC'[Q['ans']]})*")
        y = script_card(bb, t, Q)
        sr.text_card(bb, t, Q["q_ja_rows"] + [f"*({'ABC'[Q['ans']]}) {Q['opts'][Q['ans']][1]}*"], y=y - 20, size=36)
    sr.scene(S, answer, p2, ("01", "正解"))
    # 3:ポイント(日本語 ⇄ 英語の声を切りかえ)
    for no, (l1, l2), parts in [("02", Q["point_head"], Q["point"]), ("03", Q["trap_head"], Q["trap"])]:
        tot = say_dur(parts)

        def content(bb, t, l1=l1, l2=l2, parts=parts, tot=tot):
            sr.headline(bb, t, l1, l2)
            script_card(bb, t, Q, y=650)
            phrase_sub(bb, t, text_of(parts), tot)
        sr.scene(S, content, parts, (no, "ポイント" if no == "02" else "ワナ"))

    # 最後に応用問題:音声だけ(本編と国・男女を変える)→「どれ?答えと解説はコメント欄」
    ap = Q["app"]
    pa = [("ja", "最後に*応用問題*。同じ発想で、聞き取れるかな?"), ("gap", "0.4"), ap["q"], ("gap", "0.6")]
    am = []
    for i, o in enumerate(ap["opts"]):
        am.append(0.08 + say_dur(pa))
        pa += [(ap["ov"], f"{'ABC'[i]}. {o}"), ("gap", "0.5")]
    end_t = am[2] + sr.dur(ap["ov"], f"C. {ap['opts'][2]}") + 0.6
    pa += [("ja", "エー、ビー、シー、どれ?答えと解説は、コメント欄にあるよ。")]

    def app(bb, t):
        sr.headline(bb, t, "同じ発想で、", "*聞き取れる?*")
        listen_card(bb, t, [am[i] <= t < (am[i + 1] if i < 2 else end_t) for i in range(3)])
        if t >= end_t: sr.cta(bb, t, d=end_t + 0.2, y=1300)
        if t < am[0]:
            phrase_sub(bb, t, "最後に*応用問題*。同じ発想で、聞き取れるかな?", sr.dur("ja", pa[0][1]))
        elif t >= end_t:
            phrase_sub(bb, t - end_t, "(A)、(B)、(C)、どれ?*答えと解説は、コメント欄にあるよ。*", sr.dur("ja", pa[-1][1]))
    sr.scene(S, app, pa, ("Q", "応用問題"))
    return "seidoku", S


def render(no):
    sys.modules["grammar_lessons"] = types.SimpleNamespace(LESSONS=[{"no": no}])
    gr.lesson = build
    OUT.mkdir(parents=True, exist_ok=True)
    out, _ = gr.render(0, no, OUT / f"listening_{no:03d}.mp4")
    r = subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                       capture_output=True, text=True).stdout.strip()
    print(r)
    return out


if __name__ == "__main__":
    for a in sys.argv[1:] or ["1"]:
        render(int(a))
