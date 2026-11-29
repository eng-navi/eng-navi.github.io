"""@yasashii.dokkai「やさしい英文読解」にリールを投稿する。トークンは EASY_IG_*(やさしい英文読解)。

    python3 listening_post.py add 1 "2026-11-29 07:30"   # 動画を docs/listening に公開して予約表へ(push は別)
    python3 listening_post.py now 1                      # すぐ投稿(動画は先に push して公開済みのこと)
    python3 listening_post.py run                        # 時間になった予約を投稿(GitHub Actions 用)
キャプション・コメントは TEXTS に毎回書き下ろす(使い回し禁止)。正解と詳しい解説はコメント欄。
"""
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import manga_post as mp
import post

ROOT = Path(__file__).parent
SITE = os.environ.get("SITE_URL", "https://eng-navi.github.io")
SCHEDULE, LOG = ROOT / "yasashii_schedule.json", ROOT / "yasashii_posted.json"  # listening_* はクイズファイ側と紛らわしいので使わない

TEXTS = {  # 回ごとにキャプションとコメント(正解・和訳・解説)を書き下ろす
    1: dict(
        caption="""この文の主語、どこまでかわかる?🔍
What は「〜こと」、that は「〜ということ」。文全体の S・V・C と、カタマリの中の S′・V′・O′ を2段で見れば、英文はやさしく読める。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #英文法 #中学英語 #英語やり直し #大人の英語学習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
What she told me was that the train was late.
彼女が私に言ったのは、電車が遅れているということだった。

━━ 解説 ━━
① 動詞は told と was の2つ。文の動詞は2つ目の was。その手前までが S(What she told me)。
② S のカタマリの中:What が O′、she が S′、told が V′。What は「〜こと」。
③ was のあとの that は「〜ということ」。中は the train(S′)was(V′)late(C′)の完全な文。

✗ 2 は What を「何?」と疑問文のように読んだワナ。2つ目の動詞の前で切れていたら、What は「〜こと」。

📝 動画の英文
What surprised me was that the shop was closed.
私を驚かせたことは、その店が閉まっていたということだった。"""),
}

TEXTS.update({
    2: dict(
        caption="""文頭の Reading、「読んでいる」と訳してない?📖
文の頭の -ing は「〜すること」。主語のカタマリの中の V′・O′・M′ まで、2段の札でやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #動名詞 #中学英語 #英語やり直し #英文法

Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Writing a short diary in English is good practice.
英語で短い日記を書くことは、よい練習だ。

━━ 解説 ━━
① 文頭の Writing は動名詞「〜すること」。文の動詞は is なので、その手前までが S(Writing a short diary in English)。
② カタマリの中:Writing が V′、a short diary が O′、in English が M′(英語で)。
③ is good practice =「よい練習だ」(S = C の文)。

✗ 2 は Writing を「書いている人」と読んだワナ。文頭の -ing のあとに動詞(is)が来たら、-ing のカタマリが主語。

📝 動画の英文
Reading short stories in English is a good way to start.
英語で短い物語を読むことは、始めるのによい方法だ。"""),
    3: dict(
        caption="""この standing、文の動詞?🔍
名詞のうしろの -ing は「〜している」と前の名詞を説明する M。文の動詞は is。主語がどこまでかを、やさしく見分けよう。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #分詞 #中学英語 #英文法 #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
The woman sitting next to Ken is his sister.
ケンの隣に座っている女性は、彼の姉だ。

━━ 解説 ━━
① 動詞に見えるのは sitting と is。-ing の形だけでは文の動詞になれないので、文の V は is。
② The woman のうしろの sitting next to Ken は「ケンの隣に座っている」と The woman を説明する M。主語は The woman。
③ カタマリの中:sitting が V′、next to Ken が M′(場所)。

✗ 2 は sitting を文の動詞(座った)と読んだワナ。名詞のうしろの -ing は「〜している+名詞」。

📝 動画の英文
The man standing by the door is my teacher.
ドアのそばに立っている男の人は、私の先生です。"""),
})


def use():
    post.load_env()
    os.environ["IG_USER_ID"] = os.environ["EASY_IG_USER_ID"]
    os.environ["IG_ACCESS_TOKEN"] = os.environ["EASY_IG_ACCESS_TOKEN"]


def add(no, at):
    no = int(no)
    src = ROOT / "out" / "yasashii" / f"yasashii_{no:03d}.mp4"
    starts = json.loads(src.with_suffix(".starts.json").read_text())  # カバー=音声の画面(問題)
    dst = ROOT / "docs" / "yasashii" / src.name  # docs/listening はクイズファイの復習ページ
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    key = f"yasashii_{no:03d}"
    items = [s for s in mp.load(SCHEDULE, []) if s["key"] != key]
    items.append({"key": key, "at": at, "video": f"{SITE}/yasashii/{dst.name}", "caption": TEXTS[no]["caption"],
                  "comment": TEXTS[no]["comment"], "thumb_ms": int((starts[1] + 1.2) * 1000)})  # カバー=「聞き取れる?」の画面  # カバー=問題の画面(「この英文、訳せる?」)
    items.sort(key=lambda s: s["at"])
    SCHEDULE.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n")
    print("追加:", key, at, "→ docs/yasashii と yasashii_schedule.json を push してから投稿")


def publish(s):
    use()
    user = os.environ["IG_USER_ID"]
    c = post.api("POST", f"{user}/media", media_type="REELS", video_url=s["video"], caption=post.keep_blank_lines(s["caption"]),
                 share_to_feed="true", thumb_offset=str(s.get("thumb_ms", 12000)))["id"]
    post.wait_until_ready(c)
    mid = post.api("POST", f"{user}/media_publish", creation_id=c)["id"]
    post.api("POST", f"{mid}/comments", message=post.keep_blank_lines(s["comment"]))
    link = post.api("GET", mid, fields="permalink").get("permalink", "")
    log = mp.load(LOG, {})
    log[s["key"]] = {"media_id": mid, "permalink": link, "posted_at": datetime.now(post.JST).isoformat(timespec="seconds")}
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n")
    print(f"✓ {s['key']} {link}")


def run():
    if os.environ.get("CI"):
        post.git("config", "user.name", "github-actions[bot]")
        post.git("config", "user.email", "41898299+github-actions[bot]@users.noreply.github.com")
    done = mp.load(LOG, {})
    now = datetime.now(post.JST)
    due = [s for s in mp.load(SCHEDULE, []) if s["key"] not in done
           and datetime.strptime(s["at"], "%Y-%m-%d %H:%M").replace(tzinfo=post.JST) <= now]
    if not due:
        print("時間になったやさしい英文読解のリールはありません"); return
    publish(min(due, key=lambda s: s["at"]))
    mp.push([str(LOG)], "やさしい英文読解のリールを投稿")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add":
        add(sys.argv[2], sys.argv[3])
    elif cmd == "now":
        publish(next(x for x in mp.load(SCHEDULE, []) if x["key"] == f"yasashii_{int(sys.argv[2]):03d}"))
    elif cmd == "run":
        run()
    else:
        done = mp.load(LOG, {})
        for s in mp.load(SCHEDULE, []):
            print(f"{s['at']}  {s['key']}  {'投稿済み' if s['key'] in done else '予約中'}")
