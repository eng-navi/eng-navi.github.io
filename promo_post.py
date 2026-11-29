"""商材紹介リール(PROMO.md)の予約投稿。eng_navi(IG_*)・クイズファイ(QUIZIFY_IG_*)・差がつく英文読解(GEO_IG_*)・やさしい英文読解(EASY_IG_*)・耳トレ(EAR_IG_*)に出せる。CI で動くので PIL は使わない。

    python3 promo_post.py run      # 時間になった予約を投稿(GitHub Actions)
    python3 promo_post.py list
予約は promo_schedule.json:{key, account: eng_navi|quizify, at, video(公開URL), caption, thumb_ms}。キャプションは毎回書き下ろし。
フィードにも出す(固定できるように share_to_feed=true)。固定は本人が手作業で。
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import manga_post as mp
import post

ROOT = Path(__file__).parent
SCHEDULE, LOG = ROOT / "promo_schedule.json", ROOT / "promo_reels_posted.json"  # promo_posted.json は10月の別スクリプトの記録なので使わない
ENV = {"eng_navi": "", "quizify": "QUIZIFY_", "seidoku": "GEO_", "yasashii": "EASY_", "mimitore": "EAR_"}


_BASE = {}


def use(account):
    """毎回、投稿先を入れ直す(前のアカウントのまま残らないように)"""
    post.load_env()
    if not _BASE:
        _BASE.update(IG_USER_ID=os.environ["IG_USER_ID"], IG_ACCESS_TOKEN=os.environ["IG_ACCESS_TOKEN"])
    p = ENV[account]
    os.environ["IG_USER_ID"] = os.environ[f"{p}IG_USER_ID"] if p else _BASE["IG_USER_ID"]
    os.environ["IG_ACCESS_TOKEN"] = os.environ[f"{p}IG_ACCESS_TOKEN"] if p else _BASE["IG_ACCESS_TOKEN"]


def publish(s):
    use(s["account"])
    user = os.environ["IG_USER_ID"]
    c = post.api("POST", f"{user}/media", media_type="REELS", video_url=s["video"], caption=post.keep_blank_lines(s["caption"]),
                 share_to_feed="true", thumb_offset=str(s.get("thumb_ms", 1000)))["id"]
    post.wait_until_ready(c)
    mid = post.api("POST", f"{user}/media_publish", creation_id=c)["id"]
    link = post.api("GET", mid, fields="permalink").get("permalink", "")
    log = mp.load(LOG, {})
    assert isinstance(log, dict), "記録ファイルの形がおかしい(重複投稿を防ぐため止める)"
    log[s["key"]] = {"media_id": mid, "permalink": link, "posted_at": datetime.now(post.JST).isoformat(timespec="seconds")}
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n")
    print(f"✓ {s['key']} {link}")


def run():
    if os.environ.get("CI"):
        post.git("config", "user.name", "github-actions[bot]")
        post.git("config", "user.email", "41898299+github-actions[bot]@users.noreply.github.com")
    done = mp.load(LOG, {})
    if not isinstance(done, dict):
        print("記録ファイルの形がおかしいので止めます(重複投稿の防止)"); return
    now = datetime.now(post.JST)
    due = [s for s in mp.load(SCHEDULE, []) if s["key"] not in done
           and datetime.strptime(s["at"], "%Y-%m-%d %H:%M").replace(tzinfo=post.JST) <= now]
    if not due:
        print("時間になった紹介リールはありません"); return
    for s in sorted(due, key=lambda s: s["at"]):
        publish(s)  # 失敗したら止める(記録できないまま次の実行で出し直さないように)
        break       # 1回の実行で1本だけ
    mp.push([str(LOG)], "紹介リールを投稿")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "run":
        run()
    else:
        done = mp.load(LOG, {})
        for s in mp.load(SCHEDULE, []):
            print(f"{s['at']}  {s['key']}  {'投稿済み' if s['key'] in done else '予約中'}")
