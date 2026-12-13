"""TOEIC Part 3・4 本番形式(横長・30〜40分・1会話3問)。耳トレのオレンジ(投稿済み)の会話の声を使い回し、設問を2つ足して3問にする。

    python3 toeic_total.py test --draft   # 1会話+途中の案内2つ+次の一歩だけ(Kokoro)→ out/yt_explain/toeic_total_test_draft.mp4
    python3 toeic_total.py build          # 本番 → out/yt_explain/toeic_total.mp4 と .txt・サムネ(CONV がそろってから)

1会話の流れ(本番形式):問題番号の案内 → 先読みの時間 → 会話の音声1回(英語の間は BGM を下げる)
→ 設問を1つずつ読む+解答時間(カウントダウン)→ 答え合わせ(スクリプトの根拠の文に色・正解・言いかえとワナ)→ スクリプトと和訳でもう一度聞く。
作りは seidoku_total.py と同じ(チャプター名は小さい検索ワード、ctas={i: [声 or (声, 描画)]} で途中の案内)。
英文・設問はすべてオリジナル。新しく声にするのは足した設問と日本語の解説だけ。
"""
import glob
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import grammar_reel as gr
import listening_reel as lr  # 話者の声(uk_m・us_f2 など)と耳トレの台本 QS
import seidoku_reel as sr
import yt_explain as ye

ROOT = Path(__file__).parent
KEY = "toeic_total"
W, H, FPS = ye.W, ye.H, ye.FPS
BLUE, INK, GRAY, LIGHT = ye.BLUE, ye.INK, ye.GRAY, ye.LIGHT
ORANGE = lr.COLORS["orange"]
AB = "ABCD"
AB_SAY = ["エー", "ビー", "シー", "ディー"]
ANSWER_GAP = 6.0  # 解答時間(本番は8秒。動画では6秒+一時停止の案内)


def _j():
    """耳トレの台本の和訳(scripts_daily/mimitore_*.py の J)"""
    J = {}
    for f in sorted(glob.glob(str(ROOT / "scripts_daily" / "mimitore_*.py"))):
        ns = {}
        exec(compile(open(f, encoding="utf-8").read(), f, "exec"), ns)
        J.update(ns.get("J", {}))
    return J


# 1会話=3問。kind="orig" は耳トレの設問(声・解説はキャッシュ)、それ以外は足した設問(say は解説の声。英語は話者の声で)
CONV = {
    42: dict(
        chap="プレゼンの日程と心配ごと|Part 3 同僚との会話",
        qs=[dict(q="When will the man give the presentation?", opts=["On Friday", "On Monday", "This afternoon", "Next month"], ans=1, line=0,
                 head="日にち",
                 say=[("ja", "最初の女性のひとことに、*オン・マンデー*。プレゼンは、*月曜*です。"),
                      ("ja", "エーのフライデーは、*練習する日*。曜日が2つ出たら、*なんの日か*を聞き分けよう。")]),
            dict(kind="orig", head="言いかえ"),
            dict(q="What does the woman suggest?", opts=["Rehearsing with him", "Changing the date", "Hiring a translator", "Calling the clients"], ans=0, line=2,
                 head="提案",
                 say=[("ja", "女性の、最後のひとこと。"), ("us_f2", "Why don't we practice together on Friday?"),
                      ("ja", "ワイ・ドント・ウィーは、*しようよ*、という提案。いっしょに*練習*が、リハーサル、に言いかえられています。")])],
    ),
}
DISP = {"オン・マンデー": "on Monday", "フライデー": "Friday", "ワイ・ドント・ウィー": "Why don't we", "パート3とパート4": "Part 3・4",
        "トーイックリスニング": "TOEICリスニング", "クライアンツ": "clients", "ナーバス": "nervous"}

INTRO = ("TOEIC Part 3・4 本番形式", "*1つの会話に3問* を通しで",
         "トーイックリスニング、パート3とパート4の本番形式です。会話やトークを1回だけ聞いて、3つの設問に答えます。"
         "答え合わせでは、正解の根拠になる一文に、色をつけて解説します。")
SUMMARY = [("先読み", "音声の前に設問を読む", "When / What / suggest"),
           ("言いかえ", "正解は別の言葉で", "never presented → lacks experience"),
           ("ワナ", "聞こえた単語そのまま", "clients → angry?")]
SUMMARY_SAY = "まとめです。音声の前に、*設問を先読み*する。正解は、*言いかえ*で出てくる。聞こえた単語がそのまま入った選択肢は、*ワナ*をうたがう。この3つで、パート3とパート4は、ぐっと楽になります。"
END_HOOK = "先読みと言いかえが見えてきたら、次は、自分の口で使う番です。"

# 案内(声)。①処方箋=先読みが追いつかない人へ(公式問題集)②自己採点=8会話(24問)のあと
RX = ("音声が始まる前に、設問を読みきれなかった人。それは、耳の力より、*本番の形に慣れていない*だけです。"
      "説明欄の公式問題集で、同じ形を何セットか解くと、*先読みのリズム*が体に入ります。")
SCORE_AFTER, SCORE_Q, SCORE_OK = 8, 24, 18
SCORE = (f"ここで、自己採点です。ここまでの{SCORE_Q}問、何問正解できましたか?"
         f"{SCORE_OK}問以上の人は、聞き取る力は、もう十分。次は、*英語で話す練習*へ。"
         "それより少なかった人は、まず、*公式問題集で本番の形*に慣れるのが近道です。どちらも、説明欄にまとめています。")
gr.YOMI.update({"24問": "にじゅうよんもん", "18問": "じゅうはちもん", "3問": "さんもん", "何問": "なんもん", "1回": "いっかい",
                "一文": "いちぶん", "3つ": "みっつ", "2つ": "ふたつ", "読みきれなかった": "よみきれなかった", "何セット": "なんセット"})


def score_card(b, t, D):
    ye.right_card(b, t, f"自己採点|ここまでの{SCORE_Q}問", [(f"*{SCORE_OK}問以上* → 英語で話す練習へ", 34, False),
                                                       (f"*{SCORE_OK}問未満* → 公式問題集で本番の形に", 34, False)], x=980, y=150, w=880, d=0.3)


# ---------- 画面の部品 ----------
def script_lines(dialog):
    return [(lab, txt) for _, lab, txt in dialog]


def script_card(base, t, lines, x=70, y=150, w=860, on=None, dim=False, active=None, size=36, d=0.1, title="スクリプト"):
    """左:会話のスクリプト。on=根拠の行(青+うすい青の地)、dim=ほかの行を薄く、active=いま読んでいる行(オレンジの線)"""
    f, fl = gr.serif(size, 600), gr.jp(28)
    lh = int(size * 1.45)
    blocks = [(lab, ye.wrap(txt, f, w - 190)) for lab, txt in lines]
    hgt = 100 + sum(len(b) * lh + 26 for _, b in blocks) + 20
    lay, g = ye.card(w, hgt, title)
    yy = 100
    for i, (lab, rows) in enumerate(blocks):
        hit = on is not None and i == on
        col = BLUE if hit else ((185, 185, 185) if dim and not hit else INK)
        bh = len(rows) * lh
        if hit: g.rounded_rectangle([44, yy - 8, w - 4, yy + bh + 4], 14, fill=LIGHT + (255,))
        if active == i: g.rounded_rectangle([40, yy - 4, 48, yy + bh], 4, fill=ORANGE + (255,))
        g.rounded_rectangle([62, yy + 4, 150, yy + 46], 21, fill=((ORANGE if active == i else BLUE) if not (dim and not hit) else (205, 205, 205)) + (255,))
        g.text((106, yy + 25), lab, font=fl, fill=(255, 255, 255, 255), anchor="mm")
        for r in rows:
            g.text((176, yy), r, font=f, fill=col + (255,)); yy += lh
        yy += 26
    ye.appear(base, lay, x, y, t, d)


def listen_card(base, t, labels, act, x=70, y=150, w=860, d=0.1):
    """左:音声のあいだ。話者の丸(話している人が光る)。スクリプトは見せない"""
    lay, g = ye.card(w, 520, "音声")
    n = len(labels)
    for i, lab in enumerate(labels):
        cx = w / 2 + 20 + (i - (n - 1) / 2) * 250
        on = act == i
        r = 92 if on else 80
        g.ellipse([cx - r, 300 - r, cx + r, 300 + r], fill=(ORANGE if on else (240, 240, 240)) + (255,))
        lr.headphones(g, cx, 300, 44, (255, 255, 255) if on else (175, 175, 175))
        g.text((cx, 440), lab, font=gr.jp(36), fill=(ORANGE if on else GRAY) + (255,), anchor="mm")
    ye.appear(base, lay, x, y, t, d)


def questions_card(base, t, qs, first, x=980, y=150, w=880, cur=None, k=None, ans=None, d=0.2):
    """右:3問の設問と選択肢(問題用紙)。cur=いま読んでいる設問、k=解答時間の進み(0〜1)、ans=正解を見せる設問"""
    fq, fo = gr.serif(31, 700), gr.serif(29, 500)
    rows = []
    for j, Q in enumerate(qs):
        rows.append(("q", j, f"{first + j}. {Q['q']}"))
        for a, o in enumerate(Q["opts"]): rows.append(("o", j, a, f"({AB[a]}) {o}"))
    hgt = 90 + len(qs) * (52 + 4 * 42 + 22) + 10
    lay, g = ye.card(w, hgt, "問題用紙")
    yy = 92
    for r in rows:
        j = r[1]
        faint = cur is not None and j != cur
        if r[0] == "q":
            if cur == j: g.rounded_rectangle([40, yy - 6, w, yy + 46], 12, fill=(255, 240, 228, 255))
            g.text((60, yy), ye.wrap(r[2], fq, w - 80)[0], font=fq, fill=((185, 185, 185) if faint else INK) + (255,))
            if cur == j and k is not None:
                g.rounded_rectangle([60, yy + 44, 60 + (w - 100) * (1 - k), yy + 50], 3, fill=ORANGE + (255,))
            yy += 56
        else:
            ok = ans == j and r[2] == qs[j]["ans"]
            if ok: g.rounded_rectangle([76, yy - 4, 76 + fo.getlength(r[3]) + 28, yy + 38], 10, fill=LIGHT + (255,), outline=BLUE + (255,), width=3)
            col = BLUE if ok else ((185, 185, 185) if faint or ans == j else (70, 70, 70))
            g.text((90, yy), r[3], font=fo, fill=col + (255,)); yy += 42
            if r[2] == 3: yy += 22
    ye.appear(base, lay, x, y, t, d)


def answer_card(base, t, n, Q, x=980, y=150, w=880, d=0.15):
    """右:答え合わせの1問(設問+4つ+正解)"""
    fq, fo = gr.serif(34, 700), gr.serif(32, 500)
    ql = ye.wrap(f"{n}. {Q['q']}", fq, w - 100)
    lay, g = ye.card(w, 100 + len(ql) * 50 + 20 + 4 * 58 + 20, f"設問{n}|{Q.get('head', '')}")
    yy = 96
    for l in ql: g.text((60, yy), l, font=fq, fill=INK + (255,)); yy += 50
    yy += 16
    for a, o in enumerate(Q["opts"]):
        ok = a == Q["ans"]
        g.rounded_rectangle([60, yy, w - 20, yy + 50], 14, fill=(LIGHT if ok else (246, 246, 246)) + (255,),
                            outline=(BLUE if ok else (230, 230, 230)) + (255,), width=3 if ok else 2)
        g.text((84, yy + 25), f"({AB[a]}) {o}", font=fo, fill=(BLUE if ok else (170, 170, 170)) + (255,), anchor="lm")
        yy += 58
    ye.appear(base, lay, x, y, t, d)


def ja_card(base, t, rows, active=None, x=980, y=150, w=880, d=0.2):
    f = gr.jp(32, bold=False)
    wr = []
    for r in rows:
        line, out = "", []
        for ch in r:
            if f.getlength(line + ch) > w - 120 and ch not in "、。」?!": out.append(line); line = ch
            else: line += ch
        wr.append(out + [line])
    lay, g = ye.card(w, 100 + sum(len(x) * 50 + 30 for x in wr), "和訳")
    yy = 96
    for i, ls in enumerate(wr):
        if active == i: g.rounded_rectangle([40, yy - 4, 48, yy + len(ls) * 50 - 6], 4, fill=ORANGE + (255,))
        for l in ls: g.text((66, yy), l, font=f, fill=INK + (255,)); yy += 50
        yy += 30
    ye.appear(base, lay, x, y, t, d)


# ---------- 組み立て ----------
def dur(k, x):
    return float(x) if k == "gap" else sr.dur(k, x)


def starts_of(parts):
    """各パーツの始まりの時刻(scene の中)"""
    out, acc = [], 0.08
    for k, x in parts:
        out.append(acc); acc += dur(k, x) + 0.08
    return out


def build(nos, chap_fn=None, ctas=None):
    S, chapters = [], []
    ctas = ctas or {}
    J = _j()

    def scene(content, parts, default=2.0, outro=0.3, chap=None):
        ds = [dur(k, x) for k, x in parts]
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

    l1, l2, say = INTRO
    label = "TOEIC L&R リスニング"
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, l1, l2, y=280, s1=64, s2=110), ye.step_pill(b, t, "L", label, x=(W - pw) / 2, y=600)),
          [("ja", say)], chap="はじめに")
    qn = 1
    for i, no in enumerate(nos, 1):
        Q0, C = lr.QS[no], CONV[no]
        nv = Q0["qv"]  # ナレーター=耳トレで設問を読んだ声
        qs = []
        for x in C["qs"]:
            if x.get("kind") == "orig":
                qs.append(dict(q=Q0["question"], opts=Q0["opts"], ans=Q0["ans"], line=Q0["point_line"], head=x["head"],
                               say=Q0["point"] + Q0["trap"], orig=True))
            else:
                qs.append(x)
        labels = []
        for _, lab, _ in Q0["dialog"]:
            if lab not in labels: labels.append(lab)
        lines = script_lines(Q0["dialog"])
        first, last = qn, qn + len(qs) - 1
        tag = f"Q{first}-{last}"
        kind = "トーク" if "Part 4" in Q0["part"] else "会話"
        # 1) 先読み
        pre = [("ja", f"問題{first}から{last}。{kind}を聞く前に、設問を先に読もう。"), ("gap", "3.5")]
        scene(lambda b, t, D, qs=qs, first=first, tag=tag: (
            ye.step_pill(b, t, tag, "先読み"), listen_card(b, t, labels, None),
            questions_card(b, t, qs, first)),
            pre, chap=chap_fn(first, last, C) if chap_fn else f"問題{first}〜{last} {C['chap']}")
        # 2) 音声(会話1回 → 設問を読む+解答時間)
        parts = [(nv, f"Questions {first} through {last} refer to the following {'talk' if kind == 'トーク' else 'conversation'}."), ("gap", "0.5")]
        for v, lab, txt in Q0["dialog"]:
            parts += [(v, txt), ("gap", "0.3")]
        qmark = []
        for j, Q in enumerate(qs):
            parts += [("gap", "0.4"), (nv, f"Question {first + j}."), ("gap", "0.2"), (nv, Q["q"])]
            qmark.append(len(parts) - 3)
            parts += [("gap", f"{ANSWER_GAP}")]
        st = starts_of(parts)
        spk = [(st[p], labels.index(Q0["dialog"][m][1]), dur(*parts[p])) for m, p in enumerate(range(2, 2 + 2 * len(Q0["dialog"]), 2))]
        qwin = [(st[p], st[p + 4] if p + 4 < len(st) else None) for p in qmark]  # 設問 j の読み始め〜次の設問

        def listen(b, t, D, qs=qs, first=first, tag=tag, spk=spk, qwin=qwin, st=st, qmark=qmark):
            act = next((ix for s0, ix, d in spk if s0 <= t < s0 + d + 0.2), None)
            cur = next((j for j, (a, z) in enumerate(qwin) if a <= t and (z is None or t < z)), None)
            k = None
            if cur is not None:
                p = qmark[cur]; s_ans = st[p + 3]  # 解答時間の始まり
                if t >= s_ans: k = min(1.0, (t - s_ans) / ANSWER_GAP)
            ye.step_pill(b, t, tag, "音声は1回だけ")
            listen_card(b, t, labels, act, d=0)
            questions_card(b, t, qs, first, cur=cur, k=k, d=0)
        scene(listen, parts)
        # 3) 答え合わせ(1問ずつ)
        for j, Q in enumerate(qs):
            n = first + j
            p = [("ja", f"設問{n}。正解は、{AB_SAY[Q['ans']]}。")] + list(Q["say"])
            scene(lambda b, t, D, Q=Q, n=n, tag=tag: (
                ye.step_pill(b, t, tag, f"答え合わせ {n}"), script_card(b, t, lines, on=Q["line"], dim=True, d=0.0),
                answer_card(b, t, n, Q)), p)
        # 4) スクリプトと和訳でもう一度
        ja = J[no][0]
        p = [("ja", "スクリプトと和訳です。もう一度、聞いてみよう。"), ("gap", "0.3")]
        for v, lab, txt in Q0["dialog"]:
            p += [(v, txt), ("gap", "0.3")]
        st2 = starts_of(p)
        win = [(st2[2 + 2 * m], dur(*p[2 + 2 * m])) for m in range(len(Q0["dialog"]))]
        last_ans = lambda b, t, D, tag=tag, ja=ja, full=True: (ye.step_pill(b, t, tag, "スクリプトと和訳"), script_card(b, 99, lines, d=0.0),
                                                              full and ja_card(b, 99, ja))
        scene(lambda b, t, D, tag=tag, ja=ja, win=win: (
            ye.step_pill(b, t, tag, "スクリプトと和訳"),
            script_card(b, t, lines, active=next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None), d=0.0),
            ja_card(b, t, ja, active=next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None))), p)
        for say in ctas.get(i, []):
            say, extra = say if isinstance(say, tuple) else (say, None)
            scene(lambda b, t, D, last_ans=last_ans, extra=extra: (last_ans(b, 99, D, full=not extra), ye.next_badge(b, t), extra and extra(b, t, D)),
                  [("ja", say)], chap="自己採点" if extra else None)
        qn = last + 1
    scene(lambda b, t, D: ye.summary_card(b, t, SUMMARY, y=50, title="まとめ|Part 3・4 の解き方"), [("ja", SUMMARY_SAY)], chap="まとめ")
    scene(lambda b, t, D: (ye.summary_card(b, 99, SUMMARY, y=50, title="まとめ|Part 3・4 の解き方"), ye.next_steps(b, t, D, y=830)),
          [("ja", END_HOOK + ye.END_FLOW)], chap="次の一歩")
    return S, chapters


def render(S, out):
    """ye.render と同じ+英語の声のあいだは BGM を下げる(gr.DUCK_GAIN)"""
    ye.OUT.mkdir(parents=True, exist_ok=True)
    if gr.DRAFT: out = out.with_name(out.stem + "_draft.mp4")
    clips, speak, acc = [], [], 0.0
    for D, f, parts in S:
        t = acc + 0.08
        for k, x in parts:
            if k == "gap": t += float(x) + 0.08; continue
            mp3, dd = gr.tts(k, x); clips.append((t, mp3))
            if k != "ja": speak.append((t, t + dd))
            t += dd + 0.08
        acc += D
    total = acc
    starts, a = [], 0.0
    for D, _, _ in S: starts.append(a); a += D
    tr = gr.TRACKS[0]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
           "-stream_loop", "-1", "-i", str(ROOT / "assets" / "bgm" / tr["file"])]
    cond = "+".join(f"between(t,{max(0, s - 0.3):.2f},{e + 0.3:.2f})" for s, e in speak) or "0"
    fc = f"[1:a]volume=0.07,volume='if({cond},{gr.DUCK_GAIN},1)':eval=frame,afade=t=out:st={total - 1}:d=1[m];"; mix = "[m]"
    for i, (t0, mp3) in enumerate(clips):
        cmd += ["-i", str(mp3)]
        fc += f"[{2 + i}:a]loudnorm=I=-18:TP=-3:LRA=7,aresample=44100,adelay={int(t0 * 1000)}:all=1[v{i}];"; mix += f"[v{i}]"
    fc += f"{mix}amix=inputs={1 + len(clips)}:normalize=0,alimiter=limit=0.9[a]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", f"{total}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "20", "-c:a", "aac", "-b:a", "160k", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    base = ye.bg()
    for fi in range(int(total * FPS)):
        tg = fi / FPS
        k = max(i for i, s0 in enumerate(starts) if s0 <= tg)
        fr = base.copy(); S[k][1](fr, tg - starts[k])
        fr.convert("RGB").save(p.stdin, "JPEG", quality=90)
    p.stdin.close(); p.wait()
    out.with_suffix(".voice.json").write_text(json.dumps(gr.MANIFEST, ensure_ascii=False, indent=1)); gr.MANIFEST.clear()
    print(out, f"{total:.1f}s")
    return out


def stamp(x):
    h, m, s = int(x // 3600), int(x % 3600 // 60), int(x % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main(cmd):
    ye.DISP.update(DISP)
    if cmd == "test":  # 1会話+案内2つ+まとめ・次の一歩
        S, chapters = build([42], ctas={1: [RX, (SCORE, score_card)]})
        out = render(S, ye.OUT / f"{KEY}_test.mp4")
    elif cmd == "frames":  # 画面の確認用に静止画を書き出す(声は作る)
        S, _ = build([42], ctas={1: [RX, (SCORE, score_card)]})
        d = ye.OUT / "toeic_total_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            for frac in (0.5, 0.92):
                fr = ye.bg(); f(fr, D * frac); fr.convert("RGB").save(d / f"s{i:02d}_{int(frac * 100)}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    else:
        sys.exit("build は CONV がそろってから")
    print("chapters:", *[f"{stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
