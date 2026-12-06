"""英語の勉強ログをストーリー用の縦長画像(1080×1920)にする。
Threads の記録(log_posts.json の1件)から作る。写真があれば背景にする。

  python3 story_log.py sample     # 見本2枚(文字だけ・写真つき)を out/story_log/ に
"""
import re
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).parent
F = ROOT / "fonts"
OUT = ROOT / "out" / "story_log"
W, H = 1080, 1920
SAFE = 120
HAND = F / "KleeOne-SemiBold.ttf"   # 手書き風(ノートの感じ)
SANS = F / "NotoSansJP.ttf"         # Klee One にない字の予備
NUM = F / "MPLUSRounded1c-ExtraBold.ttf"  # Day の数字(Kalam は 1 が l に見える)
GREEN, INK, GRAY = (69, 97, 63), (27, 33, 29), (120, 124, 118)
_cmap = {}


def has_all(path, text):
    """フォントにない字は .notdef(□)と同じ形になるので、それと比べて見分ける。"""
    if path not in _cmap:
        f = ImageFont.truetype(str(path), 40)
        _cmap[path] = (f, bytes(f.getmask("\uE000")), {})
    f, tofu, memo = _cmap[path]
    for c in text:
        if c.isspace():
            continue
        if c not in memo:
            memo[c] = bytes(f.getmask(c)) != tofu
        if not memo[c]:
            return False
    return True


def font_for(text, size):
    for p in (HAND, SANS):
        if has_all(p, text):
            return ImageFont.truetype(str(p), size)
    missing = [c for c in text if not has_all(SANS, c)]
    sys.exit(f"フォントにない字があります(□になる): {missing} / {text}")


EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍]")


def parse(text):
    """Threads の文 → (見出し, 項目のリスト, ひとこと)。"""
    head, items, note = "", [], ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        clean = EMOJI.sub("", line).strip()
        if not head and re.match(r"^(Day|Week)\s*\d+", clean, re.I):
            head = re.sub(r"^(Day|Week)\s*(\d+)", r"\1 \2", clean, flags=re.I)
        elif line.startswith("💭"):
            note = clean
        else:
            items.append(clean)
    return head, items, note


NO_START = set("ーっゃゅょッャュョ、。,.)」』〜!?:")


def wrap(text, font, width):
    """英数字のかたまり(Unit1〜3・8/10 など)は切らない。行頭に来てはいけない字は前と一緒に送る。"""
    tokens = re.findall(r"[A-Za-z0-9〜~\-/.%]+|.", text)
    lines, cur = [], ""
    for t in tokens:
        if font.getlength(cur + t) <= width or not cur:
            cur += t
        elif t[0] in NO_START and len(cur) > 1:
            lines.append(cur[:-1])
            cur = cur[-1] + t
        else:
            lines.append(cur)
            cur = t
    return lines + [cur] if cur else lines


def grid_bg():
    img = Image.new("RGB", (W, H), (247, 244, 236))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 54):
        d.line([(x, 0), (x, H)], fill=(232, 226, 212), width=2)
    for y in range(0, H, 54):
        d.line([(0, y), (W, y)], fill=(232, 226, 212), width=2)
    return img


def photo_bg(path):
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(2))
    return Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), 0.35)


def check_icon(d, x, y, size=46):
    d.rounded_rectangle([x, y, x + size, y + size], radius=10, fill=GREEN)
    d.line([(x + 11, y + 24), (x + 20, y + 33), (x + 36, y + 13)], fill="white", width=7, joint="curve")


def render(post, photo=None, out=None):
    head, items, note = parse(post["text"])
    day = datetime.strptime(post["time"][:10], "%Y-%m-%d")
    img = photo_bg(photo) if photo else grid_bg()
    d = ImageDraw.Draw(img)
    light = bool(photo)
    top_ink = "white" if light else INK
    # 札「英語の勉強ログ」と日付
    pill = font_for("英語の勉強ログ", 40)
    pw = pill.getlength("英語の勉強ログ") + 64
    d.rounded_rectangle([SAFE, 250, SAFE + pw, 322], radius=36, fill=GREEN)
    d.text((SAFE + 32, 286), "英語の勉強ログ", font=pill, fill="white", anchor="lm")
    wd = "月火水木金土日"[day.weekday()]
    d.text((W - SAFE, 286), f"{day.month}/{day.day}({wd})", font=font_for("0123456789/()月火水木金土日", 44),
           fill=(235, 235, 235) if light else GRAY, anchor="rm")
    d.text((SAFE - 6, 360), head or "Today", font=ImageFont.truetype(str(NUM), 130), fill=top_ink)
    # 白いカード:やったこと
    inner = W - 2 * SAFE - 2 * 48 - 70
    size = 58
    while True:
        f = font_for("".join(items) or "あ", size)
        blocks = [wrap(t, f, inner) for t in items]
        nf = font_for(note or "あ", size - 6)
        nlines = wrap(note, nf, W - 2 * SAFE - 2 * 44) if note else []
        lh, nlh = int(size * 1.55), int((size - 6) * 1.6)
        card_h = 96 + sum(len(b) for b in blocks) * lh + max(0, len(blocks) - 1) * 26
        note_h = (110 + len(nlines) * nlh) if note else 0
        if 600 + card_h + 50 + note_h < H - 300 or size <= 36:
            break
        size -= 2
    y0 = 600
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([SAFE - 30, y0, W - SAFE + 30, y0 + card_h], radius=36,
                         fill=(255, 253, 248, 240 if light else 255), outline=(227, 221, 208), width=2)
    if note:
        ny = y0 + card_h + 50
        cd.rounded_rectangle([SAFE - 30, ny, W - SAFE + 30, ny + note_h], radius=36, fill=(255, 241, 196, 245))
    img.paste(card, (0, 0), card)
    d = ImageDraw.Draw(img)
    y = y0 + 48
    for b in blocks:
        check_icon(d, SAFE + 18, y + (lh - 46) // 2 - 4)
        for line in b:
            d.text((SAFE + 18 + 70, y), line, font=f, fill=INK)
            y += lh
        y += 26
    if note:
        ny = y0 + card_h + 50
        d.text((SAFE + 14, ny + 34), "ひとこと", font=font_for("ひとこと", 34), fill=(150, 112, 20))
        yy = ny + 92
        for line in nlines:
            d.text((SAFE + 14, yy), line, font=nf, fill=INK)
            yy += nlh
    foot = "毎日の記録は ハイライト「勉強ログ」から"
    d.text((W // 2, H - 230), foot, font=font_for(foot, 36), fill=(235, 235, 235) if light else GRAY, anchor="mm")
    out = out or OUT / f"log_{post['time'][:10]}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


SAMPLE = {"time": "2026-12-08 21:00", "text": "Day12\n✅ 単語:〇〇(単語帳)Unit1〜3\n✅ 長文:〇〇 1題 8/10\n"
          "✅ デイトラ:Webサイト制作コース Day5\n💭 Unit3の動詞がまだ覚えられない。明日もう一回\n#英語の勉強ログ"}

if __name__ == "__main__":
    if sys.argv[1:2] == ["sample"]:
        print(render(SAMPLE, out=OUT / "sample_text.png"))
        print(render(SAMPLE, photo=ROOT / "assets/toeic_photos/notebook_desk.jpg", out=OUT / "sample_photo.png"))
