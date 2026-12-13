"""1日分の台本を scripts_daily/<アカウント>_<日付>.py に小さく書く(大きいスクリプトを読まずに済む・トークン節約)。

ファイルに書けるもの(足したいものだけ):QS / LESSONS / DISP / TEXTS
    mimitore_2026-12-08.py  → QS(listening_reel)・TEXTS(listening_post)
    yasashii_2026-12-08.py  → LESSONS・DISP(yasashii_reel)・TEXTS(yasashii_post)
    seidoku_2026-12-08.py   → LESSONS・DISP・TEXTS(seidoku_lessons)
書き方の見本は scripts_daily/README.md(1件だけ見れば足りる)。
"""
import glob
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts_daily")


def load(acc):
    out = {"QS": {}, "LESSONS": [], "DISP": {}, "TEXTS": {}}
    for f in sorted(glob.glob(os.path.join(D, f"{acc}_*.py"))):
        ns = {}
        exec(compile(open(f, encoding="utf-8").read(), f, "exec"), ns)
        for k in out:
            if k in ns:
                (out[k].extend if k == "LESSONS" else out[k].update)(ns[k])
    return out


def sample(acc):
    """最新の1件だけを、そのまま scripts_daily に書ける形で出す(見本)"""
    import pprint
    pp = lambda name, v: print(f"{name} = " + pprint.pformat(v, width=150, sort_dicts=False) + "\n")
    if acc == "mimitore":
        import listening_reel as r, listening_post as p
        n = max(k for k in r.QS if k < 900); pp("QS", {n: r.QS[n]}); pp("TEXTS", {n: p.TEXTS[n]})
    elif acc == "yasashii":
        import yasashii_reel as r, yasashii_post as p
        L = max(r.LESSONS, key=lambda x: x["no"]); pp("LESSONS", [L]); pp("TEXTS", {L["no"]: p.TEXTS[L["no"]]})
    elif acc == "seidoku":
        import seidoku_lessons as s
        L = max(s.LESSONS, key=lambda x: x["no"]); pp("LESSONS", [L]); pp("TEXTS", {L["no"]: s.TEXTS[L["no"]]})
    print("# DISP = {'カタカナ': 'English', ...}  字幕でカタカナを英字に戻す語(新しく出た語だけ)")


if __name__ == "__main__":
    import sys
    sample(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
