"""クイズファイ黒(英検準1級の単語・瞬間英作文)の YouTube 長い動画「聞き流し」(横長 1920×1080)。

1語ごとに 英単語 → 意味 → 日本語の例文 → (考える間) → 英語の例文 → もう一度 英語の例文。
声はリールのキャッシュ(英語=Lily/ElevenLabs、日本語=Nanami/edge-tts 無料)を使い回すので、クレジットはほぼ0。
途中2回+最後に「橋渡し」の案内(覚えた単語 → 次の段階 → 教材 → お得情報)。案内の声も Nanami。

  .venv-tts/bin/python quizify_black_long.py test    → out/yt_explain/black_long_test.mp4(数語+案内2つ)
  .venv-tts/bin/python quizify_black_long.py build   → out/yt_explain/black_long.mp4(全語・約60分)

画像は場面ごとに1枚だけ描き、ffmpeg の concat で長さを指定してつなぐ(60分でも速い)。
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

import quizify_black as qb

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "yt_explain"
W, H = 1920, 1080
SR = qb.SR
BG, MINT, WHITE, GRAY = qb.BG, qb.MINT, qb.WHITE, (120, 120, 120)

F_NO = qb.font("EBGaramond-Italic%5Bwght%5D.ttf", 64, [400])
F_HEAD = qb.font("MPLUSRounded1c-Light.ttf", 40)
F_WORD = qb.font("OpenSans%5Bwdth,wght%5D.ttf", 104, [700, 100])
F_MEAN = qb.font("MPLUSRounded1c-Light.ttf", 52)
F_JA = qb.font("MPLUSRounded1c-Light.ttf", 50)
F_EN = qb.font("OpenSans%5Bwdth,wght%5D.ttf", 60, [700, 100])
F_SMALL = qb.font("MPLUSRounded1c-Light.ttf", 32)
F_CTA = qb.font("MPLUSRounded1c-Light.ttf", 58)
F_CTA2 = qb.font("MPLUSRounded1c-Light.ttf", 44)

# 間(秒)。リールと同じ+聞き流し用に英語をもう一度(別の人の声で)
GAP = {"word": qb.WORD_MEAN, "mean": qb.MEAN_JA, "ja": qb.JA_EN, "en": 1.0, "en2": 1.6}

INTRO = ("英検準1級の単語を、瞬間英作文で聞き流し。"
         "英単語、意味、日本語の例文のあと、すこし間があります。英語で言ってみてから、答えを聞いてね。")

# 案内(声, 画面の見出し, 画面の行)。商品名は声では本筋だけ。値段・割引は deal_check.py で確かめたものだけ足す
CTA_MID1 = ("ここまでで、英語の例文、いくつ言えましたか。"
            "単語は、覚えただけだと、会話ではなかなか出てきません。"
            "次の段階は、自分の言葉として、口から出す練習です。"
            "AIを相手に話せるスピークなら、いま覚えた単語で、そのまま話す練習ができます。"
            "くわしくは、説明欄にまとめています。",
            "覚えた単語を、口から出す",
            ["① 聞いて覚える(この動画)", "② 自分で使って話す → AI英会話スピーク", "くわしくは説明欄に ↓"])
CTA_MID2 = ("ここで出てきた単語は、英検準1級の長文や、単語の問題に、よく出るものばかりです。"
            "派生語や、似た語との違いまで、一冊でまとめて押さえたい人は、単語集で整理しておくと、本番で迷いません。"
            "おすすめは、説明欄に置いています。",
            "一冊で、まとめて整理する",
            ["派生語・似た語との違いまで", "英検準1級の単語集 → 説明欄に ↓"])
CTA_END = ("おつかれさまでした。"
           "聞いて覚えた単語は、使うと、ぐっと忘れにくくなります。"
           "まずは単語集で整理して、次はスピークで声に出して話してみてください。"
           "どちらも、説明欄にまとめています。",
           "次の一歩",
           ["① 単語集で整理する", "② 声に出して話す → スピーク", "説明欄にまとめています ↓"])


def items_all():
    return [i for r in qb.REELS for i in r["items"]]


# 英語の例文の2回目は別の人(2026-12-28 ユーザー):1回目=Lily(イギリス英語・女性)、2回目=Liam(アメリカ英語・男性)
EN2_VOICE, EN2_SPEED = "TX3LPaxmHKxFdv7VOQHJ", 1.0
DRAFT = "--draft" in sys.argv  # 2回目の声を無料の Kokoro(am_michael)で作る。本番は ElevenLabs(全252文で約9,200字)
qb.LEVEL[EN2_VOICE] = qb.LEVEL[qb.EN_VOICE]


def en2(text):
    if not DRAFT:
        return qb.tts(EN2_VOICE, text, EN2_SPEED)
    import hashlib
    import grammar_reel as gr
    vid = "kokoro-am_michael"
    qb.LEVEL[vid] = qb.LEVEL[qb.EN_VOICE]
    cache, keep = ROOT / "cache" / "draft_tts", qb.CACHE
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f"{vid}_{hashlib.sha1(f'{text}|1.0'.encode()).hexdigest()[:12]}.mp3"
    if not path.exists():
        wav = path.with_suffix(".wav")
        gr._kokoro("m", text, wav)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), str(path)], check=True)
        wav.unlink()
    qb.CACHE = cache
    try:
        return qb.tts(vid, text, 1.0)
    finally:
        qb.CACHE = keep


def ja(text):
    return qb.tts(qb.JA_VOICE, text, qb.JA_SPEED)


def en(text):
    return qb.tts(qb.EN_VOICE, text, qb.EN_SPEED)


def base(head="瞬間英作文 聞き流し|英検準1級", pr=False):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    qb.spaced(d, (120, 110), head, F_HEAD, MINT, 4)
    if pr:
        d.text((W - 120, 110), "PR", font=F_SMALL, fill=GRAY, anchor="rs")
    return im, d


def word_frame(item, stage, k, total):
    no, word, mean, _, ja_ex, en_ex = item[:6]
    im, d = base()
    d.text((W - 120, 110), f"{k} / {total}", font=F_SMALL, fill=GRAY, anchor="rs")
    d.text((120, 300), str(no), font=F_NO, fill=MINT, anchor="ls")
    d.text((120, 450), word, font=F_WORD, fill=WHITE, anchor="ls")
    if stage != "word":
        qb.spaced(d, (124, 560), mean, F_MEAN, MINT, 3)
    if stage in ("ja", "en", "en2"):
        d.line([(120, 640), (W - 120, 640)], fill=(60, 60, 60), width=2)
        for i, line in enumerate(qb.wrap_ja(d, ja_ex, F_JA, W - 300, 3)):
            qb.spaced(d, (124, 740 + i * 70), line, F_JA, MINT, 3)
    if stage in ("en", "en2"):
        d.text((W - 120, 822), "イギリス英語" if stage == "en" else "アメリカ英語", font=F_SMALL, fill=GRAY, anchor="rs")
        for i, line in enumerate(qb.wrap(d, en_ex, F_EN, W - 260)):
            d.text((120, 900 + i * 80), line, font=F_EN, fill=WHITE, anchor="ls")
    return im


def cta_frame(head, lines):
    im, d = base(pr=True)
    qb.spaced(d, (120, 470), head, F_CTA, WHITE, 4)
    for i, line in enumerate(lines):
        qb.spaced(d, (124, 610 + i * 90), line, F_CTA2, MINT if i < len(lines) - 1 else GRAY, 3)
    return im


def text_frame(title, sub):
    im, d = base()
    qb.spaced(d, (120, 480), title, F_CTA, WHITE, 4)
    qb.spaced(d, (124, 580), sub, F_CTA2, MINT, 3)
    return im


def plan(items, ctas):
    """[(画像, 声の配列, 後ろの間)] と チャプター。ctas={何語目のあと: CTA}"""
    total = len(items)
    seq, chapters = [], []
    seq.append((text_frame("英検準1級の単語 × 瞬間英作文", f"聞き流しで {total}語"), ja(INTRO), 1.2))
    for k, item in enumerate(items, 1):
        if k % 25 == 1 and total - k >= 10:  # 端数が10語未満なら前のチャプターにまとめる
            end = total if total - (k + 24) < 10 else k + 24
            chapters.append((len(seq), f"{k}〜{end}語目 {item[1]} など|英検準1級の単語"))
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


def render(seq, out):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    audio, lst, t, starts = [np.zeros(int(SR * 0.5), np.float32)], [], 0.5, []
    for n, (im, clip, gap) in enumerate(seq):
        png = tmp / f"{n:05d}.png"
        im.save(png)
        dur = len(clip) / SR + gap
        if n == 0:
            dur += 0.5
        starts.append(t - (0.5 if n == 0 else 0))
        audio += [clip, np.zeros(int(SR * gap), np.float32)]
        lst.append(f"file '{png}'\nduration {dur:.3f}")
        t += len(clip) / SR + gap
    lst.append(f"file '{tmp / f'{len(seq) - 1:05d}.png'}'")
    (tmp / "list.txt").write_text("\n".join(lst) + "\n")
    a = np.concatenate(audio)
    sf.write(tmp / "a.wav", a, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    "-i", str(tmp / "a.wav"), "-r", "30", "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print(f"✓ {out.relative_to(ROOT)}({len(a) / SR / 60:.1f}分・peak {float(np.max(np.abs(a))):.2f})")
    return starts


def chapters_txt(starts, chapters):
    def ts(s):
        s = int(s)
        return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"
    return "\n".join(["00:00 はじめに"] + [f"{ts(starts[i])} {name}" for i, name in chapters])


def voice_json():
    """日本語の案内(はじめ・途中・最後)を読みチェック用に書き出す。単語・例文の声は投稿済みリールと同じ。"""
    import hashlib, json
    out = []
    for text in [INTRO, CTA_MID1[0], CTA_MID2[0], CTA_END[0]]:
        ja(text)
        mp3 = qb.CACHE / f"{qb.JA_VOICE}_{hashlib.sha1(f'{text}|{qb.JA_SPEED}'.encode()).hexdigest()[:12]}.mp3"
        out.append({"kind": "ja", "text": text, "mp3": str(mp3)})
    path = OUT / "black_long.voice.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return path


BOOK_URL = "https://link.amazon/B01LkBcbV"  # 出る順で最短合格!英検準1級単熟語EX 第2版(books.json の eiken_p1_tanjukugo)
TITLE = "英検準1級の単語 瞬間英作文 252語|例文を英語で言う練習・聞き流しでも復習できる"


def write_txt(starts, chapters, minutes):
    """説明欄(タイトル・概要・橋渡しの案内・チャプター・タグ・固定コメント)。お得情報は確認できたものだけ(12/28 は未確認なので入れない)。"""
    import yt_cta
    sp = yt_cta.items()["speak"]
    desc = f"""英検準1級の単語を、瞬間英作文で{len(items_all())}語。聞き流しでも復習できる約{minutes}分です。
復習用の問題・音声は無料のサイトにまとめています👉 {yt_cta.SITE}

英単語 → 意味 → 日本語の例文のあと、少し間があります。英語で言ってみてから、答えを聞いてください。
英語の例文は2回。1回目はイギリス英語、2回目はアメリカ英語で読みます🎧

単語は、聞いて覚えただけだと、会話ではなかなか口から出てきません💡
まずは1冊で、派生語や似た語との違いまで整理しておくと、本番で迷わなくなります。
📗 出る順で最短合格!英検準1級単熟語EX 第2版
{BOOK_URL}

覚えた単語は、次は声に出して使う練習を。AIを相手に、今日の例文をそのまま話してみてください。
🗣️ スピーク(AI英会話アプリ)
{sp["a8url"]}
使ってみた感想はこちら👉 {sp["review"]}

※一部のリンクは広告(PR)です

▼チャプター
{chapters_txt(starts, chapters)}

#英検準1級 #瞬間英作文 #英単語
"""
    tags = "英検準1級 単語,英検準1級 単語 聞き流し,瞬間英作文,瞬間英作文 聞き流し,英検準1級 語彙,英単語 例文,英検準1級 単熟語,英語 聞き流し"
    pin = ("📌 復習用に、問題と音声を無料のサイトにまとめています。\n" + yt_cta.SITE +
           "\n単語集・話す練習のおすすめは説明欄にあります。")
    out = OUT / "black_long.txt"
    out.write_text(f"【タイトル】\n{TITLE}\n\n【説明欄】\n{desc}\n【タグ】\n{tags}\n\n【固定コメント】\n{pin}\n")
    import yt_thumb
    yt_thumb.make("英検準1級", "瞬間英作文 聞き流し", str(len(items_all())), "語", yt_thumb.pick("black_long"), OUT / "black_long_thumb.jpg")
    print(f"✓ {out.relative_to(ROOT)}・black_long_thumb.jpg")


if __name__ == "__main__":
    cmd = (sys.argv[1:] or ["test"])[0]
    if cmd == "voice":
        print(voice_json())
        sys.exit()
    its = items_all()
    if cmd == "test":
        items = its[:6]
        seq, ch = plan(items, {4: CTA_MID1})
        starts = render(seq, OUT / ("black_long_test_draft.mp4" if DRAFT else "black_long_test.mp4"))
        # 2つ目の案内の画面も1枚確かめる
        cta_frame(CTA_MID2[1], CTA_MID2[2]).save(OUT / "black_long_test_cta2.png")
        word_frame(items[0], "en2", 1, len(its)).save(OUT / "black_long_test_word.png")
        print(chapters_txt(starts, ch))
    elif cmd == "build":
        n = len(its)
        seq, ch = plan(its, {n // 3: CTA_MID1, n * 2 // 3: CTA_MID2})
        starts = render(seq, OUT / "black_long.mp4")
        print(chapters_txt(starts, ch))
        write_txt(starts, ch, round(starts[-1] / 60))
