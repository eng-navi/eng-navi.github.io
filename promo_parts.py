"""Audible などの紹介の後半(共通):研究 → 耳のならし方 → ハイライトへの案内。2026-12-13

耳トレ No.901(listening_reel.py の promo / hl_scene)と同じ見た目を、差がつく・やさしい(seidoku_reel.build)でも使う。
listening_reel.py は読み込むと声や BGM の設定が変わるので、部品だけここに写した(耳トレの出力は変えない)。
色は sr.BLUE(そのアカウントの色)を使う。

台本(L["promo"] / Q["promo"])の形:
  {scenes: [{head, title, rows, say, rail, size?}], hl: {label, account, say, sub, l1?}}
"""
import math
import re

from PIL import Image, ImageDraw

import grammar_reel as gr
import seidoku_reel as sr

W = gr.W


def text_of(parts):
    out = ""
    for k, x in parts:
        if k == "gap": continue
        out += (x.rstrip(".?") + "、") if k != "ja" else x
    return out


def say_dur(parts):
    return sum(sr.dur(k, x) + 0.08 for k, x in parts)


def phrase_sub(base, t, text, total, y=1560, parts=None):
    """字幕:ひとこと(、。?まで)ずつ。*語* を含むひとことは青(listening_reel.phrase_sub と同じ)。
    parts(声の部品)を渡すと、部品ごとの本当の長さで時間を割る(字幕と声のずれを防ぐ・2026-12-20)。
    表示はカタカナの英語を英字に(sr.DISP:キューキューイングリッシュ → QQ English など)"""
    segs = []  # (ひとこと, 始まり, 終わり)
    if parts:
        acc = 0.0
        for k, x in parts:
            d = sr.dur(k, x) + 0.08
            if k == "gap": acc += d; continue
            txt = x if k == "ja" else x.rstrip(".?") + "、"
            ps = [p for p in re.split(r"(?<=[、。?])", txt) if p.strip()]
            n = sum(len(p.replace("*", "")) for p in ps) or 1
            a = acc + 0.08
            for p in ps:
                b = a + (d - 0.08) * len(p.replace("*", "")) / n
                segs.append((p, a, b)); a = b
            acc += d
    else:
        ps = [x for x in re.split(r"(?<=[、。?])", text) if x.strip()]
        n = sum(len(p.replace("*", "")) for p in ps); a = 0.08
        for p in ps:
            b = a + total * len(p.replace("*", "")) / n
            segs.append((p, a, b)); a = b
    cur, t0 = segs[-1][0], segs[-1][1]
    for p, a, b in segs:
        if t < b: cur, t0 = p, a; break
    for k_, v_ in sorted(sr.DISP.items(), key=lambda kv: -len(kv[0])):
        cur = cur.replace(k_, v_)
    f = gr.jp(46)
    plain = cur.replace("*", "").rstrip("、")
    words, lines, line = re.findall(r"[A-Za-z0-9'’]+[.,?!]?\s*|\s+|.", plain), [], ""
    for w_ in words:
        if f.getlength(line + w_) > 880 and line.strip():
            lines.append(line.strip()); line = w_.lstrip()
        else:
            line += w_
    lines.append(line.strip())
    em = "*" in cur
    lay = Image.new("RGBA", (W, 80 * len(lines) + 20), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for i, ln in enumerate(lines):
        g.text((W / 2 + 20, 40 + 80 * i), ln, font=f, fill=(sr.BLUE if em else sr.INK) + (255,), anchor="mm")
    sr.appear(base, lay, 0, y - 40, t, t0, dur=0.25, rise=10)


def pr_tag(base, x=960, y=60):
    f = gr.jp(30)
    w = gr.text_w(f, "PR") + 36
    g = ImageDraw.Draw(base)
    g.rounded_rectangle([x - w, y, x, y + 50], 12, fill=(255, 255, 255), outline=(150, 150, 155), width=2)
    g.text((x - w + 18, y + 7), "PR", font=f, fill=(90, 90, 95))


def headphones(g, cx, cy, s, col):
    g.arc([cx - s, cy - s, cx + s, cy + s], 200, 340, fill=col, width=int(s * 0.16))
    for sx in (-1, 1):
        g.rounded_rectangle([cx + sx * s * 0.95 - s * 0.22, cy - s * 0.05, cx + sx * s * 0.95 + s * 0.22, cy + s * 0.7], s * 0.12, fill=col)


def hl_cover(text=None):
    """ハイライトの丸の中の絵。既定=ヘッドホン+洋書(Audible)。text を渡すと星+その文字(QQ English など)。会社のロゴは使わない"""
    im = Image.new("RGB", (300, 300), sr.BLUE); g = ImageDraw.Draw(im)
    if not text:
        headphones(g, 150, 120, 80, (255, 255, 255))
        g.text((150, 235), "洋書", font=gr.jp(60), fill=(255, 255, 255), anchor="mm")
        return im
    pts = [(150 + r * math.cos(math.radians(-90 + 36 * i)), 105 + r * math.sin(math.radians(-90 + 36 * i)))
           for i, r in zip(range(10), [70, 30] * 5)]
    g.polygon(pts, fill=(255, 255, 255))
    g.text((150, 230), text, font=gr.jp(56 if len(text) <= 3 else 44), fill=(255, 255, 255), anchor="mm")
    return im


def proof_layer(items, width=760):
    """本人の画面の切り抜き(証拠)を縦に並べた白いカード。items=[(画像のパス, (左, 上, 右, 下))]。ユーザー名などは切り抜きの外に"""
    ims = []
    for path, box in items:
        im = Image.open(path).convert("RGB").crop(box)
        ims.append(im.resize((width - 60, int(im.height * (width - 60) / im.width))))
    h = sum(i.height for i in ims) + 30 * (len(ims) + 1)
    lay = Image.new("RGBA", (width, h), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.rounded_rectangle([0, 0, width - 1, h - 1], 26, fill=(255, 255, 255, 255), outline=(200, 205, 215, 255), width=3)
    y = 30
    for im in ims:
        lay.paste(im, (30, y)); y += im.height + 30
    return lay


def scenes(S, pm, start=4):
    """研究・耳のならし方の場面(解説の続き。画面に小さく PR)"""
    for k, sc in enumerate(pm["scenes"]):
        ptot = say_dur(sc["say"])

        def promo(bb, t, sc=sc, ptot=ptot):
            sr.headline(bb, t, *sc["head"])
            sr.text_card(bb, t, sc["rows"], y=650, title=sc.get("title", ""), size=sc.get("size", 40))
            if sc.get("proof"):  # 本人の画面(証拠)をカードの下に
                lay = sc["_proof"] = sc.get("_proof") or proof_layer(sc["proof"], sc.get("proof_w", 760))
                yy = 650 + 100 + int(sc.get("size", 40) * 1.7) * len(sc["rows"]) + 40
                sr.appear(bb, lay, W // 2 - lay.width // 2, yy, t, 0.6)
                if sc.get("proof_note"):
                    ImageDraw.Draw(bb).text((W // 2, yy + lay.height + 30), sc["proof_note"], font=gr.jp(26, bold=False), fill=(110, 110, 120), anchor="mm")
            pr_tag(bb)
            phrase_sub(bb, t, text_of(sc["say"]), ptot, parts=sc["say"])
        sr.scene(S, promo, sc["say"], (f"{start + k:02d}", sc.get("rail", "耳ならし")))


def hl_scene(S, hl):
    """最後:プロフィールの見本 → ハイライトに赤い丸 → 指でタップ"""
    t0 = gr.JA_TEMPO
    import promo_speak as ps  # 読み込むと JA_TEMPO が 1.6 になるので戻す
    gr.JA_TEMPO = t0
    tot = say_dur(hl["say"])
    if hl.get("cover_img"):  # 本物のハイライトのアイコン(中央を正方形に切って使う)
        ci = Image.open(hl["cover_img"]).convert("RGB"); m = min(ci.size)
        cov = ci.crop(((ci.width - m) // 2, (ci.height - m) // 2, (ci.width + m) // 2, (ci.height + m) // 2)).resize((300, 300))
    else:
        cov = hl_cover(hl.get("cover"))

    my = 800 if hl.get("deal") else 700  # 「今だけ」の札があるときは見本を少し下に

    def cta(bb, t):
        sr.headline(bb, t, hl.get("l1", "お得なリンクは、ハイライト"), f"*「{hl['label']}」*")  # 1行だと左右いっぱいになるので2行に
        lay, (hx, hy) = ps.profile_mock(None, max(0, min(1, (t - 0.6) / 0.6)), 0, label=hl["label"], cover_img=cov, account=hl["account"])
        sr.appear(bb, lay, W // 2 - 450, my, t, 0.1)
        if t > 1.3:
            g = ImageDraw.Draw(bb)
            ox, oy = W / 2 - 450 + hx, my + hy
            bob = 18 * math.sin((t - 1.3) * 8)
            fx, fy = ox + 125, oy + 20 + bob
            g.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=(255, 220, 190), outline=(60, 60, 60), width=5)
            g.rounded_rectangle([fx - 22, fy + 20, fx + 22, fy + 150], 20, fill=(255, 220, 190), outline=(60, 60, 60), width=5)
            if (t - 1.3) % 0.8 < 0.25:
                r = 60 + 200 * ((t - 1.3) % 0.8)
                g.ellipse([ox - r, oy - r, ox + r, oy + r], outline=(222, 60, 48), width=6)
        if hl.get("deal"): deal_badge(bb, t, *hl["deal"])
        pr_tag(bb)
        phrase_sub(bb, t, hl["sub"], tot, y=1660 if hl.get("deal") else 1560, parts=hl["say"])
    sr.scene(S, cta, hl["say"], ("→", "ハイライト"))


RED = (222, 48, 48)


def deal_badge(base, t, big, small, y=625, d=0.3):
    """「今だけ」の赤い札(見出しとプロフィールの見本のあいだ)。big=大きい一言、small=期限・条件(日付つき)"""
    fb, fs = gr.jp(54), gr.jp(28, bold=False)
    w = max(gr.text_w(fb, big), gr.text_w(fs, small)) + 100
    lay = Image.new("RGBA", (w, 150), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.rounded_rectangle([0, 0, w - 1, 149], 30, fill=RED + (255,))
    g.text((w / 2, 52), big, font=fb, fill=(255, 255, 255, 255), anchor="mm")
    g.text((w / 2, 117), small, font=fs, fill=(255, 235, 235, 255), anchor="mm")
    k = 1 + 0.04 * math.sin(max(0, t - d) * 6)  # 少しだけ脈打つ
    lay = lay.resize((int(w * k), int(150 * k)))
    sr.appear(base, lay, int(W / 2 - lay.width / 2), y - (lay.height - 150) // 2, t, d, rise=20)
