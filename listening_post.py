"""@mimitore.english「聞き取れる英語耳トレ」にリールを投稿する。トークンは EAR_IG_*(リスニング専門)。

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
SCHEDULE, LOG = ROOT / "mimitore_schedule.json", ROOT / "mimitore_posted.json"  # listening_* はクイズファイ側と紛らわしいので使わない

TEXTS = {  # 回ごとにキャプションとコメント(スクリプト・和訳・解説)を書き下ろす
    1: dict(
        caption="""1回で聞き取れる?🎧 TOEIC Part 2
Why で聞かれて Because で答えない?応答問題でよく出る「事情だけ伝える答え方」と、似た音のワナを解説。最後に応用問題もあります。
答えはコメントで(A)(B)(C)👇

#TOEICリスニング #英語耳 #リスニング練習 #TOEIC #英会話

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 Why hasn't the new printer been installed yet?
新しいプリンターは、なぜまだ設置されていないのですか。
(A) It prints in color. カラーで印刷できます。
(B) The technician is coming this afternoon. 技術者が今日の午後に来ます。
(C) Yes, I installed the app. はい、アプリを入れました。

━━ 解説 ━━
Why の質問に、Because を使わず「事情」だけ伝える応答が正解になりやすい。
(A) printer → prints の似た音のワナ。
(C) Why の質問に Yes / No では答えられない。

━━ 応用問題の答え ━━
✅ (B)
🇦🇺 When will the shipment from Osaka arrive?
大阪からの荷物はいつ届きますか。
(A) It was shipped by air. 航空便で送られました。
(B) The supplier hasn't confirmed yet. 仕入れ先がまだ確認していません。
(C) Yes, it arrived safely. はい、無事に届きました。

When に「いつ」で答えず「まだ分からない」と返す形。(A) は shipment → shipped の似た音、(C) は When に Yes で×。

📝 語句
install 設置する / technician 技術者 / shipment 荷物、発送品 / supplier 仕入れ先 / confirm 確認する"""),
}


def use():
    post.load_env()
    os.environ["IG_USER_ID"] = os.environ["EAR_IG_USER_ID"]
    os.environ["IG_ACCESS_TOKEN"] = os.environ["EAR_IG_ACCESS_TOKEN"]


def add(no, at):
    no = int(no)
    src = ROOT / "out" / "listening" / f"listening_{no:03d}.mp4"
    starts = json.loads(src.with_suffix(".starts.json").read_text())  # カバー=音声の画面(問題)
    dst = ROOT / "docs" / "mimitore" / src.name  # docs/listening はクイズファイの復習ページ
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    key = f"mimitore_{no:03d}"
    items = [s for s in mp.load(SCHEDULE, []) if s["key"] != key]
    items.append({"key": key, "at": at, "video": f"{SITE}/mimitore/{dst.name}", "caption": TEXTS[no]["caption"],
                  "comment": TEXTS[no]["comment"], "thumb_ms": int((starts[1] + 1.2) * 1000)})  # カバー=「聞き取れる?」の画面  # カバー=問題の画面(「この英文、訳せる?」)
    items.sort(key=lambda s: s["at"])
    SCHEDULE.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n")
    print("追加:", key, at, "→ docs/mimitore と mimitore_schedule.json を push してから投稿")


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
        print("時間になったリスニングリールはありません"); return
    publish(min(due, key=lambda s: s["at"]))
    mp.push([str(LOG)], "リスニングリールを投稿")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add":
        add(sys.argv[2], sys.argv[3])
    elif cmd == "now":
        publish(next(x for x in mp.load(SCHEDULE, []) if x["key"] == f"mimitore_{int(sys.argv[2]):03d}"))
    elif cmd == "run":
        run()
    else:
        done = mp.load(LOG, {})
        for s in mp.load(SCHEDULE, []):
            print(f"{s['at']}  {s['key']}  {'投稿済み' if s['key'] in done else '予約中'}")
