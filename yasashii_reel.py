"""「やさしい英文読解」のリール(テスト)。差がつく英文読解(seidoku_reel)の作りで、短い英文・1本1ポイント。

    python3 yasashii_reel.py 1     # → out/yasashii/yasashii_001.mp4

二重の札(表記はこれで統一):文全体の要素は S・V・O・C・M を文字の下に青い札、カタマリの中の要素は S′・V′・O′・C′・M′ を文字の上にオレンジの小さな札(解説が進んでから)。
修飾するカタマリ(前置詞句・副詞節など)は文全体では M。カタマリの中で名詞を修飾する部分は M′。
lines の tag は "S" または "S|S'"(文全体は S、カタマリの中では S′)。show に "S" があれば文全体の札、"in:S" があればそのカタマリの中の札。
英文はすべてオリジナル(本は「何を問うか」の参考だけ)。
"""
import sys
import types
from pathlib import Path

from PIL import ImageDraw

import grammar_reel as gr
import seidoku_reel as sr

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "yasashii"
# 色は差がつく英文読解と同じ(2026-11-29 ユーザー:緑は目がチカチカする)。文全体の札=青、カタマリの中の札=スレートグレー(白抜き)、括弧=ミント
GREEN, SUB, MINT = (46, 98, 232), (110, 120, 140), (22, 163, 148)  # 中の札はスレートグレー(2026-11-29 ユーザー選択・控えめ)  # GREEN は「文全体の色」(名前は互換のため)
sr.BLUE = GREEN


def sentence_card(base, t, lines, show, labels=None, y=650, d=0.1, title="英文", size=56):
    labels = labels or {}
    BR = sr.BRACKETS

    def parts(tag):
        main, _, sub = tag.partition("|")
        return main, sub

    def vis(s, tag):
        return s if parts(tag)[0] in show else "".join(c for c in s if c not in BR)

    while max(gr.text_w(gr.serif(size, 600), "".join(vis(s, tg) for s, tg in segs)) for segs in lines) > sr.CARD_W - 90: size -= 2
    f, lf, sf = gr.serif(size, 600), gr.jp(28), gr.jp(24)
    top = int(size * 0.75)  # 上の札(S′ など)の場所
    gap = int(size * 3.4)  # 下の札と、次の行の上の札が重ならないように
    lay, g = sr._card(sr.CARD_W, 90 + gap * len(lines), title)
    # 札を置く場所:そのタグのいちばん長い部分の下(隣の札と重ならないように)
    spot = {}
    for li, segs in enumerate(lines):
        for si, (txt, tg) in enumerate(segs):
            m = tg.partition("|")[0]
            if m not in spot or len(txt.strip("()[] ")) > spot[m][2]:
                spot[m] = (li, si, len(txt.strip("()[] ")))
    done, yy = set(), 96 + top
    for li, segs in enumerate(lines):
        x = 64
        for si, (s, tag) in enumerate(segs):
            main, sub = parts(tag)
            s = vis(s, tag)
            on = main in show  # M(修飾のカタマリ)も札を出す
            cx = x
            for ch in s:
                br = ch in BR
                g.text((cx, yy), ch, font=f, fill=(MINT if br else GREEN if on else sr.INK) + (255,))
                cx += f.getlength(ch)
            w = cx - x
            lead = f.getlength(s[:len(s) - len(s.lstrip())])
            if on:
                g.line([(x + lead, yy + size * 1.32), (x + w, yy + size * 1.32)], fill=GREEN + (255,), width=4)
                if main not in done and spot.get(main, (li, si))[:2] == (li, si):
                    done.add(main)
                    lab = labels.get(main, main)
                    lw, lh = gr.text_w(lf, lab) + 36, 46
                    lx, ly = x + lead + (w - lead) / 2 - lw / 2, yy + size * 1.5
                    g.rounded_rectangle([lx, ly, lx + lw, ly + lh], lh // 2, fill=GREEN + (255,))
                    g.text((lx + lw / 2, ly + lh / 2), lab, font=lf, fill=(255, 255, 255, 255), anchor="mm")
            if sub and f"in:{main}" in show:  # カタマリの中の札(上・オレンジ)
                lab = labels.get(sub, sub)
                lw, lh = gr.text_w(sf, lab) + 26, 38
                lx, ly = x + lead + (w - lead) / 2 - lw / 2, yy - top - 6
                g.rounded_rectangle([lx, ly, lx + lw, ly + lh], lh // 2, fill=(255, 255, 255, 255), outline=SUB + (255,), width=3)
                g.text((lx + lw / 2, ly + lh / 2), lab, font=sf, fill=SUB + (255,), anchor="mm")
            x += w
        yy += gap
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)


sr.sentence_card = sentence_card

LESSONS = [
    dict(no=1, theme="名詞節の what と that(二重の札)",
         hook=("この文の、", "主語はどこまで?"),
         en="What surprised me was that the shop was closed.",
         lines=[[("(What", "S|S'"), (" surprised", "S|V'"), (" me)", "S|O'")],
                [("was", "V"), (" [that", "C"), (" the shop", "C|S'"), (" was", "C|V'"), (" closed]", "C|C'")]],
         labels={"S": "S(〜こと)", "C": "C(〜ということ)"},
         steps=[
             ("01", "動詞", "動詞は2つ。", "*2つ目の was* が文の V", {"S", "V", "C"},
              "動詞は、サプライズドと、ワズの2つ。文の動詞は、ふたつめの、*ワズ*。その手前までが、*主語*です。"),
             ("02", "What", "主語のカタマリの中にも", "*S′ V′ O′*", {"S", "V", "C", "in:S"},
              "主語のカタマリの中も見てみよう。ワットが、*小さな主語*。サプライズドが動詞、ミーが目的語。ワットは、*「こと」*と訳します。"),
             ("03", "that", "that のあとは", "*〜ということ*", {"S", "V", "C", "in:S", "in:C"},
              "ワズのあとのザットは、*「ということ」*。中は、ザ・ショップが主語。ワズが動詞の、*完全な文*です。"),
         ],
         ja=["*私を驚かせたこと*は、", "その店が閉まっていた*ということ*だった。"],
         ja_say="わたしを驚かせたことは、その店が閉まっていたということだった。",
         q=dict(en=["What she told me was that", "the train was late."],
                chs=[["彼女が私に言ったのは、", "電車が遅れているということだった"],
                     ["彼女は私に何と言ったか。", "電車は遅れていた"]],
                answer=1)),
]
sr.DISP.update({"サプライズド": "surprised", "ワズ": "was", "ワット": "What", "ミー": "me", "ザット": "that", "ザ・ショップ": "the shop"})

LESSONS += [
    dict(no=2, theme="動名詞の主語(-ing のカタマリ)",
         hook=("文頭の -ing、", "訳せる?"),
         en="Reading short stories in English is a good way to start.",
         lines=[[("(Reading", "S|V'"), (" short stories", "S|O'"), (" in English)", "S|M'")],
                [("is", "V"), (" a good way to start.", "C")]],
         labels={"S": "S(〜すること)"},
         steps=[
             ("01", "-ing", "文頭の -ing は", "*〜すること*", {"S"},
              "いちばん最初のリーディング。文の頭のイングは、*「すること」*。ここから、主語のカタマリです。"),
             ("02", "動詞", "文の動詞は", "*is*", {"S", "V", "C"},
              "文の動詞は、イズ。その手前までが*主語*です。主語イコール、*ア・グッド・ウェイ*、の文になります。"),
             ("03", "中", "カタマリの中も", "*V′ O′ M′*", {"S", "V", "C", "in:S"},
              "カタマリの中は、リーディングが*動詞の働き*。ショート・ストーリーズが目的語。イン・イングリッシュが、英語で、と説明しています。"),
         ],
         ja=["*英語で短い物語を読むこと*は、", "始めるのに*よい方法*だ。"],
         ja_say="英語で短い物語を読むことは、始めるのに、よい方法だ。",
         q=dict(en=["Writing a short diary in English", "is good practice."],
                chs=[["英語で短い日記を書くことは、", "よい練習だ"],
                     ["英語で短い日記を書いている人は、", "よい練習をしている"]],
                answer=1)),
    dict(no=3, theme="名詞のうしろの -ing(形容詞句)",
         hook=("この -ing、", "文の動詞?"),
         en="The man standing by the door is my teacher.",
         lines=[[("The man", "S"), (" (standing", "M|V'"), (" by the door)", "M|M'")],
                [("is", "V"), (" my teacher.", "C")]],
         labels={"M": "M(名詞を説明)"},
         steps=[
             ("01", "動詞", "動詞は2つに見える。", "*is* が文の V", {"S", "V", "C"},
              "スタンディングと、イズ。でも、イングの形だけでは、文の動詞になれません。文の動詞は、*イズ*です。"),
             ("02", "-ing", "名詞のうしろの -ing は", "*名詞を説明*", {"S", "V", "C", "M"},
              "ザ・マンのうしろの、スタンディング。名詞のうしろのイングは、*「している」*と、前の名詞を説明します。"),
             ("03", "中", "カタマリの中も", "*V′ と M′*", {"S", "V", "C", "M", "in:M"},
              "カタマリの中は、スタンディングが*動詞の働き*。バイ・ザ・ドアが、場所の説明。主語は、*ザ・マンだけ*です。"),
         ],
         ja=["*ドアのそばに立っている*男の人は、", "私の先生です。"],
         ja_say="ドアのそばに立っている男の人は、わたしの先生です。",
         q=dict(en=["The woman sitting next to Ken", "is his sister."],
                chs=[["ケンの隣に座っている女性は、", "彼の姉だ"],
                     ["その女性はケンの隣に座って、", "彼の姉になった"]],
                answer=1)),
]
sr.DISP.update({"リーディング": "Reading", "イズ": "is", "ショート・ストーリーズ": "short stories", "イン・イングリッシュ": "in English",
                "スタンディング": "standing", "ザ・マン": "the man", "バイ・ザ・ドア": "by the door", "イング": "-ing", "ア・グッド・ウェイ": "a good way"})


def render(no):
    L = next(x for x in LESSONS if x["no"] == no)
    sys.modules["grammar_lessons"] = types.SimpleNamespace(LESSONS=[L])
    gr.lesson = sr.build
    OUT.mkdir(parents=True, exist_ok=True)
    return gr.render(0, no, OUT / f"yasashii_{no:03d}.mp4")


if __name__ == "__main__":
    import subprocess
    for a in sys.argv[1:] or ["1"]:
        out, _ = render(int(a))
        print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                             capture_output=True, text=True).stdout.strip())
