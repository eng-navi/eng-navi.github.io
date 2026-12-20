"""QQ English のカランメソッド体験談(YouTube の横長・1920x1080・2026-12-20)。

    TTS_DRAFT=1 .venv-tts/bin/python callan_long.py test    # 最初の約1分(Kokoro・クレジット0)→ out/yt_explain/callan_test_draft.mp4
小さい検索ワード「カランメソッド 効果/きつい/向いてない人」向け。事実は affiliates.md「QQ English」(本人の体験・画面)。
流れ:はじめに → カランを体験(先生の速い質問に2秒で文で答える)→ 私の結果(画面)→ 効果 → きつい点・向いていない人 → 無料体験の使い方 → 次の一歩。
カランの本の文は使わない(質問と答えはオリジナル)。終了日は言わない(「今お得なキャンペーン中」)。
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

import grammar_reel as gr
import seidoku_reel as sr
import yt_explain as ye
import promo_parts as pp
import promo_qq as pq

ROOT = Path(__file__).parent
W, H = ye.W, ye.H
ye.DISP.update({**pq.DISP, "カランメソッド": "カランメソッド"})

# 先生の質問(男性)→ 2秒 → 答え(女性)。文で答えるのがカランの形
DRILL = [
    ("Do you usually drink coffee in the morning?", "Yes, I usually drink coffee in the morning."),
    ("Is the window behind you?", "No, the window isn't behind me. It's in front of me."),
]


def build(part="test"):
    S, chapters = [], []

    def scene(content, parts, default=2.0, outro=0.3, chap=None):
        ds = [float(x) if k == "gap" else sr.dur(k, x) for k, x in parts]
        D = max(1.3, 0.08 + sum(x + 0.08 for x in ds) + 0.12) if parts else default
        subs, acc = [], 0.08
        for (k, x), dd in zip(parts, ds):
            if k == "ja": subs.append((acc, x, dd))
            acc += dd + 0.08
        if chap: chapters.append((sum(s0[0] for s0 in S), chap))

        def f(bb, t):
            def draw(b):
                content(b, t, D)
                for st, x, dd in subs:
                    if st <= t < st + dd + 0.5: ye.subtitle(b, t, x, dd, start=st)
            ko = max(0.0, (t - (D - outro)) / outro)
            if ko <= 0: draw(bb); return
            k = gr.ease(ko); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(lay)
            lay = lay.filter(ImageFilter.GaussianBlur(10 * k)); lay.putalpha(lay.split()[3].point(lambda v: int(v * (1 - k))))
            bb.alpha_composite(lay.crop((0, int(60 * k), W, H)), (0, 0))
        S.append((D, f, parts))
        return D

    proof = pp.proof_layer([(pq.PROOF / "total_hours.png", (480, 285, 1070, 445)),
                            (pq.PROOF / "progress_books.png", (560, 1180, 1700, 1590))], width=820)

    # はじめに
    label = "カランメソッド|効果・きつい点・向いていない人"
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, "653レッスン受けて、わかった", "*カランメソッドの効果*", y=280, s1=64, s2=110),
                           ye.step_pill(b, t, "PR", label, x=(W - pw) / 2, y=600)),
          [("ja", "カランメソッドって、本当に効果があるの?きついって聞くけど、続けられる?この動画では、*キューキューイングリッシュ*で、*653レッスン*受けた私が、効果と、きつかったところを、正直に話します。")],
          chap="はじめに")

    # カランを体験
    scene(lambda b, t, D: (ye.step_pill(b, t, "01", "カランを体験"),
                           ye.right_card(b, t, "やり方", [("先生の質問に、", 44, False), ("*2秒で、文で* 答える", 60, True)], x=560, y=300, w=800)),
          [("ja", "まずは、どんな練習か、体験してみましょう。先生の質問に、*2秒で*、*文で*答えてください。")],
          chap="カランメソッドとは(体験してみる)")
    for i, (q, a) in enumerate(DRILL, 1):
        tq = 0.08 + sr.dur("m", q) + 0.08 + 2.0
        scene(lambda b, t, D, q=q, a=a, i=i, tq=tq: (
            ye.step_pill(b, t, f"Q{i}", "2秒で答える"),
            ye.right_card(b, t, "先生", [(q, 50, True)], x=160, y=200, w=1600),
            ye.pause_tip(b, t, D, d=0.1 + sr.dur("m", q), x=760, y=520) if t < tq else None,
            ye.right_card(b, t, "答え", [(a, 50, True)], x=160, y=560, w=1600, d=tq) if t >= tq else None),
            [("m", q), ("gap", "2.0"), ("f", a), ("gap", "0.4")])
    scene(lambda b, t, D: (ye.step_pill(b, t, "01", "カランを体験"),
                           ye.right_card(b, t, "ポイント", [("考えてから答えると、", 44, False), ("*もう間に合わない*", 60, True)], x=560, y=300, w=800)),
          [("ja", "考えてから答えると、もう間に合いません。これを、1回25分、何十問もくり返す。まさに、*英語の100本ノック*です。")])

    # 私の結果
    def result(b, t, D):
        ye.step_pill(b, t, "02", "私の結果")
        sr.appear(b, proof, 110, 190, t, 0.2)
        ye.right_card(b, t, "私がやったこと", [("QQ English のカランメソッド", 40, True), ("1日4コマ × 約半年", 40, False),
                                              ("*653レッスン(約270時間)*", 44, True), ("TOEIC *850超え*", 48, True)], x=1020, y=190, w=800, d=0.5)
    scene(result, [("ja", "私は、10年ほど前に、1日4コマを、約半年。合計で、*653レッスン*、約270時間です。そのころ、TOEICは、*850点を超えました*。とくに、*リスニング*が伸びました。")],
          chap="653レッスンの結果(TOEIC 850超え)")
    return S, chapters


if __name__ == "__main__":
    import subprocess
    S, _ = build()
    out = ye.render(S, ye.OUT / "callan_test.mp4")
    print(out, round(sum(x[0] for x in S), 1))
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(Path(out).with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())
