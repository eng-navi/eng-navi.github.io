"""参考動画の URL から、話している中身を文字にして reference/videos/ に保存する(動画本体は残さない)。

    .venv-tts/bin/python ref_video.py <URL>

- YouTube に字幕があれば字幕だけ取る(一番軽い)
- なければ音声だけ取り、faster-whisper(Mac の中・無料)で文字にして、音声は消す
- 保存:reference/videos/<id>.txt(1行目にタイトル・チャンネル・URL)。reference/ は公開しない
- 一度文字にした動画は保存済みのものを使う(トークン・時間の節約)
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "reference" / "videos"
YTDLP = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings"]


def info(url):
    j = json.loads(subprocess.run(YTDLP + ["-J", "--skip-download", url], capture_output=True, text=True, check=True).stdout)
    return j


def vtt_to_text(p):
    lines, prev = [], None
    for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "-->" in ln or not ln.strip() or ln.startswith(("WEBVTT", "Kind:", "Language:")) or ln.strip().isdigit():
            continue
        t = re.sub(r"<[^>]+>", "", ln).strip()
        if t and t != prev:
            lines.append(t)
            prev = t
    return "\n".join(lines)


def subs(url, tmp):
    for auto in ([], ["--write-auto-subs"]):
        subprocess.run(YTDLP + ["--skip-download", "--write-subs", *auto, "--sub-langs", "ja,ja-orig,en,en-orig",
                                "--sub-format", "vtt", "-o", f"{tmp}/s.%(ext)s", url], capture_output=True)
        fs = sorted(Path(tmp).glob("s*.vtt"), key=lambda f: ("ja" not in f.name, f.name))
        if fs:
            return vtt_to_text(fs[0]), ("字幕" if not auto else "自動字幕") + f"({fs[0].suffixes[0][1:]})"
    return None, None


def whisper(url, tmp):
    subprocess.run(YTDLP + ["-f", "bestaudio/best", "-x", "--audio-format", "m4a", "-o", f"{tmp}/a.%(ext)s", url], check=True)
    a = next(Path(tmp).glob("a.*"))
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(a), vad_filter=True)
    return "\n".join(s.text.strip() for s in segs), "Whisper(音声から)"


def main(url):
    OUT.mkdir(parents=True, exist_ok=True)
    j = info(url)
    dst = OUT / f"{j.get('extractor_key', 'v').lower()}_{j['id']}.txt"
    if dst.exists():
        print(dst); return
    with tempfile.TemporaryDirectory() as tmp:
        text, how = subs(url, tmp) if "youtube" in j.get("extractor_key", "").lower() else (None, None)
        if not text:
            text, how = whisper(url, tmp)
    head = f"# {j.get('title')}\n# {j.get('channel') or j.get('uploader')} / {j.get('duration_string')} / {how}\n# {url}\n"
    desc = (j.get("description") or "").strip()
    dst.write_text(head + "\n## 説明欄\n" + desc + "\n\n## 中身\n" + text + "\n", encoding="utf-8")
    print(dst, f"{len(text)}字", how)


if __name__ == "__main__":
    main(sys.argv[1])
