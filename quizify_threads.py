"""@quizify_english の Threads。Instagram に投稿した回を、30分後に Threads 向けの形で投稿する(予約表はいらない)。

    python3 quizify_threads.py run          # 時間になった回を投稿(GitHub Actions が15分おきに実行)
    python3 quizify_threads.py show black_280   # 投稿する文の確認だけ

・青(リスニング):動画+「A・B どっち?」→ 答えはツリーの返信で
・白:前置詞などを2択の投票に(作れない表現は、日本語→英語の形)→ 答えはツリーで
・黒:「この日本語、英語で言える?」→ 答えはツリーで
答えの返信の最後に、サイトの復習ページへのリンクをつける。データは quizify_site_data.json(build_quizify_site.py が作る)
"""
import json
import os
import random
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import threads as th

ROOT = Path(__file__).parent
DATA = ROOT / "quizify_site_data.json"
IG_LOG = ROOT / "quizify_posted.json"
LOG = ROOT / "quizify_threads_posted.json"
SITE = "https://eng-navi.github.io"
START = "2099-01-01"  # Instagram 連動の投稿は 2026/11/9 から止めた(穴埋め・動画は閲覧10〜25、5選は平均180のため)。再開するときは日付を戻す
DELAY = timedelta(minutes=30)
PREPS = ["in", "on", "to", "with", "for", "of", "about", "from", "at", "into"]
PAGE = {"black": "tango-advanced", "white": "tango", "listening": "listening"}


def use_account():
    th.load_env()
    os.environ["THREADS_USER_ID"] = os.environ["QUIZIFY_THREADS_USER_ID"]
    os.environ["THREADS_ACCESS_TOKEN"] = os.environ["QUIZIFY_THREADS_ACCESS_TOKEN"]


def link(kind):
    return f"{SITE}/{PAGE[kind]}/?utm_source=threads&utm_medium=social&utm_campaign=quizify"


def blank(word):
    """be involved in A → ('be involved ( ) A', 'in', 'on')。前置詞がなければ None"""
    toks = word.split()
    for i, t in enumerate(toks):
        if t in PREPS:
            wrong = random.Random(word).choice([p for p in PREPS[:7] if p != t])
            return " ".join(toks[:i] + ["( )"] + toks[i + 1:]), t, wrong
    return None


# ---- 投稿の見た目(2026/11/2〜):前に伸びた型(帯+罫線+「これ解ける❓」+「正解はこちら👇👇」)にそろえる ----
BAR = "━━━━━━━━━━━━━━━━━━"


def banner(label, ask, body):
    return f"▂▅▇　{label}　▇▅▂\n\n━━━━＼ {ask} ／━━━━━━\n{body}\n{BAR}\n\n正解はこちら👇👇"


def fill_black(it, pool):
    """黒の例文の単語を( )にして、①② の2択。pool は ほかの単語(活用形)の候補"""
    stem = it["word"].lower()[:5]
    toks = it["en"].split()
    for i, t in enumerate(toks):
        core = re.sub(r"[^A-Za-z]", "", t)
        if core.lower().startswith(stem):
            wrong = random.Random(it["word"]).choice([p for p in pool if p.lower()[:4] != core.lower()[:4]])
            q = " ".join(toks[:i] + [t.replace(core, "(　　)")] + toks[i + 1:])
            opts = [core, wrong] if random.Random(it["en"]).random() < 0.5 else [wrong, core]
            return q, core, opts
    return None


def answer_reply(ans_line, en, ja, gloss, kind):
    return f"✅ 正解:{ans_line}\n\n{en}\n({ja})\n\n{gloss}\n\n音声つきで復習するなら🔊\n{link(kind)}"


QUOTES = [
    ("Imagination is more important than knowledge.", "Albert Einstein", "imagination:想像力", "想像力は知識よりも大切だ。"),
    ("Stay hungry, stay foolish.", "Steve Jobs", "foolish:愚かな、ばかげた", "ハングリーであれ。愚か者であれ。"),
    ("The unexamined life is not worth living.", "Socrates", "unexamined:吟味されていない\nbe worth ~ing:〜する価値がある", "吟味されない人生は、生きる価値がない。"),
    ("That which does not kill us makes us stronger.", "Friedrich Nietzsche", "that which ~:〜するもの", "私たちを殺さないものは、私たちをより強くする。"),
    ("Genius is one percent inspiration and ninety-nine percent perspiration.", "Thomas Edison", "inspiration:ひらめき\nperspiration:汗、努力", "天才とは1%のひらめきと99%の努力である。"),
    ("The best way to predict the future is to invent it.", "Alan Kay", "predict:予測する\ninvent:発明する、生み出す", "未来を予測する最善の方法は、それを発明することだ。"),
    ("Life is what happens to you while you're busy making other plans.", "John Lennon", "be busy ~ing:〜するのに忙しい", "人生とは、ほかの計画を立てるのに忙しいあいだに起こるものだ。"),
    ("The only thing we have to fear is fear itself.", "Franklin D. Roosevelt", "fear:恐れる、恐怖\nitself:それ自体", "私たちが恐れるべき唯一のものは、恐怖そのものだ。"),
    ("Not everything that is faced can be changed, but nothing can be changed until it is faced.", "James Baldwin", "face:向き合う", "向き合ったものすべてが変えられるわけではない。しかし、向き合うまでは何も変えられない。"),
    ("Education is the most powerful weapon which you can use to change the world.", "Nelson Mandela", "weapon:武器\npowerful:強力な", "教育は、世界を変えるために使える最も強力な武器だ。"),
    ("We are what we repeatedly do.", "Will Durant", "repeatedly:くり返し", "私たちは、くり返し行うことの積み重ねでできている。"),
    ("Knowledge is power.", "Francis Bacon", "knowledge:知識", "知識は力なり。"),
    ("The journey of a thousand miles begins with one step.", "Lao Tzu(老子)", "journey:旅\na thousand miles:千マイル", "千里の道も一歩から。"),
    ("I think, therefore I am.", "René Descartes", "therefore:それゆえに", "我思う、ゆえに我あり。"),
]


def quote_post(idx):
    en, who, gloss, ja = QUOTES[idx % len(QUOTES)]
    head = banner("英検準1級でよく出る↓", "これ読める❓", f"{en}\n——— {who}")
    reply = f"✅ 訳\n{ja}\n\n{gloss}\n\n英検準1級の単語を、音声つきで🔊\n{link('black')}"
    return [(head, {}), reply]


def phrase_post(idx):
    """Threads の5選から1つ:日本語 → 英語(ひとこと)"""
    lists = json.loads((ROOT / "threads_lists.json").read_text())
    items = [it for l in lists if "TOEIC" not in l["title"] and not l.get("reveal") for it in l["items"]]
    it = items[(idx * 7) % len(items)]
    head = banner("ネイティブがよく使う↓", "英語で言える❓", f"「{it[1]}」\n\nヒント:{it[0][0]}…")
    reply = f"✅ 正解:{it[0]}\n\n{it[2]}\n({it[3]})\n\nほかのフレーズも音声つきで🔊\n{SITE}/list/?utm_source=threads&utm_medium=social&utm_campaign=quizify"
    return [(head, {}), reply]


def posts(key, items):
    """Instagram に出た回 → [(本文, 追加パラメータ), 返信]"""
    kind = key.split("_")[0]
    if kind == "listening":
        a = items[0]
        head = banner("TOEIC・英検リスニング↓", "聞き取れる❓", f"1回だけ聞いて、正しい訳はどっち?\n\n① {a['a']}\n② {a['b']}")
        reply = answer_reply("①" if a["ans"] == "A" else "②", a["en"], a["a"] if a["ans"] == "A" else a["b"], "2問目(長めの会話)は、サイトで解けます", kind)
        return [(head, {"video": items[0].get("_video")}), reply]
    if kind == "white":
        it = items[0]
        b = blank(it["word"])
        if b and it.get("en"):
            q, ans, wrong = b
            sent = re.sub(rf"\b{ans}\b", "(　　)", it["en"], count=1)
            opts = [ans, wrong] if random.Random(it.get("no") or it["word"]).random() < 0.5 else [wrong, ans]
            head = banner("英検2級でよく出る↓", "これ解ける❓", f"{sent}\n\n① {opts[0]}　　② {opts[1]}")
            return [(head, {}), answer_reply(f"{'①' if opts[0] == ans else '②'} {ans}", it["en"], it["ja"], f"{it['word']}:{it['mean']}", kind)]
    if kind == "black":
        pool = [re.sub(r"[^A-Za-z]", "", t) for x in items for t in x["en"].split() if re.sub(r"[^A-Za-z]", "", t).lower()[:5] == x["word"][:5]]
        it = items[0]
        f = fill_black(it, pool or [items[-1]["word"]])
        if f:
            q, ans, opts = f
            head = banner("英検準1級でよく出る↓", "これ解ける❓", f"{q}\n\n① {opts[0]}　　② {opts[1]}")
            return [(head, {}), answer_reply(f"{'①' if opts[0] == ans else '②'} {ans}", it["en"], it["ja"], f"{it['word']}:{it['mean']}", kind)]
    it = items[0]
    head = banner("英検でよく出る↓", "英語で言える❓", f"「{it['ja']}」\n\nヒント:{it['word']}")
    return [(head, {}), answer_reply(it["word"], it["en"], it["ja"], f"{it['word']}:{it['mean']}", kind)]


def publish_video(text, url):
    user = os.environ["THREADS_USER_ID"]
    cid = th.api("POST", f"{user}/threads", media_type="VIDEO", video_url=url, text=text, topic_tag=th.TOPIC)["id"]
    for _ in range(40):  # 動画の処理を待つ
        st = th.api("GET", cid, fields="status").get("status")
        if st == "FINISHED":
            break
        if st == "ERROR":
            raise RuntimeError("Threads の動画処理に失敗")
        time.sleep(10)
    return th.api("POST", f"{user}/threads_publish", creation_id=cid)["id"]


def post(key, data):
    items = [dict(x) for x in data[key]]
    if key.startswith("listening"):
        items[0]["_video"] = f"{SITE}/quizify/{key}.mp4"
    (head, extra), reply = posts(key, items)
    assert len(head) <= 500 and len(reply) <= 500, key
    if extra.get("video"):
        mid = publish_video(head, extra["video"])
    else:
        mid = th.publish(head, topic_tag=th.TOPIC, **{k: v for k, v in extra.items() if k != "video"})
    time.sleep(5)
    th.publish(reply, reply_to_id=mid)
    return th.api("GET", mid, fields="permalink").get("permalink")


# ---- 過去の投稿(アーカイブ)からの追加投稿。予約表 quizify_threads_queue.json ----
QUEUE = ROOT / "quizify_threads_queue.json"
ARCHIVE = ROOT / "quizify_archive.json"


def archive_items(kind):
    d = json.loads(ARCHIVE.read_text())
    return [it for v in sorted(d[kind].values(), key=lambda v: v["date"]) for it in v.get("items", [])]


def reel5_post(item):
    """25秒リスニングクイズのリール(manga_posted.json)に出てくる単語の5選。リールへのリンクは返信に"""
    log = json.loads((ROOT / "manga_posted.json").read_text())
    link = log.get(item["reel"], {}).get("permalink")
    if not link:
        return None  # リールがまだ投稿されていない
    return [(item["head"], {}), f"この5語が全部入った25秒リスニング、聞き取れる?🎧\n2択クイズで腕試し👇\n{link}"]


def extra_posts(item):
    kind, idx = item["kind"], item.get("idx", 0)
    if kind == "reel5":
        return reel5_post(item)
    if kind.startswith("list5_"):
        return list5_posts(kind[6:], idx, item.get("words"), item.get("title"))
    if kind == "quote":
        return quote_post(idx)
    if kind == "phrase":
        return phrase_post(idx)
    if kind == "talk":  # 勉強法・問いかけ(リンクなし)
        return [(item["head"], {}), item["reply"]]
    src = "black" if kind == "fill_black" else "white"
    data = json.loads(DATA.read_text())  # 読み取りミスのない今の回を先に、そのあと過去の投稿
    its = [x for k, v in data.items() if k.startswith(src) for x in v]
    its += [x for x in archive_items(src) if x.get("en") and "  " not in x["en"] and not re.search(r"[a-z]'[a-z]{2,}we|don'tw", x["en"])]
    it = its[idx % len(its)]
    return posts(f"{src}_x", [it] + [x for x in its if x is not it][:6])


# ---- 5選(2026/11/3〜):eng_navi で伸びている型を、試験・レベル別の中身で ----
EMO = ["🔥", "💡", "📌", "✨", "🎯", "🧠", "📚", "⚡", "🌟", "✅"]
# 白で、熟語ではなく「名詞+名詞」などの連語が中心の回のタイトル(予約に "title": 番号 を書く)
COLLO_TITLES = [
    ('英作文・長文で使える 連語5選', '単語は、組み合わせで覚えると忘れにくい📗'),
    ('ニュース・長文によく出る 連語5選', '英検2級・共通テストの長文で見かける形📰'),
    ('セットで覚える 英単語5選', '1語ずつより、かたまりで覚えよう✍️'),
]

LIST_TITLES = {
    "black": [("英検準1級によく出る単語5選", "知ってたら一気に読める、準1級の頻出語📕"),
              ("「知ってるけど言えない」準1級の単語5選", "読めても、英作文で出てこない単語たち🧠"),
              ("長文で差がつく 準1級の単語5選", "ここが読めると、長文がスラスラ📖"),
              ("ニュースによく出る 準1級の単語5選", "英字ニュースでよく見るやつ📰"),
              ("「知ってるけど言えない」準1級の単語5選②", "見たことあるのに、英作文で出てこない🧠"),
              ("英検準1級に受かる人は知ってる単語5選", "これ全部わかったら、準1級の語彙は合格圏🎯"),
              ("日常でも使える 準1級の単語5選", "試験だけじゃもったいない、使える単語✨")],
    "white": [("前置詞までセットで覚える熟語5選", "英検2級・共通テストで問われる形📗"),
              ("入試の並べかえで出る 熟語5選", "この形、そのまま覚えると強い✍️"),
              ("英検2級で差がつく 熟語5選", "前置詞をまちがえやすいもの中心に🎯")],
    "listening": [("TOEIC Part 3・4 によく出る表現5選", "会話・説明文でよく聞く表現🎧"),
                  ("TOEICリスニングで聞き取りたい表現5選", "聞こえた瞬間わかると、スコアが上がる📈"),
                  ("ビジネス英語でそのまま使える表現5選", "TOEICにも仕事にも効く💼")],
}

# Threads の5選用に足す準1級の単語(英検準1級 単熟語EX の見出し語。例文はオリジナル)
EXTRA_BLACK = [
    ("enforce", "(法律などを)施行する、守らせる", "The police enforce the speed limit strictly.", "警察は速度制限を厳しく取り締まっている。"),
    ("disguise", "変装させる、隠す", "She disguised herself as a waiter.", "彼女はウェイターに変装した。"),
    ("surplus", "余り、黒字", "The company had a budget surplus this year.", "その会社は今年、予算が黒字だった。"),
    ("petition", "嘆願書、請願", "Over 1,000 people signed the petition.", "1,000人以上が嘆願書に署名した。"),
    ("habitual", "習慣的な、いつもの", "He is a habitual late riser.", "彼はいつも朝寝坊だ。"),
    ("thrive", "繁栄する、元気に育つ", "These plants thrive in warm weather.", "この植物は暖かい気候でよく育つ。"),
    ("accelerate", "加速する、早める", "The new system will accelerate the process.", "新しいシステムで作業が速くなる。"),
    ("decay", "腐る、衰える", "Sugar can cause your teeth to decay.", "砂糖は虫歯の原因になる。"),
    ("refine", "洗練する、改良する", "She refined her speech before the event.", "彼女はイベントの前にスピーチを磨いた。"),
    ("obsessed", "取りつかれた、夢中な", "My brother is obsessed with video games.", "弟はゲームに夢中だ。"),
    ("uphold", "支持する、守る", "The court upheld the decision.", "裁判所はその判決を支持した。"),
    ("itinerary", "旅程(表)", "I'll email you the itinerary for the trip.", "旅行の旅程表をメールで送ります。"),
    ("explicit", "明確な、はっきりした", "The rules are explicit about phone use.", "スマホの使用についてのルールは明確だ。"),
    ("lenient", "寛大な、甘い", "Our teacher is lenient about homework.", "うちの先生は宿題に甘い。"),
    ("contemplate", "じっくり考える", "I'm contemplating a career change.", "転職をじっくり考えている。"),
    ("vacant", "空いている", "Is this seat vacant?", "この席は空いていますか。"),
    ("daring", "大胆な、思い切った", "It was a daring plan.", "それは大胆な計画だった。"),
    ("compartment", "区画、仕切り", "Put your bag in the overhead compartment.", "かばんは頭上の収納棚に入れてください。"),
    ("swell", "ふくらむ、腫れる", "My ankle swelled after the fall.", "転んだあと足首が腫れた。"),
    ("bribe", "賄賂(を贈る)", "The official was accused of taking bribes.", "その役人は賄賂を受け取ったとして告発された。"),
    ("faint", "かすかな、気を失う", "I heard a faint sound outside.", "外でかすかな音が聞こえた。"),
    ("tranquil", "静かな、穏やかな", "We spent a tranquil weekend in the mountains.", "山で穏やかな週末を過ごした。"),
    ("hectic", "とても忙しい", "Monday was a hectic day at work.", "月曜は仕事がとても忙しい日だった。"),
    ("notorious", "悪名高い", "This road is notorious for traffic jams.", "この道は渋滞で悪名高い。"),
    ("vivid", "鮮やかな、生き生きとした", "I have a vivid memory of that day.", "あの日のことを鮮明に覚えている。"),
]


def pool(src):
    data = json.loads(DATA.read_text())
    if src == "listening":
        seen, out = set(), []
        for k, v in data.items():
            if not k.startswith("listening"):
                continue
            for it in v:
                for w in it["words"]:
                    en, ja = w.split("：", 1)
                    if en.lower() not in seen and len(en) <= 30 and len(en.split()) >= 2:  # 1語だけのものは5選に向かないので外す
                        seen.add(en.lower())
                        ex = next((m.strip() for m in re.findall(r"[^.?!]+[.?!]", it["en"]) if en.split()[0].lower() in m.lower()), "")
                        out.append(dict(word=en, mean=ja, en=ex[:120], ja=""))
        return out
    its = [x for k, v in data.items() if k.startswith(src) for x in v]
    if src == "black":
        its += [dict(word=w, mean=m_, en=e_, ja=j) for w, m_, e_, j in EXTRA_BLACK]
    its += [x for x in archive_items(src) if x.get("mean") and len(x["mean"]) <= 24 and (not x.get("en") or not re.search(r"don'tw|  ", x["en"]))]
    seen, out = set(), []
    for x in its:
        if x["word"].lower() not in seen:
            seen.add(x["word"].lower())
            out.append(x)
    return out


WORDS = ROOT / "quizify_threads_words.json"  # 5選の新しい単語(2026-12-13〜)
USED = ROOT / "quizify_threads_used.json"    # 5選で使った語。二度と選ばない
SLOTS = [("07:00", "black"), ("12:00", "white"), ("18:30", "listening"), ("21:00", "black")]


def word_items(src):
    return [dict(word=w, mean=m_, en=e_, ja=j) for w, m_, e_, j in json.loads(WORDS.read_text())[src]]


def list5_posts(src, idx, words=None, title_idx=None):
    if words:  # 予約に単語が書いてある回(くり返しなし)
        book = {x["word"].lower(): x for x in pool(src) + word_items(src)}
        items = [book[w.lower()] for w in words]
    else:
        p = pool(src)
        items = [p[(idx * 5 + i) % len(p)] for i in range(5)]
    title, hook = (COLLO_TITLES[title_idx % len(COLLO_TITLES)] if title_idx is not None  # 予約で "title" を指定した回(白の連語など)
                   else LIST_TITLES[src][idx % len(LIST_TITLES[src])])
    emo = EMO[idx % 5: idx % 5 + 5]
    head = f"{hook}\n\n【{title}】\n\n" + "\n".join(f"{emo[i]} {it['word']} = {it['mean'][:20]}" for i, it in enumerate(items))
    used, blocks = set(), []
    for i, it in enumerate(items):  # 同じ例文は1回だけ
        if it.get("en") and it["en"] not in used:
            used.add(it["en"])
            blocks.append(f"{emo[i]} {it['word']}\n{it['en']}" + (f"\n({it['ja']})" if it.get("ja") else ""))
    reply = ("例文で覚えよう✍️\n\n" + "\n\n".join(blocks) if blocks else "保存して、すきま時間に見返してね📌")
    tail = f"\n\n音声つきで復習するなら🔊\n{link(src)}"
    if len(reply) + len(tail) > 500:
        reply = reply[: 500 - len(tail) - 1].rsplit("\n\n", 1)[0]
    return [(head, {}), reply + tail]


def plan5(start, end):
    """start〜end(日付)の5選を、まだ使っていない語だけで予約する。足りなければ何も変えずに止まる"""
    used = json.loads(USED.read_text())
    done = json.loads(LOG.read_text())
    q = [x for x in json.loads(QUEUE.read_text())
         if not (x["kind"].startswith("list5_") and x["key"] not in done and start <= x["at"][:10] <= end)]
    nxt = {s: max([x.get("idx", -1) for x in q if x["kind"] == f"list5_{s}"] + [-1]) + 1 for s in ("black", "white", "listening")}
    free = {s: [x["word"] for x in word_items(s) if x["word"].lower() not in {u.lower() for u in used[s]}] for s in nxt}
    d, new = datetime.strptime(start, "%Y-%m-%d"), []
    while d.strftime("%Y-%m-%d") <= end:
        for t, s in SLOTS:
            if len(free[s]) < 5:
                sys.exit(f"✗ {s} の未使用の語が足りません({d:%m/%d} {t})。quizify_threads_words.json に足してください")
            words, free[s] = free[s][:5], free[s][5:]
            new.append(dict(key=f"v6_list5_{s}_{nxt[s]}", at=f"{d:%Y-%m-%d} {t}", kind=f"list5_{s}", idx=nxt[s], words=words))
            used[s] += words
            nxt[s] += 1
        d += timedelta(days=1)
    for x in new:
        (h, _), r = list5_posts(x["kind"][6:], x["idx"], x["words"])
        assert len(h) <= 500 and len(r) <= 500, x["key"]
    QUEUE.write_text(json.dumps(sorted(q + new, key=lambda x: x["at"]), ensure_ascii=False, indent=1) + "\n")
    USED.write_text(json.dumps(used, ensure_ascii=False, indent=1) + "\n")
    print(f"✓ {len(new)}本を予約({start}〜{end})。残りの未使用:" + " / ".join(f"{s} {len(v)}語" for s, v in free.items()))


def post_extra(item):
    (head, extra), reply = extra_posts(item)
    assert len(head) <= 500 and len(reply) <= 500, item
    mid = th.publish(head, topic_tag=th.TOPIC, **{k: v for k, v in extra.items() if k != "video"})
    time.sleep(5)
    th.publish(reply, reply_to_id=mid)
    return th.api("GET", mid, fields="permalink").get("permalink")


def run():
    import manga_post as mp
    if os.environ.get("CI"):
        import post as p
        p.git("config", "user.name", "github-actions[bot]")
        p.git("config", "user.email", "41898299+github-actions[bot]@users.noreply.github.com")
    use_account()
    ig = mp.load(IG_LOG, {})
    done = mp.load(LOG, {})
    data = json.loads(DATA.read_text())
    now = datetime.now(th.JST)
    due = sorted((k for k, v in ig.items() if k not in done and k in data and v["posted_at"][:10] >= START
                  and datetime.fromisoformat(v["posted_at"]) + DELAY <= now), key=lambda k: ig[k]["posted_at"])
    if not due:  # Instagram の回がなければ、アーカイブの予約を見る
        q = [x for x in mp.load(QUEUE, []) if x["key"] not in done
             and datetime.strptime(x["at"], "%Y-%m-%d %H:%M").replace(tzinfo=th.JST) <= now
             and (x["kind"] != "reel5" or reel5_post(x))]
        if not q:
            print("時間になった quizify の Threads はありません")
            return
        x = min(q, key=lambda x: x["at"])
        done[x["key"]] = {"permalink": post_extra(x), "posted_at": now.isoformat(timespec="seconds")}
        LOG.write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n")
        print(f"✓ Threads {x['key']} {done[x['key']]['permalink']}")
        mp.push([str(LOG)], "quizify の Threads を投稿")
        return
    k = due[0]  # 1回に1本
    done[k] = {"permalink": post(k, data), "posted_at": now.isoformat(timespec="seconds")}
    LOG.write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n")
    print(f"✓ Threads {k} {done[k]['permalink']}")
    mp.push([str(LOG)], "quizify の Threads を投稿")


if __name__ == "__main__":
    if sys.argv[1:2] == ["plan5"]:
        plan5(sys.argv[2], sys.argv[3])
    elif sys.argv[1:2] == ["showx"]:
        for x in json.loads(QUEUE.read_text())[: int(sys.argv[2]) if len(sys.argv) > 2 else 3]:
            (h, e), r = extra_posts(x)
            print("=====", x["at"], x["kind"], "\n" + h, e, "\n--- 返信 ---\n" + r)
    elif sys.argv[1:2] == ["show"]:
        data = json.loads(DATA.read_text())
        items = [dict(x) for x in data[sys.argv[2]]]
        (head, extra), reply = posts(sys.argv[2], items)
        print(head, "\n", {k: v for k, v in extra.items()}, "\n----- 返信 -----\n" + reply)
    else:
        run()
