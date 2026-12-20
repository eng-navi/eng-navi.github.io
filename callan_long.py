"""QQ English のカランメソッド体験談(YouTube の横長・1920x1080・2026-12-20)。

    TTS_DRAFT=1 .venv-tts/bin/python callan_long.py test    # 最初の約1分(Kokoro・クレジット0)→ out/yt_explain/callan_test_draft.mp4
    .venv-tts/bin/python callan_long.py build               # 本番 → out/yt_explain/callan_review.mp4・_thumb.jpg・.txt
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
DRILL2 = [  # 最後にもう一度(過去形・現在完了・比較)
    ("Did you get up early this morning?", "Yes, I got up early this morning."),
    ("Have you ever been to Canada?", "No, I've never been to Canada."),
    ("Which is bigger, a cat or a horse?", "A horse is bigger than a cat."),
]
KEY = "callan_review"
A8 = "https://px.a8.net/svt/ejp?a8mat=3BDOYJ+662QYQ+4HHM+614CY"
META = dict(
    title="カランメソッドの効果|653レッスン受けた正直な感想と向いていない人【QQ English】",
    title_b="カランメソッドはきつい?|半年続けて TOEIC 850を超えた体験談【オンライン英会話】",
    thumb=("カランメソッド", "効果ときつい点を正直に", "653", "レッスンの感想"),
    tags="カランメソッド,カランメソッド 効果,カランメソッド きつい,カランメソッド 向いてない人,QQ English,QQイングリッシュ,オンライン英会話,瞬間英作文,スピーキング,TOEIC リスニング,発音矯正,英語 学び直し,聞き流しでも復習",
)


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
    if part == "test":
        return S, chapters

    def card(no, name, title, rows, say, chap=None, left=None):
        def c(b, t, D):
            ye.step_pill(b, t, no, name)
            if left: left(b, t, D)
            ye.right_card(b, t, title, rows, x=(1020 if left else 360), y=190, w=(800 if left else 1200), d=0.2)
        scene(c, [("ja", x) for x in say], chap=chap)

    # 効果
    card("03", "効果", "効果① 話すスピード", [("聞かれた瞬間に、", 44, False), ("*文で答えるくせ* がつく", 60, True)],
         ["1つめの効果は、*話すスピード*。聞かれた瞬間に、文で答えるくせがつきます。頭の中で、日本語から英語に直す時間が、なくなっていきます。"],
         chap="カランメソッドの効果3つ")
    card("03", "効果", "効果② リスニング", [("自分で言える音は、", 44, False), ("*聞き取れる*", 60, True)],
         ["2つめは、*リスニング*。先生の質問を、何百回も聞いて、すぐ自分の口でくり返します。自分で言える音は、聞き取れる。私は、TOEICのリスニングが、いちばん伸びました。"])
    card("03", "効果", "効果③ 発音", [("L と R、TH のズレを", 44, False), ("*その場で直してもらえる*", 56, True)],
         ["3つめは、*発音*。エルとアール、ティーエイチの音がずれると、先生が、その場で、テキパキ直してくれます。ひとりの練習では、気づけないところです。"])
    # きつい点
    card("04", "きつい点", "正直、きつかったこと", [("❶ 自由に話す時間は *ほとんどない*", 42, False), ("❷ テンポが速く、最初は *口が追いつかない*", 42, False),
                                                ("❸ 文法の説明も *英語*", 42, False)],
         ["ただし、きつい点もあります。答えの形が決まっていて、自由に話す時間は、ほとんどありません。テンポが速いので、最初は、口が追いつきません。それに、文法の説明も英語です。"],
         chap="カランメソッドがきつい点")
    card("05", "向き不向き", "向いている人・向いていない人", [("◯ 基礎はある *社会人の学び直し*", 42, False), ("◯ *話す・聞く* を速くしたい", 42, False),
                                                       ("△ 自由な会話を楽しみたい人", 42, False), ("△ まったくの初心者", 42, False)],
         ["向いているのは、大学受験くらいの基礎があって、*話す力と聞く力*を、一気に上げたい、学び直しの人。向いていないのは、自由な会話を楽しみたい人と、まったくの初心者です。",
          "合うかどうかは、1回やってみるのが、いちばん早いです。キューキューイングリッシュには、*無料体験*があるので、気になる人は、説明欄からどうぞ。"],
         chap="向いている人・向いていない人")
    # 無料体験の使い方
    card("06", "無料体験", "無料体験で見る2つ", [("❶ 先生のスピードに *ついていけるか*", 44, False), ("❷ 終わったあと *口が疲れたか*", 44, False)],
         ["無料体験では、2つを見てください。1つめ、先生のスピードに、ついていけるか。2つめ、25分終わったあと、*口が疲れた*と感じるか。疲れたなら、それだけ、英語を口に出せた証拠です。"],
         chap="無料体験で見るべき2つのこと")
    # もう一度体験
    scene(lambda b, t, D: (ye.step_pill(b, t, "07", "もう3問"),
                           ye.right_card(b, t, "最後に", [("もう3問、", 44, False), ("*2秒で、文で* 答えよう", 60, True)], x=560, y=300, w=800)),
          [("ja", "最後に、もう3問。2秒で、文で答えてみましょう。")], chap="もう3問、カランを体験")
    for i, (q, a) in enumerate(DRILL2, 3):
        tq = 0.08 + sr.dur("m", q) + 0.08 + 2.0
        scene(lambda b, t, D, q=q, a=a, i=i, tq=tq: (
            ye.step_pill(b, t, f"Q{i}", "2秒で答える"),
            ye.right_card(b, t, "先生", [(q, 50, True)], x=160, y=200, w=1600),
            ye.pause_tip(b, t, D, d=0.1 + sr.dur("m", q), x=760, y=520) if t < tq else None,
            ye.right_card(b, t, "答え", [(a, 50, True)], x=160, y=560, w=1600, d=tq) if t >= tq else None),
            [("m", q), ("gap", "2.0"), ("f", a), ("gap", "0.4")])
    # まとめ・次の一歩
    card("→", "次の一歩", "まとめ", [("カランは *英語の100本ノック*", 44, True), ("効果:話すスピード・リスニング・発音", 40, False),
                                   ("きつい点:自由に話せない・速い", 40, False), ("*今お得なキャンペーン中*", 46, True)],
         ["まとめです。カランメソッドは、*英語の100本ノック*。話すスピード、リスニング、発音が伸びる一方で、自由には話せず、テンポも速い練習です。",
          "いま、キューキューイングリッシュは、*お得なキャンペーン中*。無料体験もついているので、まずは1回、2秒で答える感覚を、試してみてください。くわしくは、説明欄に。"],
         chap="まとめと次の一歩", left=lambda b, t, D: sr.appear(b, proof, 110, 190, t, 0.1))
    return S, chapters


def write_txt(chapters, total):
    import yt_thumb
    stamp = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    chap = "\n".join(f"{stamp(t)} {c}" for t, c in chapters)
    desc = ("カランメソッドの効果と、きつい点・向いていない人を、653レッスン受けた私が正直に話します。\n"
            "QQ English で1日4コマ×約半年。TOEIC は 850 を超え、とくにリスニングが伸びました。聞き流しでも復習できるように、声だけでわかる説明にしています。\n\n"
            "動画では、カランの「先生の質問に2秒で、文で答える」練習を5問いっしょに体験できます。\n"
            "問題集で正解を選べても、聞かれてすぐ口から出すのは別の力。そこを反復で鍛えるのがカランメソッドです💡\n\n"
            "合うかどうかは、1回やってみるのがいちばん早いです。\n"
            "🎁 今お得なキャンペーン中:全プランの初月999円+無料体験つき(新規入会・条件あり。12/20時点)\n"
            f"👉 QQ English の無料体験\n{A8}\n\n"
            "無料体験では「先生のスピードについていけるか」「25分後に口が疲れたか」の2つを見てください。\n\n"
            f"📚 英語の復習・音声つきのページ(無料)\nhttps://eng-navi.github.io/?utm_source=youtube\n\n▼ チャプター\n{chap}\n\n"
            f"{gr.TRACKS[0]['credit']}\n\n※一部のリンクは広告(PR)です\n\n#カランメソッド #オンライン英会話 #英語の学び直し")
    pin = ("カランは合う・合わないがはっきり分かれる練習です。気になる人は、まず無料体験で「2秒で答える」感覚を試してみてください👇\n"
           f"{A8}\n(今お得なキャンペーン中・12/20時点 #PR)")
    txt = ye.OUT / f"{KEY}.txt"
    txt.write_text(f"タイトル:\n{META['title']}\n\nタイトル案B(ずらし):\n{META['title_b']}\n\n説明欄:\n{desc}\n\n"
                   f"タグ(任意。YouTube Studio →「すべて表示」→「タグ」欄に):\n{META['tags']}\n\n固定コメント(投稿後にコメントして「固定」):\n{pin}\n")
    yt_thumb.make(*META["thumb"], yt_thumb.pick(KEY), ye.OUT / f"{KEY}_thumb.jpg")
    print(txt, stamp(total))


if __name__ == "__main__":
    import subprocess
    part = sys.argv[1] if len(sys.argv) > 1 else "test"
    S, chapters = build(part)
    out = ye.render(S, ye.OUT / ("callan_test.mp4" if part == "test" else f"{KEY}.mp4"))
    if part != "test" and not gr.DRAFT: write_txt(chapters, sum(x[0] for x in S))
    print(out, round(sum(x[0] for x in S), 1))
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(Path(out).with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())
