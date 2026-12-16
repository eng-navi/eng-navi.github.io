"""補充を1コマンドで(トークン節約):作る → 読みチェック → 予約 → commit/push。出力は要点だけ。

    python3 restock.py mimitore 29 31 --day 2026-12-08    # 耳トレ No.29〜31 を 12/8 の3枠に
    python3 restock.py seidoku 31 36 --day 2026-12-08     # 6本なら 12/8・12/9 の2日分
    python3 restock.py yasashii 28 30 --day 2026-12-08 --no-push
    python3 restock.py yasashii 27 --day 2026-12-07 --dry      # 作成+読みチェックだけ

台本(LESSONS/QS/TEXTS)は先に書いておく。読みチェックで ✗ か ⚠ が1つでも出たら、予約も push もせずに止まる
(チェックの基準は yomi_check.py のまま。ゆるめない)。
"""
import datetime as dt
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
VPY = str(ROOT / ".venv-tts/bin/python")

ACC = {
    "mimitore": {"build": lambda n: [VPY, "listening_reel.py", str(n)], "post": "listening_post.py",
                 "slots": ["08:00", "12:30", "20:00"], "name": "耳トレ"},
    "seidoku": {"build": lambda n: [VPY, "make_seidoku.py", str(n), str(n)], "post": "seidoku_post.py",
                "slots": ["07:30", "12:30", "20:30"], "name": "差がつく英文読解"},
    "yasashii": {"build": lambda n: [VPY, "yasashii_reel.py", str(n)], "post": "yasashii_post.py",
                 "slots": ["08:00", "12:30", "20:30"], "name": "やさしい英文読解"},
}


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def main():
    argv = sys.argv[1:]
    args = [x for i, x in enumerate(argv) if not x.startswith("--") and (i == 0 or argv[i - 1] != "--day")]
    acc, a, b = ACC[args[0]], int(args[1]), int(args[2] if len(args) > 2 else args[1])
    day = dt.date.fromisoformat(sys.argv[sys.argv.index("--day") + 1])
    push = "--no-push" not in sys.argv
    dry = "--dry" in sys.argv  # 作成+読みチェックだけ(予約・push しない)

    # 1) 作る+読みチェック(全部作ってから判定。✗/⚠ があればここで止まる)
    bad = []
    for no in range(a, b + 1):
        code, out = run(acc["build"](no))
        lines = [l for l in out.splitlines() if l.strip()]
        warn = [l for l in lines if "✗" in l or "⚠" in l or "△" in l or l.startswith("      ")]
        if code != 0:
            bad.append(f"No.{no}: 作成に失敗\n" + "\n".join(lines[-5:]))
        elif any("✗" in l or "⚠" in l for l in warn):
            bad.append(f"No.{no}:\n" + "\n".join(warn))
        else:
            auto = [l for l in warn if "△" in l]
            print(f"✓ No.{no}" + (("\n" + "\n".join(auto)) if auto else ""))
    if bad:
        print("■ 要確認(予約していません)\n" + "\n".join(bad))
        sys.exit(1)
    if dry:
        return

    # 2) 予約(1日3枠、あふれたら次の日)
    for i, no in enumerate(range(a, b + 1)):
        at = f"{day + dt.timedelta(days=i // 3)} {acc['slots'][i % 3]}"
        code, out = run(["python3", acc["post"], "add", str(no), at])
        if code != 0:
            print(f"■ No.{no} の予約に失敗\n" + out[-400:])
            sys.exit(1)
        print(f"予約 No.{no} {at}")
        if args[0] in ("seidoku", "mimitore") and no < 900:  # TikTok の表紙(大きい英文)つきの動画も作る(2026-12-16)
            code, out = run([VPY, "tiktok_cover.py", "make", args[0], str(no)])
            if code != 0:
                print(f"⚠ No.{no} の TikTok 表紙つき動画を作れませんでした(TikTok は元の動画の 2.5 秒目を表紙にします)\n" + out[-300:])

    # 3) commit + push
    if push:
        last = day + dt.timedelta(days=(b - a) // 3)
        msg = f"{acc['name']} No.{a}〜{b} を予約({day.month}/{day.day}〜{last.month}/{last.day})"
        run(["git", "add", "-A"])
        code, out = run(["git", "commit", "-m", msg + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"])
        run(["git", "pull", "--rebase", "-q"])
        code, out = run(["git", "push", "-q"])
        print("push 済み" if code == 0 else "■ push 失敗\n" + out[-300:])


if __name__ == "__main__":
    main()
