"""YouTube の長い動画の「おすすめ(松竹梅)」と案内(CTA)。まとめ動画を作るたびに必ずこれを通す(2026-11-28 ユーザー指定)。

    python3 yt_cta.py out/yt_compile/theme_tense.txt ...   # 既存の .txt の説明欄を松竹梅の形に書きかえ、固定コメントを足す

決めごと:
- おすすめは3つまで。「こうしたい人はこれ」と、目的別に並べる(松=最短で結果/竹=自分のペースで本/梅=スキマ時間のアプリ)。
  3つで多すぎないかは、yt の数字(/osusume/?from=yt のクリック)を見て2つと比べる。
- 本は Amazon 直リンク。A8 のサービスも直リンク(2026-11-28〜:A8 のメディアに YouTube チャンネルを登録済み・掲載可を確認済み)。
  A8 にないものだけ /osusume/ 経由。
- 案内は「途中(約1/3・2/3)と最後」に画面で「おすすめ教材は説明欄に」。説明欄の最初の2行はサイト。固定コメントでも1回だけ自然に。
- キーワード:大きい語(英語学習・英文法・英会話・TOEIC・英検)と絞った語(その回のテーマ)を、自然な文章で入れる。誇張しない。
"""
import re
import sys

OSU = "https://eng-navi.github.io/osusume/?from=yt"
SITE = "https://eng-navi.github.io/?utm_source=youtube"

# 竹(本)は動画のテーマに合わせて選ぶ。(書名, ひとこと, URL)
BOOKS = {
    "grammar": ("『大学受験 英文法・語法SHORTCUTS』", "よく出る良問254問。全問に正解率つきで、苦手がひと目でわかる", "https://link.amazon/B0bwqM40M"),
    "speaking": ("『英語のハノン 初級』", "わかる文法を、口から出る英語に変えるドリル",
                 "https://www.amazon.co.jp/dp/B09NY53725?tag=mokumoku70e-22&linkCode=ll2&linkId=aaa9fc05b00ffc5bcfd72de9d08bdca0&language=ja_JP&ref_=as_li_ss_tl"),
    "listening": ("『キクフレ』", "TOEICによく出るフレーズを、音声つきで覚えられる", "https://link.amazon/B09qOB6Ou"),
    "vocab": ("『大学入試英単語 OVERSIGHT』", "「見たことはあるのに訳せない」単語をなくす",
              "https://www.amazon.co.jp/dp/B0H2BMN624?tag=mokumoku70e-22&linkCode=ll2&linkId=c9b5d7da796b8d08904c91469500b648&language=ja_JP&ref_=as_li_ss_tl"),
}


# ---------- おすすめの候補(docs/recommend.js の ITEMS から読む。A8=サービス、Amazon=本)----------
# 松=人と一緒に最短で/梅=スキマ時間・アプリやオンライン/竹=テーマに合う本。動画ごとに選び分けて、毎回同じにならないように。
MATSU = {"default": ["progrit", "liberty"], "toeic": ["liberty", "progrit"]}
UME = {"default": ["speak", "torabit", "nativecamp", "sankei"], "toeic": ["studysapuri", "speak", "torabit"],
       "listening": ["audible", "torabit", "studysapuri"], "speaking": ["speak", "nativecamp", "torabit", "sankei"]}
TAKE = {"grammar": ["shortcuts", "scramble", "eureka", "toeic_bunpo_1000"], "toeic": ["kikufure", "toeic_official_13", "toeic_bunpo_1000", "toeic_seisen_r"],
        "eiken_p1": ["eiken_p1_tanjukugo", "eiken_p1_kakomon", "eiken_p1_writing"], "eiken_2": ["eiken_2_kakomon", "eiken_2_writing"], "listening": ["kikufure", "toeic_seisen_l2", "toeic_official_13"],
        "idiom": ["idiomatic", "setphrase"], "vocab": ["oversight", "pinnacle"], "speaking": ["hanon", "hanon_phrase"],
        "reading": ["reading", "horikoshi", "brushup", "crack10", "classic_basic", "realize", "yellow_reading", "hajime_dokkai", "yazawa_7h"]}
LEAD = {"matsu": "期限までに最短で結果を出したい人", "take": "自分のペースで、問題をしっかり解きたい人", "ume": "スキマ時間に、続けやすい形で練習したい人"}


def items():
    import re as _re
    js = open(__file__.replace("yt_cta.py", "docs/recommend.js"), encoding="utf-8").read()
    out = {}
    for m in _re.finditer(r"^  ([a-z_0-9]+): \{(.*?)\},?\s*$", js, _re.M):
        k, body = m.group(1), m.group(2)
        name = _re.search(r'name: "([^"]+)"', body); note = _re.search(r'note: "([^"]+)"', body)
        if not name or k in out: continue
        url = None
        am = _re.search(r'AMAZON\("([A-Z0-9]+)", "([0-9a-f]+)"\)', body)
        if am:
            url = f"https://www.amazon.co.jp/dp/{am.group(1)}?tag=mokumoku70e-22&linkCode=ll2&linkId={am.group(2)}&language=ja_JP&ref_=as_li_ss_tl"
        else:
            u = _re.search(r'url: "(https://(?:link\.amazon|www\.amazon)[^"]+)"', body)
            url = u.group(1) if u else None
        a8 = _re.search(r'A8\("([0-9A-Z+]+)"', body)
        rv = _re.search(r'review: "([^"]+)"', body)
        out[k] = dict(name=name.group(1), note=note.group(1) if note else "", amazon=url, a8="A8(" in body,
                      a8url=f"https://px.a8.net/svt/ejp?a8mat={a8.group(1)}" if a8 else None, review=rv.group(1) if rv else None)
    return out


def books():
    """books.json(本の要点)。items() と同じ形で返す"""
    import json as _j
    d = _j.load(open(__file__.replace("yt_cta.py", "books.json"), encoding="utf-8"))
    return {k: dict(name=v["name"], note=v["note"], amazon=v["url"], a8=False, a8url=None)
            for k, v in d.items() if not k.startswith("_") and v.get("url")}


def deals():
    """キャンペーン(recommend.js の SALES=セール、PERKS=無料体験)。ユーザーがくれた情報は正しいものとして使う。
    YouTube の説明欄・動画の案内を書く前に必ずこれを見る。選んだおすすめにキャンペーンがなければ、公式サイトを見て SALES に足す(確認日つき)。
    調べ方・記録は deal_check.py(古いものに ⚠・set/ok/off で記録・line で一文の材料)。"""
    import re as _re, datetime as _dt
    js = open(__file__.replace("yt_cta.py", "docs/recommend.js"), encoding="utf-8").read()
    out = {}
    sales = js[js.index("window.SALES"):js.index("window.PERKS")]
    for m in _re.finditer(r'^  ([a-z_0-9]+): \{ text: "([^"]+)", until: (null|"[0-9-]+"), checked: "([0-9-]+)"(?:, fine: "([^"]+)")?', sales, _re.M):
        k, text, until, checked, fine = m.groups()
        if until != "null" and until.strip('"') < _dt.date.today().isoformat():
            continue
        if (_dt.date.today() - _dt.date.fromisoformat(checked)).days >= 3:
            import sys as _s; print(f"⚠ セール {k} の確認が {checked}(3日以上前)。python3 deal_check.py {k} で調べ直す", file=_s.stderr)
        mm, dd = checked[5:7].lstrip("0"), checked[8:].lstrip("0")
        out[k] = f"{text}({mm}/{dd}時点{'・' + fine if fine else ''})"
    perks = js[js.index("window.PERKS"):]
    for m in _re.finditer(r'^  ([a-z_0-9]+): \["([^"]+)"', perks, _re.M):
        out.setdefault(m.group(1), m.group(2))
    return out


def pick(pool, seed):
    import hashlib
    return pool[int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(pool)]


def shochikubai(book="grammar", topic="この動画の内容", seed=None, area="default"):
    """説明欄のおすすめ(PR)。目的別に3つ。seed(動画名)ごとに候補から選び分ける。リンクに from=yt_<seed> をつけて比べる"""
    if seed:
        it = {**books(), **items()}  # recommend.js の ITEMS + books.json の本
        frm = f"https://eng-navi.github.io/osusume/?from={seed if seed.startswith('yt_') else 'yt_' + seed}"
        log = __import__("json")
        lp = __file__.replace("yt_cta.py", "yt_cta_log.json")
        try: d = log.load(open(lp))
        except Exception: d = {}
        # 一度決めた動画はそのまま。新しい動画は、これまでの本数で順番に回す(毎回同じにならないように)
        n = list(d).index(seed) if seed in d else len(d)
        rot = lambda pool, off=0: pool[(n + off) % len(pool)]
        mk = rot(MATSU.get(area, MATSU["default"]))
        tk = rot(TAKE.get(book, TAKE["grammar"]), 1)
        uk = rot(UME.get(area, UME["default"]), 2)
        m, t, u = it[mk], it[tk], it[uk]
        dl = deals()
        tag = lambda k: f"\n🎁 {dl[k]}" if k in dl and dl[k].split("(")[0] not in it[k]["note"] else ""  # 説明と同じなら出さない
        d[seed] = {"matsu": mk, "take": tk, "ume": uk}
        log.dump(d, open(lp, "w"), ensure_ascii=False, indent=1)
        return f"""🎯 {topic}を、目的別にもっと伸ばすなら(PR)

🏆 {LEAD["matsu"]} → {m["name"]}
{m["note"]}{tag(mk)}
→ {m["a8url"] or frm + "#" + mk}

📗 {LEAD["take"]} → 『{t["name"].strip("『』")}』
{t["note"]}
{t["amazon"]}

📱 {LEAD["ume"]} → {u["name"]}
{u["note"]}{tag(uk)}
→ {u["a8url"] or frm + "#" + uk}"""
    b = BOOKS[book]
    return f"""🎯 {topic}を、目的別にもっと伸ばすなら(PR)

🏆 期限までに最短で結果を出したい人 → 英語コーチング PROGRIT
何を・どれだけやるかを一緒に決めて、毎日の学習を管理してくれます。
→ {OSU}#progrit

📗 自分のペースで、問題をしっかり解きたい人 → {b[0]}
{b[1]}
{b[2]}

📱 スキマ時間に、声に出して続けたい人 → AI英会話アプリ スピーク
覚えた英語を、AI相手にすぐ話して練習できます。
→ {OSU}#speak"""


# まとめ動画の「場面の一言」(動画の具体的な問題がないので、テーマに合わせて)
MOMENTS = {"grammar": "文法の問題は、解き方がわかれば選べるようになります。\nでも、会話でとっさに正しい形を使うのは、また別の力です💡",
           "idiom": "イディオムは、意味がわかれば問題では選べます。\nでも、会話でとっさに口から出すのは、また別の力です💡",
           "toeic": "TOEICの問題は、形に慣れれば解けるようになります。\nでも、仕事の英語でとっさに使うのは、また別の力です💡",
           "listening": "聞き取れるようになっても、\n同じ英語を自分の口で言えるかは、また別の力です💡",
           "speaking": "フレーズは、意味がわかれば読めます。\nでも、会話でとっさに口から出すのは、また別の力です💡",
           "vocab": "単語は、見てわかれば問題は解けます。\nでも、話すときに自分で使うのは、また別の力です💡"}


# ---------- 「ほかにも、目的に合わせて」の枠(2026-11-30 ユーザー:相性がよければ、合計6つまで) ----------
# 本筋3つ(本・アプリ・コーチング)の下に、相性のいいサービス2つ+テーマの本1つ。動画ごとに順番に回して、押された数を比べる。
# 新しい A8 案件は、YouTube 掲載可を確認してから recommend.js に足し、ここの EXTRA_LEAD と EXTRA に入れる
MAX_LINKS = 6
EXTRA_LEAD = {"yumekana": "✈️ 留学やワーホリも考えている人に", "audible": "🎧 通勤中に、耳から英語に慣れたい人に",
              "nativecamp": "💬 予約なしで、すぐ人と話したい人に", "sankei": "💬 日本人の先生にも教わりたい人に",
              "studysapuri": "📱 TOEICをパート別に対策したい人に", "torabit": "🗣️ シャドーイングを、採点つきで続けたい人に",
              "speak": "📱 AI相手に、気軽に話す練習をしたい人に", "liberty": "🎯 TOEIC・TOEFLのハイスコアを目指す人に",
              "progrit": "🏃 最短で結果を出したい人に", "qqenglish": "💬 カランメソッドで、話す量を一気に増やしたい人に"}
EXTRA = {"default": ["qqenglish", "yumekana", "audible", "nativecamp", "sankei", "studysapuri", "torabit", "speak"],
         "listening": ["audible", "qqenglish", "yumekana", "speak", "nativecamp", "studysapuri"],
         "speaking": ["qqenglish", "nativecamp", "sankei", "yumekana", "audible", "torabit", "speak"],
         "toeic": ["studysapuri", "audible", "liberty", "yumekana", "torabit"]}


def extras(seed, used, area, book):
    """本筋で使っていない、相性のいいもの(サービス2つ+本1つ)を動画ごとに順番に選ぶ。yt_cta_log.json に記録"""
    import json as _j
    lp = __file__.replace("yt_cta.py", "yt_cta_log.json")
    d = _j.load(open(lp))
    if "extra" in d.get(seed, {}):
        return d[seed]["extra"]
    from collections import Counter
    cnt = Counter(k for v in d.values() if isinstance(v, dict) for k in v.get("extra", []))  # これまでの使用回数(少ないものから=比べやすく)
    order = lambda ks: sorted(ks, key=lambda k: (cnt[k], ks.index(k)))
    pool = order([k for k in EXTRA.get(area, EXTRA["default"]) if k not in used])
    sv = pool[:2]
    bpool = order([k for k in TAKE.get(book, TAKE["grammar"]) if k not in used])
    bk = bpool[:1]
    out = (sv + bk)[:MAX_LINKS - 3]
    d.setdefault(seed, {})["extra"] = out
    _j.dump(d, open(lp, "w"), ensure_ascii=False, indent=1)
    return out


# ---------- 説明欄のおすすめを「つながった文章」で(2026-11-30 ユーザー:宣伝セクションに見えないように) ----------
UME_LEAD = {"speak": "次は声に出して使う番。", "nativecamp": "次は人と話して使う番。", "sankei": "次は人と話して使う番。",
            "torabit": "次は声に出して使う番。", "qqenglish": "次は人と話して使う番。"}
UME_FREE = {"studysapuri": "スキマ時間にも少しずつ続けたいなら、", "audible": "耳から英語に慣れておきたいなら、"}
# 動画の種類ごとのつなぎ(文法の問題・リスニング・単語…で言い方を変える)
TAKE_LEAD = {"grammar": "まずは、問題で確実に点を取れるようにしたい人に。", "toeic": "まずは、問題で確実に点を取れるようにしたい人に。",
             "listening": "まずは、聞いた英語を本でも確かめたい人に。", "vocab": "まずは、単語をまとめて固めたい人に。",
             "idiom": "まずは、熟語を例文ごと覚えたい人に。", "speaking": "まずは、言いたい形を口にしみこませたい人に。",
             "reading": "まずは、読み方の型を身につけたい人に。"}
AFTER = {"grammar": "解けるようになったら、", "toeic": "解けるようになったら、", "listening": "聞き取れるようになったら、",
         "vocab": "覚えたら、", "idiom": "覚えたら、", "speaking": "形が身についたら、", "reading": "読めるようになったら、"}


def extra_block(seed, d, area, book, it, url, rv, deal):
    ks = extras(seed, [d["matsu"], d["take"], d["ume"]], area, book)
    if not ks:
        return ""
    rows = []
    for k in ks:
        x = it[k]
        if k in EXTRA_LEAD:
            rows.append(f"{EXTRA_LEAD[k]} → {x['name']}\n{x['note'].rstrip('。')}。{deal(k)}\n{url(k, x)}{rv(x)}")
        else:  # 本
            rows.append(f"📘 もう1冊、じっくり取り組みたい人に → 『{x['name'].strip('『』')}』\n{x['note'].rstrip('。')}。\n{x.get('amazon') or url(k, x)}{rv(x)}")
    return "ほかにも、目的に合わせて選べます👇\n\n" + "\n\n".join(rows) + "\n\n"


def flow(book="grammar", topic="この動画の内容", seed=None, area="default", moment=""):
    """松竹梅を、動画の場面 → 本 → アプリ → コーチング の順に、つなぎ言葉で1本の文章にする。
    選ぶ商品は shochikubai と同じ(動画ごとに yt_cta_log.json で固定・順番に回す)。PR は最後に小さく。レビュー記事(note)があれば迷っている人向けに添える"""
    shochikubai(book, topic, seed=seed, area=area)  # 選び分けと記録
    d = __import__("json").load(open(__file__.replace("yt_cta.py", "yt_cta_log.json")))[seed]
    it = {**books(), **items()}
    m, t, u = it[d["matsu"]], it[d["take"]], it[d["ume"]]
    dl = deals()
    frm = f"https://eng-navi.github.io/osusume/?from={seed if seed.startswith('yt_') else 'yt_' + seed}"
    note = lambda x: x["note"].rstrip("。")
    deal = lambda k: f"\n🎁 {dl[k]}" if k in dl and dl[k][:4] not in it[k]["note"] else ""  # 説明と同じ(7日間無料 など)なら出さない
    rv = lambda x: f"\n迷っている人は、使ってみた感想もどうぞ👉 {x['review']}" if x.get("review") else ""
    url = lambda k, x: x.get("a8url") or x.get("amazon") or (frm + "#" + k)
    tname = t["name"].strip("『』")
    lead_u = UME_FREE.get(d["ume"]) or (AFTER.get(book, "使えるようになったら、") + UME_LEAD.get(d["ume"], "次は声に出して使う番。"))
    out = (f"{moment.strip()}\n\n" if moment else "") + (
        f"📗 {TAKE_LEAD.get(book, TAKE_LEAD['grammar'])}\n『{tname}』は、{note(t)}。\n{t.get('amazon') or url(d['take'], t)}{rv(t)}\n\n"
        f"🗣️ {lead_u}\n{u['name']}は、{note(u)}。{deal(d['ume'])}\n{url(d['ume'], u)}{rv(u)}\n\n"
        f"🏃 ひとりだと続かない、試験まで時間がない、という人は、\n{m['name']}も選択肢です。{note(m)}。{deal(d['matsu'])}\n{url(d['matsu'], m)}{rv(m)}\n\n"
        + extra_block(seed, d, area, book, it, url, rv, deal) +
        "※一部のリンクは広告(PR)です")
    return out


def pinned(topic="この動画の内容"):
    """固定コメント(1つだけ。自然に)"""
    return (f"📌 {topic}の復習用に、全問の答え・解説・音声を無料のサイトにまとめています。\n{SITE}\n"
            "目的別のおすすめ教材(コーチング・問題集・アプリ)は説明欄にあります。")


CTA_CARD = "おすすめ教材は 説明欄に"  # 動画の途中(約1/3・2/3)と最後に出す画面の文言


def rewrite(path, book=None, topic=None):
    """既存の .txt のおすすめ(🎁/🎯 …(PR) の箇条書き、または前回の flow)を、つながった文章に置きかえ、固定コメントを足す"""
    s = open(path, encoding="utf-8").read()
    name = path.split("/")[-1]
    book = book or ("listening" if "listening" in name else "vocab" if "vocab" in name else
                    "speaking" if "eng_navi" in name or "idiom" in name else "grammar")
    title = s.split("\n")[1]
    topic = topic or re.sub(r"[|｜【].*", "", re.sub(r"^【[^】]*】", "", title)).strip() or "英文法"
    seed = name.replace(".txt", "")
    area = "listening" if "listening" in name else "toeic" if ("toeic" in name or "TOEIC" in title) else "speaking" if "eng_navi" in name else "default"
    tb = ("idiom" if "idiom" in name else "toeic" if "toeic" in name else "listening" if "listening" in name else
          "speaking" if "eng_navi" in name else "grammar")
    # 2026-11-30〜:つながった文章(flow)にする。動画の場面がわからないまとめ動画は、テーマで一般的な一言から入る
    moment = MOMENTS.get(tb, MOMENTS["grammar"])
    block = flow(tb, topic, seed=seed, area=area, moment=moment)
    s = re.sub(r"\n\n固定コメント\(.*\Z", "\n", s, flags=re.S)  # 作り直すときは固定コメントも入れかえ
    s2 = re.sub(r"(🎁|🎯) [^\n]*\(PR\)\n.*?(?=\n\n▼|\n\nMusic|\Z)", lambda _: block, s, count=1, flags=re.S)
    # 前回の flow(場面の2行+おすすめ+PR)を丸ごと置きかえ。重なって残った行も消す
    s2 = re.sub(r"(?:[^\n]+\n)*[^\n]*また別の力です💡\n.*?※一部のリンクは広告\(PR\)です", lambda _: block, s2, count=1, flags=re.S)
    if "🎯" not in s and "🎁" not in s and "広告(PR)" not in s:  # おすすめがまだない古い説明欄 → チャプターの前に入れる
        s2 = s.replace("\n▼ チャプター", "\n" + block + "\n\n▼ チャプター", 1)
    if "広告(PR)" not in s2:
        print("× おすすめを入れる場所が見つからない:", path); return
    if "固定コメント" not in s2:
        s2 = s2.rstrip("\n") + f"\n\n固定コメント(投稿後にコメントして「固定」):\n{pinned(topic)}\n"
    s2 = re.sub(r"説明欄(\(\d+字\))?:", "説明欄:", s2, count=1)
    open(path, "w", encoding="utf-8").write(s2)
    print("✓", path)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        rewrite(p)
