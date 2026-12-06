"""英文読解のリールを、YouTube の横長の解説動画(1テーマ1本・小さいワードごと)にまとめる。
差がつく英文読解(seidoku)とやさしい英文読解(yasashii)の共通。リールの声を使い回すので、クレジットは新しい言葉の分だけ。

    python3 reading_long.py seidoku test that --draft   # 1問だけの試し版(Kokoro)→ out/yt_explain/seidoku_that_test_draft.mp4
    python3 reading_long.py seidoku build that          # 本番 → out/yt_explain/seidoku_that.mp4 と .txt・サムネ
    python3 reading_long.py yasashii txt svoc           # 説明欄(.txt)とサムネだけ作り直す(動画は作らない)

台本:seidoku = seidoku_long_themes.py の THEMES / yasashii = yasashii_long.py の THEMES。
作りは seidoku_long.py の build(問題 → ヒント → 3ステップ → 和訳 → 応用と答え → 途中の案内 → まとめ → 次の一歩)。
"""
import importlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent

SERIES = {
    # data=台本のファイル / reel=リールの台本(None は seidoku_reel のまま。yasashii_reel を読むと札が二重の版に替わる)
    "seidoku": dict(data="seidoku_long_themes", reel=None, ans_lines=True),
    "yasashii": dict(data="yasashii_long", reel="yasashii_reel", ans_lines=True),
}


def setup(series, key):
    C = SERIES[series]
    import seidoku_long as sl
    import yt_explain as ye
    data = importlib.import_module(C["data"])
    T = data.THEMES[key]
    ye.DISP.update(data.DISP)
    if C["reel"]:
        reel = importlib.import_module(C["reel"])
        sl.lesson = lambda no: next(x for x in reel.LESSONS if x["no"] == no)
    sl.APP_SAY = T["app"]
    sl.INTRO, sl.SUMMARY, sl.SUMMARY_SAY, sl.END_HOOK = T["intro"], T["summary"], T["summary_say"], T["end_hook"]
    sl.LABEL, sl.HINT, sl.SUM_TITLE, sl.MID_SAY = T["label"], T["hint"], T["sum_title"], T["mid"]
    sl.META, sl.PERSON, sl.SEED = T["meta"], T["person"], f"{series}_long_"
    sl.ANS_LINES = T.get("ans_lines", C["ans_lines"])
    return T


def main(argv):
    series, cmd, key = argv[0], argv[1], argv[2]
    T = setup(series, key)
    import grammar_reel as gr
    import seidoku_long as sl
    import yt_explain as ye
    name = f"{series}_{key}"
    if cmd == "test":
        S, _ = sl.build(T["nos"][-1:])
        out = ye.render(S, ye.OUT / f"{name}_test.mp4")
    else:
        nos = T["nos"]
        S, chapters = sl.build(nos, mid_after=round(len(nos) * 0.6))
        if cmd == "txt":  # 声はキャッシュ済み → 長さだけ測って説明欄とサムネを作り直す
            sl.write_txt(name, chapters, sum(x[0] for x in S))
            return
        out = ye.render(S, ye.OUT / f"{name}.mp4")
        if not gr.DRAFT: sl.write_txt(name, chapters, sum(x[0] for x in S))
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")])
