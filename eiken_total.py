"""英検準1級 リスニング Part 1 本番形式(横長・30〜40分・1会話1問)。耳トレの緑(投稿済み)の会話の声と解説を使い回す。

    python3 eiken_total.py test --draft    # 1会話+途中の案内2つ+次の一歩だけ(Kokoro)→ out/yt_explain/eiken_total_test_draft.mp4
    python3 eiken_total.py frames --draft  # テスト版の静止画 → out/yt_explain/eiken_total_frames/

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

# 1会話1問。キー=耳トレの番号(緑・投稿済み)。chap=チャプター名(小さい検索ワード)
CONV = {
    47: dict(chap="Actually のあとに別の案|駅までの行き方"),
}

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
                "一文": "いちぶん", "4つ": "よっつ", "1回分ずつ": "いっかいぶんずつ", "準1級": "じゅんいっきゅう", "読みはじめた": "よみはじめた", "何を聞く": "なにをきく"})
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
    for no in CONV:
        if no not in J:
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
        C, Q0 = CONV[no], lr.QS[no]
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
            [("ja", f"ナンバー{n}。会話を聞く前に、選択肢を先に読もう。"), ("gap", "3.0")],
            chap=chap_fn(i, n, C) if chap_fn else f"No.{n} {C['chap']}")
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
    else:
        sys.exit("本番(build)はテスト版の OK のあとに作る")
    print("chapters:", *[f"{tt.stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    import subprocess
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
