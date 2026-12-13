"""差がつく英文読解(@seidoku.lab)のリールを、YouTube の横長の解説動画(1920x1080)にまとめる。

    python3 seidoku_long.py test --draft     # 1問だけの試し版(Kokoro・クレジット0)→ out/yt_explain/seidoku_test_draft.mp4
    python3 seidoku_long.py build 1 15       # No.1〜15 をまとめた本番 → out/yt_explain/seidoku_01_15.mp4 と .txt

左に英文(リールと同じ図解:青の下線と札・ミントの括弧)、右に解説、下に字幕。
1問の流れ:問題(英文を1回読む・考える時間)→ 解説(リールの3ステップ)→ 和訳 → 応用問題(考える時間)→ 応用の正解と解説。
声はリールで作ったもの(cache/grammar_tts)をそのまま使うので、ElevenLabs のクレジットは新しい言葉の分だけ。
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

import grammar_reel as gr
import seidoku_reel as sr
import yt_explain as ye

ROOT = Path(__file__).parent
W, H = ye.W, ye.H
sr.CARD_X, sr.CARD_W = 130, 880  # 英文のカードは左半分に

# 応用問題の解説(リールではコメント欄に書いていたもの。YouTube は動画の中で完結させる)
APP_SAY = {
    1: "ザットから始まる主語は、*ということ*。彼がなにも言わなかったことは、賢明だった。マッチ・ライクは、*とほぼ同じように*、です。",
    2: "ワットのカタマリが主語で、*コーチが心配したこと*。ザット以下が補語で、選手たちが*疲れて見えたこと*、です。",
    3: "ウェザーのカタマリが主語で、*勝つかどうか*。ディペンズ・オンは、*次第だ*、です。",
    4: "ハウのカタマリが主語で、*どう変えるか*。リメインズ・アンクリアで、*まだはっきりしない*、です。",
    5: "主語は、ザ・チャンス・トゥー・トラベル。*旅する機会*。オルゾウのあとの、ウィッチ・カントリーは、*どの国を*、です。",
    6: "ザットのカタマリが主語で、*ということ*。フーズは、*その絵が*。最後のイズ・レアリー・リポーテッドが、文の動詞です。",
    7: "ライティングから始まる主語は、*書くこと*。ザ・ウェイ・ユー・シーは、関係詞の省略で、*見え方*、です。",
    8: "フーのカタマリが主語で、*だれと勉強するか*。マターは、*大事である*、です。",
    9: "イットは形式主語で、本当の主語は、トゥー・フォゲット以下。*忘れやすい*、とやくします。",
    10: "サンクス・トゥーは、*のおかげで*。カンマのあとの、メニー・カスタマーズが、本当の主語です。",
    11: "主語のザ・ウーマンと、動詞のイズ・カミングのあいだに、説明が2つ。*きのう電話をくれた、銀行の女性*、です。",
    12: "メンションドのあとの、アット・ランチは、目的語ではなく修飾。ザット以下が、*話した内容*です。",
    13: "ザ・アイディア・ザットのザットは、*という*。文の動詞は、イズ・ノット・サポーテッドで、*裏づけられていない*、です。",
    14: "文の頭のリトゥンは、分詞構文。*書かれているので*。本当の主語は、ザ・ガイドです。",
    15: "ワット・マターズが主語で、*大事なのは*。ノット・エー・バット・ビーで、*ではなく*、とつなぎます。",
}
DISP = {"マッチ・ライク": "much like", "ワット": "What", "ウェザー": "Whether", "ディペンズ・オン": "depends on", "リメインズ・アンクリア": "remains unclear",
        "ザ・チャンス・トゥー・トラベル": "The chance to travel", "オルゾウ": "although", "ウィッチ・カントリー": "which country",
        "イズ・レアリー・リポーテッド": "is rarely reported", "ライティング": "Writing", "ザ・ウェイ・ユー・シー": "the way you see", "フー": "Who",
        "マター": "matter", "トゥー・フォゲット": "to forget", "サンクス・トゥー": "Thanks to", "メニー・カスタマーズ": "many customers",
        "ザ・ウーマン": "The woman", "イズ・カミング": "is coming", "メンションド": "mentioned", "アット・ランチ": "at lunch",
        "ザ・アイディア・ザット": "The idea that", "イズ・ノット・サポーテッド": "is not supported", "リトゥン": "Written",
        "ザ・ガイド": "the guide", "ワット・マターズ": "What matters", "ノット・エー・バット・ビー": "not A but B", "ザット": "that", "イット": "It"}
ye.DISP.update(DISP)

INTRO = ("訳しにくい英文、", "*主語と動詞* から読む",
         "訳しにくい英文も、*主語と動詞*が見つかれば、すっと読めます。この動画では、大学受験や英検準1級で差がつく構文を、図解で解説します。")
SUMMARY = [("What / How / Whether 〜", "長い主語(〜こと・〜か)", "What worried the coach was …"),
           ("It is 〜 to …", "形式主語(本当の主語はうしろ)", "It is easy to forget …"),
           ("Thanks to 〜,", "文頭の修飾 → カンマのあとが主語", "Thanks to the new app, …"),
           ("S(説明)V", "主語と動詞のあいだの説明", "The woman from the bank who …"),
           ("the idea that 〜", "同格の that(という)", "The idea that robots …")]
SUMMARY_SAY = "まとめです。長い英文は、まず、*主語と動詞*をさがす。主語が長いとき、文の頭に飾りがあるとき、主語と動詞のあいだに説明があるとき。この3つを見分けられれば、訳しにくい英文も、*型で読めます*。"
END_HOOK = "構文の型が見えると、長い英文も、こわくなくなります。"
# 別のシリーズ(yasashii_long.py など)が差し替えられるように(既定値は今の差がつく英文読解と同じ)
LABEL = "英文読解・大学受験・英検準1級"
HINT = "*主語* と *動詞* はどこ?"
SUM_TITLE = "まとめ|長い英文の読み方"
MID_SAY = "ここまでで、型は見えてきましたか?問題で読めても、*自分で長い英文を読む*と、まだ止まる。そこは、*一冊を通して型を体に入れる*と、ぐっと楽になります。"
PERSON = 2
ANS_LINES = False  # True:応用の正解の訳を選択肢の行ごとに(変なところで折り返さない)
SEED = "seidoku_long_"


META = dict(
    title="訳しにくい英文、主語と動詞から読める?|英文解釈で差がつく構文15問【大学受験・英検準1級 英文読解】",
    title_b="長い英文がすっと読める|What・It・Thanks to で見分ける英文解釈15問【英語の学び直し・TOEIC長文にも】",
    book="reading", topic="長い英文の読み方(主語と動詞の見つけ方)",
    thumb=("英文解釈", "訳しにくい英文の読み方", "15", "問で構文を攻略"),
    overview="大学受験・英検準1級で差がつく「訳しにくい英文」を、15問の図解で解説します📖\n"
             "What・How・Whether で始まる長い主語、形式主語の It、文頭の Thanks to など、主語と動詞さえ見つかれば、長い英文もすっと読めます。\n\n"
             "1問ずつ「英文 → 考える時間 → 3ステップの解説 → 和訳 → 応用問題と答え」の順に進みます。\n"
             "共通テスト・TOEIC の長文や、大人の英語の学び直しにも。",
    moment="第1問の That young children ask endless questions のように、主語の始まりと終わりが見えれば、問題では訳せます。\n"
           "でも、初めて見る長文を、止まらずに読み進めるのは、また別の力です💡",
    hashtags="#英文読解 #英文解釈 #大学受験英語",
    tags="英文読解,英文解釈,構文,長文読解,大学受験,英検準1級,英検2級,共通テスト,TOEIC長文,和訳,主語と動詞,形式主語,同格のthat,分詞構文,英語の学び直し",
)


def write_txt(key, chapters, total):
    import yt_cta, yt_thumb
    stamp = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    chap = "\n".join(f"{stamp(t)} {c}" for t, c in chapters)
    V = META
    desc = (f"📚 英文読解の復習・音声つきのページ(無料)はこちら👇\nhttps://eng-navi.github.io/?utm_source=youtube\n\n"
            f"{V['overview'].strip()}\n\n"
            f"{yt_cta.flow(V['book'], V['topic'], seed=SEED + key, moment=V['moment'])}\n\n▼ チャプター\n{chap}\n\n"
            f"{gr.TRACKS[0]['credit']}\n\n{V['hashtags']}")
    txt = ye.OUT / f"{key}.txt"
    txt.write_text(f"タイトル:\n{V['title']}\n\nタイトル案B(ずらし):\n{V['title_b']}\n\n説明欄:\n{desc}\n\n"
                   f"タグ(任意。パソコンの YouTube Studio →「すべて表示」→「タグ」欄に。説明欄には貼らない=キーワードの詰め込みになる):\n{V['tags']}\n\n固定コメント(投稿後にコメントして「固定」):\n{yt_cta.pinned(V['topic'])}\n")
    yt_thumb.make(*V["thumb"], yt_thumb.PEOPLE[PERSON], ye.OUT / f"{key}_thumb.jpg")
    print(txt, stamp(total))


def lesson(no):
    return next(x for x in sr.LESSONS if x["no"] == no)


def build(nos, mid_after=None, chap_fn=None, ctas=None):
    """chap_fn(i, L) → チャプター名(既定は「第i問 テーマ」)。ctas={i: [声, ...]} で i 問目の応用の答えのあとに案内(既定は mid_after に MID_SAY)"""
    S, chapters = [], []
    if ctas is None: ctas = {mid_after: [MID_SAY]} if mid_after else {}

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

    def sent(b, t, L, show, d=0.1, size=52):
        sr.sentence_card(b, t, L["lines"], show, L["labels"], y=170, d=d, size=size)

    l1, l2, say = INTRO
    label = LABEL
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, l1, l2, y=280, s1=64, s2=110), ye.step_pill(b, t, "英", label, x=(W - pw) / 2, y=600)),
          [("ja", say)], chap="はじめに")
    for i, no in enumerate(nos, 1):
        L = lesson(no)
        ALL = set().union(*(st[4] for st in L["steps"]))
        qa = f"第{i}問。この英文、やくせますか?"
        tip = sr.dur("ja", qa) + 0.6 + sr.dur("m", L["en"]) + 0.4
        scene(lambda b, t, D, L=L, i=i, tip=tip: (ye.step_pill(b, t, f"Q{i}", "問題"), sent(b, t, L, set()),
                                                  ye.right_card(b, t, "考えるヒント", [(HINT, 50, True)], x=1060, y=170, w=780, d=0.4),
                                                  ye.pause_tip(b, t, D, d=tip, x=1110, y=420)),
              [("ja", qa), ("gap", "0.6"), ("m", L["en"]), ("gap", "3.2")], chap=chap_fn(i, L) if chap_fn else f"第{i}問 {L['theme']}")
        for sno, name, s1, s2, show, ssay in L["steps"]:
            scene(lambda b, t, D, L=L, i=i, sno=sno, name=name, s1=s1, s2=s2, show=show: (
                ye.step_pill(b, t, f"Q{i}", f"{sno} {name}"), sent(b, t, L, show, d=0.0),
                ye.right_card(b, t, "ポイント", [(s1, 40, False), (s2, 58, True)], x=1060, y=170, w=780)),
                [("ja", ssay)])
        scene(lambda b, t, D, L=L, i=i, ALL=ALL: (ye.step_pill(b, t, f"Q{i}", "和訳"), sent(b, t, L, ALL, d=0.0, size=46),
                                                  ye.right_card(b, t, "和訳", [(r, 42, True) for r in L["ja"]], x=1060, y=170, w=780)),
              [("ja", L["ja_say"])])
        q = L["q"]
        aq = "では、同じ形で、応用問題。この英文の、ただしいやくは?"  # リールと同じ文(声を使い回す)
        tip2 = sr.dur("ja", aq) + 0.5 + sr.dur("f", " ".join(q["en"])) + 0.4
        scene(lambda b, t, D, q=q, i=i, tip2=tip2: (ye.step_pill(b, t, f"Q{i}", "応用"), sr.quiz_card(b, t, q["en"], q["chs"], y=170, d=0.1),
                                                     ye.pause_tip(b, t, D, d=tip2, x=1110, y=420)),
              [("ja", aq), ("gap", "0.5"), ("f", " ".join(q["en"])), ("gap", "0.3"), ("ja", "1と2、どっち?"), ("gap", "3.0")])
        a = q["answer"]
        expl = lambda b, t, D, q=q, i=i, a=a: (
            ye.step_pill(b, t, f"Q{i}", "応用の答え"), sr.quiz_card(b, 99, q["en"], q["chs"], y=170, d=0.0),
            ye.right_card(b, t, "正解", [(f"正解は *{a}*", 52, True)] + ([(r, 38, False) for r in q["chs"][a - 1]] if ANS_LINES else [("".join(q["chs"][a - 1]), 38, False)]), x=1060, y=170, w=780))
        scene(expl, [("ja", f"正解は、{a}番。"), ("ja", APP_SAY[no])])
        for say in ctas.get(i, []):
            # 途中の案内:解説の画面のまま、解説の続きとして(右上に小さく PR)。(声, 追加の描画) なら画面に足す
            say, extra = say if isinstance(say, tuple) else (say, None)
            scene(lambda b, t, D, expl=expl, extra=extra: (expl(b, 99, D), ye.next_badge(b, t), extra and extra(b, t, D)),
                  [("ja", say)])
    scene(lambda b, t, D: ye.summary_card(b, t, SUMMARY, y=50, title=SUM_TITLE), [("ja", SUMMARY_SAY)], chap="まとめ")
    scene(lambda b, t, D: (ye.summary_card(b, 99, SUMMARY, y=50, title=SUM_TITLE), ye.next_steps(b, t, D, y=830)),
          [("ja", END_HOOK + ye.END_FLOW)], chap="次の一歩")
    return S, chapters


if __name__ == "__main__":
    import subprocess
    if sys.argv[1:2] == ["test"]:
        S, _ = build([2])
        out = ye.render(S, ye.OUT / "seidoku_test.mp4")
    elif sys.argv[1:2] == ["build"]:
        a, b = int(sys.argv[2]), int(sys.argv[3])
        nos = list(range(a, b + 1))
        S, chapters = build(nos, mid_after=round(len(nos) * 0.6))
        out = ye.render(S, ye.OUT / f"seidoku_{a:02d}_{b:02d}.mp4")
        if not gr.DRAFT: write_txt(f"seidoku_{a:02d}_{b:02d}", chapters, sum(x[0] for x in S))
    r = subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                       capture_output=True, text=True).stdout.strip()
    print(r)
