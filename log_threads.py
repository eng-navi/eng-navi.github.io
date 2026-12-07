"""英語の勉強ログ(本人の毎日の勉強記録)。
eng_navi の Threads から TAG を付けた投稿を集めて log_posts.json にため、
docs/log/(新しい順の1ページ)と docs/log/<年>-w<週>/(週ごと)を書き出す。

  python3 log_threads.py          # 集める+ページを作る(CI で毎回)
  python3 log_threads.py build    # ページだけ作り直す
"""
import html
import re
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "log_posts.json"
OUT = ROOT / "docs" / "log"
API = "https://graph.threads.net/v1.0"
JST = timezone(timedelta(hours=9))
TAG = "英語の勉強ログ"          # Threads のトピック(#英語の勉強ログ)
START = "2026-12-06"            # 記録を始めた日(Day の数え方の起点)
GOAL = "TOEIC 900 の運営者が、毎日の英語の勉強を記録しています"
# 今使っている教材:(名前, 一言, リンク)。リンクは Amazon のストーリー用トラッキングID か /go/?from=log
MATERIALS = []
# ログの本文に出てきたら青いリンクにする教材(言い方のゆれも拾う)。日ごとの下にも「この日に使った教材」でまとめる。
# url は docs/recommend.js の ITEMS と同じもの。pixel は A8 の表示計測。
AMZ = "https://www.amazon.co.jp/dp/{}?tag=mokumoku70e-22&linkCode=ll2&linkId={}&language=ja_JP&ref_=as_li_ss_tl"
A8 = "https://px.a8.net/svt/ejp?a8mat={}"
LINKS = [
    (["英語のハノン", "ハノン", "Hanon", "HANON"], "英語のハノン 初級",
     AMZ.format("B09NY53725", "aaa9fc05b00ffc5bcfd72de9d08bdca0"), "", "わかる文法を「口から出る」ところまで落とし込むドリル"),
    (["カランメソッド", "カラメソッド", "QQ English", "QQイングリッシュ", "QQ"], "QQ English(カランメソッド)",
     A8.format("3BDOYJ+662QYQ+4HHM+614CY"), "https://www12.a8.net/0.gif?a8mat=3BDOYJ+662QYQ+4HHM+614CY",
     "質問にすぐ英語で答えるくり返しで、話す・聞く力を伸ばす"),
    (["スピーク", "Speak", "SPEAK"], "スピーク(AI英会話アプリ)",
     A8.format("45KI4S+B1PKVM+5PZU+5YRHE"), "https://www10.a8.net/0.gif?a8mat=45KI4S+B1PKVM+5PZU+5YRHE",
     "AIを相手に声に出して英会話の練習。1日5分から"),
]
_WORDS = sorted(((w, i) for i, (ws, *_r) in enumerate(LINKS) for w in ws), key=lambda x: -len(x[0]))
_RE = re.compile("|".join(re.escape(html.escape(w)) for w, _ in _WORDS))
_IDX = {html.escape(w): i for w, i in _WORDS}


def link_text(text):
    """本文をエスケープし、教材名を青いリンクにする。使った教材の番号も返す。"""
    used = []

    def rep(m):
        i = _IDX[m.group(0)]
        if i not in used:
            used.append(i)
        return f'<a class="mat" href="{html.escape(LINKS[i][2])}" rel="sponsored nofollow" target="_blank">{m.group(0)}</a>'
    return _RE.sub(rep, html.escape(text)), used


def day_materials(used):
    if not used:
        return ""
    items = "".join(
        f'<li><a class="mat" href="{html.escape(LINKS[i][2])}" rel="sponsored nofollow" target="_blank">{html.escape(LINKS[i][1])}</a>'
        f'<span>{html.escape(LINKS[i][4])}</span>'
        + (f'<img src="{html.escape(LINKS[i][3])}" width="1" height="1" alt="">' if LINKS[i][3] else "") + '</li>'
        for i in used)
    return f'<div class="mats"><b>この日に使った教材</b> <em>PR</em><ul>{items}</ul></div>'
e = html.escape


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def get(path, **params):
    params["access_token"] = os.environ["THREADS_ACCESS_TOKEN"]
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as res:
        return json.load(res)


def fetch():
    """最近の投稿(2ページ分=最大100件)から TAG つきを返す。"""
    user = os.environ["THREADS_USER_ID"]
    fields = "id,text,timestamp,permalink,topic_tag"
    try:
        res = get(f"{user}/threads", fields=fields, limit=50)
    except urllib.error.HTTPError:  # topic_tag が使えない場合
        fields = "id,text,timestamp,permalink"
        res = get(f"{user}/threads", fields=fields, limit=50)
    posts = res.get("data", [])
    nxt = res.get("paging", {}).get("cursors", {}).get("after")
    if nxt:
        posts += get(f"{user}/threads", fields=fields, limit=50, after=nxt).get("data", [])
    out = []
    for p in posts:
        text = p.get("text") or ""
        if p.get("topic_tag") == TAG or f"#{TAG}" in text:
            t = datetime.strptime(p["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(JST)
            out.append({"id": p["id"], "time": t.strftime("%Y-%m-%d %H:%M"),
                        "text": text.replace(f"#{TAG}", "").strip(), "url": p.get("permalink", "")})
    return out


def load():
    return json.loads(DATA.read_text()) if DATA.exists() else []


def week_key(day):
    y, w, _ = datetime.strptime(day, "%Y-%m-%d").isocalendar()
    return f"{y}-w{w:02d}"


def week_range(key):
    y, w = key.split("-w")
    mon = datetime.fromisocalendar(int(y), int(w), 1)
    return mon, mon + timedelta(days=6)


def md(d):
    return f"{d.month}/{d.day}"


CSS = """body{background:#f4f1ea;color:#1b211d;font-family:"Noto Sans JP",system-ui,sans-serif;line-height:1.9;margin:0}
main{max-width:680px;margin:0 auto;padding:24px 16px 64px}h1{font-size:24px;line-height:1.5;margin-bottom:4px}
h2{font-size:17px;margin:28px 0 6px;color:#45613f}.lead{color:#6a6f69;font-size:14px}
.post{background:#fffdf8;border:1px solid #e3ddd0;border-radius:14px;padding:12px 16px;margin-top:10px;white-space:pre-wrap;word-break:break-word}
.post small{display:block;color:#8a8f88;font-size:12px;margin-top:6px;white-space:normal}.post small a{color:#8a8f88}
.box{background:#e9efe6;border-radius:12px;padding:12px 16px;margin-top:18px;font-size:14px}.box a{color:#45613f;font-weight:700}
.weeks a{display:inline-block;background:#fffdf8;border:1px solid #e3ddd0;border-radius:999px;padding:4px 12px;margin:4px 4px 0 0;color:#1b211d;text-decoration:none;font-size:14px}
a.mat{color:#1d6fd8;text-decoration:underline;text-underline-offset:3px;font-weight:700}
a.mat:hover{background:#e3efff;border-radius:4px}
.mats{background:#eef4ff;border:1px solid #cfe0fb;border-radius:12px;padding:10px 16px;margin-top:10px;font-size:14px}
.mats em{font-style:normal;font-size:11px;color:#6a6f69;border:1px solid #c9ccc8;border-radius:4px;padding:0 4px}
.mats ul{margin:4px 0 0;padding-left:18px}.mats span{display:block;color:#6a6f69;font-size:12px;line-height:1.6}
.empty{color:#6a6f69;background:#fffdf8;border:1px dashed #d5cfc2;border-radius:14px;padding:16px;margin-top:12px}"""


def page(title, desc, body):
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><style>{CSS}</style></head>
<body><script src="/nav.js"></script><main>{body}</main></body></html>"""


def day_no(day):
    return (datetime.strptime(day, "%Y-%m-%d") - datetime.strptime(START, "%Y-%m-%d")).days + 1


def posts_html(posts):
    """日付ごとに見出し → その日の投稿(古い順)。posts は新しい順。"""
    days = {}
    for p in posts:
        days.setdefault(p["time"][:10], []).append(p)
    out = []
    for day in sorted(days, reverse=True):
        d = datetime.strptime(day, "%Y-%m-%d")
        out.append(f'<h2>{d.year}/{md(d)}(Day {day_no(day)})</h2>')
        used = []
        for p in sorted(days[day], key=lambda p: p["time"]):
            link = f' ・ <a href="{e(p["url"])}" rel="nofollow">Threads</a>' if p["url"] else ""
            body, u = link_text(p["text"])
            used += [i for i in u if i not in used]
            out.append(f'<div class="post">{body}<small>{p["time"][11:]}{link}</small></div>')
        out.append(day_materials(used))
    return "".join(out)


def materials_html():
    if not MATERIALS:
        return ""
    items = "".join(f'<li><a href="{e(u)}" rel="sponsored nofollow">{e(n)}</a>:{e(c)}</li>' for n, c, u in MATERIALS)
    return f'<div class="box"><b>今使っている教材</b>(PR)<ul>{items}</ul></div>'


FOOT = ('<div class="box">📚 毎日の復習には、無料の <a href="/tango-advanced/?utm_source=log">英単語(上級)</a>と'
        ' <a href="/?utm_source=log">英文法クイズ</a>。<br>教材選びに迷ったら'
        ' <a href="/go/?from=log">目的別のおすすめ</a>(PR)。</div>')


def build():
    posts = sorted(load(), key=lambda p: p["time"], reverse=True)
    OUT.mkdir(parents=True, exist_ok=True)
    weeks = {}
    for p in posts:
        weeks.setdefault(week_key(p["time"][:10]), []).append(p)
    week_links = "".join(
        f'<a href="/log/{k}/">{md(week_range(k)[0])}〜{md(week_range(k)[1])}</a>' for k in sorted(weeks, reverse=True))
    for k, ps in weeks.items():
        mon, sun = week_range(k)
        title = f"英語の勉強ログ|{mon.year}年{md(mon)}〜{md(sun)}の記録(TOEIC900から)"
        body = (f'<p class="lead"><a href="/log/">← 英語の勉強ログ(すべての記録)</a></p><h1>{e(title)}</h1>'
                f'<p class="lead">{e(GOAL)}。この週の記録 {len(ps)} 件。</p>{posts_html(ps)}{materials_html()}{FOOT}')
        (OUT / k).mkdir(exist_ok=True)
        (OUT / k / "index.html").write_text(page(title, f"{md(mon)}〜{md(sun)}の英語の勉強記録。やった量・点数・使った教材。", body))
    latest = posts[0]["time"][:10] if posts else START
    intro = (f'<h1>英語の勉強ログ</h1><p class="lead">{e(GOAL)}'
             f'(Day {day_no(latest)}・新しい順)。</p>')
    weeks_box = f'<div class="weeks">{week_links}</div>' if week_links else ""
    feed = posts_html(posts) or '<div class="empty">ここに毎日の記録がたまっていきます。</div>'
    (OUT / "index.html").write_text(page("英語の勉強ログ|TOEIC900からの毎日の勉強記録", "TOEIC900の運営者が毎日の英語の勉強を記録。やった量・点数・使っている教材。",
                                         intro + weeks_box + materials_html() + feed + FOOT))
    print(f"log: {len(posts)}件 / {len(weeks)}週")


def main():
    if sys.argv[1:2] != ["build"]:
        load_env()
        old = load()
        seen = {p["id"] for p in old}
        new = [p for p in fetch() if p["id"] not in seen]
        if new:
            DATA.write_text(json.dumps(old + new, ensure_ascii=False, indent=1) + "\n")
        print(f"新しい記録 {len(new)}件")
    build()


if __name__ == "__main__":
    main()
