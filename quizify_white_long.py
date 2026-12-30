"""クイズファイ白(英単語・初級=やさしめのコロケーション)の YouTube 長い動画「聞き流し」(横長 1920×1080)。

黒の聞き流し(quizify_black_long.py)と同じ作り。1表現ごとに 英語 → 意味 → 日本語の例文 → (考える間) → 英語の例文 → もう一度 英語の例文。
声は白のリールのキャッシュ(英語1回目=Lily イギリス英語・女性/2回目=Charlie 男性、日本語=Nanami)を使い回すので、クレジットは0。
見た目は白のリールと同じ(明るいグレーの地・黒い字・Cardo+筑紫A丸ゴシック)。

  .venv-tts/bin/python quizify_white_long.py test    → out/yt_explain/white_long_test.mp4(6表現+案内1つ)
  .venv-tts/bin/python quizify_white_long.py build   → out/yt_explain/white_long.mp4(全表現)
"""
import sys

from PIL import Image, ImageDraw, ImageFont

import quizify_black as qb
import quizify_black_long as bl
import quizify_white as qw

ROOT, OUT = bl.ROOT, bl.OUT
W, H = bl.W, bl.H
BG, INK = qw.BG, qw.INK
ACCENT = (52, 120, 92)   # 黒のミントの代わり(明るい地で読める深い緑)
GRAY = (130, 134, 130)
LINE = (205, 210, 205)


def tsu(size):
    return ImageFont.truetype(qw.TSUKUSHI, size, index=1)


F_NO = qb.font("Cardo-Italic.ttf", 64)
F_HEAD = tsu(40)
F_MEAN = tsu(52)
F_JA = tsu(50)
F_EN = qb.font("Cardo-Bold.ttf", 62)
F_SMALL = tsu(32)
F_CTA = tsu(58)
F_CTA2 = tsu(44)

HEAD = "英熟語・連語の瞬間英作文 聞き流し|英検3級〜2級"
GAP = {"word": qw.WORD_MEAN, "mean": qw.MEAN_JA, "ja": qw.JA_EN, "en": qw.EN_EN, "en2": 1.6}
EN2_LABEL = "オーストラリア英語"  # Charlie(ElevenLabs の説明ではオーストラリアの男性)

INTRO = ("英検3級から2級によく出る、英語のフレーズを、瞬間英作文で聞き流し。"
         "英語、意味、日本語の例文のあと、すこし、まがあります。英語で言ってみてから、答えを聞いてね。")

CTA_MID1 = ("ここまでで、英語の例文、いくつ言えましたか。"
            "フレーズは、覚えただけだと、会話ではなかなか出てきません。"
            "次の段階は、自分の言葉として、口から出す練習です。"
            "AIを相手に話せるスピークなら、いま覚えたフレーズで、そのまま話す練習ができます。"
            "くわしくは、説明欄にまとめています。",
            "覚えたフレーズを、口から出す",
            ["① 聞いて覚える(この動画)", "② 自分で使って話す → AI英会話スピーク", "くわしくは説明欄に ↓"])
CTA_MID2 = ("ここで出てきたフレーズは、英検や、大学入試の、ならべかえや、穴うめの問題に、よく出るものばかりです。"
            "組み合わせごと、セットで覚えたい人は、一冊の単語集で、まとめて整理しておくと、本番で迷いません。"
            "おすすめは、説明欄に置いています。",
            "一冊で、まとめて整理する",
            ["前置詞まで、セットで覚える", "受験・英検の単語集 → 説明欄に ↓"])
CTA_END = ("おつかれさまでした。"
           "聞いて覚えたフレーズは、使うと、ぐっと忘れにくくなります。"
           "まずは単語集で整理して、次はスピークで声に出して話してみてください。"
           "どちらも、説明欄にまとめています。",
           "次の一歩",
           ["① 単語集で整理する", "② 声に出して話す → スピーク", "説明欄にまとめています ↓"])


def items_all():
    return qw.ITEMS


def en(text):
    return qb.tts(qw.EN_VOICE, text, qw.EN_SPEED)


def en2(text):
    return qb.tts(qw.EN2_VOICE, text, qw.EN2_SPEED)


def ja(text):
    return qb.tts(qw.JA_VOICE, text, qw.JA_SPEED)


def fit(d, text, name, size, width, low=60):
    """1行に収まる一番大きい英字(収まらなければ low で2行に)"""
    while size > low and d.textlength(text, font=qb.font(name, size)) > width:
        size -= 4
    return qb.font(name, size)


def base(pr=False):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    qb.spaced(d, (120, 110), HEAD, F_HEAD, ACCENT, 3)
    if pr:
        d.text((W - 120, 110), "PR", font=F_SMALL, fill=GRAY, anchor="rs")
    return im, d


def word_frame(item, stage, k, total):
    no, word, mean, _, ja_ex, en_ex = item[:6]
    im, d = base()
    d.text((W - 120, 110), f"{k} / {total}", font=F_SMALL, fill=GRAY, anchor="rs")
    d.text((120, 290), str(no), font=F_NO, fill=ACCENT, anchor="ls")
    f = fit(d, word, "Cardo-Bold.ttf", 104, W - 240)
    lines = qb.wrap(d, word, f, W - 240)
    for i, line in enumerate(lines):
        d.text((120, 440 + i * 100 - (len(lines) - 1) * 100), line, font=f, fill=INK, anchor="ls")
    if stage != "word":
        qb.spaced(d, (124, 555), mean, F_MEAN, ACCENT, 2)
    if stage in ("ja", "en", "en2"):
        d.line([(120, 640), (W - 120, 640)], fill=LINE, width=2)
        for i, line in enumerate(qb.wrap_ja(d, ja_ex, F_JA, W - 300, 2)):
            qb.spaced(d, (124, 740 + i * 70), line, F_JA, INK, 2)
    if stage in ("en", "en2"):
        d.text((W - 120, 822), "イギリス英語" if stage == "en" else EN2_LABEL, font=F_SMALL, fill=GRAY, anchor="rs")
        for i, line in enumerate(qb.wrap(d, en_ex, F_EN, W - 260)):
            d.text((120, 905 + i * 80), line, font=F_EN, fill=INK, anchor="ls")
    return im


def cta_frame(head, lines):
    im, d = base(pr=True)
    qb.spaced(d, (120, 470), head, F_CTA, INK, 4)
    for i, line in enumerate(lines):
        qb.spaced(d, (124, 610 + i * 90), line, F_CTA2, ACCENT if i < len(lines) - 1 else GRAY, 3)
    return im


def text_frame(title, sub):
    im, d = base()
    qb.spaced(d, (120, 480), title, F_CTA, INK, 4)
    qb.spaced(d, (124, 580), sub, F_CTA2, ACCENT, 3)
    return im


def plan(items, ctas):
    total = len(items)
    seq, chapters = [], []
    seq.append((text_frame("英熟語・連語 × 瞬間英作文", f"聞き流しで {total}フレーズ"), ja(INTRO), 1.2))
    for k, item in enumerate(items, 1):
        if k % 25 == 1 and total - k >= 10:
            end = total if total - (k + 24) < 10 else k + 24
            chapters.append((len(seq), f"{k}〜{end} {item[1]} など|英検2級の英熟語"))
        _, word, _, said, ja_ex, en_ex = item[:6]
        for stage, clip in (("word", en(word)), ("mean", ja(said)), ("ja", ja(ja_ex)), ("en", en(en_ex)), ("en2", en2(en_ex))):
            seq.append((word_frame(item, stage, k, total), clip, GAP[stage]))
        if k in ctas:
            say, head, lines = ctas[k]
            chapters.append((len(seq), "次の一歩(おすすめ教材)"))
            seq.append((cta_frame(head, lines), ja(say), 1.2))
    chapters.append((len(seq), "まとめ・次の一歩"))
    say, head, lines = CTA_END
    seq.append((cta_frame(head, lines), ja(say), 1.5))
    return seq, chapters


def voice_json():
    """日本語の案内(はじめ・途中・最後)を読みチェック用に。フレーズ・例文の声は投稿済みリールと同じ。"""
    import hashlib, json
    out = []
    for text in [INTRO, CTA_MID1[0], CTA_MID2[0], CTA_END[0]]:
        ja(text)
        mp3 = qb.CACHE / f"{qw.JA_VOICE}_{hashlib.sha1(f'{text}|{qw.JA_SPEED}'.encode()).hexdigest()[:12]}.mp3"
        out.append({"kind": "ja", "text": text, "mp3": str(mp3)})
    path = OUT / "white_long.voice.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return path


if __name__ == "__main__":
    qb.LEVEL.update(qw.LEVEL)
    cmd = (sys.argv[1:] or ["test"])[0]
    if cmd == "voice":
        print(voice_json())
        sys.exit()
    its = items_all()
    if cmd == "test":
        items = its[:6]
        seq, ch = plan(items, {4: CTA_MID1})
        starts = bl.render(seq, OUT / "white_long_test.mp4")
        cta_frame(CTA_MID2[1], CTA_MID2[2]).save(OUT / "white_long_test_cta2.png")
        word_frame(items[0], "en2", 1, len(its)).save(OUT / "white_long_test_word.png")
        long = max(its, key=lambda i: len(i[1]) + len(i[5]))  # 一番長い表現・例文で、はみ出しを確かめる
        word_frame(long, "en2", 1, len(its)).save(OUT / "white_long_test_longest.png")
        print(chapters_txt := bl.chapters_txt(starts, ch))
    elif cmd == "build":
        n = len(its)
        seq, ch = plan(its, {n // 3: CTA_MID1, n * 2 // 3: CTA_MID2})
        starts = bl.render(seq, OUT / "white_long.mp4")
        print(bl.chapters_txt(starts, ch))
