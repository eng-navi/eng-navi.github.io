"""聞き取れる英語耳トレ(@mimitore.english)の動画を TikTok(2つ目の Buffer・engbites)に、インスタに出た順に1本ずつ出す。

    python3 tiktok_mimitore.py run      # GitHub Actions が15分おきに実行
    python3 tiktok_mimitore.py status

- インスタに出た回(mimitore_posted.json)だけを、番号順に出す(答えを先に見せない)
- 1日3本(SLOTS の時刻に1本ずつ)、前の投稿から2時間以上あける(まとめて出さない)
- 説明文:キャプション+答えと解説(TikTok は自分でコメントを付けられないので説明文に入れる)
- Buffer の投稿先は名前(engbites)で固定。鍵は BUFFER_TIKTOK2_API_KEY。記録は tiktok_mimitore_posted.json
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import post
import youtube_buffer

ROOT = Path(__file__).parent
STATE = ROOT / "tiktok_mimitore_posted.json"
SLOTS = ["08:00", "18:30", "21:00"]  # 1日3本(2026-11-29 ユーザー指定)
CHANNEL = os.environ.get("TIKTOK_MIMITORE_CHANNEL", "engbites")
SITE = os.environ.get("SITE_URL", "https://eng-navi.github.io").rstrip("/")


def load():
    return json.loads(STATE.read_text()) if STATE.exists() else {"last": 0, "log": []}


def text_for(no):
    import listening_post as sp
    t = sp.TEXTS[no]
    body = t["caption"].split("\n\nMusic:")[0].replace("答えはコメントで", "答えは説明文の下に")  # TikTok は説明文に答えを入れる
    music = "Music:" + t["caption"].split("\n\nMusic:")[1] if "\n\nMusic:" in t["caption"] else ""
    return f"{body}\n\n━━ 答えと解説 ━━\n{t['comment']}\n\n{music}".strip()


DONE_FILES = []


def cover_video(acc, no, url):
    """表紙つきの動画(docs/tiktok/、tiktok_cover.py make で作る)が公開されていればそれを表紙0ミリ秒で。
    なければ元の動画で、最初の白いコマを避けて 2.5 秒目を表紙に(2026-12-16)"""
    import urllib.request
    tv = ROOT / "docs" / "tiktok" / f"{acc}_{no:03d}.mp4"
    if tv.exists():
        u = f"{SITE}/tiktok/{tv.name}"
        try:
            urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=20)
            return u, 0, tv
        except Exception:
            print(f"表紙つきの動画がまだ公開されていないので元の動画で出します: {u}")
    return url, 2500, None


def run():
    st = load()
    now = datetime.now(post.JST)
    today = now.strftime("%Y-%m-%d")
    done_today = sum(1 for e in st["log"] if e["at"].startswith(today))
    due = sum(1 for s in SLOTS if s <= now.strftime("%H:%M"))
    posted = sorted(int(k.split("_")[1]) for k in json.loads((ROOT / "mimitore_posted.json").read_text()))
    posted = [n for n in posted if n < 900]  # 紹介の回(901〜)は TikTok に出さない・番号順を乱さない
    nxt = next((n for n in posted if n > st["last"]), None)
    if nxt is None:
        print(f"TikTok(耳トレ):インスタに追いついています(最後 {st['last']})"); return False
    if st["log"] and (now - datetime.fromisoformat(st["log"][-1]["at"])).total_seconds() < 2 * 3600:
        print("TikTok(耳トレ):前の投稿から2時間たっていないので待ちます"); return False
    if done_today >= due:
        print(f"TikTok(耳トレ):次の時刻まで待ちます(今日 {done_today} 本)"); return False
    url, cover_ms, tv = cover_video("mimitore", nxt, f"{SITE}/mimitore/listening_{nxt:03d}.mp4")
    pid = youtube_buffer.send_tiktok(url, text_for(nxt), channel=CHANNEL, key_env="BUFFER_TIKTOK2_API_KEY", cover_ms=cover_ms)
    if not pid:
        return False
    st["last"] = nxt
    if tv:
        tv.unlink()  # 表紙つきの動画は送ったら消す(サイトを重くしない)
        DONE_FILES.append(str(tv))
    st["log"].append({"no": nxt, "post": pid, "at": now.isoformat(timespec="seconds")})
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n")
    print(f"✓ TikTok(耳トレ)に No.{nxt} を出しました")
    return True


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "run":
        post.load_env()  # Mac で動かすときも .env から鍵を読む
        if os.environ.get("CI"):
            post.git("config", "user.name", "github-actions[bot]")
            post.git("config", "user.email", "41898299+github-actions[bot]@users.noreply.github.com")
        if run():
            import manga_post as mp
            mp.push([str(STATE)] + DONE_FILES, "TikTok(耳トレ)に投稿")
    else:
        st = load()
        print("最後に出した No.", st["last"], "/ 記録", len(st["log"]), "本")
