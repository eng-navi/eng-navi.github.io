"""お得情報(セール・無料体験・無料相談)の確認と「背中を押す一文」。

紹介文(YouTube の声・説明欄、リール・ストーリー・Threads のキャプション、note)を書く前に必ず:
  python3 deal_check.py speak progrit hanon     # 紹介する商材のキー(recommend.js の ITEMS)
→ ⚠ が出たものは Web で調べる(表示される検索語・公式ページ)。調べたら結果を記録:
  python3 deal_check.py set speak "今なら1ヶ月180円で使い放題" --until 2026-12-31 --fine "お試し後は自動更新"
  python3 deal_check.py ok nativecamp           # 無料体験など、内容が変わっていないことを確認した
  python3 deal_check.py off speak               # セールが終わっていた(SALES から消す)
  python3 deal_check.py line speak              # 背中を押す一文の材料(声・説明欄・キャプション用)
  python3 deal_check.py stale                   # 古くなったものの一覧(すべての商材)

ルール:確認できない割引は書かない。値段・割引率には必ず確認日(M/D時点)、本は「Kindle版」も添える。
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JS = os.path.join(HERE, "docs/recommend.js")
LOG = os.path.join(HERE, "deal_checks.json")  # セール以外(無料体験・本)の確認日
TODAY = dt.date.today()
SALE_DAYS = 3    # セールはこれより古いと再確認
OTHER_DAYS = 14  # 無料体験・本の値段

# 公式の確認先(わかっているものだけ。ないものは検索語で調べる)
OFFICIAL = {
    "speak": "https://www.speak.com/ja",
    "progrit": "https://www.progrit.co.jp/",
    "nativecamp": "https://nativecamp.net/",
    "studysapuri": "https://eigosapuri.jp/",
    "audible": "https://www.audible.co.jp/",
    "qqenglish": "https://www.qqeng.com/",
}


def read_js():
    return open(JS, encoding="utf-8").read()


def items(js):
    out = {}
    body = js[js.index("const ITEMS"):]
    for m in re.finditer(r'^  ([a-z_0-9]+): \{(.*)$', body, re.M):
        k, rest = m.groups()
        nm = re.search(r'name: "([^"]+)"', rest)
        if not nm:
            continue
        book = "AMAZON(" in rest or "amazon" in rest or "amzn" in rest
        asin = re.search(r'AMAZON\("([A-Z0-9]+)"', rest) or re.search(r'/dp/([A-Z0-9]{10})', rest)
        out.setdefault(k, {"name": nm.group(1), "book": book, "asin": asin.group(1) if asin else None})
        if body[m.end():].startswith("\n};"):
            break
    return out


def sales(js):
    blk = js[js.index("window.SALES = {"):js.index("window.PERKS = {")]
    out = {}
    for m in re.finditer(r'^  ([a-z_0-9]+): \{ text: "([^"]+)", until: (null|"[0-9-]+"), checked: "([0-9-]+)"(?:, fine: "([^"]+)")?', blk, re.M):
        k, text, until, checked, fine = m.groups()
        out[k] = {"text": text, "until": None if until == "null" else until.strip('"'), "checked": checked, "fine": fine}
    return out


def perks(js):
    a = js.index("window.PERKS = {")
    blk = js[a:js.index("\n};", a)]
    return {m.group(1): m.group(2) for m in re.finditer(r'^  ([a-z_0-9]+): \["([^"]+)"', blk, re.M)}


def log():
    try:
        return json.load(open(LOG))
    except Exception:
        return {}


def md(d):
    return f"{int(d[5:7])}/{int(d[8:10])}"


def status(k, it, sl, pk, lg):
    """(記号, 説明, 調べ方)"""
    s = sl.get(k)
    q = f"{it['name']} {'Kindle セール 価格' if it['book'] else 'キャンペーン 無料体験'} {TODAY.year}年{TODAY.month}月"
    where = OFFICIAL.get(k) or (f"https://www.amazon.co.jp/dp/{it['asin']}" if it.get("asin") else "")
    how = f"検索「{q}」" + (f" / {where}" if where else "")
    if s:
        age = (TODAY - dt.date.fromisoformat(s["checked"])).days
        if s["until"] and s["until"] < TODAY.isoformat():
            return "✗", f"セール「{s['text']}」は {md(s['until'])} で終了 → off で消す", how
        end = f"・{md(s['until'])}まで" if s["until"] else ""
        mark = "✓" if age < SALE_DAYS else "⚠"
        return mark, f"セール「{s['text']}」{end}({md(s['checked'])}確認・{age}日前)", how
    perk = pk.get(k) or (pk.get("_amazon") if it["book"] else None)
    c = lg.get(k)
    age = (TODAY - dt.date.fromisoformat(c)).days if c else None
    mark = "✓" if age is not None and age < OTHER_DAYS else "⚠"
    when = f"{md(c)}確認・{age}日前" if c else "未確認"
    kind = "本(セール・ポイント還元は?)" if it["book"] else "セールなし"
    return mark, f"{kind}/いつもの一言「{perk or 'なし'}」({when})", how


def line(k, it, sl, pk):
    """背中を押す一文の材料。媒体ごとに言い回しは書き下ろす(同じ文の使い回しはしない)"""
    s = sl.get(k)
    if s and not (s["until"] and s["until"] < TODAY.isoformat()):
        end = f"{md(s['until'])}まで" if s["until"] else "終了日は未発表"
        tag = "Kindle版・" if it["book"] else ""
        return {
            "声": f"今なら{s['text'].removeprefix('今なら')}。" + (f"{int(s['until'][5:7])}月{int(s['until'][8:])}日までなので、" if s["until"] else "いつまで続くかわからないので、") + "気になっていた人は今のうちに。",
            "説明欄・キャプション": f"🎁 {s['text']}({tag}{md(s['checked'])}時点・{end}{'・' + s['fine'] if s['fine'] else ''})",
        }
    perk = pk.get(k) or (pk.get("_amazon") if it["book"] else None)
    if not perk:
        return {}
    return {
        "声": f"{perk}。合うかどうか、試すだけでも。",
        "説明欄・キャプション": f"👉 {perk}",
    }


def set_sale(k, text, until, fine):
    js = read_js()
    a = js.index("window.SALES = {"); b = js.index("window.PERKS = {")
    blk = js[a:b]
    new = f'  {k}: {{ text: "{text}", until: {json.dumps(until) if until else "null"}, checked: "{TODAY.isoformat()}"' + (f', fine: "{fine}"' if fine else "") + " },"
    pat = re.compile(rf'^  {k}: \{{ text:.*$', re.M)
    blk = pat.sub(new, blk) if pat.search(blk) else blk.replace("\n};", f"\n{new}\n}};", 1)
    open(JS, "w", encoding="utf-8").write(js[:a] + blk + js[b:])


def off_sale(k):
    js = read_js()
    a = js.index("window.SALES = {"); b = js.index("window.PERKS = {")
    blk = re.sub(rf'^  {k}: \{{ text:.*\n', "", js[a:b], flags=re.M)
    open(JS, "w", encoding="utf-8").write(js[:a] + blk + js[b:])


def main(argv):
    js = read_js()
    it, sl, pk, lg = items(js), sales(js), perks(js), log()
    if not argv:
        print(__doc__); return
    cmd = argv[0]
    if cmd == "set":
        k, text = argv[1], argv[2]
        until = argv[argv.index("--until") + 1] if "--until" in argv else None
        fine = argv[argv.index("--fine") + 1] if "--fine" in argv else None
        set_sale(k, text, until, fine); print(f"✓ SALES.{k} を更新({md(TODAY.isoformat())}確認)"); return
    if cmd == "off":
        for k in argv[1:]:
            off_sale(k); print(f"✓ SALES.{k} を削除")
        return
    if cmd == "ok":
        for k in argv[1:]:
            if k in sl:
                s = sl[k]; set_sale(k, s["text"], s["until"], s["fine"])
            lg[k] = TODAY.isoformat()
        json.dump(lg, open(LOG, "w"), ensure_ascii=False, indent=1); print("✓ 確認日を記録:", " ".join(argv[1:])); return
    if cmd == "line":
        for k in argv[1:]:
            print(f"[{k}] {it[k]['name']}")
            for kk, v in line(k, it[k], sl, pk).items():
                print(f"  {kk}: {v}")
        return
    keys = list(it) if cmd in ("stale", "all") else argv
    bad = 0
    for k in keys:
        if k not in it:
            print(f"? {k}: recommend.js の ITEMS にない"); bad += 1; continue
        mark, desc, how = status(k, it[k], sl, pk, lg)
        if cmd == "stale" and mark == "✓":
            continue
        print(f"{mark} {k}({it[k]['name'][:24]}): {desc}")
        if mark != "✓":
            print(f"    → {how}"); bad += 1
    if bad:
        print(f"\n⚠ {bad}件は調べてから使う(調べたら set / ok / off)。確認できない割引は書かない。")
    sys.exit(1 if bad and cmd not in ("stale", "all") else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
