"""紹介の回(Audible など)を、差がつく英文読解の作りで書き出す(eng_navi・クイズファイ用。2026-12-13)。

    TTS_DRAFT=1 .venv-tts/bin/python promo_reel.py eng_navi 901   # → out/promo/eng_navi_901_draft.mp4
台本は scripts_daily/<アカウント>_promo.py(LESSONS・DISP・TEXTS。書き方は seidoku と同じ+promo)。
前半=そのアカウントの問題・解説、後半=共通(promo_parts.py)。
"""
import subprocess
import sys
import types
from pathlib import Path

import grammar_reel as gr
import seidoku_reel as sr
import daily

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "promo"


def render(acc, no):
    d = daily.load(acc)
    sr.DISP.update(d["DISP"])
    L = next(x for x in d["LESSONS"] if x["no"] == no)
    sys.modules["grammar_lessons"] = types.SimpleNamespace(LESSONS=[L])
    gr.lesson = sr.build
    OUT.mkdir(parents=True, exist_ok=True)
    out, _ = gr.render(0, no, OUT / f"{acc}_{no:03d}.mp4")
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    render(args[0], int(args[1]))
