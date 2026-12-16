"""英検準1級 リスニング Part 1 本番形式(横長・30〜40分・1会話1問)。耳トレの緑(投稿済み)の会話の声と解説を使い回す。

    python3 eiken_total.py test --draft    # 1会話+途中の案内2つ+次の一歩だけ(Kokoro)→ out/yt_explain/eiken_total_test_draft.mp4
    python3 eiken_total.py frames --draft  # テスト版の静止画 → out/yt_explain/eiken_total_frames/
    python3 eiken_total.py pick a2 a26 --draft  # 指定した問題の静止画
    python3 eiken_total.py build           # 本番(3回分36問=本編18+応用18)→ out/yt_explain/eiken_total.mp4 と .txt・サムネ
    python3 eiken_total.py txt             # 説明欄とサムネだけ作り直す

作りは toeic_total.py と同じ(画面の部品・render・案内の入れ方はそのまま使う)。ちがうのは英検の本番の形:
問題用紙には選択肢だけ(設問は音声で1回だけ読まれる)→「No.n」→ 会話1回 →「Question: …」→ 解答時間。
1会話1問(設問は足さない)。色は耳トレの緑。
"""
import glob
import sys
from pathlib import Path

import grammar_reel as gr
import listening_reel as lr
import seidoku_reel as sr
import toeic_total as tt
import yt_explain as ye

ROOT = Path(__file__).parent
KEY = "eiken_total"
W, H = ye.W, ye.H
BLUE, INK, GRAY, LIGHT = ye.BLUE, ye.INK, ye.GRAY, ye.LIGHT
GREEN = lr.COLORS["green"]
tt.ORANGE = GREEN  # 話している人・読んでいる行の色を緑に
AB, AB_SAY = tt.AB, tt.AB_SAY
ANSWER_GAP = tt.ANSWER_GAP  # 6秒(TOEIC と同じ。12/14 ユーザー:短い方がサクサク)

# 1会話1問。キー=耳トレの番号(緑・投稿済み)、"a47"=その回の応用問題(リールでは答えはコメント欄だけ → 解説を書き足した)。
# chap=チャプター名(小さい検索ワード)。1回分=12問(本編6+応用6)、同じ回の本編と応用は別の回に分ける。
MAIN_CHAP = {
    2: "imply の問題|行間を読む会話", 5: "返金の会話|男性が受け取るもの", 8: "依頼の気持ちを読む|予約を優先させる",
    11: "次の行動を聞く|車で送ってもらう", 14: "理由を聞く|早く来たわけ", 17: "次にすること|自転車で図書館へ",
    20: "提案を聞く|昼休みに仮眠", 23: "問題点を聞く|かさをなくした", 26: "but のあとが本音|土曜日の予定",
    29: "場所を聞く|美術館は公園のとなり", 32: "理由を聞く|犬のせいで眠れない", 35: "問題点を聞く|ちがう色が届いた",
    38: "買うものを聞く|祖母へのプレゼント", 41: "話題を聞く|本の話", 44: "次にすること|部屋のそうじ",
    47: "Actually のあとに別の案|駅までの行き方", 50: "相談と解決|アドバイスに従う", 53: "男女の意見のちがい|計画への考え",
}


def A(src, chap, pl, point, trap, ja=None):
    """応用問題(lr.QS[src]["app"])に、答え合わせの解説を足す。point の英文は会話の行と同じ文(声のキャッシュを使う)"""
    ap = lr.QS[src]["app"]
    v = ap["dialog"][pl][0]
    pt = [("ja", point[0]), (v, ap["dialog"][pl][2])] + [("ja", x) for x in point[1:]]
    d = dict(ap, point_line=pl, point=pt, trap=[("ja", x) for x in trap], chap=chap)
    if ja: d["ja"] = ja
    return d


APPS = {
    "a2": A(2, "imply の問題|お昼に食べたもの", 1, ["お昼に、おすしを食べた、ということは。", "今夜は*別のもの*がいい、という行間です。"],
            ["ディーは、会話に出てきた言葉を、そのまま使ったワナ。"],
            ["今夜、新しいおすし屋さんに行ってみない?", "お昼に、おすしを食べたんだ。"]),
    "a5": A(5, "提案を聞く|映画は今夜か明日か", 1, ["あしたは、はやい時間に会議がある。", "だから、*今夜のほうがいい*、という提案です。"],
            ["ディーは、会話の言葉を使ったワナ。朝はやいのは、会議のほうです。"],
            ["映画、今夜見る?それとも明日?", "明日は朝早く会議があるから、今夜のほうがいいな。"]),
    "a8": A(8, "提案を聞く|休憩室のソファ", 2, ["まだ1時間ある。休憩室のソファが、あいている。", "つまり、*少し休んだら*、という提案です。"],
            ["シーは、ソファを使ったワナ。新しいソファを買う話では、ありません。"],
            ["疲れてるみたいだね。ゆうべは寝た?", "あまり。でも午後にテストがあるの。", "まだ1時間あるよ。休憩室のソファ、空いてるよ。"]),
    "a11": A(11, "次の行動を聞く|かさを借りる", 1, ["女性の、このひとこと。", "*わたしのを借りていい*。だから男性は、女性のかさを使います。"],
             ["ディーは、女性の予定。今夜、家にいるのは女性です。"],
             ["会社にかさを置いてきちゃった。今夜は雨なのに。", "わたしのを貸すよ。どうせ今夜は家にいるから。"]),
    "a14": A(14, "理由を聞く|階段を使うわけ", 1, ["理由は、このひとこと。", "医者に、もっと歩くように言われた。つまり、*運動のため*です。"],
             ["エーはワナです。エレベーターは、すぐそこにあります。"],
             ["なんで階段を使ってるの?エレベーターはすぐそこなのに。", "医者に、毎日もっと歩くように言われたんだ。"]),
    "a17": A(17, "男性がすること|プリンターの修理", 1, ["男性の、このひとこと。", "*修理の人を呼ぶ*。これが、男性のすることです。"],
             ["エーは、ワナ。上の階に行くのは、女性のほうです。"],
             ["この階のプリンター、また壊れてる。", "上の階のを使って。こっちは修理の人を呼んでおくよ。"]),
    "a20": A(20, "How about の提案|誕生日のプレゼント", 1, ["提案の合図は、このひとこと。", "*花をおくる*ことを、提案しています。"],
             ["ビーは、庭から連想させるワナ。"],
             ["母の誕生日に、何をあげるか決められなくて。", "花はどう?お母さん、庭いじりが大好きだし。"]),
    "a23": A(23, "問題点を聞く|スマホの電源が入らない", 0, ["女性の、最初のひとこと。", "*電源が入らない*。つまり、スマホが動いていません。"],
             ["ビーは、ワナ。充電器は、男性が持っています。"],
             ["うそ、スマホの電源が入らない。", "電池が切れたのかも。ほら、ぼくの充電器を使って。"]),
    "a26": A(26, "I wish I could の断り方|4時の予定", 1, ["断るときの、このかたち。", "*うしろ半分*が本音。4時には、*息子をむかえに*行きます。"],
             ["エーは、ワナ。行きたい気持ちはあっても、会議には出ません。"],
             ["4時の会議に出られる?", "出られたらいいんだけど、息子を学校にむかえに行かないといけなくて。"]),
    "a29": A(29, "場所を聞く|かさを置いた場所", 1, ["女性の、このひとこと。", "*玄関のそば*に置いた。打ち消された車は、ワナです。"],
             ["エーは、打ち消された場所。ここを選ばせるワナです。"]),
    "a32": A(32, "理由を聞く|パーティーに来なかったわけ", 1, ["理由は、このひとこと。", "電車が2時間止まった。それを*遅れた*と言いかえた、ビーが正解。"],
             ["エーは、ワナ。仕事の話は、出てきません。"]),
    "a35": A(35, "言いかえを聞く|新しいスマホが動かない", 0, ["女性の、最初のひとこと。", "*電源が入らない*が、*起動しない*に言いかえられています。正解は、ビー。"],
             ["シーは、ワナ。バッテリーの話から、充電器を連想させています。"]),
    "a38": A(38, "instead のほうを選ぶ|今夜の食事", 1, ["女性の、このひとこと。", "*かわりに*、おすしにしよう。今夜は、おすしに決まりです。"],
             ["エーのピザは、最初に出た案。金曜に食べたので、ワナです。"]),
    "a41": A(41, "話題を聞く|京都の週末", 1, ["男性の答え。", "京都の週末、お寺、混んでいた。まとめると、*旅行*の話です。"],
             ["ディーは、ワナ。食事の話は、出てきません。"]),
    "a44": A(44, "first のほうが先|映画の前にすること", 1, ["男性の、このひとこと。", "*先に*、ポップコーンを作る。最初にすることは、ビーです。"],
             ["エーは、ワナ。映画を見るのは、そのあとです。"]),
    "a47": A(47, "Actually のあとの提案|どこに座るか", 1, ["アクチュアリーは、*別の案を出す*合図。", "*テラスに座らない*?という提案です。"],
             ["エーの店内は、最初の案。ここでも、うしろの提案が答えです。"]),
    "a50": A(50, "提案を聞く|くしゃみが止まらない", 1, ["女性の、このひとこと。", "しばらく、*窓を開けたら*?という提案です。"],
             ["シーは、ワナ。ほこりの話から、そうじを連想させています。"]),
    "a53": A(53, "worth の言いかえ|遠いレストラン", 1, ["女性は、男性に反対しています。", "*歩く価値がある*を、*行く価値がある*と言いかえた、ビーが正解。"],
             ["エーは、男性の意見。だれの考えかを、聞きわけよう。"]),
}
# 1回分=本編6+応用6(交互)。応用はほかの回の本編から(続けて同じ発想にならないように)
ROUNDS = [
    [2, "a38", 5, "a41", 8, "a44", 11, "a47", 14, "a50", 17, "a53"],
    [20, "a2", 23, "a5", 26, "a8", 29, "a11", 32, "a14", 35, "a23"],
    [38, "a17", 41, "a20", 44, "a26", 47, "a29", 50, "a32", 53, "a35"],
]
CONV = {k: (APPS[k] if isinstance(k, str) else dict(chap=MAIN_CHAP[k])) for r in ROUNDS for k in r}
Q_OF = lambda k: APPS[k] if isinstance(k, str) else lr.QS[k]


DISP = {"アクチュアリー": "Actually", "パート1": "Part 1", "ナンバー": "No."}

INTRO = ("英検準1級 リスニング Part 1", "*会話の内容一致* を本番の形で",
         "英検準1級、リスニングのパート1。会話の内容一致を、本番と同じ形で解きます。"
         "問題用紙にあるのは、選択肢だけ。会話のあとに、質問が1回だけ読まれます。"
         "答え合わせでは、正解の根拠になる一文に、色をつけて解説します。")
SUMMARY = [("選択肢の先読み", "会話の前に4つを見る", "人・手段・理由"),
           ("言いかえ", "正解は別の言葉で", "tournament → competition"),
           ("逆転の合図", "but・Actually のあと", "最初の案はワナ")]
SUMMARY_SAY = ("まとめです。会話の前に、*選択肢を先読み*して、何を聞くかの見当をつける。正解は、*言いかえ*で出てくる。"
               "バットや、アクチュアリーのあとで、話が*ひっくり返る*。最初に出た案は、ワナをうたがう。")
END_HOOK = "会話の流れが聞き取れてきたら、次は、自分の口で返す番です。"

# 案内(声)。①処方箋(過去問)②自己採点=12問(1回分)のあと
RX = ("質問を聞いてから、選択肢を読みはじめた人。それは、耳の力より、*本番の形に慣れていない*だけです。"
      "説明欄の過去問題集で、同じ形を1回分ずつ解くと、*選択肢を先読みするリズム*が体に入ります。")
RX_AFTER = 2
SCORE_AFTER, SCORE_Q, SCORE_OK = 12, 12, 10
SCORE = (f"ここで、1回分です。自己採点です。{SCORE_Q}問中、何問正解できましたか?"
         f"{SCORE_OK}問以上の人は、聞き取る力は、もう十分。次は、*英語で話す練習*へ。"
         "それより少なかった人は、まず、*過去問題集で本番の形*に慣れるのが近道です。どちらも、説明欄にまとめています。")
gr.YOMI.update({"12問中": "じゅうにもんちゅう", "10問": "じゅうもん", "1回分": "いっかいぶん", "何問": "なんもん", "1回": "いっかい",
                "一文": "いちぶん", "1時間": "いちじかん", "2時間": "にじかん", "4時": "よじ", "上の階": "うえのかい",
                "第2回": "だいにかい", "第3回": "だいさんかい", "4つ": "よっつ", "1回分ずつ": "いっかいぶんずつ", "準1級": "じゅんいっきゅう", "読みはじめた": "よみはじめた", "何を聞く": "なにをきく"})
gr.YOMI["1回"] = gr.YOMI.pop("1回")  # 「1回分」を先に置きかえる(「いっかい分」になるため)


def score_card(b, t, D):
    ye.right_card(b, t, f"自己採点|{SCORE_Q}問(1回分)", [(f"*{SCORE_OK}問以上* → 英語で話す練習へ", 34, False),
                                                    (f"*{SCORE_OK}問未満* → 過去問題集で本番の形に", 34, False)], x=980, y=150, w=880, d=0.3)


def _j():
    """和訳:耳トレの台本の J(scripts_daily/mimitore_*.py)、古い回は投稿のコメントから"""
    J = {}
    for f in sorted(glob.glob(str(ROOT / "scripts_daily" / "mimitore_*.py"))):
        ns = {}
        exec(compile(open(f, encoding="utf-8").read(), f, "exec"), ns)
        J.update(ns.get("J", {}))
    import listening_post as lp
    for no, C in CONV.items():
        if isinstance(no, str):
            if "ja" in C: J[no] = (C["ja"],)
            else:  # 応用問題の和訳は投稿のコメントの英文の次の行
                c = lp.TEXTS[int(no[1:])]["comment"].split("\n")
                c = c[next(i for i, l in enumerate(c) if "応用問題の答え" in l):]
                J[no] = ([c[next(i for i, l in enumerate(c) if txt in l) + 1].strip() for _, _, txt in C["dialog"]],)
        elif no not in J:
            c = lp.TEXTS[no]["comment"].split("\n")
            J[no] = ([c[next(i for i, l in enumerate(c) if txt in l) + 1].strip() for _, _, txt in lr.QS[no]["dialog"]],)
    return J


def options_card(base, t, n, Q, show_q=False, k=None, ans=False, x=980, y=150, w=880, d=0.2):
    """右:問題用紙(英検は選択肢だけ)。show_q=読まれた質問を下に出す、k=解答時間の進み、ans=正解に色"""
    fn, fo, fq = gr.serif(48, 700), gr.serif(42, 500), gr.serif(40, 700)
    ql = ye.wrap(Q["question"], fq, w - 140) if show_q else []
    lay, g = ye.card(w, 180 + 4 * 84 + 20 + (70 + len(ql) * 56 + 30 if show_q else 0), "問題用紙")
    g.text((60, 92), f"No. {n}", font=fn, fill=INK + (255,))
    yy = 180
    for a, o in enumerate(Q["opts"]):
        ok = ans and a == Q["ans"]
        g.rounded_rectangle([60, yy, w - 30, yy + 68], 16, fill=(LIGHT if ok else (246, 246, 246)) + (255,),
                            outline=(BLUE if ok else (230, 230, 230)) + (255,), width=3 if ok else 2)
        g.text((88, yy + 34), f"({AB[a]}) {o}", font=fo, fill=(BLUE if ok else ((170, 170, 170) if ans else (60, 60, 60))) + (255,), anchor="lm")
        yy += 84
    if show_q:
        yy += 24
        g.rounded_rectangle([40, yy - 8, w - 20, yy + 48 + len(ql) * 56], 12, fill=(232, 245, 237, 255))
        g.text((60, yy), "Question", font=gr.jp(30), fill=GREEN + (255,))
        yy += 46
        for l in ql: g.text((60, yy), l, font=fq, fill=INK + (255,)); yy += 56
        if k is not None:
            g.rounded_rectangle([60, yy + 4, 60 + (w - 120) * (1 - k), yy + 10], 3, fill=GREEN + (255,))
    ye.appear(base, lay, x, y, t, d)


def build(nos, chap_fn=None, ctas=None):
    S, chapters = [], []
    ctas = ctas or {}
    J = _j()
    dur, starts_of = tt.dur, tt.starts_of

    def scene(content, parts, chap=None):
        # tt.build の scene と同じ(字幕・ぼけて上へ消える)
        from PIL import Image, ImageFilter
        ds = [dur(k, x) for k, x in parts]
        D = max(1.3, 0.08 + sum(x + 0.08 for x in ds) + 0.12)
        subs, acc = [], 0.08
        for (k, x), dd in zip(parts, ds):
            if k == "ja": subs.append((acc, x, dd))
            acc += dd + 0.08
        if chap: chapters.append((sum(s0[0] for s0 in S), chap))
        outro = 0.3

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

    l1, l2, say = INTRO
    label = "英検準1級 リスニング"
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, l1, l2, y=280, s1=64, s2=110), ye.step_pill(b, t, "L", label, x=(W - pw) / 2, y=600)),
          [("ja", say)], chap="はじめに")
    for i, no in enumerate(nos, 1):
        C, Q0 = CONV[no], Q_OF(no)
        nv = Q0["qv"]
        n = (i - 1) % 12 + 1  # 英検は1回分12問。No.1〜12 をくり返す
        tag = f"No.{n}"
        labels = []
        for _, lab, _ in Q0["dialog"]:
            if lab not in labels: labels.append(lab)
        lines = tt.script_lines(Q0["dialog"])
        # 1) 選択肢の先読み
        scene(lambda b, t, D, Q0=Q0, n=n, tag=tag, labels=labels: (
            ye.step_pill(b, t, tag, "選択肢を先読み"), tt.listen_card(b, t, labels, None), options_card(b, t, n, Q0)),
            ([("ja", f"ここから、第{(i - 1) // 12 + 1}回。"), ("gap", "0.3")] if n == 1 and i > 1 else [])
            + [("ja", f"ナンバー{n}。会話を聞く前に、選択肢を先に読もう。"), ("gap", "3.0")],
            chap=chap_fn(i, n, C) if chap_fn else f"第{(i - 1) // 12 + 1}回 No.{n} {C['chap']}")
        # 2) 音声(No.n → 会話1回 → Question → 解答時間)
        parts = [(nv, f"No. {n}."), ("gap", "0.5")]
        for v, lab, txt in Q0["dialog"]:
            parts += [(v, txt), ("gap", "0.3")]
        parts += [("gap", "0.3"), (nv, f"Question: {Q0['question']}"), ("gap", f"{ANSWER_GAP}")]
        st = starts_of(parts)
        spk = [(st[p], labels.index(Q0["dialog"][m][1]), dur(*parts[p])) for m, p in enumerate(range(2, 2 + 2 * len(Q0["dialog"]), 2))]
        q_at, ans_at = st[-2], st[-1]

        def listen(b, t, D, Q0=Q0, n=n, tag=tag, spk=spk, q_at=q_at, ans_at=ans_at, labels=labels):
            act = next((ix for s0, ix, d in spk if s0 <= t < s0 + d + 0.2), None)
            k = min(1.0, (t - ans_at) / ANSWER_GAP) if t >= ans_at else None
            ye.step_pill(b, t, tag, "会話は1回だけ")
            tt.listen_card(b, t, labels, act, d=0)
            options_card(b, t, n, Q0, show_q=t >= q_at, k=k, d=0)
        scene(listen, parts)
        # 3) 答え合わせ(耳トレの解説の声をそのまま)
        p = [("ja", f"ナンバー{n}。正解は、{AB_SAY[Q0['ans']]}。")] + list(Q0["point"]) + list(Q0["trap"])
        scene(lambda b, t, D, Q0=Q0, n=n, tag=tag, lines=lines: (
            ye.step_pill(b, t, tag, "答え合わせ"), tt.script_card(b, t, lines, on=Q0["point_line"], dim=True, size=42, d=0.0),
            options_card(b, t, n, Q0, show_q=True, ans=True, d=0.0)), p)
        # 4) スクリプトと和訳でもう一度
        ja = J[no][0]
        p = [("ja", "スクリプトと和訳です。もう一度、聞いてみよう。"), ("gap", "0.3")]
        for v, lab, txt in Q0["dialog"]:
            p += [(v, txt), ("gap", "0.3")]
        st2 = starts_of(p)
        win = [(st2[2 + 2 * m], dur(*p[2 + 2 * m])) for m in range(len(Q0["dialog"]))]
        cur = lambda t, win=win: next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None)
        scene(lambda b, t, D, tag=tag, ja=ja, lines=lines, cur=cur: (
            ye.step_pill(b, t, tag, "スクリプトと和訳"), tt.script_card(b, t, lines, active=cur(t), size=42, d=0.0),
            tt.ja_card(b, t, ja, active=cur(t))), p)
        last = lambda b, full, tag=tag, ja=ja, lines=lines: (ye.step_pill(b, 99, tag, "スクリプトと和訳"), tt.script_card(b, 99, lines, size=42, d=0.0),
                                                             full and tt.ja_card(b, 99, ja))
        for say in ctas.get(i, []):
            say, extra = say if isinstance(say, tuple) else (say, None)
            scene(lambda b, t, D, last=last, extra=extra: (last(b, not extra), ye.next_badge(b, t), extra and extra(b, t, D)),
                  [("ja", say)], chap="自己採点" if extra else None)
    scene(lambda b, t, D: ye.summary_card(b, t, SUMMARY, y=50, title="まとめ|英検 Part 1 の解き方"), [("ja", SUMMARY_SAY)], chap="まとめ")
    scene(lambda b, t, D: (ye.summary_card(b, 99, SUMMARY, y=50, title="まとめ|英検 Part 1 の解き方"), ye.next_steps(b, t, D, y=830)),
          [("ja", END_HOOK + ye.END_FLOW)], chap="次の一歩")
    return S, chapters


META = dict(
    title="英検準1級 リスニング Part 1 本番形式 36問|会話を1回だけ聞いて解く通し練習【聞き流しでも復習できる】",
    title_b="英検準1級 リスニング Part1 会話の内容一致 3回分|先読み・言いかえ・but のあとを1問ずつ解説",
    topic="英検準1級 リスニング Part 1",
    thumb=("英検準1級", "Part 1 本番形式で解く", "36", "問を解説"),
    overview="英検準1級リスニングの Part 1(会話の内容一致)を、本番と同じ形で3回分=36問まとめました🎧 聞き流しでも復習できます。\n"
             "問題用紙は選択肢だけ → 会話は1回 → 質問が1回だけ読まれる → 答え合わせ(根拠の一文に色)→ スクリプトと和訳でもう一度。\n\n"
             "12問(1回分)ごとに自己採点があります。チャプターから、好きな問題だけ解くこともできます。\n"
             "英文・設問はすべてオリジナルです。",
    moment="答え合わせを聞けば分かるのに、本番だと質問を聞いてから慌てて選択肢を読んでしまう…。\n"
           "それは耳の力より、本番の形に慣れているかどうかの差です💡",
    hashtags="#英検準1級 #英検リスニング #英検対策",
    tags="英検準1級,英検準1級リスニング,英検リスニング,Part1,会話の内容一致,本番形式,過去問,先読み,言いかえ,聞き流し,英語リスニング,英検対策,英検2級",
)


def write_txt(chapters, total):
    import yt_cta, yt_thumb
    # 声の案内と同じ順(過去問題集 → スピーク → PROGRIT)
    yt_cta.TAKE[KEY] = ["eiken_p1_kakomon"]; yt_cta.MATSU[KEY] = ["progrit"]; yt_cta.UME[KEY] = ["speak"]
    for d in (yt_cta.TAKE_LEAD, yt_cta.AFTER, *[v for v in vars(yt_cta).values() if isinstance(v, dict) and "listening" in v and KEY not in v]):
        if "listening" in d and KEY not in d: d[KEY] = d["listening"]
    V = META
    chap = "\n".join(f"{tt.stamp(t)} {c}" for t, c in chapters)
    desc = (f"🎧 リスニングの復習・音声つきのページ(無料)はこちら👇\nhttps://eng-navi.github.io/listening/?utm_source=youtube\n\n"
            f"{V['overview'].strip()}\n\n"
            f"{yt_cta.flow(KEY, V['topic'], seed='yt_long_' + KEY, area=KEY, moment=V['moment'])}\n\n▼ チャプター\n{chap}\n\n"
            f"{gr.TRACKS[0]['credit']}\n\n{V['hashtags']}")
    txt = ye.OUT / f"{KEY}.txt"
    txt.write_text(f"タイトル:\n{V['title']}\n\nタイトル案B(ずらし):\n{V['title_b']}\n\n説明欄:\n{desc}\n\n"
                   f"タグ(任意。パソコンの YouTube Studio →「すべて表示」→「タグ」欄に。説明欄には貼らない=キーワードの詰め込みになる):\n{V['tags']}\n\n固定コメント(投稿後にコメントして「固定」):\n{yt_cta.pinned(V['topic'])}\n")
    yt_thumb.make(*V["thumb"], yt_thumb.pick(KEY), ye.OUT / f"{KEY}_thumb.jpg")
    print(txt, tt.stamp(total))


ALL = [k for r in ROUNDS for k in r]
CTAS = {RX_AFTER: [RX], SCORE_AFTER: [(SCORE, score_card)], 2 * SCORE_AFTER: [(SCORE, score_card)]}


def main(cmd):
    ye.DISP.update(DISP)
    test = ([47], {1: [RX, (SCORE, score_card)]})
    if cmd == "frames":
        S, _ = build(test[0], ctas=test[1])
        d = ye.OUT / f"{KEY}_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            for frac in (0.5, 0.92):
                fr = ye.bg(); f(fr, D * frac); fr.convert("RGB").save(d / f"s{i:02d}_{int(frac * 100)}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    if cmd == "test":
        S, chapters = build(test[0], ctas=test[1])
        out = tt.render(S, ye.OUT / f"{KEY}_test.mp4")
    elif cmd == "pick":  # 指定した問題だけの静止画(例:pick a2 a26 --draft)
        nos = [int(x) if x.isdigit() else x for x in sys.argv[2:] if not x.startswith("--")]
        S, _ = build(nos)
        d = ye.OUT / f"{KEY}_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            fr = ye.bg(); f(fr, D * 0.92); fr.convert("RGB").save(d / f"p{i:02d}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    elif cmd == "txt":  # 説明欄とサムネだけ作り直す
        S, chapters = build(ALL, ctas=CTAS)
        write_txt(chapters, sum(x[0] for x in S)); return
    else:  # build:本番(3回分36問)
        S, chapters = build(ALL, ctas=CTAS)
        out = tt.render(S, ye.OUT / f"{KEY}.mp4")
        if not gr.DRAFT: write_txt(chapters, sum(x[0] for x in S))
    print("chapters:", *[f"{tt.stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    import subprocess
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
