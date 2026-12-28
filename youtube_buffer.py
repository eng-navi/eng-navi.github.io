"""インスタに出した動画を、Buffer 経由で YouTube ショートにも出す。

    python3 youtube_buffer.py test <動画URL>   # 非公開で1本試す

- YouTube の公式 API は審査が通るまで動画が非公開に制限されるので、審査済みの Buffer を通す。
- 鍵は BUFFER_API_KEY(.env と GitHub の Secrets)。期限は 2027/11/22(作り直すときは Buffer の Settings → API)。
- 無料プランは予約が10件まで、YouTube は1日2本まで。まとめて予約せず、インスタに出たときに shareNow で送る。
- 失敗してもインスタの投稿は止めない(ログだけ出す)。
"""
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://api.buffer.com"
TIKTOK = "6b026f288541f09ecb5e0c42"  # TikTok @quizify_english(名前は quizify だが、中身は eng_navi の動画。緑→ピンク→青のグリッドを守る)
CHANNEL = "6b02693d8541f09ecb5dca6f"  # 英語クイズ | サクサク英会話・瞬間英作文トレ(eng_navi とクイズファイを両方流す)
SITE = "https://eng-navi.github.io/"
MUTATION = """mutation($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id } }
    ... on MutationError { message }
  }
}"""


def gql(query, variables, key=None):
    req = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"Bearer {key or os.environ['BUFFER_API_KEY']}",
                                          "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


# 検索で引っかかる2〜3語のキーワード。動画の番号で順番に回し、同じ言い回しが続かないようにする
# タイトルの後半(キーワード2つを含む自然な一文)と、説明欄の2〜3文。動画の番号で順番に回す
TITLE = {
    "mimitore": ["TOEIC・英検のリスニング練習", "英語耳を鍛えるTOEICリスニング対策", "英検リスニングのひっかけ対策"],
    "seidoku": ["大学受験・英検準1級の英文読解", "英文解釈で差がつく構文の読み方", "難関大の和訳問題に強くなる英文読解"],
    "yasashii": ["中学英語からやり直す英文読解", "大人の英語やり直しにやさしい英文法", "英語が読めるようになる文の組み立て"],
    "grammar": ["英検2級・大学受験によく出る英文法", "高校英語とTOEICで差がつく文法", "中学・高校で習う英文法の確認に", "共通テストにも出る英文法の2択"],
    "idiom": ["ネイティブが日常会話で使う英語表現", "海外ドラマにも出る英語フレーズ", "英検準1級にも出る便利な英熟語", "英会話ですぐ使えるイディオム"],
    "toeic": ["TOEIC Part 5によく出る単語と文法", "TOEIC 600点を目指す人の頻出語", "ビジネス英語とTOEICで使える単語"],
    "white": ["大学受験・英検2級によく出る英熟語", "高校英語で覚えたい頻出の英熟語", "共通テストにも出る英熟語クイズ"],
    "black": ["英検準1級によく出る英単語クイズ", "大人の語彙力アップに英検準1級の単語", "英検準1級の語彙問題に強くなる"],
    "listening": ["イギリス英語のリスニング練習", "TOEICリスニング対策にもなる英語", "英語耳を鍛える1回聞き取りクイズ"],
}
DESC = {
    "mimitore": ["TOEICのPart 2〜4と英検のリスニングによく出る形を、1問ずつ聞き取る練習です。正解の理由と、ひっかけのワナまで解説します。",
                 "アメリカ・イギリス・オーストラリア英語で、TOEICと英検のリスニング対策。1回で聞き取れるか挑戦して、言いかえのパターンを覚えましょう。"],
    "seidoku": ["大学受験や英検準1級でよく出る、訳しにくい英文の読み方を1文ずつ解説します。主語と動詞を見つけて、構文から正しく訳すコツがわかります。",
                "難関大の和訳問題やTOEICの長文で差がつく構文を、図解でやさしく。英文解釈の基本を1日1文で身につけましょう。"],
    "yasashii": ["中学英語からやり直したい大人向けに、英文の組み立てをやさしく解説します。主語・動詞・カタマリが見えると、英語がすっと読めるようになります。",
                 "英語のやり直しに、短い英文を1つずつ。英文法の大事なポイントを図解で確認して、英文読解の土台をつくりましょう。"],
    "grammar": ["英検2級や大学受験によく出る英文法の2択クイズです。1日1問で、迷いやすいポイントを確認しましょう。TOEICの文法問題(Part 5)の練習にも使えます。",
                "高校で習う英文法を、2択でサクッと確認できるクイズです。共通テストや英検の文法対策に。答えと解説はコメント欄・プロフィールのリンクから。"],
    "idiom": ["ネイティブが日常会話でよく使う英語表現を、2択クイズで覚えましょう。海外ドラマや英会話でもよく出てくる言い回しです。",
              "知っていると便利な英熟語・イディオムのクイズです。英検やTOEICの語彙対策にも、英会話の練習にも使えます。"],
    "toeic": ["TOEICによく出る単語と文法の2択クイズです。Part 5の対策や、スキマ時間の語彙力アップにどうぞ。ビジネス英語でもよく使う表現です。",
              "TOEIC 600点〜800点を目指す人向けの頻出問題です。1日1問、通勤時間などのスキマ時間で続けましょう。"],
    "white": ["大学受験や英検2級によく出る英熟語のクイズです。例文ごと覚えると、長文読解でもすぐ意味がわかるようになります。",
              "高校英語の頻出の英熟語を、例文といっしょに確認しましょう。共通テストや英検の対策にも使えます。"],
    "black": ["英検準1級によく出る英単語のクイズです。例文ごと覚えて、長文読解と語彙問題に強くなりましょう。大人の語彙力アップにもどうぞ。",
              "英検準1級の語彙問題に出る、少し難しい英単語を1日1語。英作文やスピーキングで使える例文つきです。"],
    "listening": ["イギリス英語のリスニング練習です。1回で聞き取れるか挑戦してみましょう。TOEICのリスニング対策にも使えます。",
                  "英語の耳を鍛える、短いリスニングクイズです。毎日少しずつ聞いて、英語の音に慣れましょう。"],
}
TAGS = {"mimitore": "#英語リスニング", "seidoku": "#英文読解", "yasashii": "#英語やり直し", "grammar": "#英文法", "idiom": "#英語表現", "toeic": "#TOEIC", "white": "#英熟語", "black": "#英検準1級", "listening": "#英語リスニング"}
GRAMMAR_CATS = {"時制", "助動詞", "語法", "前置詞", "品詞", "受動態", "分詞", "不定詞", "動名詞", "関係詞", "比較", "仮定法", "接続詞"}

def topic_of_quiz(q):
    """eng_navi の問題の種類(緑=文法/ピンク=イディオム/青=TOEIC)"""
    cat = q.get("category") or ""
    if cat in GRAMMAR_CATS: return "grammar"
    if "TOEIC" in cat or "toeic" in cat.lower(): return "toeic"
    if cat: return "idiom"
    return ["idiom", "toeic", "grammar"][q["no"] % 3]

def pick(table, topic, n):
    pool = table.get(topic) or table["grammar"]
    return pool[n % len(pool)]

def make_title(caption, topic=None, n=0):
    """問題の一言+キーワード2つを含む自然な一文(45字前後まで)。"""
    first = next((l.strip() for l in caption.splitlines() if l.strip()), "英語クイズ")
    first = re.sub(r"#\S+", "", first).strip()
    head = re.split(r"[🎧🔍]", first)[0].strip()  # 「…🎧 TOEIC Part 2」の絵文字から後ろは外す(途中で切れないように)
    if len(head) >= 8:
        first = head
    if not topic:
        return first[:90] + " #shorts"
    rest = pick(TITLE, topic, n)
    lim = max(8, 56 - len(rest))
    if len(first) > lim:  # 単語の途中で切らない(空白・読点・?で切る)
        cut = first[:lim]
        i = max(cut.rfind(" "), cut.rfind("、"), cut.rfind("?"))
        first = cut[:i].rstrip("、 ") if i >= 8 else cut
    return f"{first} {rest} #shorts"

def make_description(caption, topic=None, n=0):
    # インスタ向けの案内(プロフィールのリンク・ハイライト)と、ハッシュタグは外す(タグは最後に3つまで)
    caption = caption.replace("#Uppbeat", "Uppbeat").replace("答えはコメントで", "答えは説明欄の下に").replace("、コメントで👇", "。答えは説明欄の下に👇")
    lines = [re.sub(r"#\S+", "", l).rstrip() for l in caption.replace("　", "").splitlines()
             if "プロフィールのリンク" not in l and "ハイライト" not in l]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    # ショートの説明欄のリンクは押せない(YouTube の仕様)ので、チャンネルのプロフィールのリンク(/go/)に案内する
    head = "📚 答え合わせ・音声つき復習(無料)と、おすすめの単語集・英会話アプリは、チャンネル名を押して出るプロフィールのリンクから\n\n"
    if topic:
        head = pick(DESC, topic, n) + "\n\n" + head  # 自然な2〜3文(キーワード3〜4つ)
    note = "\n\n🔗 eng-navi.github.io/go" + (f"\n\n{TAGS.get(topic, '#英語学習')} #英語学習 #shorts" if topic else "")
    return head + text[: 4800 - len(note) - len(head)] + note


# YouTube ショートに送るのは eng_navi の7秒の2択だけ(2026-12-17)。1日17本に増やしたら合計再生も中央値も落ちたため。
# 25秒以上の回(耳トレ・差がつく・やさしい・クイズファイ)はインスタ・TikTok だけに出す。戻すときはここに topic を足す
SHORTS_TOPICS = {"grammar", "idiom", "toeic"}


# 無料の Buffer は YouTube 1チャンネルにつき1日1本(2026-12-23〜。太平洋時間の0時=日本時間17:00 に戻る)。
# 同じ YouTube チャンネルを複数の無料 Buffer につなぎ、空いている鍵から順に送る(2026-12-28)。
# 鍵を足すときはここに名前を足し、post.yml の YouTube に送る手順の env にも足す。YouTube がつながっていない鍵は自動で飛ばす。
YT_KEYS = ["BUFFER_API_KEY", "BUFFER_TIKTOK2_API_KEY", "BUFFER_TIKTOK_API_KEY"]
_yt = None


def yt_channels():
    """[(鍵の名前, 鍵, 組織ID, YouTube のチャンネルID)]。YouTube がつながっている Buffer だけ。"""
    global _yt
    if _yt is None:
        _yt = []
        for env in YT_KEYS:
            key = os.environ.get(env)
            if not key:
                continue
            try:
                org = gql("{ account { organizations { id } } }", {}, key)["data"]["account"]["organizations"][0]["id"]
                chs = gql("query($o: OrganizationId!) { channels(input:{organizationId:$o}) { id service } }", {"o": org}, key)["data"]["channels"]
                for c in chs:
                    if c["service"] == "youtube":
                        _yt.append((env, key, org, c["id"]))
            except Exception as e:
                print(f"YouTube: {env} のチャンネルを読めません: {e}")
    return _yt


def day_start():
    """Buffer の「1日」の始まり(UTC 8:00=日本時間 17:00)。12/23〜27 の成功・失敗の時刻から。"""
    now = datetime.now(timezone.utc)
    b = now.replace(hour=8, minute=0, second=0, microsecond=0)
    return b if now >= b else b - timedelta(days=1)


def used_today(key, org, ch):
    """この Buffer のチャンネルが今日(Buffer の1日)もう出したか。"""
    q = """query($o: OrganizationId!, $c: ChannelId!){ posts(first:5, input:{organizationId:$o,
      filter:{channelIds:[$c], status:[sent, sending]}, sort:[{field:createdAt,direction:desc}]}){ edges{ node{ createdAt sentAt } } } }"""
    edges = gql(q, {"o": org, "c": ch}, key)["data"]["posts"]["edges"]
    b = day_start()
    return any(datetime.fromisoformat((e["node"]["sentAt"] or e["node"]["createdAt"]).replace("Z", "+00:00")) >= b for e in edges)


def free_channels():
    out = []
    for c in yt_channels():
        try:
            if not used_today(*c[1:]):
                out.append(c)
        except Exception as e:
            print(f"YouTube: {c[0]} の今日の投稿数を読めません: {e}")
    return out


def wait_status(key, pid, limit=120):
    """shareNow のあと、送れたか(sent)・上限などで止まったか(error)を確かめる。"""
    q = "query($id: PostId!){ post(input:{id:$id}){ status error{ message } } }"
    for _ in range(limit // 5):
        p = (gql(q, {"id": pid}, key).get("data") or {}).get("post") or {}
        if p.get("status") in ("sent", "error"):
            return p["status"], (p.get("error") or {}).get("message", "")
        time.sleep(5)
    return p.get("status", "?"), ""


def send(video_url, caption, title=None, privacy="public", due=None, topic=None, n=0):
    """空いている Buffer から YouTube に送る。本当に出たときだけ post id を返す(上限で止まったら次の鍵へ)。"""
    if topic and topic not in SHORTS_TOPICS:
        print(f"YouTube: {topic} はショートに出さない設定なので送りません(出しすぎ防止)")
        return None
    chans = free_channels() if not due else yt_channels()[:1]
    if not chans:
        print(f"YouTube: 今日の枠を使い切りました(Buffer {len(yt_channels())} つ × 1日1本)。送りません")
        return None
    desc = make_description(caption, topic, n)
    for env, key, org, ch in chans:
        try:
            res = gql(MUTATION, {"input": {
                "channelId": ch, "text": desc, "schedulingType": "automatic",
                **({"mode": "customScheduled", "dueAt": due} if due else {"mode": "shareNow"}),
                "assets": [{"video": {"url": video_url}}],
                "metadata": {"youtube": {"title": make_title(title or caption, topic, n), "categoryId": "27",
                                         "privacy": privacy, "madeForKids": False, "notifySubscribers": True}},
            }}, key)
            out = (res.get("data") or {}).get("createPost") or {}
            if not out.get("post"):
                print(f"YouTube(Buffer・{env})の送信に失敗: {out.get('message') or res.get('errors')}")
                continue
            pid = out["post"]["id"]
            if due:
                return pid
            st, msg = wait_status(key, pid)
            if st == "error":
                print(f"YouTube(Buffer・{env})で止まりました: {msg[:80]} → 次の鍵へ")
                continue
            print(f"✓ YouTube(Buffer・{env})に送りました {pid}({st})")
            return pid
        except Exception as e:  # インスタの投稿は止めない
            print(f"YouTube(Buffer・{env})の送信に失敗: {e}")
    return None


def tiktok_text(caption):
    """TikTok の説明文(2200字まで)。リンクは押せないので「プロフィールから」と書く。"""
    lines = [l.rstrip() for l in caption.replace("\u3000", "").splitlines()
             if "プロフィールのリンク" not in l and "ハイライト" not in l]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    first, _, rest = text.partition("\n")  # 2行目に短く案内(「もっと見る」を開く前に見える位置)
    text = f"{first}\n📚 答え合わせ・おすすめ教材はプロフィールのリンクから\n{rest}"
    note = "\n\n📚 無料のクイズ・音声つき復習と、おすすめの単語集・英会話アプリは、プロフィールのリンクのページにまとめています"
    return text[: 2150 - len(note)] + note


def tiktok_channel(key, name="quizify_english"):
    """TikTok 用の Buffer アカウント(無料)から、名前で TikTok のチャンネル ID を探す。
    TikTok が複数つながっているので、必ず名前で選ぶ(2026-11-29 seidoku.lab を追加。最初の1つを選ぶと投稿先を間違える)。"""
    q = "{ account { organizations { id } } }"
    org = gql(q, {}, key)["data"]["account"]["organizations"][0]["id"]
    chs = gql("query($o: OrganizationId!) { channels(input:{organizationId:$o}) { id service name } }", {"o": org}, key)["data"]["channels"]
    return next(c["id"] for c in chs if c["service"] == "tiktok" and c["name"] == name)


def send_tiktok(video_url, caption, due=None, channel="quizify_english", key_env="BUFFER_TIKTOK_API_KEY", cover_ms=None, draft=False):
    # cover_ms:TikTok の表紙にするコマ(ミリ秒)。tiktok_cover.py の表紙つき動画は 0(2026-12-16)
    # TikTok は別の無料アカウント(YouTube だけ有料のアカウントに置いている)。
    # 無料は1アカウント3チャンネルまでなので、2つ目の Buffer は BUFFER_TIKTOK2_API_KEY(耳トレ用 engbites)
    key = os.environ.get(key_env)
    if not key:
        print(f"TikTok: {key_env} がないので送りません")
        return None
    try:
        res = gql(MUTATION, {"input": {
            "channelId": tiktok_channel(key, channel), "text": tiktok_text(caption), "schedulingType": "automatic",
            **({"mode": "customScheduled", "dueAt": due} if due else {"mode": "shareNow"}),
            **({"saveToDraft": True} if draft else {}),
            "assets": [{"video": {"url": video_url, **({"metadata": {"thumbnailOffset": int(cover_ms)}} if cover_ms is not None else {})}}],
        }}, key)
        out = (res.get("data") or {}).get("createPost") or {}
        if out.get("post"):
            print(f"✓ TikTok(Buffer)に送りました {out['post']['id']}")
            return out["post"]["id"]
        print(f"TikTok(Buffer)の送信に失敗: {out.get('message') or res.get('errors')}")
    except Exception as e:
        print(f"TikTok(Buffer)の送信に失敗: {e}")
    return None


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "test":
        send(sys.argv[2], "テスト投稿です(あとで消します)\n動作確認", title="テスト #shorts", privacy="private")
