"""TOEIC Part 2 本番形式(横長・30〜40分・応答問題)。耳トレの青(投稿済み)の声と解説を使い回す。

    python3 toeic_p2_total.py test --draft    # 1問+途中の案内2つ+まとめ・次の一歩だけ(Kokoro)→ out/yt_explain/toeic_p2_total_test_draft.mp4
    python3 toeic_p2_total.py frames --draft  # テスト版の静止画 → out/yt_explain/toeic_p2_total_frames/
    python3 toeic_p2_total.py pick 52 --draft # 指定した問題の静止画
    python3 toeic_p2_total.py build           # 本番 → out/yt_explain/toeic_p2_total.mp4 と .txt・サムネ(ROUNDS を埋めてから)
    python3 toeic_p2_total.py txt             # 説明欄とサムネだけ作り直す

作りは toeic_total.py / eiken_total.py と同じ(画面の部品・render・案内の入れ方はそのまま使う)。ちがうのは Part 2 の本番の形:
問題用紙には何もない(Mark your answer だけ)→「No.n」→ 質問1回 → (A)(B)(C) の応答を1回ずつ → 解答時間5秒(本番と同じ)。
先読みの場面はない。色は耳トレの青。答え合わせは耳トレのリールの声(正解・ポイント・ワナ)をそのまま使う。

本番の予定(テスト版の OK のあと):耳トレの青の本編17+応用17(応用は答えがコメント欄だけ → 解説を書き足す)
+クイズファイ青の短い質問(145・147・149・151…)に応答3つを足して6問 = 40問 = 20問×2回(各回のあとに自己採点)。
"""
import sys

import grammar_reel as gr
import listening_reel as lr
import toeic_total as tt
import yt_explain as ye

KEY = "toeic_p2_total"
W, H = ye.W, ye.H
BLUE, INK, GRAY, LIGHT = ye.BLUE, ye.INK, ye.GRAY, ye.LIGHT
P2 = lr.COLORS["blue"]
tt.ORANGE = P2  # 話している人・読んでいる行の色を青に
AB = "ABC"
AB_SAY = ["エー", "ビー", "シー"]
ANSWER_GAP = 5.0  # Part 2 の本番は5秒
NARR = "uk_m"     # 「No. n.」を読む声
PER_ROUND = 20

# キー=耳トレの番号(青・投稿済み)。chap=チャプター名(小さい検索ワード)
MAIN_CHAP = {
    52: "Where の質問|会議のメモはどこ?",
}
APPS = {}  # 本番で足す:"a52" など(応用問題+書き足した解説)
QZ = {}    # 本番で足す:クイズファイ青の質問+応答3つ
ROUNDS = [[52]]
CONV = {k: (APPS.get(k) or QZ.get(k) or dict(chap=MAIN_CHAP[k])) for r in ROUNDS for k in r}
Q_OF = lambda k: APPS.get(k) or QZ.get(k) or lr.QS[k]

DISP = {"パート2": "Part 2", "ナンバー": "No.", "ウェア": "Where", "ウェン": "When", "ミーティング": "meeting", "イエス": "Yes",
        "トーイックリスニング": "TOEICリスニング"}

INTRO = ("TOEIC Part 2 本番形式", "*応答問題* を1回だけ聞いて解く",
         "トーイックリスニング、パート2の応答問題を、本番と同じ形で解きます。"
         "問題用紙には、なにも書かれていません。質問と、3つの応答が、1回だけ読まれます。"
         "答え合わせでは、正解の理由と、ワナを解説します。")
SUMMARY = [("最初のひとこと", "疑問詞を聞きのがさない", "Where → 場所"),
           ("同じ音のワナ", "質問の単語をくり返す", "meeting → meeting?"),
           ("遠回しの答え", "Yes / No がなくても正解", "Let me check.")]
SUMMARY_SAY = ("まとめです。*最初のひとこと*、疑問詞を聞きのがさない。質問と*同じ音*がくり返される応答は、ワナをうたがう。"
               "正解は、イエスやノーを使わない、*遠回しの答え*のことも多い。この3つで、パート2は、ぐっと楽になります。")
END_HOOK = "質問に、さっと答えを選べるようになったら、次は、自分の口で返す番です。"

# 案内(声)。①処方箋(公式問題集)=2問目のあと ②自己採点=20問(1回分)ごと
RX = ("最初のひとことを聞きのがして、あとの応答で迷った人。それは、耳の力より、*本番の速さに慣れていない*だけです。"
      "説明欄の公式問題集で、パート2を、何回分か解いてみると、*最初のひとことに集中するリズム*が体に入ります。")
RX_AFTER = 2
SCORE_Q, SCORE_OK = PER_ROUND, 16
SCORE = (f"ここで、1回分です。自己採点です。{SCORE_Q}問中、何問正解できましたか?"
         f"{SCORE_OK}問以上の人は、聞き取る力は、もう十分。次は、*英語で話す練習*へ。"
         "それより少なかった人は、まず、*公式問題集で本番の形*に慣れるのが近道です。どちらも、説明欄にまとめています。")
gr.YOMI.update({"20問中": "にじゅうもんちゅう", "16問": "じゅうろくもん", "1回分": "いっかいぶん", "何問": "なんもん", "何回分": "なんかいぶん",
                "1回": "いっかい", "3つ": "みっつ", "第2回": "だいにかい", "聞きのがして": "ききのがして", "聞きのがさない": "ききのがさない"})
gr.YOMI["1回"] = gr.YOMI.pop("1回")  # 「1回分」「何回分」を先に置きかえる


def score_card(b, t, D):
    ye.right_card(b, t, f"自己採点|{SCORE_Q}問(1回分)", [(f"*{SCORE_OK}問以上* → 英語で話す練習へ", 34, False),
                                                    (f"*{SCORE_OK}問未満* → 公式問題集で本番の形に", 34, False)], x=980, y=150, w=880, d=0.3)


def sheet_card(base, t, n, read=None, k=None, ans=None, x=980, y=150, w=880, d=0.2):
    """右:問題用紙(Part 2 は Mark your answer だけ)。read=いま読まれている応答、k=解答時間の進み、ans=正解を塗る"""
    lay, g = ye.card(w, 520, "問題用紙")
    g.text((60, 96), f"No. {n}", font=gr.serif(56, 700), fill=INK + (255,))
    g.text((60, 180), "Mark your answer on your answer sheet.", font=gr.serif(34, 500), fill=GRAY + (255,))
    for a in range(3):
        cx = w / 2 + 20 + (a - 1) * 220
        on, ok = read == a, ans == a
        fill = BLUE if ok else (P2 if on else (244, 244, 244))
        g.ellipse([cx - 70, 330 - 70, cx + 70, 330 + 70], fill=fill + (255,),
                  outline=((210, 210, 210) if not (on or ok) else fill) + (255,), width=3)
        g.text((cx, 330), AB[a], font=gr.serif(64, 700), fill=((255, 255, 255) if on or ok else (150, 150, 150)) + (255,), anchor="mm")
    if k is not None:
        g.rounded_rectangle([60, 450, 60 + (w - 100) * (1 - k), 460], 5, fill=P2 + (255,))
    ye.appear(base, lay, x, y, t, d)


def lines_of(Q0):
    return [("Q", Q0["q"][1])] + [(AB[a], o) for a, (o, _) in enumerate(Q0["opts"])]


def ja_rows(Q0):
    return ["".join(Q0["q_ja_rows"])] + [f"({AB[a]}) {j}" for a, (_, j) in enumerate(Q0["opts"])]


def build(nos, chap_fn=None, ctas=None):
    from PIL import Image, ImageFilter
    S, chapters = [], []
    ctas = ctas or {}
    dur, starts_of = tt.dur, tt.starts_of

    def scene(content, parts, chap=None):
        # tt.build の scene と同じ(字幕・ぼけて上へ消える)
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
    label = "TOEIC リスニング"
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, l1, l2, y=280, s1=64, s2=110), ye.step_pill(b, t, "L", label, x=(W - pw) / 2, y=600)),
          [("ja", say)], chap="はじめに")
    labels = ["質問", "応答"]
    for i, no in enumerate(nos, 1):
        C, Q0 = CONV[no], Q_OF(no)
        n = (i - 1) % PER_ROUND + 1
        rnd = (i - 1) // PER_ROUND + 1
        tag = f"No.{n}"
        ov, (qv, qtext) = Q0["ov"], Q0["q"]
        # 1) 音声(No.n → 質問 → A・B・C → 解答時間)。応答の声は耳トレのリールと同じ「A. 〜」(キャッシュを使う)
        parts = ([("ja", f"ここから、第{rnd}回。"), ("gap", "0.4")] if n == 1 and i > 1 else []) + [(NARR, f"No. {n}."), ("gap", "0.4"), (qv, qtext), ("gap", "0.6")]
        for a, (o, _) in enumerate(Q0["opts"]):
            parts += [(ov, f"{AB[a]}. {o}"), ("gap", "0.5")]
        parts += [("gap", f"{ANSWER_GAP - 0.5}")]
        st = starts_of(parts)
        o0 = len(parts) - 1 - 6  # 最初の応答の位置
        q_at = st[o0 - 2]
        spk = [(st[o0 + 2 * a], a, dur(*parts[o0 + 2 * a])) for a in range(3)]
        ans_at = st[-1]

        def listen(b, t, D, n=n, tag=tag, spk=spk, q_at=q_at, ans_at=ans_at):
            rd = next((a for s0, a, d in spk if s0 <= t < s0 + d + 0.2), None)
            act = 1 if rd is not None else (0 if q_at <= t < spk[0][0] else None)
            k = min(1.0, (t - ans_at) / ANSWER_GAP) if t >= ans_at else None
            ye.step_pill(b, t, tag, "音声は1回だけ")
            tt.listen_card(b, t, labels, act, d=0)
            sheet_card(b, t, n, read=rd, k=k, d=0)
        scene(listen, parts, chap=chap_fn(i, n, C) if chap_fn else f"第{rnd}回 No.{n} {C['chap']}")
        # 2) 答え合わせ(耳トレのリールの声をそのまま:正解は〜 → 正解の応答 → 訳 → ポイント → ワナ)
        lines = lines_of(Q0)
        p = [("ja", f"正解は、{AB_SAY[Q0['ans']]}。"), (ov, Q0["opts"][Q0["ans"]][0]), ("ja", Q0["ja_say"])] + list(Q0["point"]) + list(Q0["trap"])
        scene(lambda b, t, D, Q0=Q0, n=n, tag=tag, lines=lines: (
            ye.step_pill(b, t, tag, "答え合わせ"), tt.script_card(b, t, lines, on=Q0["ans"] + 1, dim=True, size=40, d=0.0),
            sheet_card(b, t, n, ans=Q0["ans"], d=0.0)), p)
        # 3) スクリプトと和訳でもう一度(声はキャッシュ)
        ja = ja_rows(Q0)
        p = [("ja", "スクリプトと和訳です。もう一度、聞いてみよう。"), ("gap", "0.3"), (qv, qtext), ("gap", "0.4")]
        for a, (o, _) in enumerate(Q0["opts"]):
            p += [(ov, f"{AB[a]}. {o}"), ("gap", "0.4")]
        st2 = starts_of(p)
        win = [(st2[2 + 2 * m], dur(*p[2 + 2 * m])) for m in range(4)]
        cur = lambda t, win=win: next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None)
        scene(lambda b, t, D, tag=tag, ja=ja, lines=lines, cur=cur: (
            ye.step_pill(b, t, tag, "スクリプトと和訳"), tt.script_card(b, t, lines, active=cur(t), size=40, d=0.0),
            tt.ja_card(b, t, ja, active=cur(t))), p)
        last = lambda b, full, tag=tag, ja=ja, lines=lines: (ye.step_pill(b, 99, tag, "スクリプトと和訳"), tt.script_card(b, 99, lines, size=40, d=0.0),
                                                             full and tt.ja_card(b, 99, ja))
        for say in ctas.get(i, []):
            say, extra = say if isinstance(say, tuple) else (say, None)
            scene(lambda b, t, D, last=last, extra=extra: (last(b, not extra), ye.next_badge(b, t), extra and extra(b, t, D)),
                  [("ja", say)], chap="自己採点" if extra else None)
    scene(lambda b, t, D: ye.summary_card(b, t, SUMMARY, y=50, title="まとめ|Part 2 の解き方"), [("ja", SUMMARY_SAY)], chap="まとめ")
    scene(lambda b, t, D: (ye.summary_card(b, 99, SUMMARY, y=50, title="まとめ|Part 2 の解き方"), ye.next_steps(b, t, D, y=830)),
          [("ja", END_HOOK + ye.END_FLOW)], chap="次の一歩")
    return S, chapters


META = dict(
    title="TOEIC Part 2 本番形式 40問|応答問題を1回だけ聞いて解く通し練習【聞き流しでも復習できる】",
    title_b="TOEICリスニング Part2 応答問題 2回分|疑問詞・同じ音のワナ・遠回しの答えを1問ずつ解説",
    topic="TOEIC Part 2 の応答問題",
    thumb=("Part 2", "応答問題を本番形式で", "40", "問を解説"),
    overview="TOEIC L&R リスニングの Part 2(応答問題)を、本番と同じ形で40問まとめました🎧 聞き流しでも復習できます。\n"
             "問題用紙はなし → 質問と3つの応答は1回だけ → 解答時間5秒 → 答え合わせ(正解の理由とワナ)→ スクリプトと和訳でもう一度。\n\n"
             "20問(1回分)ごとに自己採点があります。チャプターから、好きな問題だけ解くこともできます。\n"
             "英文はすべてオリジナルです。",
    moment="答え合わせを聞けば分かるのに、本番だと最初のひとことを聞きのがして迷ってしまう…。\n"
           "それは耳の力より、本番の速さに慣れているかどうかの差です💡",
    hashtags="#TOEICリスニング #TOEICPart2 #TOEIC対策",
    tags="TOEIC,TOEICリスニング,Part2,TOEIC Part2,応答問題,本番形式,模試,疑問詞,ひっかけ,TOEIC600点,TOEIC730点,聞き流し,英語リスニング,ビジネス英語",
)


def write_txt(chapters, total):
    import yt_cta, yt_thumb
    # 声の案内と同じ順(公式問題集 → スピーク → PROGRIT)
    yt_cta.TAKE[KEY] = ["toeic_official_13"]; yt_cta.MATSU[KEY] = ["progrit"]; yt_cta.UME[KEY] = ["speak"]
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
CTAS = {RX_AFTER: [RX], **{PER_ROUND * r: [(SCORE, score_card)] for r in range(1, len(ROUNDS) + 1)}}


def main(cmd):
    ye.DISP.update(DISP)
    test = ([52], {1: [RX, (SCORE, score_card)]})
    if cmd in ("frames", "pick"):
        nos = test[0] if cmd == "frames" else [int(x) if x.isdigit() else x for x in sys.argv[2:] if not x.startswith("--")]
        S, _ = build(nos, ctas=test[1] if cmd == "frames" else None)
        d = ye.OUT / f"{KEY}_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            for frac in ((0.5, 0.92) if cmd == "frames" else (0.92,)):
                fr = ye.bg(); f(fr, D * frac); fr.convert("RGB").save(d / f"s{i:02d}_{int(frac * 100)}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    if cmd == "test":
        S, chapters = build(test[0], ctas=test[1])
        out = tt.render(S, ye.OUT / f"{KEY}_test.mp4")
    elif cmd == "txt":
        S, chapters = build(ALL, ctas=CTAS)
        write_txt(chapters, sum(x[0] for x in S)); return
    else:
        S, chapters = build(ALL, ctas=CTAS)
        out = tt.render(S, ye.OUT / f"{KEY}.mp4")
        if not gr.DRAFT: write_txt(chapters, sum(x[0] for x in S))
    print("chapters:", *[f"{tt.stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    import subprocess
    print(subprocess.run([str(tt.ROOT / ".venv-tts/bin/python"), str(tt.ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
