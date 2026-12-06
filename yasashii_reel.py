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
        right_b = right_t = -1e9  # この行で最後に置いた札の右端(下・上)。重なるときは右へずらす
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
                    lx = max(lx, right_b + 8); right_b = lx + lw
                    g.rounded_rectangle([lx, ly, lx + lw, ly + lh], lh // 2, fill=GREEN + (255,))
                    g.text((lx + lw / 2, ly + lh / 2), lab, font=lf, fill=(255, 255, 255, 255), anchor="mm")
            if sub and f"in:{main}" in show:  # カタマリの中の札(上・オレンジ)
                lab = labels.get(sub, sub)
                lw, lh = gr.text_w(sf, lab) + 26, 38
                lx, ly = x + lead + (w - lead) / 2 - lw / 2, yy - top - 6
                lx = max(lx, right_t + 8); right_t = lx + lw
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

LESSONS += [
    dict(no=4, theme="不定詞の主語(To 〜)",
         hook=("文頭の To、", "訳せる?"),
         en="To keep a diary every day is not easy.",
         lines=[[("(To keep", "S|V'"), (" a diary", "S|O'"), (" every day)", "S|M'")],
                [("is", "V"), (" not easy.", "C")]],
         labels={"S": "S(〜すること)"},
         steps=[
             ("01", "To", "文頭の To + 動詞は", "*〜すること*", {"S"},
              "いちばん最初の、トゥー・キープ。文の頭の、トゥーと動詞は、*「すること」*。ここから、主語のカタマリです。"),
             ("02", "動詞", "文の動詞は", "*is*", {"S", "V", "C"},
              "文の動詞は、イズ。その手前までが*主語*。日記をつけることは、*簡単ではない*、という文です。"),
             ("03", "中", "カタマリの中も", "*V′ O′ M′*", {"S", "V", "C", "in:S"},
              "カタマリの中は、トゥー・キープが*動詞の働き*。ア・ダイアリーが目的語。エブリ・デイが、毎日、と説明しています。"),
         ],
         ja=["*毎日日記をつけること*は、", "*簡単ではない*。"],
         ja_say="毎日日記をつけることは、簡単ではない。",
         q=dict(en=["To learn a new language", "takes time."],
                chs=[["新しい言語を学ぶことは、", "時間がかかる"],
                     ["新しい言語を学ぶために、", "時間をとる"]],
                answer=1)),
    dict(no=5, theme="疑問詞 + to 不定詞",
         hook=("what to say、", "訳せる?"),
         en="I don't know what to say to her.",
         lines=[[("I", "S"), (" don't know", "V")],
                [("(what", "O|O'"), (" to say", "O|V'"), (" to her)", "O|M'")]],
         labels={"O": "O(何を〜すべきか)"},
         steps=[
             ("01", "SV", "まずは", "*I don't know*", {"S", "V"},
              "まず、アイ・ドント・ノウ。わたしは、知らない。何を知らないのかが、うしろに来ます。"),
             ("02", "what to", "what + to + 動詞は", "*何を〜すべきか*", {"S", "V", "O"},
              "ワット・トゥー・セイは、*何を言うべきか*。疑問詞とトゥーのセットは、*べきか*、と訳します。"),
             ("03", "中", "カタマリの中も", "*O′ V′ M′*", {"S", "V", "O", "in:O"},
              "カタマリの中は、ワットが目的語、トゥー・セイが*動詞の働き*。トゥー・ハーが、彼女に、と説明しています。"),
         ],
         ja=["彼女に*何を言うべきか*、", "わからない。"],
         ja_say="彼女に、何を言うべきか、わからない。",
         q=dict(en=["Please tell me", "where to put this box."],
                chs=[["この箱を、どこに置けばいいか", "教えてください"],
                     ["この箱を置いた場所を", "教えてください"]],
                answer=1)),
    dict(no=6, theme="名詞のうしろの to 不定詞(形容詞的用法)",
         hook=("この to、", "何を説明してる?"),
         en="She has a lot of work to finish today.",
         lines=[[("She", "S"), (" has", "V"), (" a lot of work", "O")],
                [("(to finish", "M|V'"), (" today)", "M|M'")]],
         labels={"M": "M(名詞を説明)"},
         steps=[
             ("01", "SVO", "まずは", "*She has a lot of work*", {"S", "V", "O"},
              "主語はシー、動詞はハズ。彼女には、*たくさんの仕事*がある。ここで文は、一度完成しています。"),
             ("02", "to", "名詞のうしろの to は", "*〜するべき*", {"S", "V", "O", "M"},
              "そのうしろの、トゥー・フィニッシュ。名詞のうしろのトゥーは、*「するべき」*と、前の名詞を説明します。"),
             ("03", "中", "カタマリの中も", "*V′ と M′*", {"S", "V", "O", "M", "in:M"},
              "カタマリの中は、トゥー・フィニッシュが*動詞の働き*。トゥデイが、今日、と説明しています。"),
         ],
         ja=["彼女には、*今日終わらせるべき*", "仕事がたくさんある。"],
         ja_say="彼女には、今日終わらせるべき仕事が、たくさんある。",
         q=dict(en=["I have no time", "to watch TV this week."],
                chs=[["今週は、テレビを見る", "時間がない"],
                     ["今週は、テレビを見るために", "時間をつくらない"]],
                answer=1)),
]
sr.DISP.update({"トゥー・キープ": "to keep", "ア・ダイアリー": "a diary", "エブリ・デイ": "every day", "アイ・ドント・ノウ": "I don't know",
                "ワット・トゥー・セイ": "what to say", "トゥー・セイ": "to say", "トゥー・ハー": "to her", "トゥー・フィニッシュ": "to finish",
                "シー": "She", "ハズ": "has", "トゥデイ": "today", "トゥー": "to"})

LESSONS += [
    dict(no=7, theme="疑問詞 how の名詞節", hook=("この how、", "どう訳す?"),
         en="I don't know how she solved the problem.",
         lines=[[("I", "S"), (" don't know", "V")], [("(how", "O|M'"), (" she", "O|S'"), (" solved", "O|V'"), (" the problem)", "O|O'")]],
         labels={"O": "O(どのように〜か)"},
         steps=[("01", "SV", "まずは", "*I don't know*", {"S", "V"}, "まず、アイ・ドント・ノウ。わたしは、知らない。何を知らないのかが、うしろに来ます。"),
                ("02", "how", "how のカタマリは", "*どのように〜か*", {"S", "V", "O"}, "ハウから最後までが、*どのように、か*。ドント・ノウの*目的語*です。"),
                ("03", "中", "カタマリの中も", "*S′ V′ O′*", {"S", "V", "O", "in:O"}, "カタマリの中は、彼女を表すシーが、*小さな主語*。ソルブドが動詞、ザ・プロブレムが目的語です。")],
         ja=["彼女が*どのように*その問題を", "解いたのか、わからない。"],
         ja_say="彼女がどのように、その問題を解いたのか、わからない。",
         q=dict(en=["Do you know why", "the store is closed?"],
                chs=[["その店がなぜ閉まっているか、", "知っていますか"], ["あなたは知っていますか。なぜ?", "その店は閉まっている"]], answer=1)),
    dict(no=8, theme="whether の名詞節(〜かどうか)", hook=("文頭の Whether、", "訳せる?"),
         en="Whether we win or lose is not important.",
         lines=[[("(Whether", "S"), (" we", "S|S'"), (" win or lose)", "S|V'")], [("is", "V"), (" not important.", "C")]],
         labels={"S": "S(〜かどうか)"},
         steps=[("01", "動詞", "文の動詞は", "*is*", {"S", "V", "C"}, "動詞は、ウィンと、ルーズと、イズ。文の動詞は、いちばんうしろの、*イズ*。その手前までが、*主語*です。"),
                ("02", "Whether", "主語の Whether は", "*〜かどうか*", {"S", "V", "C"}, "主語になっているウェザーは、*かどうか*。勝つか負けるか、ということ。"),
                ("03", "中", "カタマリの中も", "*S′ と V′*", {"S", "V", "C", "in:S"}, "カタマリの中は、ウィーが小さな主語、ウィン・オア・ルーズが動詞。勝つか負けるかは、*大切ではない*。")],
         ja=["*勝つか負けるかは*、", "大切ではない。"],
         ja_say="勝つか負けるかは、大切ではない。",
         q=dict(en=["Whether he comes or not", "doesn't matter."],
                chs=[["彼が来るかどうかは、", "問題ではない"], ["彼が来ても来なくても、", "何も起きない"]], answer=1)),
    dict(no=9, theme="ask O if 〜(〜かどうか)", hook=("この if、", "もし?"),
         en="My sister asked me if I could help her.",
         lines=[[("My sister", "S"), (" asked", "V"), (" me", "O")], [("(if", "X|"), (" I", "X|S'"), (" could help", "X|V'"), (" her)", "X|O'")]],
         labels={"O": "O(私に)", "X": "O(〜かどうか)"},
         steps=[("01", "SVO", "まずは", "*姉は私に尋ねた*", {"S", "V", "O"}, "マイ・シスター・アスクト・ミー。姉は、わたしに、*たずねた*。何をたずねたのかが、うしろに来ます。"),
                ("02", "if", "asked のうしろの if は", "*〜かどうか*", {"S", "V", "O", "X"}, "たずねた、のうしろのイフは、*もし*ではなく、*かどうか*。たずねた内容です。"),
                ("03", "中", "カタマリの中も", "*S′ V′ O′*", {"S", "V", "O", "X", "in:X"}, "カタマリの中は、アイが小さな主語、クッド・ヘルプが動詞、ハーが目的語です。")],
         ja=["姉は私に、*手伝ってくれるかどうか*", "たずねた。"],
         ja_say="姉はわたしに、手伝ってくれるかどうか、たずねた。",
         q=dict(en=["I wonder if it will", "rain tomorrow."],
                chs=[["明日、雨が降るかどうか", "気になる"], ["もし明日雨が降ったら、", "不思議に思う"]], answer=1)),
]
sr.DISP.update({"ハウ": "how", "ソルブド": "solved", "ザ・プロブレム": "the problem", "ウィン": "win", "ルーズ": "lose", "ウェザー": "Whether",
                "ウィー": "we", "ウィン・オア・ルーズ": "win or lose", "マイ・シスター・アスクト・ミー": "My sister asked me", "イフ": "if",
                "アイ": "I", "クッド・ヘルプ": "could help", "ハー": "her"})


# ---------- 12/2 分(No.10〜12) ----------
LESSONS += [
    dict(no=10, theme="主語を説明する who(関係代名詞)", hook=("この who、", "だれ?"),
         en="The man who lives next door is a doctor.",
         lines=[[("The man", "S"), (" (who", "S|S'"), (" lives", "S|V'")], [(" next door)", "S|M'")], [("is", "V"), (" a doctor.", "C")]],
         labels={"S": "S(となりに住む男性)"},
         steps=[("01", "動詞", "文の動詞は", "*is*", {"S", "V", "C"}, "動詞は、リブズと、イズ。文の動詞は、*イズ*。その手前までが、長い*主語*です。"),
                ("02", "who", "man のうしろの who は", "*どんな人か*", {"S", "V", "C"}, "ザ・マンのすぐあとのフーは、*どんな男性か*の説明。となりに住んでいる男性、です。"),
                ("03", "中", "カタマリの中も", "*S′ V′ M′*", {"S", "V", "C", "in:S"}, "カタマリの中は、フーが小さな主語、リブズが動詞、ネクスト・ドアが修飾。となりに住む男性は、*お医者さん*です。")],
         ja=["*となりに住んでいる*男性は、", "お医者さんだ。"],
         ja_say="となりに住んでいる男性は、お医者さんだ。",
         q=dict(en=["The girl who is singing", "is my cousin."],
                chs=[["その女の子は歌っていて、", "わたしのいとこでもある"], ["歌っている女の子は、", "わたしのいとこだ"]], answer=2)),
    dict(no=11, theme="think のうしろの that(〜ということ)", hook=("この that、", "あれ?"),
         en="I think that this book is too difficult for beginners.",
         lines=[[("I", "S"), (" think", "V")], [("(that", "O|"), (" this book", "O|S'"), (" is", "O|V'")], [(" too difficult", "O|C'"), (" for beginners)", "O|M'")]],
         labels={"O": "O(〜ということ)"},
         steps=[("01", "SV", "まずは", "*I think*", {"S", "V"}, "まず、アイ・シンク。わたしは、思う。何を思うのかが、うしろに来ます。"),
                ("02", "that", "think のうしろの that は", "*〜ということ*", {"S", "V", "O"}, "シンクのうしろのザットは、*あれ*ではなく、*ということ*。思った内容のカタマリで、*目的語*です。"),
                ("03", "中", "カタマリの中も", "*S′ V′ C′*", {"S", "V", "O", "in:O"}, "カタマリの中は、ディス・ブックが小さな主語、イズが動詞、トゥー・ディフィカルトが補語。初心者には、*むずかしすぎる*。")],
         ja=["この本は、初心者には", "*むずかしすぎる*と思う。"],
         ja_say="この本は、初心者には、むずかしすぎると思う。",
         q=dict(en=["She said that the meeting", "was canceled."],
                chs=[["彼女は、会議が中止に", "なったと言った"], ["彼女はあの会議を言って、", "中止にした"]], answer=1)),
    dict(no=12, theme="when のカタマリ(〜したとき)は飾り", hook=("この when、", "いつ?"),
         en="When I got home, my dog was sleeping on the sofa.",
         lines=[[("[When", "M|"), (" I", "M|S'"), (" got", "M|V'"), (" home],", "M|M'")], [("my dog", "S"), (" was sleeping", "V")], [(" on the sofa.", "X")]],
         labels={"M": "M(〜したとき)", "X": "M(ソファの上で)"},
         steps=[("01", "when", "文頭の When は", "*〜したとき*", {"M"}, "いちばん最初のウェン。ここは、*いつ?*ではなく、*したとき*。カンマまでが、文の飾りです。"),
                ("02", "SV", "カンマのあとが", "*本当の主語と動詞*", {"M", "S", "V", "X"}, "カンマのあとの、マイ・ドッグが主語、ワズ・スリーピングが動詞。犬は、*眠っていた*。"),
                ("03", "中", "カタマリの中も", "*S′ V′ M′*", {"M", "S", "V", "X", "in:M"}, "カタマリの中は、アイが小さな主語、ガットが動詞、ホームが修飾。*家に着いたとき*、です。")],
         ja=["*家に帰ったとき*、", "うちの犬はソファで眠っていた。"],
         ja_say="家に帰ったとき、うちの犬は、ソファで眠っていた。",
         q=dict(en=["Call me when you arrive", "at the station."],
                chs=[["いつ駅に着くのか、", "わたしに電話して"], ["駅に着いたら、", "わたしに電話して"]], answer=2)),
]
sr.DISP.update({"リブズ": "lives", "イズ": "is", "ザ・マン": "The man", "フー": "who", "ネクスト・ドア": "next door",
                "アイ・シンク": "I think", "シンク": "think", "ザット": "that", "ディス・ブック": "this book", "トゥー・ディフィカルト": "too difficult",
                "ウェン": "When", "マイ・ドッグ": "my dog", "ワズ・スリーピング": "was sleeping", "ガット": "got", "ホーム": "home"})



# ---------- 12/3 分(No.13〜15) ----------
LESSONS += [
    dict(no=13, theme="is のあとの to(〜すること)", hook=("この to、", "どう訳す?"),
         en="My dream is to open a small café.",
         lines=[[("My dream", "S"), (" is", "V")], [("(to open", "C|V'"), (" a small café)", "C|O'")]],
         labels={"C": "C(〜すること)"},
         steps=[("01", "SV", "まずは", "*My dream is*", {"S", "V"}, "マイ・ドリーム・イズ。わたしの夢は、と始まります。夢がなんなのかが、うしろに来ます。"),
                ("02", "to", "is のあとの to は", "*〜すること*", {"S", "V", "C"}, "イズのあとのトゥー・オープンは、*開くこと*。夢の中身で、*補語*です。"),
                ("03", "中", "カタマリの中も", "*V′ と O′*", {"S", "V", "C", "in:C"}, "カタマリの中は、オープンが動詞、ア・スモール・カフェが目的語。*小さなカフェを開くこと*、です。")],
         ja=["わたしの夢は、", "*小さなカフェを開くこと*だ。"],
         ja_say="わたしの夢は、小さなカフェを開くことだ。",
         q=dict(en=["His plan is to study", "abroad next year."],
                chs=[["彼の計画は、来年", "留学することだ"], ["彼は来年留学するために、", "計画を立てている"]], answer=1)),
    dict(no=14, theme="文のうしろの to(〜するために)", hook=("この to、", "何のため?"),
         en="I got up early to catch the first train.",
         lines=[[("I", "S"), (" got up", "V"), (" early", "X")], [("(to catch", "M|V'"), (" the first train)", "M|O'")]],
         labels={"M": "M(〜するために)", "X": "M(早く)"},
         steps=[("01", "SV", "まずは", "*I got up early*", {"S", "V", "X"}, "アイ・ガット・アップ・アーリー。わたしは、早く起きた。ここで、文は一度できあがっています。"),
                ("02", "to", "うしろの to は", "*〜するために*", {"S", "V", "X", "M"}, "そのあとのトゥー・キャッチは、*つかまえるために*。なんのために早く起きたのか、の説明です。"),
                ("03", "中", "カタマリの中も", "*V′ と O′*", {"S", "V", "X", "M", "in:M"}, "カタマリの中は、キャッチが動詞、ザ・ファースト・トレインが目的語。*始発電車に乗るために*、です。")],
         ja=["*始発電車に乗るために*、", "早く起きた。"],
         ja_say="始発電車に乗るために、早く起きた。",
         q=dict(en=["She went to the library", "to return a book."],
                chs=[["彼女は、本を返す", "図書館へ行った"], ["彼女は、本を返すために", "図書館へ行った"]], answer=2)),
    dict(no=15, theme="前置詞のうしろの -ing(〜すること)", hook=("この -ing、", "どう訳す?"),
         en="She is good at drawing animals.",
         lines=[[("She", "S"), (" is", "V"), (" good", "C")], [("(at", "M|"), (" drawing", "M|V'"), (" animals)", "M|O'")]],
         labels={"M": "M(〜することが)"},
         steps=[("01", "SVC", "まずは", "*She is good*", {"S", "V", "C"}, "シー・イズ・グッド。彼女は、じょうずだ。なにがじょうずなのかが、うしろに来ます。"),
                ("02", "at", "前置詞のうしろの -ing は", "*〜すること*", {"S", "V", "C", "M"}, "アットのうしろのドローイングは、*描くこと*。前置詞のうしろの、イング形は、*すること*です。"),
                ("03", "中", "カタマリの中も", "*V′ と O′*", {"S", "V", "C", "M", "in:M"}, "カタマリの中は、ドローイングが動詞、アニマルズが目的語。*動物を描くことが*、じょうずです。")],
         ja=["彼女は、", "*動物を描くことが*じょうずだ。"],
         ja_say="彼女は、動物を描くことが、じょうずだ。",
         q=dict(en=["He is interested in", "learning Korean."],
                chs=[["彼は、韓国語を学ぶことに", "興味がある"], ["彼は韓国語を学んでいて、", "おもしろい人だ"]], answer=1)),
]
sr.DISP.update({"マイ・ドリーム・イズ": "My dream is", "イズ": "is", "トゥー・オープン": "to open", "オープン": "open", "ア・スモール・カフェ": "a small café",
                "アイ・ガット・アップ・アーリー": "I got up early", "トゥー・キャッチ": "to catch", "キャッチ": "catch", "ザ・ファースト・トレイン": "the first train",
                "シー・イズ・グッド": "She is good", "アット": "at", "ドローイング": "drawing", "アニマルズ": "animals"})
LESSONS += [
    dict(no=16, theme="名詞のうしろの to(〜するべき)", hook=("この to、", "どう訳す?"),
         en="I have a lot of homework to do.",
         lines=[[("I", "S"), (" have", "V"), (" a lot of homework", "O")], [("(to do)", "M|V'")]],
         labels={"M": "M(〜するべき)"},
         steps=[("01", "SVO", "まずは", "*I have a lot of homework*", {"S", "V", "O"}, "アイ・ハブ・ア・ロット・オブ・ホームワーク。わたしには、たくさんの宿題がある。ここで、文は一度できあがっています。"),
                ("02", "to", "名詞のうしろの to は", "*〜するべき*", {"S", "V", "O", "M"}, "そのあとのトゥー・ドゥーは、*やるべき*。前の宿題を、うしろから説明しています。"),
                ("03", "中", "カタマリの中は", "*V′*", {"S", "V", "O", "M", "in:M"}, "カタマリの中は、ドゥーが動詞。*やるべき宿題が、たくさんある*、です。")],
         ja=["わたしには、", "*やるべき宿題*がたくさんある。"],
         ja_say="わたしには、やるべき宿題が、たくさんある。",
         q=dict(en=["She needs something", "to drink."],
                chs=[["彼女は、なにか", "飲むものが必要だ"], ["彼女は、飲むために", "なにかを必要とした"]], answer=1)),
    dict(no=17, theme="文の頭の -ing(〜すること)", hook=("文の頭の -ing、", "どう訳す?"),
         en="Walking every day is good for your health.",
         lines=[[("(Walking", "S|V'"), (" every day)", "S|M'")], [("is", "V"), (" good", "C")], [("for your health.", "X")]],
         labels={"S": "S(〜すること)", "X": "M(健康に)"},
         steps=[("01", "-ing", "文の頭の -ing は", "*〜すること*", {"S"}, "いちばん最初のウォーキング。文の頭のイング形は、*すること*。歩くこと、が主語です。"),
                ("02", "動詞", "文の動詞は", "*is*", {"S", "V", "C"}, "動詞は、イズ。歩くことは、*よい*、と続きます。"),
                ("03", "中", "カタマリの中も", "*V′ と M′*", {"S", "V", "C", "X", "in:S"}, "カタマリの中は、ウォーキングが動詞、エブリ・デイが修飾。*毎日歩くこと*は、健康によい、です。")],
         ja=["*毎日歩くこと*は、", "健康によい。"],
         ja_say="毎日歩くことは、健康によい。",
         q=dict(en=["Cooking for friends", "makes me happy."],
                chs=[["友だちのために料理することは、", "わたしを幸せにする"], ["友だちのための料理人が、", "わたしを幸せにする"]], answer=1)),
    dict(no=18, theme="if の中は現在形", hook=("tomorrow なのに", "rains?"),
         en="If it rains tomorrow, we will stay home.",
         lines=[[("(If", "M|"), (" it", "M|S'"), (" rains", "M|V'"), (" tomorrow),", "M|M'")], [("we", "S"), (" will stay", "V"), (" home.", "X")]],
         labels={"M": "M(もし〜なら)", "X": "M(家に)"},
         steps=[("01", "If", "文の頭の If は", "*もし〜なら*", {"M"}, "いちばん最初のイフ。*もし、雨が降ったら*、という条件のカタマリです。"),
                ("02", "SV", "カンマのあとに", "*本当の主語と動詞*", {"M", "S", "V", "X"}, "カンマのあとの、ウィー・ウィル・ステイが、文の主語と動詞。わたしたちは、家にいる、です。"),
                ("03", "rains", "未来の話でも", "*rains(現在形)*", {"M", "S", "V", "X", "in:M"}, "トゥモローなのに、レインズ。条件のイフの中は、*未来のことでも、現在形*を使います。")],
         ja=["*もし明日雨が降ったら*、", "わたしたちは家にいる。"],
         ja_say="もし、あした雨が降ったら、わたしたちは、家にいる。",
         q=dict(en=["If you finish early,", "please call me."],
                chs=[["もし早く終わったら、", "電話してね"], ["早く終わったのなら、", "電話してくれた"]], answer=1)),
]
sr.DISP.update({"アイ・ハブ・ア・ロット・オブ・ホームワーク": "I have a lot of homework", "トゥー・ドゥー": "to do", "ドゥー": "do",
                "ウォーキング": "Walking", "エブリ・デイ": "every day", "イフ": "If", "ウィー・ウィル・ステイ": "we will stay",
                "トゥモロー": "tomorrow", "レインズ": "rains"})
LESSONS += [
    dict(no=19, theme="as 〜 as(同じくらい)", hook=("as tall as、", "どう訳す?"),
         en="My brother is as tall as my father.",
         lines=[[("My brother", "S"), (" is", "V"), (" as tall", "C")], [("(as my father)", "M")]],
         labels={"C": "C(同じくらい背が高い)", "M": "M(〜と)"},
         steps=[("01", "SVC", "まずは", "*My brother is as tall*", {"S", "V", "C"}, "マイ・ブラザー・イズ・アズ・トール。兄は、同じくらい、背が高い。だれと同じくらいかが、うしろに来ます。"),
                ("02", "as", "うしろの as は", "*〜と*", {"S", "V", "C", "M"}, "うしろのアズ・マイ・ファーザーは、*父と*。比べる相手です。"),
                ("03", "訳", "as と as で", "*同じくらい*", {"S", "V", "C", "M"}, "アズとアズではさむと、*同じくらい*。兄は、*父と同じくらい背が高い*、です。")],
         ja=["兄は、", "*父と同じくらい*背が高い。"],
         ja_say="兄は、父と、同じくらい、背が高い。",
         q=dict(en=["This box is as heavy as", "that one."],
                chs=[["この箱は、あの箱と", "同じくらい重い"], ["この箱は、あの箱より", "ずっと重い"]], answer=1)),
    dict(no=20, theme="have been to(行ったことがある)", hook=("have been to、", "どう訳す?"),
         en="I have been to Kyoto three times.",
         lines=[[("I", "S"), (" have been", "V")], [("to Kyoto", "M"), (" three times.", "X")]],
         labels={"V": "V(行ったことがある)", "M": "M(京都に)", "X": "M(3回)"},
         steps=[("01", "have been", "have been to は", "*行ったことがある*", {"S", "V", "M"}, "アイ・ハブ・ビーン・トゥー。ハブ・ビーン・トゥーは、*行ったことがある*。いる、ではありません。"),
                ("02", "回数", "うしろの three times は", "*3回*", {"S", "V", "M", "X"}, "うしろのスリー・タイムズは、*3回*。経験の回数を表します。"),
                ("03", "訳", "まとめると", "*3回行ったことがある*", {"S", "V", "M", "X"}, "まとめると、わたしは、京都に、*3回行ったことがある*、です。")],
         ja=["わたしは、京都に", "*3回行ったことがある*。"],
         ja_say="わたしは、京都に、3回、行ったことがある。",
         q=dict(en=["Have you ever been to", "Hokkaido?"],
                chs=[["北海道に、", "行ったことはある?"], ["北海道に、", "今いるの?"]], answer=1)),
    dict(no=21, theme="受け身 was written by", hook=("was written by、", "どう訳す?"),
         en="This song was written by a high school student.",
         lines=[[("This song", "S"), (" was written", "V")], [("(by a high school student).", "M")]],
         labels={"V": "V(書かれた)", "M": "M(〜によって)"},
         steps=[("01", "受け身", "was written は", "*書かれた*", {"S", "V"}, "ディス・ソング・ワズ・リトゥン。ワズと過去分詞で、*受け身*。この歌は、*書かれた*、です。"),
                ("02", "by", "by のあとは", "*だれによって*", {"S", "V", "M"}, "うしろのバイ・ア・ハイスクール・スチューデントは、*高校生によって*。書いた人を表します。"),
                ("03", "訳", "自然な日本語では", "*高校生が書いた*", {"S", "V", "M"}, "そのままだと、高校生によって書かれた。自然な日本語にすると、*この歌は、高校生が書いた*、となります。")],
         ja=["この歌は、", "*高校生が書いた*。"],
         ja_say="この歌は、高校生が、書いた。",
         q=dict(en=["This bridge was built", "100 years ago."],
                chs=[["この橋は、", "100年前に建てられた"], ["この橋は、", "100年前に建て始めた"]], answer=1)),
]
sr.DISP.update({"マイ・ブラザー・イズ・アズ・トール": "My brother is as tall", "アズ・マイ・ファーザー": "as my father", "アズ": "as",
                "アイ・ハブ・ビーン・トゥー": "I have been to", "ハブ・ビーン・トゥー": "have been to", "スリー・タイムズ": "three times",
                "ディス・ソング・ワズ・リトゥン": "This song was written", "ワズ": "was", "バイ・ア・ハイスクール・スチューデント": "by a high school student"})
LESSONS += [
    dict(no=22, theme="比較級 more 〜 than", hook=("more interesting than、", "どう訳す?"),
         en="This book is more interesting than the movie.",
         lines=[[("This book", "S"), (" is", "V")], [("more interesting", "C")], [("(than the movie).", "M")]],
         labels={"C": "C(もっとおもしろい)", "M": "M(〜より)"},
         steps=[("01", "SVC", "まずは", "*This book is*", {"S", "V"}, "ディス・ブック・イズ。この本は、と始まります。"),
                ("02", "more", "more interesting は", "*もっとおもしろい*", {"S", "V", "C"}, "モア・インタレスティングは、*もっとおもしろい*。長い形容詞は、モアをつけて比べます。"),
                ("03", "than", "than のあとは", "*比べる相手*", {"S", "V", "C", "M"}, "ザン・ザ・ムービーは、*映画より*。この本は、*映画よりおもしろい*、です。")],
         ja=["この本は、", "*映画よりおもしろい*。"],
         ja_say="この本は、映画より、おもしろい。",
         q=dict(en=["This question is more", "difficult than the last one."],
                chs=[["この問題は、前の問題より", "むずかしい"], ["この問題は、前の問題と", "同じくらいむずかしい"]], answer=1)),
    dict(no=23, theme="There are(〜がある)", hook=("There are、", "「そこに」?"),
         en="There are three parks near my house.",
         lines=[[("There are", "V"), (" three parks", "S")], [("(near my house).", "M")]],
         labels={"V": "V(ある)", "S": "S(3つの公園)", "M": "M(家の近くに)"},
         steps=[("01", "There", "There are は", "*〜がある*", {"V"}, "ゼア・アー。ここのゼアは、そこに、ではなく、*がある*、という合図です。"),
                ("02", "主語", "主語は", "*are のうしろ*", {"V", "S"}, "主語は、アーのうしろの、スリー・パークス。*3つの公園が*、あります。"),
                ("03", "near", "near のカタマリは", "*場所*", {"V", "S", "M"}, "ニア・マイ・ハウスは、*家の近くに*。家の近くに、公園が3つある、です。")],
         ja=["家の近くに、", "*公園が3つある*。"],
         ja_say="家の近くに、公園が、3つある。",
         q=dict(en=["There is a cat", "under the table."],
                chs=[["テーブルの下に、", "ねこがいる"], ["そこのテーブルの下で、", "ねこが寝ている"]], answer=1)),
    dict(no=24, theme="let 人 動詞(〜させてくれる)", hook=("let me use、", "どう訳す?"),
         en="My mother let me use her car.",
         lines=[[("My mother", "S"), (" let", "V"), (" me", "O")], [("(use", "C|V'"), (" her car)", "C|O'")]],
         labels={"V": "V(させてくれた)", "C": "C(〜するのを)"},
         steps=[("01", "let", "let は", "*〜させてくれる*", {"S", "V", "O"}, "マイ・マザー・レット・ミー。レットは、*させてくれる*。母は、わたしに、させてくれた、です。"),
                ("02", "原形", "me のあとは", "*動詞の原形*", {"S", "V", "O", "C"}, "ミーのあとの、ユーズ。トゥーはつかず、*動詞の原形*がきます。"),
                ("03", "中", "カタマリの中も", "*V′ と O′*", {"S", "V", "O", "C", "in:C"}, "カタマリの中は、ユーズが動詞、ハー・カーが目的語。*車を使わせてくれた*、です。")],
         ja=["母は、わたしに", "*車を使わせてくれた*。"],
         ja_say="母は、わたしに、車を、使わせてくれた。",
         q=dict(en=["Please let me know", "your answer."],
                chs=[["あなたの答えを、", "わたしに教えてください"], ["わたしは、あなたの答えを", "知っています"]], answer=1)),
]
sr.DISP.update({"ディス・ブック・イズ": "This book is", "モア・インタレスティング": "more interesting", "ザン・ザ・ムービー": "than the movie",
                "ゼア・アー": "There are", "ゼア": "There", "アー": "are", "スリー・パークス": "three parks", "ニア・マイ・ハウス": "near my house",
                "マイ・マザー・レット・ミー": "My mother let me", "レット": "let", "ミー": "me", "ユーズ": "use", "トゥー": "to", "ハー・カー": "her car"})
LESSONS += [
    dict(no=25, theme="be going to(〜するつもり)", hook=("am going to、", "「行っている」?"),
         en="I am going to visit my aunt this weekend.",
         lines=[[("I", "S"), (" am going to visit", "V")], [("my aunt", "O"), (" this weekend.", "X")]],
         labels={"V": "V(〜するつもり)", "X": "M(今週末)"},
         steps=[("01", "be going to", "am going to は", "*〜するつもり*", {"S", "V"}, "アイ・アム・ゴーイング・トゥー。ここは、行っている、ではなく、*するつもり*。これからの予定です。"),
                ("02", "visit", "うしろの visit は", "*たずねる*", {"S", "V", "O"}, "うしろのビジット・マイ・アント。*おばをたずねる*、です。"),
                ("03", "いつ", "this weekend は", "*今週末*", {"S", "V", "O", "X"}, "ディス・ウィークエンドは、*今週末*。今週末に、おばをたずねるつもりだ、です。")],
         ja=["今週末、", "*おばをたずねるつもりだ*。"],
         ja_say="今週末、おばを、たずねるつもりだ。",
         q=dict(en=["It is going to rain", "this afternoon."],
                chs=[["今日の午後は、", "雨が降りそうだ"], ["雨は、午後に", "どこかへ行く"]], answer=1)),
    dict(no=26, theme="because のカタマリ(〜なので)は飾り", hook=("because、", "どこまで?"),
         en="I stayed home because it was raining.",
         lines=[[("I", "S"), (" stayed", "V"), (" home", "X")], [("(because", "M|"), (" it", "M|S'"), (" was raining)", "M|V'")]],
         labels={"X": "M(家に)", "M": "M(〜なので)"},
         steps=[("01", "SV", "まずは", "*I stayed home*", {"S", "V", "X"}, "アイ・ステイド・ホーム。わたしは、家にいた。ここで文はできあがっています。"),
                ("02", "because", "because のカタマリは", "*〜なので*", {"S", "V", "X", "M"}, "ビコーズのカタマリは、*なので*、という理由。文を説明する*飾り*です。"),
                ("03", "中", "カタマリの中も", "*S′ と V′*", {"S", "V", "X", "M", "in:M"}, "カタマリの中は、イットが主語、ワズ・レイニングが動詞。*雨が降っていたので*、家にいた、です。")],
         ja=["*雨が降っていたので*、", "家にいた。"],
         ja_say="雨が、降っていたので、家にいた。",
         q=dict(en=["She was happy because", "she passed the test."],
                chs=[["テストに受かったので、", "彼女はうれしかった"], ["彼女はうれしかったので、", "テストに受かった"]], answer=1)),
    dict(no=27, theme="最上級 the -est in", hook=("the tallest、", "どう訳す?"),
         en="This is the tallest building in the city.",
         lines=[[("This", "S"), (" is", "V")], [("the tallest building", "C")], [("(in the city).", "M")]],
         labels={"C": "C(いちばん高いビル)", "M": "M(〜の中で)"},
         steps=[("01", "SVC", "まずは", "*This is*", {"S", "V"}, "ディス・イズ。これは、と始まります。"),
                ("02", "-est", "the tallest は", "*いちばん高い*", {"S", "V", "C"}, "ザ・トーレスト・ビルディング。エスト、がつくと*いちばん*。*いちばん高いビル*です。"),
                ("03", "in", "in the city は", "*どの中で?*", {"S", "V", "C", "M"}, "イン・ザ・シティは、*町の中で*。これは、*町でいちばん高いビル*だ、です。")],
         ja=["これは、", "*町でいちばん高いビル*だ。"],
         ja_say="これは、町で、いちばん、高いビルだ。",
         q=dict(en=["She is the fastest runner", "in our class."],
                chs=[["彼女は、わたしたちのクラスで", "いちばん足が速い"], ["彼女は、わたしたちのクラスより", "速く走る"]], answer=1)),
]
sr.DISP.update({"アイ・アム・ゴーイング・トゥー": "I am going to", "ビジット・マイ・アント": "visit my aunt", "ディス・ウィークエンド": "this weekend",
                "アイ・ステイド・ホーム": "I stayed home", "ビコーズ": "because", "イット": "it", "ワズ・レイニング": "was raining",
                "ディス・イズ": "This is", "ザ・トーレスト・ビルディング": "the tallest building", "イン・ザ・シティ": "in the city"})



def render(no):
    L = next(x for x in LESSONS if x["no"] == no)
    sys.modules["grammar_lessons"] = types.SimpleNamespace(LESSONS=[L])
    gr.lesson = sr.build
    OUT.mkdir(parents=True, exist_ok=True)
    return gr.render(0, no, OUT / f"yasashii_{no:03d}.mp4")


import daily as _dy  # scripts_daily/yasashii_*.py の台本
_d = _dy.load("yasashii")
LESSONS += _d["LESSONS"]


def _no_sub(v):  # ₁ ₂ はフォントにない(□になる)ので 1 2 に
    if isinstance(v, str): return v.replace("₁", "1").replace("₂", "2")
    if isinstance(v, dict): return {_no_sub(k): _no_sub(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)): return type(v)(_no_sub(x) for x in v)
    return v


LESSONS[:] = [_no_sub(L) for L in LESSONS]
sr.DISP.update(_d["DISP"])


if __name__ == "__main__":
    import subprocess
    for a in sys.argv[1:] or ["1"]:
        out, _ = render(int(a))
        print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                             capture_output=True, text=True).stdout.strip())
