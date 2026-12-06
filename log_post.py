"""英語の勉強ログを発信する(Threads 2つ・X・インスタのストーリー5つ)。
使い方: python3 log_post.py out/log_drafts/<日付>.post.json
入力: {"date","eng":eng_navi の文,"quizify":言いかえ文,"image":画像のパス,"reply":3日に1回のツリー返信(任意)}
1つ失敗してもほかは続ける。出したものは log_post_done.json に記録し、同じ日の同じ投稿先には2回出さない。"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import post as ig
import threads as th
import youtube_buffer as yb

ROOT = Path(__file__).parent
DONE = ROOT / "log_post_done.json"
TAG = "英語の勉強ログ"
SITE = "https://eng-navi.github.io"
IG = [("eng_navi", ""), ("quizify", "QUIZIFY_"), ("seidoku", "GEO_"), ("mimitore", "EAR_"), ("yasashii", "EASY_")]


def threads(name, text, reply=None):
    pre = "" if name == "eng_navi" else "QUIZIFY_"
    os.environ["THREADS_USER_ID"] = os.environ[pre + "THREADS_USER_ID"]
    os.environ["THREADS_ACCESS_TOKEN"] = os.environ[pre + "THREADS_ACCESS_TOKEN"]
    mid = th.publish(text, topic_tag=TAG)
    if reply:
        time.sleep(5)
        th.publish(reply, reply_to_id=mid)
    return mid


def x(text):
    key = os.environ["BUFFER_TIKTOK2_API_KEY"]
    org = yb.gql("{ account { organizations { id } } }", {}, key)["data"]["account"]["organizations"][0]["id"]
    chs = yb.gql("query($o: OrganizationId!) { channels(input:{organizationId:$o}) { id service name } }",
                 {"o": org}, key)["data"]["channels"]
    ch = next(c["id"] for c in chs if c["name"] == "daily_eigo_log")  # 必ず名前で選ぶ
    res = yb.gql(yb.MUTATION, {"input": {"channelId": ch, "text": f"{text}\n#{TAG}",
                                         "schedulingType": "automatic", "mode": "shareNow"}}, key)
    post = ((res.get("data") or {}).get("createPost") or {}).get("post")
    if not post:
        raise RuntimeError(str(res)[:200])
    return post["id"]


def publish_image(date, image):
    dst = ROOT / "docs" / "stories" / "log" / f"{date}.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(image, dst)
    url = f"{SITE}/stories/log/{date}.png"
    subprocess.run(["git", "add", str(dst)], cwd=ROOT, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode:
        subprocess.run(["git", "commit", "-qm", f"勉強ログ {date} のストーリー画像を公開"], cwd=ROOT, check=True)
        subprocess.run(["git", "pull", "-q", "--rebase", "--autostash"], cwd=ROOT, check=True)
        subprocess.run(["git", "push", "-q"], cwd=ROOT, check=True)
    for _ in range(40):  # GitHub Pages に出るまで待つ
        try:
            if urllib.request.urlopen(url, timeout=10).status == 200:
                return url
        except Exception:
            pass
        time.sleep(10)
    raise RuntimeError("画像が公開されませんでした")


def story(pre, url):
    os.environ["IG_USER_ID"] = os.environ[pre + "IG_USER_ID"]
    os.environ["IG_ACCESS_TOKEN"] = os.environ[pre + "IG_ACCESS_TOKEN"]
    user = os.environ["IG_USER_ID"]
    c = ig.api("POST", f"{user}/media", media_type="STORIES", image_url=url)["id"]
    ig.wait_until_ready(c)
    return ig.api("POST", f"{user}/media_publish", creation_id=c)["id"]


def main():
    th.load_env()
    keep = {k: os.environ.get(k) for k in ("IG_USER_ID", "IG_ACCESS_TOKEN")}
    d = json.loads(Path(sys.argv[1]).read_text())
    date = d["date"]
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    today = done.setdefault(date, {})

    def run(target, fn):
        if target in today:
            print(f"- {target}: 出し済み(とばす)")
            return
        try:
            today[target] = fn()
            print(f"✓ {target}")
        except (Exception, SystemExit) as e:
            print(f"✗ {target}: {str(e)[:150]}")
        DONE.write_text(json.dumps(done, ensure_ascii=False, indent=1))

    run("threads_eng_navi", lambda: threads("eng_navi", d["eng"], d.get("reply")))
    run("threads_quizify", lambda: threads("quizify", d["quizify"], d.get("reply_quizify")))
    run("x", lambda: x(d["eng"]))
    if any(f"story_{n}" not in today for n, _ in IG):
        try:
            url = publish_image(date, d["image"])
            for name, pre in IG:
                run(f"story_{name}", lambda pre=pre: story(pre, url))
        except Exception as e:
            print(f"✗ ストーリー: {e}")
    os.environ.update({k: v for k, v in keep.items() if v})


if __name__ == "__main__":
    main()
