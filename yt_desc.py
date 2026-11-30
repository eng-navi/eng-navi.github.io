"""YouTube の説明欄を、シリーズごとの型で作って書きかえる(再生回数の多い順に少しずつ)。

    .venv-tts/bin/python yt_desc.py next 20     # まだ書きかえていない上位20本を書きかえる
    .venv-tts/bin/python yt_desc.py preview <動画ID>

- 型:動画の一言 → サイトの案内 → おすすめ(PR)3つ(本は Amazon 直リンク、アプリ・サービスは /osusume/ 経由)→ 再生リストのリンク(元の説明欄にあれば残す)→ ハッシュタグ
- 書きかえた動画は out/yt_desc/done.json に記録。前の説明欄は out/yt_desc/backup/
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DIR = ROOT / "out" / "yt_desc"
DONE = DIR / "done.json"
SITE = "https://eng-navi.github.io/?utm_source=youtube"
OSU = "https://eng-navi.github.io/osusume/?from=yt"
AMZ = lambda asin, lid: f"https://www.amazon.co.jp/dp/{asin}?tag=mokumoku70e-22&linkCode=ll2&linkId={lid}&language=ja_JP&ref_=as_li_ss_tl"

BOOKS = {
    "pinnacle": ("『大学入試 無敵の難単語 PINNACLE 420』", "難しい単語で手が止まる人に。最難関レベルの語彙をまとめて固められます", AMZ("B0CK4HSRZN", "8ecd3ddef08dd6642b8ef647882ce7d7")),
    "kikufure": ("『TOEIC L&Rテスト 聞いて覚える頻出英語フレーズ キクフレ』", "よく出るフレーズを音声つきで。聞いた英語を本で確認したい人に", "https://link.amazon/B09qOB6Ou"),
    "idiomatic": ("『飛躍のフレーズ IDIOMATIC 300』", "よくある言い回しを英文ごと覚えられる。問題300問つき", "https://link.amazon/B0eHBRPkB"),
    "hanon": ("『英語のハノン 初級』", "わかる英語を「口から出る」ところまで落とし込むドリル\n▶ 実際に使った感想:https://note.com/english__nonono/n/n8b3b665fef6a", AMZ("B09NY53725", "aaa9fc05b00ffc5bcfd72de9d08bdca0")),
    "oversight": ("『大学入試英単語 OVERSIGHT』", "「見たことはあるのに訳せない」単語をクイズ形式で", AMZ("B0H2BMN624", "c9b5d7da796b8d08904c91469500b648")),
    "shortcuts": ("『大学受験 英文法・語法SHORTCUTS』", "よく出る良問だけの254問。全問に正解率つきで、苦手がわかる", "https://link.amazon/B0bwqM40M"),
}
APPS = {
    "speak": ("🗣 アプリ:スピーク(AI英会話)", "聞いた英語を、AI相手に声に出して使う練習に。24時間・予約なしで、1日5分から\n▶ 600分使ってみた体験記:https://note.com/english__nonono/n/n99960bcd7af3", "speak"),
    "torabit": ("🗣 アプリ:TORAbit(トラビット)", "シャドーイングと瞬間英作文を、AIの採点つきで1日5分から", "torabit"),
    "studysapuri": ("📱 アプリ:スタディサプリENGLISH TOEIC対策コース", "文法の学び直しからパート別の対策まで、スマホで。無料体験あり", "studysapuri"),
}
BIG = ("🏆 本気で伸ばしたい人へ:PROGRIT(英語コーチング)", "何をどれだけやるかを一緒に決めて、伴走してくれる英語コーチング", "progrit")

# シリーズ:(タイトルに含まれる語, 一言, 本, アプリ, ハッシュタグ)
SERIES = [
    ("英語耳をつくるリスニング", "ネイティブの自然な英語を聞き取る、リスニングのトレーニングです。1回で聞き取れるか試してみてください。", "kikufure", "speak", "#英語リスニング #英語耳 #shorts"),
    ("必勝パターン", "TOEIC によく出る問題の「解き方の型」を、短いクイズで身につけるシリーズです。", "kikufure", "studysapuri", "#TOEIC #TOEIC対策 #shorts"),
    ("英検準1級の英熟語", "英検準1級によく出る英熟語を、ネイティブの例文で1つずつ覚えるシリーズです。", "idiomatic", "speak", "#英検準1級 #英熟語 #shorts"),
    ("よく使う英単語", "ネイティブが日常でよく使う英単語を、聞き流しで覚えるシリーズです。", "hanon", "speak", "#英単語 #聞き流し #shorts"),
    ("瞬間英作文", "日本語を見て、すぐに英語で言う「瞬間英作文」のトレーニングです。声に出して練習してみてください。", "hanon", "torabit", "#瞬間英作文 #英会話 #shorts"),
    ("英検一級", "英検1級レベルの単語を、イギリス英語で聞き流せる動画です。すきま時間に、耳から語彙を増やしましょう。", "pinnacle", "speak", "#英検1級 #英単語 #聞き流し"),
    ("英検1級", "英検1級レベルの単語を、イギリス英語で聞き流せる動画です。すきま時間に、耳から語彙を増やしましょう。", "pinnacle", "speak", "#英検1級 #英単語 #聞き流し"),
    ("TOEIC", "TOEIC によく出る単語・フレーズを、イギリス英語で聞き流せる動画です。", "kikufure", "studysapuri", "#TOEIC #英単語 #聞き流し"),
    ("", "自然なイギリス英語を聞き流して、英語の耳をつくる動画です。作業中や寝る前のBGMにどうぞ。", "kikufure", "speak", "#英語リスニング #聞き流し #イギリス英語"),
]


def series_of(title):
    return next(s for s in SERIES if s[0] in title)


def is_short(v):
    import re as _re
    m = _re.fullmatch(r"PT(?:(\d+)M)?(?:(\d+)S)?", v.get("duration", ""))
    return bool(m) and int(m.group(1) or 0) * 60 + int(m.group(2) or 0) <= 180


def make_short(v):
    """ショートは説明欄のリンクを押せないので、プロフィールのリンク(/go/)に案内する短い形。"""
    _, intro, book, app, tags = series_of(v["title"])
    b, a = BOOKS[book], APPS[app]
    return (f"📚 答え合わせ・音声つき復習(無料)と、おすすめの教材は、チャンネル名を押して出るプロフィールのリンクから\n\n{intro}\n\n"
            f"🎁 おすすめ(PR):{b[0]}/{a[0].split(':', 1)[-1]}/PROGRIT(英語コーチング)\n🔗 eng-navi.github.io/go\n\n{tags}")


# 横長の動画:2026-11-30〜 yt_cta.flow(動画の一言 → 本 → アプリ → コーチング → ほかの選択肢、最大6つ・PR は最後に小さく)
# シリーズごとの yt_cta の本の種類・相性(area)・場面の一言
LONG = {"英語耳をつくるリスニング": ("listening", "listening", "聞き取れるようになっても、\n同じ英語を自分の口で言えるかは、また別の力です💡"),
        "必勝パターン": ("toeic", "toeic", "解き方の型がわかれば、TOEICの問題は解けるようになります。\nでも、仕事の英語でとっさに使うのは、また別の力です💡"),
        "英検準1級の英熟語": ("idiom", "default", "熟語は、意味がわかれば問題では選べます。\nでも、会話でとっさに口から出すのは、また別の力です💡"),
        "よく使う英単語": ("speaking", "speaking", "聞いてわかる単語も、\n自分の口からとっさに出せるかは、また別の力です💡"),
        "瞬間英作文": ("speaking", "speaking", "動画のスピードで言えたら、かなりの力です。\nあとは、相手のいる会話でとっさに出せるかが、次の段階です💡"),
        "英検一級": ("vocab", "default", "聞き流しで覚えた単語も、\n読んだり話したりする中で使えるかは、また別の力です💡"),
        "英検1級": ("vocab", "default", "聞き流しで覚えた単語も、\n読んだり話したりする中で使えるかは、また別の力です💡"),
        "TOEIC": ("toeic", "toeic", "聞き流しで覚えた単語も、\n本番の問題や仕事の英語で使えるかは、また別の力です💡"),
        "": ("listening", "listening", "聞き流しで耳が慣れてきたら、\n同じ英語を自分の口で言えるかが、次の段階です💡")}


def make(v):
    if is_short(v):
        return make_short(v)
    import yt_cta
    key, intro, _, _, tags = series_of(v["title"])
    book, area, moment = LONG.get(key, LONG[""])
    m = re.search(r"(\*🍿 WATCH NEXT:\*.*?)(?=\n\s*\n?\*|\Z)", v.get("description", ""), re.S)
    watch = ("\n\n" + m.group(1).strip()) if m else ""
    rec = yt_cta.flow(book, v["title"], seed="yt_long_" + v["id"], area=area, moment=moment)
    return (f"📚 この動画の英語は、無料のサイトで答え合わせ・音声つき復習ができます👇\n{SITE}\n\n{intro}\n\n"
            f"{rec}{watch}\n\n{tags}")


def own_desc(title):
    """out/yt_explain・out/yt_compile の .txt で、タイトル(A案・B案)が同じものの説明欄"""
    import glob
    for p in glob.glob(str(ROOT / "out" / "yt_explain" / "*.txt")) + glob.glob(str(ROOT / "out" / "yt_compile" / "*.txt")):
        t = open(p, encoding="utf-8").read()
        heads = re.findall(r"タイトル[^:\n]*:\n([^\n]+)", t)
        if any(h.strip()[:25] == title.strip()[:25] for h in heads) and "説明欄:" in t:
            return t.split("説明欄:\n", 1)[1].split("\n\nタグ", 1)[0].strip()
    return None


def main():
    import yt_api
    vids = json.loads((DIR / "videos.json").read_text())
    done = json.loads(DONE.read_text()) if DONE.exists() else ["An68yJqgE9U", "tggOVDA9n_Q", "z5LknIGplVY", "MNXDpCCqcy8", "Ft2ANjkB0MU"]
    if sys.argv[1] == "preview":
        print(make(next(v for v in vids if v["id"] == sys.argv[2])))
        return
    if sys.argv[1] == "redo":  # 型を変えたとき:書きかえ済みの動画をもう一度、新しい型で
        for vid in list(done):
            v = next(x for x in vids if x["id"] == vid)
            old = (DIR / "backup" / f"{vid}.txt")
            if old.exists():
                v = {**v, "description": old.read_text()}  # 再生リストのリンクは元の説明欄から拾う
            yt_api.update(vid, make(v), backup=False)
        print(f"作り直し {len(done)} 本")
        return
    if sys.argv[1] == "long":  # 横長の動画を全部、新しい型に(済みのものも)。前の説明欄は backup/
        import re as _re
        def sec(d):
            m_ = _re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
            return int(m_[1] or 0) * 3600 + int(m_[2] or 0) * 60 + int(m_[3] or 0) if m_ else 0
        LDONE = DIR / "long_done.json"
        ldone = json.loads(LDONE.read_text()) if LDONE.exists() else []
        todo = [v for v in vids if sec(v["duration"]) > 180 and v["id"] not in ldone][: int(sys.argv[2]) if len(sys.argv) > 2 else 999]
        for v in todo:
            old = DIR / "backup" / f"{v['id']}.txt"
            if old.exists():
                v = {**v, "description": old.read_text()}  # 再生リストのリンクは元の説明欄から
            own = own_desc(v["title"])  # 私が作った動画(解説・まとめ)は、チャプターつきの専用の説明欄を使う
            yt_api.update(v["id"], own or make(v), backup=not old.exists())
            ldone.append(v["id"]); LDONE.write_text(json.dumps(ldone, indent=1))
        print(f"横長 {len(todo)} 本を書きかえ(合計 {len(ldone)} 本)")
        return
    n = int(sys.argv[2])
    for v in [v for v in vids if v["id"] not in done][:n]:
        yt_api.update(v["id"], make(v))
        done.append(v["id"])
        DONE.write_text(json.dumps(done, indent=1))
    print(f"書きかえ済み {len(done)} / {len(vids)} 本")


if __name__ == "__main__":
    main()
