"""リスニング専門アカウント(テスト):差がつく英文読解の見た目で、TOEIC Part 2(応答問題)。

    python3 listening_reel.py 1     # → out/listening/listening_001.mp4

流れ:問いかけ(日本語)→ 音声だけ(問いかけ+(A)(B)(C)。字幕なし・読み上げ中の目印・ゲージ)→ 正解 → ポイント → ワナ → 「スクリプトと和訳はコメント欄に」
解説は「日本語の声 → 英語の部分はネイティブの声 → 日本語の声」と切りかえる(英語がカタカナ読みにならないように)。
英文はすべてオリジナル(本は Part ごとの出題パターンの参考だけ)。
"""
import math
import subprocess
import sys
import types
from pathlib import Path

from PIL import Image, ImageDraw

import seidoku_reel as sr
import grammar_reel as gr

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "listening"
W = gr.W
BLUE, INK, GRAY, LIGHT = sr.BLUE, sr.INK, sr.GRAY, (232, 239, 255)

# 話者(国・男女を回す)。m = Liam(US)、uk_f = Alice(UK)
gr.VOICE.update({"uk_f": "Xb7hH8MSUJpSbSDYk0k2", "uk_m": "onwK4e9ZLuTAKqWW03F9", "au_m": "IKne3meq5aSn9XLyUdCD",
                 "us_f2": "XrExE9yKIg1WjnnlVkGX", "us_m2": "bIHbv24MWmeRgasZH58o"})  # Matilda / Will(米)
gr.SPEED.update({"uk_f": 0.95, "uk_m": 0.95, "au_m": 0.95, "us_f2": 0.95, "us_m2": 0.95})
gr.MODEL.update({k: "eleven_multilingual_v2" for k in ("uk_f", "uk_m", "au_m", "us_f2", "us_m2")})
gr.SPEAK_Y, gr.GAUGE_SCENE = sr.PILL_Y, 1
gr.DUCK_EN = True  # 英語の音声のあいだは BGM を下げる(リスニングに集中できるように)

FLAG = {"m": "🇺🇸", "f": "🇺🇸", "uk_f": "🇬🇧", "uk_m": "🇬🇧"}

QS = {
    1: dict(
        part="TOEIC Part 2|応答問題",
        q=("m", "Why hasn't the new printer been installed yet?"),
        opts=[("It prints in color.", "カラーで印刷できます。"),
              ("The technician is coming this afternoon.", "技術者が今日の午後に来ます。"),
              ("Yes, I installed the app.", "はい、アプリを入れました。")],
        ans=1, ov="uk_f",
        q_ja_rows=["新しいプリンターは、", "なぜまだ設置されていないのですか。"],
        ja_say="技術者が、今日の午後に来ます。",
        point=[("ja", "質問は、"), ("m", "Why"), ("ja", "。でも正解は、理由の言葉を使わずに、"),
               ("uk_f", "The technician is coming this afternoon."), ("ja", "と、*事情だけ*を伝えています。")],
        point_head=("Why の答えに", "*Because がない*"),
        trap=[("ja", "まず、エーの選択肢。"), ("m", "printer"), ("ja", "と、"), ("m", "prints"), ("ja", "の、*似た音*のひっかけ。シーは、"),
              ("m", "Why"), ("ja", "の質問に、"), ("m", "Yes"), ("ja", "で答えているので、*ばつ*。")],
        trap_head=("(A)(C) は", "*ひっかけ*"),
        # 応用問題:同じ発想(疑問詞に、その答えの言葉で答えない)・場面と話者を変える。答えはコメント欄
        app=dict(q=("au_m", "When will the shipment from Osaka arrive?"), ov="f",
                 opts=["It was shipped by air.", "The supplier hasn't confirmed yet.", "Yes, it arrived safely."], ans=1),
    ),
}

QS.update({
    2: dict(type="dialog", color="green", part="英検リスニング|会話の行間を読む",
            intro="会話を聞いて、男性が言いたいことを、えらんでね。",
            dialog=[("uk_f", "女性", "I was planning to go hiking this weekend, but look at this forecast."),
                    ("m", "男性", "Well, the new art museum downtown just opened.")],
            qv="us_f2", question="What does the man imply?",
            opts=["They should go hiking anyway.", "The forecast is often wrong.", "They could visit the museum instead.", "The museum is closed this weekend."],
            ans=2, ans_say="美術館に行けばいい、と、代わりの案を出しています。",
            point_head=("言いたいことは", "*行間* にある"), point_line=1,
            point=[("ja", "男性は、ハイキングをやめよう、とは言っていません。でも、"), ("m", "the new art museum just opened"),
                   ("ja", "と、*代わりの行き先*を出しています。天気が悪いなら、美術館へ、という*行間*を読みます。")],
            trap_head=("会話の単語を使った", "*選択肢はワナ*"),
            trap=[("ja", "ディーは、会話に出てきた"), ("m", "museum"), ("ja", "をそのまま使ったワナ。閉まっているとは言っていません。"),
                  ("ja", "聞こえた単語が入っている選択肢ほど、*疑ってかかる*。")],
            app=dict(dialog=[("us_m2", "男性", "Do you want to try the new sushi place tonight?"), ("uk_f", "女性", "I had sushi for lunch.")],
                     qv="au_m", question="What does the woman imply?",
                     opts=["She wants to eat something else.", "She loves sushi.", "She already ate dinner.", "The restaurant is new."], ans=0)),
    3: dict(type="dialog", color="orange", part="TOEIC Part 3|3人の会話",
            intro="3人の会話を聞いて、答えてね。",
            dialog=[("uk_f", "女性", "Ken, Tom, the client now wants the brochure by Thursday instead of Friday."),
                    ("m", "Ken", "That's a day earlier. The photos haven't been edited yet."),
                    ("uk_m", "Tom", "I can edit them this afternoon if someone covers my phone calls.")],
            qv="us_f2", question="What does Tom offer to do?",
            opts=["Call the client", "Edit some photos", "Print the brochure", "Change the deadline"],
            ans=1, ans_say="写真を編集する、と申し出ています。",
            point_head=("申し出は", "*I can 〜* を聞く"), point_line=2,
            point=[("ja", "設問に名前があるので、*3人目*の、トムの発言に集中。トムは、"), ("uk_m", "I can edit them this afternoon"),
                   ("ja", "と言っています。*アイ・キャン*は、*申し出*の合図です。")],
            trap_head=("聞こえた単語の", "*ワナ*"),
            trap=[("ja", "エーは、トムの"), ("uk_m", "phone calls"), ("ja", "につられたワナ。ディーの締め切りを変えたのは、*クライアント*です。")],
            app=dict(dialog=[("au_m", "男性", "The printer on the third floor is jammed again."), ("f", "女性", "I'll call the repair company right away.")],
                     qv="uk_m", question="What will the woman most likely do next?",
                     opts=["Contact a repair service", "Go to the third floor", "Buy a new printer", "Print a report"], ans=0)),
    4: dict(part="TOEIC Part 2|申し出への応答", color="blue",
            q=("uk_m", "Would you like me to send you the meeting notes?"),
            opts=[("The meeting room is on the second floor.", "会議室は2階です。"),
                  ("Yes, that would be helpful.", "はい、助かります。"),
                  ("I sent it yesterday.", "昨日送りました。")],
            ans=1, ov="f",
            q_ja_rows=["会議のメモを、", "お送りしましょうか。"],
            ja_say="はい、助かります。",
            point=[("ja", "質問の"), ("uk_m", "Would you like me to"), ("ja", "は、*申し出*。だから、"),
                   ("f", "Yes, that would be helpful."), ("ja", "と、*受け入れる*答えが自然です。")],
            point_head=("Would you like me to は", "*申し出*"),
            trap=[("ja", "まず、エーの選択肢。"), ("uk_m", "meeting"), ("ja", "と同じ単語を使った*ワナ*。シーは、"), ("uk_m", "send"),
                  ("ja", "と、"), ("f", "sent"), ("ja", "の、*似た音*のワナ。")],
            trap_head=("(A)(C) は", "*ひっかけ*"),
            app=dict(q=("f", "Should we take a taxi or the train to the airport?"), ov="au_m",
                     opts=["The flight leaves at noon.", "The train is faster at this hour.", "Yes, I'll take it."], ans=1)),
})

QS.update({
    5: dict(type="dialog", color="green", part="英検リスニング|行動を聞く問題",
            intro="会話を聞いて、男性がもらうものを、えらんでね。",
            dialog=[("au_m", "男性", "Hi, I bought this jacket last week, but the zipper is already broken."),
                    ("uk_f", "店員", "I'm sorry. We can repair it by Friday, or give you a full refund."),
                    ("au_m", "男性", "I'm leaving for Canada on Wednesday, so I can't wait that long."),
                    ("uk_f", "店員", "I understand. Then I'll process the refund now.")],
            qv="us_f2", question="What will the man most likely get?",
            opts=["A repaired jacket on Friday", "His money back", "A new jacket in a different color", "A discount on his next purchase"],
            ans=1, ans_say="お金を返してもらう、です。",
            point_head=("2択を出されたら", "*どっちを選んだか*"), point_line=2,
            point=[("ja", "店員は、修理か返金か、の*2択*を出しています。男性は、"), ("au_m", "I can't wait that long"),
                   ("ja", "と、*待てない*。だから返金。選択肢では、返金を、"), ("us_f2", "his money back"), ("ja", "と*言いかえて*います。")],
            trap_head=("出てきた予定の", "*ワナ*"),
            trap=[("ja", "エーは、会話に出てきた"), ("uk_f", "Friday"), ("ja", "を使ったワナ。男性は、金曜までは*待てない*と言っています。")],
            app=dict(dialog=[("f", "女性", "Do you want to see the movie tonight or tomorrow?"),
                             ("uk_m", "男性", "I have an early meeting tomorrow, so tonight works better.")],
                     qv="au_m", question="What does the man suggest?",
                     opts=["Watching the movie tonight", "Skipping the meeting", "Going to the movie tomorrow", "Meeting early in the morning"], ans=0)),
    6: dict(type="dialog", color="orange", part="TOEIC Part 4|アナウンス",
            intro="アナウンスを聞いて、目的を、えらんでね。",
            dialog=[("uk_m", "話し手", "Attention, shoppers. Our store will close one hour early today because of the holiday."),
                    ("uk_m", "話し手", "The pharmacy counter, however, will stay open until nine p.m. as usual.")],
            qv="us_f2", question="What is the purpose of the announcement?",
            opts=["To introduce a new pharmacy", "To announce a change in closing time", "To advertise a holiday sale", "To ask shoppers to leave now"],
            ans=1, ans_say="閉店時間の変更を知らせるため、です。",
            point_head=("目的は", "*最初の1文*"), point_line=0,
            point=[("ja", "アナウンスの目的は、だいたい*最初*に言います。"), ("uk_m", "Our store will close one hour early today"),
                   ("ja", "。1時間早く閉まる、つまり、*閉店時間の変更*です。")],
            trap_head=("however のあとは", "*例外*"),
            trap=[("ja", "エーの薬局は、"), ("uk_m", "however"), ("ja", "のあとの*例外*の話。シーは、"), ("uk_m", "holiday"),
                  ("ja", "の単語につられたワナです。セールとは言っていません。")],
            app=dict(dialog=[("f", "話し手", "Good morning, everyone. Before we start today's tour, please turn off your phones."),
                             ("f", "話し手", "Photos are not allowed inside the gallery.")],
                     qv="au_m", question="Who most likely is the speaker?",
                     opts=["A tour guide", "A photographer", "A phone salesperson", "A museum visitor"], ans=0)),
    7: dict(part="TOEIC Part 2|Who の質問", color="blue",
            q=("f", "Who's in charge of ordering office supplies?"),
            opts=[("On the second shelf.", "2番目の棚です。"),
                  ("Maria handles that now.", "今はマリアが担当しています。"),
                  ("Yes, I ordered them.", "はい、私が注文しました。")],
            ans=1, ov="uk_m",
            q_ja_rows=["事務用品の注文は、", "だれの担当ですか。"],
            ja_say="今は、マリアが担当しています。",
            point=[("ja", "質問は、"), ("f", "Who"), ("ja", "。だれ、と聞かれたら、*人*で答えます。"),
                   ("uk_m", "Maria handles that now."), ("ja", "と、*名前*で答えている、ビーが正解。")],
            point_head=("Who には", "*人* で答える"),
            trap=[("ja", "まず、エーの選択肢は、*場所*の答え。ウェアの質問なら合います。シーは、"), ("f", "Who"),
                  ("ja", "の質問に、"), ("uk_m", "Yes"), ("ja", "で答えているので、ばつ。")],
            trap_head=("(A)(C) は", "*ひっかけ*"),
            app=dict(q=("m", "Where should I put these boxes?"), ov="uk_f",
                     opts=["Just leave them by the door.", "About ten boxes.", "Tomorrow morning."], ans=0)),
})

QS.update({
    8: dict(type="dialog", color="green", part="英検リスニング|依頼の気持ちを読む",
            intro="会話を聞いて、女性が男性に頼んでいることを、えらんでね。",
            dialog=[("f", "女性", "Are you still working, Tom? I thought you had a doctor's appointment."),
                    ("uk_m", "男性", "I do, at four. But I haven't finished this report yet."),
                    ("f", "女性", "I can finish it for you. Your health comes first.")],
            qv="au_m", question="What does the woman want the man to do?",
            opts=["Finish the report quickly", "Go to his appointment", "Call the doctor", "Work until four"],
            ans=1, ans_say="病院の予約に行ってほしい、です。",
            point_head=("依頼は Please がなくても", "*気持ち* で読む"), point_line=2,
            point=[("ja", "女性は、行って、とは言っていません。でも、"), ("f", "I can finish it for you."),
                   ("ja", "と、*仕事を代わる*と言っています。つまり、*予約に行ってほしい*、という気持ちです。")],
            trap_head=("出てきた言葉の", "*ワナ*"),
            trap=[("ja", "エーは、会話に出てきた"), ("uk_m", "report"), ("ja", "という単語を使ったワナ。ディーの4時は、*予約の時間*です。")],
            app=dict(dialog=[("au_m", "男性", "You look tired. Did you sleep last night?"), ("uk_f", "女性", "Not really. But I have a test this afternoon."),
                             ("au_m", "男性", "There's still an hour. The sofa in the break room is free.")],
                     qv="us_f2", question="What does the man suggest the woman do?",
                     opts=["Study for the test", "Take a short rest", "Buy a new sofa", "Leave work early"], ans=1)),
    9: dict(type="dialog", color="orange", part="TOEIC Part 3|発言の意図",
            intro="会話を聞いて、女性の発言の意図を、えらんでね。",
            dialog=[("m", "男性", "The new copier on the second floor keeps jamming."),
                    ("uk_f", "女性", "Did you try the one in the lobby?"),
                    ("m", "男性", "Good idea. I'll print the handouts there.")],
            qv="us_f2", question='Why does the woman say, "Did you try the one in the lobby?"',
            opts=["To ask for a repair", "To suggest another machine", "To report a delay", "To invite him to lunch"],
            ans=1, ans_say="別の機械を使うことを、すすめるためです。",
            point_head=("意図問題は", "*前後の発言* を見る"), point_line=1,
            point=[("ja", "直前は、コピー機が*紙づまり*。女性の"), ("uk_f", "Did you try the one in the lobby?"),
                   ("ja", "は、質問の形だけど、*ロビーのを使ったら*、という提案です。男性も"), ("m", "Good idea"), ("ja", "と返しています。")],
            trap_head=("修理を頼む?", "*言っていない*"),
            trap=[("ja", "エーの、修理を頼む、は、紙づまりの話から想像した*ワナ*。だれも、修理を頼んでいません。")],
            app=dict(dialog=[("uk_m", "男性", "The client meeting is at three, and I still need the price list."),
                             ("f", "女性", "Isn't it on the shared drive?")],
                     qv="au_m", question='What does the woman imply when she says, "Isn\'t it on the shared drive?"',
                     opts=["The list may already be available.", "The meeting has been canceled.", "The drive is broken.", "She will call the client."], ans=0)),
    10: dict(part="TOEIC Part 2|When の質問", color="blue",
            q=("au_m", "When does the training session start?"),
            opts=[("In the main conference room.", "大会議室です。"),
                  ("Right after lunch.", "昼食のすぐあとです。"),
                  ("Yes, it was very useful.", "はい、とても役に立ちました。")],
            ans=1, ov="uk_f",
            q_ja_rows=["研修は、", "いつ始まりますか。"],
            ja_say="昼食のすぐあとです。",
            point=[("ja", "質問は、"), ("au_m", "When"), ("ja", "。いつ、と聞かれたら、*時*で答えます。"),
                   ("uk_f", "Right after lunch."), ("ja", "は、時計の時刻ではないけれど、*いつか*を表しています。")],
            point_head=("When には", "*時* で答える"),
            trap=[("ja", "まず、エーの選択肢は、*場所*の答え。シーは、"), ("au_m", "When"), ("ja", "の質問に、"), ("uk_f", "Yes"),
                  ("ja", "で答えていて、しかも*過去*の話なので、ばつ。")],
            trap_head=("(A)(C) は", "*ひっかけ*"),
            app=dict(q=("f", "Who will lead the workshop tomorrow?"), ov="uk_m",
                     opts=["At nine o'clock.", "Someone from the sales team.", "It was canceled last week."], ans=1)),
})


def text_of(parts):
    """字幕用:日本語はそのまま、英語は英字で。英語はひとことずつ区切って出す(長いと切れるため)"""
    out = ""
    for k, x in parts:
        if k == "gap": continue
        out += (x.rstrip(".?") + "、") if k != "ja" else x.replace("エー", "(A) ").replace("ビー", "(B) ").replace("シー", "(C) ")
    return out


def phrase_sub(base, t, text, total, y=1560):
    """字幕:ひとこと(、。?まで)ずつ、そのひとことだけを出す(英語が長くても切れないよう2行まで折り返す)。*語* は青"""
    import re
    ps = [x for x in re.split(r"(?<=[、。?])", text) if x.strip()]
    n = sum(len(p.replace("*", "")) for p in ps); acc, cur, t0 = 0.08, ps[-1], 0
    for p in ps:
        if t < acc + total * len(p.replace("*", "")) / n: cur, t0 = p, acc; break
        acc += total * len(p.replace("*", "")) / n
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
        g.text((W / 2 + 20, 40 + 80 * i), ln, font=f, fill=(BLUE if em else INK) + (255,), anchor="mm")
    sr.appear(base, lay, 0, y - 40, t, t0, dur=0.25, rise=10)


def say_dur(parts):
    return sum(sr.dur(k, x) + 0.08 for k, x in parts)


def headphones(g, cx, cy, s, col):
    g.arc([cx - s, cy - s, cx + s, cy + s], 200, 340, fill=col, width=int(s * 0.16))
    for sx in (-1, 1):
        g.rounded_rectangle([cx + sx * s * 0.95 - s * 0.22, cy - s * 0.05, cx + sx * s * 0.95 + s * 0.22, cy + s * 0.7], s * 0.12, fill=col)


def listen_card(base, t, chips_on, y=640, d=0.1):
    """音声だけで解く画面:ヘッドホン+(A)(B)(C)のチップ(読まれているものが光る)"""
    lay, g = sr._card(sr.CARD_W, 560, None)
    headphones(g, sr.CARD_W / 2 + 20, 190, 90, BLUE + (255,))
    g.text((sr.CARD_W / 2 + 20, 330), "音声だけで、解いてみよう", font=gr.jp(44), fill=INK + (255,), anchor="mm")
    for i, L in enumerate("ABC"):
        cx = sr.CARD_W / 2 + 20 + (i - 1) * 250
        on = chips_on[i]
        g.rounded_rectangle([cx - 100, 410, cx + 100, 510], 50, fill=(BLUE if on else (244, 244, 247)) + (255,),
                            outline=(BLUE if on else (225, 225, 230)) + (255,), width=3)
        g.text((cx, 460), f"({L})", font=gr.serif(54, 700), fill=((255, 255, 255) if on else (170, 170, 175)) + (255,), anchor="mm")
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)


def script_card(base, t, Q, y=620, d=0.1, show_ans=True, hl=None):
    """スクリプト:問いかけ+(A)(B)(C)。正解は青、ほかは灰色"""
    fq, fo = gr.serif(46, 700), gr.serif(42, 600)
    qlines = sr._wrap(Q["q"][1], 28) if hasattr(sr, "_wrap") else [Q["q"][1]]
    import textwrap
    qlines = textwrap.wrap(Q["q"][1], 30)
    olines = [textwrap.wrap(f"({'ABC'[i]}) {o}", 32) for i, (o, _) in enumerate(Q["opts"])]
    h = 110 + 66 * len(qlines) + 40 + sum(30 + 60 * len(o) for o in olines) + 20
    lay, g = sr._card(sr.CARD_W, h, "スクリプト")
    yy = 100
    for ln in qlines:
        g.text((64, yy), ln, font=fq, fill=INK + (255,)); yy += 66
    yy += 30
    for i, ls in enumerate(olines):
        ok = show_ans and i == Q["ans"]
        bh = 20 + 60 * len(ls)
        g.rounded_rectangle([50, yy, sr.CARD_W - 10, yy + bh], 16, fill=(LIGHT if ok else sr.CH_BG) + (255,),
                            outline=(BLUE if ok else sr.CH_LINE) + (255,), width=3 if ok else 2)
        for j, ln in enumerate(ls):
            col = BLUE if ok else ((150, 150, 155) if show_ans else INK)
            g.text((76, yy + 12 + 60 * j), ln, font=fo, fill=col + (255,))
        yy += bh + 14
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)
    return y + h + 40


def pr_tag(base, x=960, y=60):
    """右上の小さな PR(紹介の場面だけ)"""
    f = gr.jp(30)
    w = gr.text_w(f, "PR") + 36
    g = ImageDraw.Draw(base)
    g.rounded_rectangle([x - w, y, x, y + 50], 12, fill=(255, 255, 255), outline=(150, 150, 155), width=2)
    g.text((x - w + 18, y + 7), "PR", font=f, fill=(90, 90, 95))


def hl_cover():
    """ハイライトの丸の中の絵(ヘッドホン+洋書)。会社のロゴは使わない"""
    im = Image.new("RGB", (300, 300), BLUE); g = ImageDraw.Draw(im)
    headphones(g, 150, 120, 80, (255, 255, 255))
    g.text((150, 235), "洋書", font=gr.jp(60), fill=(255, 255, 255), anchor="mm")
    return im


def hl_scene(S, hl):
    """最後:プロフィールの見本 → ハイライトに赤い丸 → 指でタップ(promo_book と同じ見本の絵)"""
    t0 = gr.JA_TEMPO
    import promo_speak as ps  # 読み込むと JA_TEMPO が 1.6 になるので戻す
    gr.JA_TEMPO = t0
    tot = say_dur(hl["say"])
    cov = hl_cover()

    def cta(bb, t):
        sr.headline(bb, t, hl.get("l1", "お得なリンクは"), f"*ハイライト「{hl['label']}」*")
        lay, (hx, hy) = ps.profile_mock(None, max(0, min(1, (t - 0.6) / 0.6)), 0, label=hl["label"], cover_img=cov, account=hl["account"])
        sr.appear(bb, lay, W // 2 - 450, 700, t, 0.1)
        if t > 1.3:
            g = ImageDraw.Draw(bb)
            ox, oy = W / 2 - 450 + hx, 700 + hy
            bob = 18 * math.sin((t - 1.3) * 8)
            fx, fy = ox + 125, oy + 20 + bob
            g.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=(255, 220, 190), outline=(60, 60, 60), width=5)
            g.rounded_rectangle([fx - 22, fy + 20, fx + 22, fy + 150], 20, fill=(255, 220, 190), outline=(60, 60, 60), width=5)
            if (t - 1.3) % 0.8 < 0.25:
                r = 60 + 200 * ((t - 1.3) % 0.8)
                g.ellipse([ox - r, oy - r, ox + r, oy + r], outline=(222, 60, 48), width=6)
        pr_tag(bb)
        phrase_sub(bb, t, hl["sub"], tot)
    sr.scene(S, cta, hl["say"], ("→", "ハイライト"))


def build(L):
    Q = QS[L["no"]]
    if Q.get("type") == "dialog":
        return build_dialog(Q)
    set_color(Q.get("color", "blue"))
    S = []
    sr.scene(S, lambda bb, t: (sr.hook(bb, t, "1回で、", "聞き取れる?")), [], default=gr.HOOK)
    # 1:問いかけ(日本語)→ 音声だけ
    qk, qtext = Q["q"]
    ov = Q["ov"]
    parts1 = [("ja", "この英語、1回で聞き取れる?いちばん自然な応答を、選んでね。"), ("gap", "0.4"), (qk, qtext), ("gap", "0.6")]
    marks = []
    for i, (o, _) in enumerate(Q["opts"]):
        marks.append(0.08 + say_dur(parts1))
        parts1 += [(ov, f"{'ABC'[i]}. {o}"), ("gap", "0.5")]
    parts1 += [("ja", "どれが正解?解くなら、ここで止めてね。")]

    def listen(bb, t):
        sr.headline(bb, t, Q["part"], "*聞き取れる?*")
        listen_card(bb, t, [marks[i] <= t < (marks[i + 1] if i < 2 else marks[2] + sr.dur(ov, Q["opts"][2][0]) + 0.6) for i in range(3)])
        sr.subtitle(bb, t, "この英語、1回で聞き取れる?いちばん自然な応答を、選んでね。", sr.dur("ja", parts1[0][1]))
    sr.scene(S, listen, parts1, ("00", "音声"))
    # 2:正解
    a = Q["opts"][Q["ans"]][0]
    p2 = [("ja", f"正解は、{'エービーシー'[Q['ans'] * 2:Q['ans'] * 2 + 2] if False else ['エー', 'ビー', 'シー'][Q['ans']]}。"), (ov, a), ("ja", Q["ja_say"])]

    def answer(bb, t):
        sr.headline(bb, t, "正解は", f"*({'ABC'[Q['ans']]})*")
        y = script_card(bb, t, Q)
        sr.text_card(bb, t, Q["q_ja_rows"] + [f"*({'ABC'[Q['ans']]}) {Q['opts'][Q['ans']][1]}*"], y=y - 20, size=36)
    sr.scene(S, answer, p2, ("01", "正解"))
    # 3:ポイント(日本語 ⇄ 英語の声を切りかえ)
    for no, (l1, l2), parts in [("02", Q["point_head"], Q["point"]), ("03", Q["trap_head"], Q["trap"])]:
        tot = say_dur(parts)

        def content(bb, t, l1=l1, l2=l2, parts=parts, tot=tot):
            sr.headline(bb, t, l1, l2)
            script_card(bb, t, Q, y=650)
            phrase_sub(bb, t, text_of(parts), tot)
        sr.scene(S, content, parts, (no, "ポイント" if no == "02" else "ワナ"))

    # 紹介(Audible など・解説の続き。2026-12-13):Q["promo"] = {scenes:[{head, title, rows, say, rail}], end_say, end_sub, hl:{label, account, say, sub}}
    pm = Q.get("promo")
    if pm:
        for k, sc in enumerate(pm["scenes"]):
            ptot = say_dur(sc["say"])

            def promo(bb, t, sc=sc, ptot=ptot):
                sr.headline(bb, t, *sc["head"])
                sr.text_card(bb, t, sc["rows"], y=650, title=sc.get("title", ""), size=sc.get("size", 40))
                pr_tag(bb)
                phrase_sub(bb, t, text_of(sc["say"]), ptot)
            sr.scene(S, promo, sc["say"], (f"{4 + k:02d}", sc.get("rail", "耳ならし")))

    # 最後に応用問題:音声だけ(本編と国・男女を変える)→「どれ?答えと解説はコメント欄」
    ap = Q["app"]
    pa = [("ja", "最後に*応用問題*。同じ発想で、聞き取れるかな?"), ("gap", "0.4"), ap["q"], ("gap", "0.6")]
    am = []
    for i, o in enumerate(ap["opts"]):
        am.append(0.08 + say_dur(pa))
        pa += [(ap["ov"], f"{'ABC'[i]}. {o}"), ("gap", "0.5")]
    end_t = am[2] + sr.dur(ap["ov"], f"C. {ap['opts'][2]}") + 0.6
    end_say, end_sub = "エー、ビー、シー、どれ?答えと解説は、コメント欄にあるよ。", "(A)、(B)、(C)、どれ?*答えと解説は、コメント欄にあるよ。*"
    if pm and pm.get("end_say"):
        end_say, end_sub = pm["end_say"], pm["end_sub"]
    pa += [("ja", end_say)]

    def app(bb, t):
        sr.headline(bb, t, "同じ発想で、", "*聞き取れる?*")
        listen_card(bb, t, [am[i] <= t < (am[i + 1] if i < 2 else end_t) for i in range(3)])
        if t >= end_t: sr.cta(bb, t, d=end_t + 0.2, y=1300)
        if t < am[0]:
            phrase_sub(bb, t, "最後に*応用問題*。同じ発想で、聞き取れるかな?", sr.dur("ja", pa[0][1]))
        elif t >= end_t:
            phrase_sub(bb, t - end_t, end_sub, sr.dur("ja", pa[-1][1]))
        if pm: pr_tag(bb)
    sr.scene(S, app, pa, ("Q", "応用問題"))
    if pm and pm.get("hl"):
        import promo_parts as pp  # 最後の場面は全アカウント共通(「今だけ」の札つき・2026-12-13)
        pp.hl_scene(S, pm["hl"])
    return "seidoku", S


# ---------- 会話型(英検・TOEIC Part 3/4)。2026-11-29 ----------
# ---------- 12/2 分(No.11 緑・12 オレンジ・13 青) ----------
QS.update({
    11: dict(type="dialog", color="green", part="英検リスニング|次の行動を聞く問題",
             intro="会話を聞いて、女性がこのあとすることを、えらんでね。",
             dialog=[("uk_f", "女性", "Dad, can you drive me to the station? My bike has a flat tire."),
                     ("au_m", "男性", "Sorry, I'm waiting for a delivery until noon. How about taking the bus?"),
                     ("uk_f", "女性", "The bus is too slow. I'll ask Mom when she gets back from the store.")],
             qv="us_m2", question="What will the woman probably do?",
             opts=["Fix her bike", "Take the bus", "Ask her mother for a ride", "Wait for a delivery"], ans=2,
             ans_say="お母さんに、送ってもらうよう頼む、です。",
             point_head=("次の行動は", "*最後の発言* に"), point_line=2,
             point=[("ja", "このあとすることは、*最後の発言*に出てきます。"), ("uk_f", "I'll ask Mom when she gets back."), ("ja", "お母さんが帰ってきたら、*頼んでみる*、と言っています。")],
             trap_head=("すすめられた", "*バス* はワナ"),
             trap=[("ja", "ビーのバスは、お父さんが*すすめた*だけ。女性は、"), ("uk_f", "The bus is too slow."), ("ja", "と、*断って*います。")],
             app=dict(dialog=[("m", "男性", "I left my umbrella at the office, and it's going to rain this evening."),
                              ("us_f2", "女性", "You can borrow mine. I'm staying home tonight anyway.")],
                      qv="uk_m", question="What will the man probably do?",
                      opts=["Go back to the office", "Buy a new umbrella", "Use the woman's umbrella", "Stay home tonight"], ans=2)),
    12: dict(type="dialog", color="orange", part="TOEIC Part 3|場所を聞く問題",
             intro="ふたりの話を聞いて、どこにいるかを、えらんでね。",
             dialog=[("us_m2", "男性", "Hi, I'd like to return these shoes. They're a size too small."),
                     ("f", "女性", "I'm sorry about that. Would you like to exchange them for a larger pair?"),
                     ("us_m2", "男性", "Yes, please. And could you check if you have them in black?")],
             qv="uk_f", question="Where most likely are the speakers?",
             opts=["At a shoe store", "At a post office", "At a sports stadium", "At a hotel front desk"], ans=0,
             ans_say="くつ屋さん、です。",
             point_head=("場所は", "*キーワード* を集める"), point_line=0,
             point=[("ja", "場所の問題は、*キーワード*を集めます。"), ("us_m2", "return these shoes"), ("ja", "、サイズ、交換。*くつ*を返しに来たお店、つまり*くつ屋さん*です。")],
             trap_head=("返品だから", "*郵便局*?"),
             trap=[("ja", "ビーの郵便局は、*返す*、という言葉からの連想のワナ。なにかを送る話は、出てきません。")],
             app=dict(dialog=[("uk_m", "男性", "Your room is on the fifth floor, and breakfast is served from seven."),
                              ("f", "女性", "Thank you. Could I also get a late checkout tomorrow?")],
                      qv="au_m", question="Where most likely is the conversation taking place?",
                      opts=["At a restaurant", "At a hotel", "At an airport", "At a bank"], ans=1)),
    13: dict(part="TOEIC Part 2|Why の質問", color="blue",
             q=("uk_m", "Why is the meeting room locked?"),
             opts=[("The cleaning staff is inside.", "清掃スタッフが中にいます。"), ("At two thirty.", "2時半です。"),
                   ("Yes, I'll meet them there.", "はい、そこで彼らに会います。")], ans=0, ov="us_f2",
             q_ja_rows=["会議室は、", "なぜかぎがかかっているのですか。"], ja_say="清掃スタッフが、中にいるからです。",
             point=[("ja", "質問は、"), ("uk_m", "Why"), ("ja", "。理由を聞かれても、ビコーズで始まるとは限りません。"), ("us_f2", "The cleaning staff is inside."), ("ja", "は、*理由そのもの*を答えています。")],
             point_head=("Why には", "*理由* で答える"),
             trap=[("ja", "ビーは*時*の答え。シーは、"), ("uk_m", "meeting"), ("ja", "に似た、"), ("us_f2", "meet"), ("ja", "を使った、*似た音*のワナです。")],
             trap_head=("(B)(C) は", "*ひっかけ*"),
             app=dict(q=("m", "Why don't we take a taxi to the airport?"), ov="uk_f",
                      opts=["It leaves at six.", "Good idea, it's raining.", "I flew there last year."], ans=1)),
})


# ---------- 12/3 分(No.14 緑・15 オレンジ・16 青) ----------
QS.update({
    14: dict(type="dialog", color="green", part="英検リスニング|理由を聞く問題",
             intro="会話を聞いて、男性が早く来た理由を、えらんでね。",
             dialog=[("f", "女性", "Kenji, you're early today. Practice doesn't start until four."),
                     ("us_m2", "男性", "I know. Coach asked me to help set up the new nets."),
                     ("f", "女性", "That's nice of you. I'll bring some drinks later.")],
             qv="uk_m", question="Why did the man come early?",
             opts=["To buy some drinks", "To practice alone", "To meet the woman", "To help prepare the nets"], ans=3,
             ans_say="新しいネットの準備を、手伝うため、です。",
             point_head=("理由は", "*頼まれたこと* を聞く"), point_line=1,
             point=[("ja", "理由は、男性の返事にあります。"), ("us_m2", "Coach asked me to help set up the new nets."), ("ja", "コーチに、*ネットの準備を手伝って*、と頼まれた、と言っています。")],
             trap_head=("飲み物は", "*女性の予定*"),
             trap=[("ja", "エーの飲み物は、女性が、あとで持ってくる、と言っただけ。*男性の理由ではありません*。")],
             app=dict(dialog=[("uk_f", "女性", "Why are you taking the stairs? The elevator is right there."),
                              ("au_m", "男性", "My doctor told me to walk more every day.")],
                      qv="us_f2", question="Why is the man using the stairs?",
                      opts=["The elevator is broken", "He wants more exercise", "He is in a hurry", "He works on the first floor"], ans=1)),
    15: dict(type="dialog", color="orange", part="TOEIC Part 4|お知らせ",
             intro="お知らせを聞いて、聞き手が受けられるものを、えらんでね。",
             dialog=[("uk_m", "話し手", "Good morning, shoppers. Our café on the third floor is closed today for repairs."),
                     ("uk_m", "話し手", "However, free coffee is available at the information desk on the first floor."),
                     ("uk_m", "話し手", "We apologize for any inconvenience.")],
             qv="f", question="What are listeners offered?",
             opts=["A discount at the café", "Free coffee", "A map of the store", "Free parking"], ans=1,
             ans_say="無料のコーヒー、です。",
             point_head=("However のあとに", "*大事な情報*"), point_line=1,
             point=[("ja", "お知らせは、ハウエバーのあとが大事。"), ("uk_m", "free coffee is available at the information desk"), ("ja", "と、*無料のコーヒー*がもらえる、と言っています。")],
             trap_head=("カフェだから", "*割引*?"),
             trap=[("ja", "エーは、カフェ、という言葉からの連想のワナ。カフェは、今日は*閉まって*います。")],
             app=dict(dialog=[("us_f2", "話し手", "Attention, passengers. The ten fifteen train to Hilltown will leave from platform four instead of platform two."),
                              ("us_f2", "話し手", "Please check the signs before boarding.")],
                      qv="uk_m", question="What has changed?",
                      opts=["The departure time", "The platform", "The destination", "The ticket price"], ans=1)),
    16: dict(part="TOEIC Part 2|Where の質問", color="blue",
             q=("au_m", "Where can I find extra paper for the printer?"),
             opts=[("It's very expensive.", "とても高いです。"), ("Yes, I printed it this morning.", "はい、今朝印刷しました。"),
                   ("In the cabinet next to the door.", "ドアの横の棚の中です。")], ans=2, ov="uk_f",
             q_ja_rows=["プリンター用の予備の紙は、", "どこにありますか。"], ja_say="ドアの横の、棚の中です。",
             point=[("ja", "質問は、"), ("au_m", "Where"), ("ja", "。どこ、と聞かれたら、*場所*で答えます。"), ("uk_f", "In the cabinet next to the door."), ("ja", "が、*場所そのもの*です。")],
             point_head=("Where には", "*場所* で答える"),
             trap=[("ja", "エーは、値段の答え。ビーは、"), ("uk_f", "Yes"), ("ja", "で答えている上に、"), ("uk_f", "printed"), ("ja", "は、プリンターに*似た音*のワナです。")],
             trap_head=("(A)(B) は", "*ひっかけ*"),
             app=dict(q=("f", "Where is the nearest bus stop?"), ov="uk_m",
                      opts=["Every ten minutes.", "Just around the corner.", "I'll take a taxi, thanks."], ans=1)),
    17: dict(type="dialog", color="green", part="英検リスニング|女性がこれからすること",
             intro="会話を聞いて、女性がこれからすることを、えらんでね。",
             dialog=[("uk_f", "女性", "Dad, the library closes at six, right? I need to return these books today."),
                     ("au_m", "男性", "Actually, it closes early on Sundays. You only have twenty minutes."),
                     ("uk_f", "女性", "Then I'd better take my bike instead of walking.")],
             qv="us_m2", question="What will the woman probably do next?",
             opts=["Walk to the library", "Ride her bike to the library", "Ask her father to drive", "Borrow some new books"], ans=1,
             ans_say="自転車で、図書館に行く、です。",
             point_head=("最後のひとことに", "*次の行動*"), point_line=2,
             point=[("ja", "答えは、女性の最後のひとこと。"), ("uk_f", "I'd better take my bike instead of walking."), ("ja", "歩くのはやめて、*自転車で行く*、と言っています。")],
             trap_head=("walking は", "*やめる方*"),
             trap=[("ja", "エーは、ウォーキング、が聞こえたからえらぶワナ。インステッドオブは、*そのかわりに*、という意味です。")],
             app=dict(dialog=[("us_f2", "女性", "The printer on this floor is broken again."),
                              ("uk_m", "男性", "Use the one upstairs. I'll call someone to fix this one.")],
                      qv="au_m", question="What will the man do?",
                      opts=["Go upstairs", "Buy a new printer", "Call for repairs", "Print the documents"], ans=2)),
    18: dict(type="dialog", color="orange", part="TOEIC Part 3|問題点を聞く",
             intro="会話を聞いて、男性の問題を、えらんでね。",
             dialog=[("us_m2", "男性", "Hi, I ordered a desk lamp from your store last week, but it hasn't arrived yet."),
                     ("f", "女性", "I'm sorry about that. Could you tell me your order number?"),
                     ("us_m2", "男性", "Sure. It's four five two eight.")],
             qv="uk_f", question="What is the man's problem?",
             opts=["He received the wrong item", "His order has not been delivered", "The lamp is broken", "He lost his receipt"], ans=1,
             ans_say="注文した品が、まだ届いていない、です。",
             point_head=("問題点は", "*最初の発言* に出る"), point_line=0,
             point=[("ja", "問題点は、たいてい、最初に言います。"), ("us_m2", "it hasn't arrived yet"), ("ja", "まだ*届いていない*。選択肢では、*ノット・デリバード*、に言いかえています。")],
             trap_head=("lamp だから", "*こわれた*?"),
             trap=[("ja", "シーは、ランプ、という言葉からの連想のワナ。こわれた、とは*言っていません*。")],
             app=dict(dialog=[("uk_m", "男性", "Excuse me, I booked a room for two nights, but this receipt shows three."),
                              ("us_f2", "女性", "Oh, let me check that for you right away.")],
                      qv="f", question="What is the man's problem?",
                      opts=["His room is too small", "He was charged for an extra night", "He lost his key", "He wants to stay longer"], ans=1)),
    19: dict(part="TOEIC Part 2|提案への応答", color="blue",
             q=("uk_m", "Why don't we take a short break?"),
             opts=[("Because it was broken.", "こわれていたからです。"), ("Good idea. I'm a little tired.", "いいですね。少しつかれました。"),
                   ("It's a short story.", "それは短い話です。")], ans=1, ov="us_f2",
             q_ja_rows=["少し、休憩しませんか。"], ja_say="いいですね。少しつかれました。",
             point=[("ja", "質問は、"), ("uk_m", "Why don't we"), ("ja", "。理由ではなく、*しませんか*、という提案です。"), ("us_f2", "Good idea."), ("ja", "と、*賛成*で返すのが自然です。")],
             point_head=("Why don't we は", "*提案*"),
             trap=[("ja", "エーは、ワイ、を理由と思わせて、ビコーズで答えるワナ。シーは、ショート、の*同じ音*のワナです。")],
             trap_head=("Why に", "*Because* はワナ"),
             app=dict(q=("au_m", "Why don't you join us for lunch?"), ov="f",
                      opts=["Because I was hungry.", "Thanks, I'd love to.", "At the new restaurant."], ans=1)),
    20: dict(type="dialog", color="green", part="英検リスニング|提案を聞く問題",
             intro="会話を聞いて、女性の提案を、えらんでね。",
             dialog=[("us_f2", "女性", "You look tired, Tom. Did you stay up late again?"),
                     ("uk_m", "男性", "Yeah, I was working on my report until two."),
                     ("us_f2", "女性", "Why don't you take a short nap during lunch?")],
             qv="au_m", question="What does the woman suggest the man do?",
             opts=["Finish his report", "Sleep during his lunch break", "Go to bed at two", "Eat a bigger lunch"], ans=1,
             ans_say="お昼休みに、少し寝ること、です。",
             point_head=("提案は", "*Why don't you*"), point_line=2,
             point=[("ja", "提案は、女性の最後のひとこと。"), ("us_f2", "Why don't you take a short nap during lunch?"), ("ja", "お昼に、*短い仮眠*をとったら、と言っています。")],
             trap_head=("two は", "*起きていた時間*"),
             trap=[("ja", "シーは、ツー、が聞こえたからえらぶワナ。2時まで、*レポートをしていた*、という話です。")],
             app=dict(dialog=[("uk_f", "女性", "I can't decide what to get Mom for her birthday."),
                              ("au_m", "男性", "How about some flowers? She loves her garden.")],
                      qv="us_m2", question="What does the man suggest?",
                      opts=["Buying flowers", "Working in the garden", "Asking Mom", "Baking a cake"], ans=0)),
    21: dict(type="dialog", color="orange", part="TOEIC Part 3|次の行動を聞く",
             intro="会話を聞いて、男性が次にすることを、えらんでね。",
             dialog=[("uk_f", "女性", "The projector in meeting room B isn't working, and our presentation starts in ten minutes."),
                     ("us_m2", "男性", "Let's move to room C. I'll go tell the clients right now.")],
             qv="f", question="What will the man do next?",
             opts=["Fix the projector", "Inform the clients", "Start the presentation", "Book room B"], ans=1,
             ans_say="お客さんに、知らせに行く、です。",
             point_head=("次の行動は", "*I'll* のあと"), point_line=1,
             point=[("ja", "次の行動は、アイル、のあとに出ます。"), ("us_m2", "I'll go tell the clients right now."), ("ja", "お客さんに*伝えに行く*。テル、が、*インフォーム*に言いかえられています。")],
             trap_head=("projector は", "*問題点*"),
             trap=[("ja", "エーは、プロジェクター、という言葉からのワナ。直す、とは*言っていません*。")],
             app=dict(dialog=[("f", "女性", "The chairs we ordered arrived, but two of them are damaged."),
                              ("uk_m", "男性", "I'll call the supplier and ask for replacements.")],
                      qv="au_m", question="What will the man do?",
                      opts=["Repair the chairs", "Contact the supplier", "Return all the chairs", "Order new tables"], ans=1)),
    22: dict(part="TOEIC Part 2|A or B の質問", color="blue",
             q=("au_m", "Would you prefer a window seat or an aisle seat?"),
             opts=[("Yes, I would.", "はい、そうです。"), ("The window, please.", "窓側でお願いします。"),
                   ("It's a nice view.", "いい景色ですね。")], ans=1, ov="uk_f",
             q_ja_rows=["窓側と通路側、", "どちらの席がいいですか。"], ja_say="窓側で、お願いします。",
             point=[("ja", "質問は、窓側か、通路側か、*どちらか*を聞く形。"), ("uk_f", "The window, please."), ("ja", "と、*片方をえらぶ*のが自然です。")],
             point_head=("A or B には", "*どちらか* で答える"),
             trap=[("ja", "エーは、"), ("uk_f", "Yes"), ("ja", "で答えるワナ。どちらか、の質問に、はい、では答えになりません。シーは、窓からの*連想のワナ*です。")],
             trap_head=("or の質問に", "*Yes* はワナ"),
             app=dict(q=("us_m2", "Should we meet on Monday or Tuesday?"), ov="f",
                      opts=["Yes, let's meet.", "Tuesday works better for me.", "At the station."], ans=1)),
    23: dict(type="dialog", color="green", part="英検リスニング|問題点を聞く問題",
             intro="会話を聞いて、男性の問題を、えらんでね。",
             dialog=[("uk_m", "男性", "Excuse me, I think I left my umbrella on the bus this morning."),
                     ("us_f2", "女性", "Which bus were you on?"),
                     ("uk_m", "男性", "The eight thirty one to the city hall. It's a black one.")],
             qv="au_m", question="What is the man's problem?",
             opts=["He missed the bus", "He lost his umbrella", "He is late for work", "He bought the wrong ticket"], ans=1,
             ans_say="かさを、バスに置いてきた、です。",
             point_head=("問題は", "*最初のひとこと*"), point_line=0,
             point=[("ja", "問題は、男性の最初のひとこと。"), ("uk_m", "I think I left my umbrella on the bus"), ("ja", "かさを、*バスに置いてきた*。レフト、が、*ロスト*に言いかえられています。")],
             trap_head=("bus だから", "*乗りおくれ*?"),
             trap=[("ja", "エーは、バス、という言葉からのワナ。乗りおくれた、とは*言っていません*。")],
             app=dict(dialog=[("f", "女性", "Oh no, my phone won't turn on."),
                              ("au_m", "男性", "Maybe the battery is dead. Here, use my charger.")],
                      qv="uk_f", question="What is the woman's problem?",
                      opts=["Her phone is not working", "She lost her charger", "She forgot her password", "Her phone is too old"], ans=0)),
    24: dict(type="dialog", color="orange", part="TOEIC Part 4|電話のメッセージ",
             intro="メッセージを聞いて、電話の目的を、えらんでね。",
             dialog=[("us_f2", "話し手", "Hi, this is Laura from Green Dental Clinic. I'm calling about your appointment tomorrow at three."),
                     ("us_f2", "話し手", "Unfortunately, the doctor is sick, so we need to move it to Friday."),
                     ("us_f2", "話し手", "Please call us back to confirm.")],
             qv="uk_m", question="Why is the speaker calling?",
             opts=["To change an appointment", "To ask for a payment", "To introduce a new doctor", "To order supplies"], ans=0,
             ans_say="予約を、変更するため、です。",
             point_head=("電話の目的は", "*予約の話*のあと"), point_line=1,
             point=[("ja", "目的は、予約の話のあとに出ます。"), ("us_f2", "we need to move it to Friday"), ("ja", "予約を*金曜に移す*。ムーブ、が、*チェンジ*に言いかえられています。")],
             trap_head=("doctor だから", "*新しい先生*?"),
             trap=[("ja", "シーは、ドクター、という言葉からのワナ。新しい先生の紹介は、*していません*。")],
             app=dict(dialog=[("uk_m", "話し手", "Hello, this is Mark from the city library. The book you reserved has arrived."),
                              ("uk_m", "話し手", "You can pick it up at the front desk until Sunday.")],
                      qv="f", question="What is the purpose of the message?",
                      opts=["To report a late book", "To say a book is ready", "To announce new hours", "To ask for a donation"], ans=1)),
    25: dict(part="TOEIC Part 2|否定の質問", color="blue",
             q=("us_m2", "Didn't you go to the conference last week?"),
             opts=[("Yes, it was very useful.", "はい、とても役に立ちました。"), ("It's in the conference room.", "会議室にあります。"),
                   ("Next week is fine.", "来週で大丈夫です。")], ans=0, ov="uk_f",
             q_ja_rows=["先週の会議に、", "行かなかったんですか。"], ja_say="はい、とても、役に立ちました。",
             point=[("ja", "否定の形で聞かれても、*いったならイエス*。"), ("uk_f", "Yes, it was very useful."), ("ja", "と、*いった感想*まで言えています。")],
             point_head=("否定の質問も", "*事実で答える*"),
             trap=[("ja", "ビーは、カンファレンス、の*同じ音*のワナ。シーは、ネクスト・ウィーク、で*時をずらした*ワナです。")],
             trap_head=("同じ語は", "*ワナ*"),
             app=dict(q=("au_m", "Isn't this your jacket?"), ov="us_f2",
                      opts=["Yes, thanks for finding it.", "It's very cold today.", "I'll take a size medium."], ans=0)),
    26: dict(type="dialog", color="green", part="英検リスニング|but のあとを聞く",
             intro="会話を聞いて、女性が土曜日にすることを、えらんでね。",
             dialog=[("au_m", "男性", "Are you coming to the barbecue on Saturday, Emma?"),
                     ("uk_f", "女性", "I'd love to, but I promised to help my sister move that day."),
                     ("au_m", "男性", "That's too bad. Maybe next time.")],
             qv="us_m2", question="What will the woman do on Saturday?",
             opts=["Go to a barbecue", "Help her sister move", "Visit a new house", "Cook for her family"], ans=1,
             ans_say="妹の引っ越しを、手伝う、です。",
             point_head=("大事なのは", "*but のあと*"), point_line=1,
             point=[("ja", "大事なのは、バットのあと。"), ("uk_f", "I promised to help my sister move that day."), ("ja", "その日は、*妹の引っ越しを手伝う*、と約束しています。")],
             trap_head=("I'd love to は", "*ことわりの前置き*"),
             trap=[("ja", "エーは、アイド・ラブ・トゥー、だけを聞いたワナ。バットのあとで、*ことわって*います。")],
             app=dict(dialog=[("us_f2", "女性", "Can you join the meeting at four?"),
                              ("uk_m", "男性", "I wish I could, but I have to pick up my son from school.")],
                      qv="f", question="What will the man do at four?",
                      opts=["Join the meeting", "Pick up his son", "Teach a class", "Call the school"], ans=1)),
    27: dict(type="dialog", color="orange", part="TOEIC Part 3|職業を聞く問題",
             intro="会話を聞いて、女性の職業を、えらんでね。",
             dialog=[("us_m2", "男性", "Good afternoon. I'd like to check out these three books, please."),
                     ("f", "女性", "Sure. Can I see your library card?"),
                     ("us_m2", "男性", "Here it is. When are they due?")],
             qv="uk_f", question="Who most likely is the woman?",
             opts=["A librarian", "A bookstore clerk", "A teacher", "A bank teller"], ans=0,
             ans_say="図書館の、職員、です。",
             point_head=("職業は", "*キーワード*で決める"), point_line=1,
             point=[("ja", "カギは、女性のひとこと。"), ("f", "Can I see your library card?"), ("ja", "*図書館のカード*を見せて、と言える人。だから、*図書館の職員*です。")],
             trap_head=("books だから", "*本屋*?"),
             trap=[("ja", "ビーは、ブックス、からの連想のワナ。本屋では、*カードを見せて、返す日を聞く*ことはありません。")],
             app=dict(dialog=[("uk_m", "男性", "I'd like to send this package to Canada by airmail."),
                              ("us_f2", "女性", "Certainly. Please put it on the scale.")],
                      qv="au_m", question="Who most likely is the woman?",
                      opts=["A pilot", "A post office clerk", "A travel agent", "A store manager"], ans=1)),
    28: dict(part="TOEIC Part 2|How long の質問", color="blue",
             q=("uk_f", "How long does it take to get to the airport?"),
             opts=[("About forty minutes by bus.", "バスで40分ほどです。"), ("It's a long flight.", "長いフライトです。"),
                   ("At gate twelve.", "12番ゲートです。")], ans=0, ov="us_m2",
             q_ja_rows=["空港まで、", "どのくらいかかりますか。"], ja_say="バスで、40分ほどです。",
             point=[("ja", "質問は、"), ("uk_f", "How long"), ("ja", "。どのくらい*時間がかかるか*を聞いています。"), ("us_m2", "About forty minutes by bus."), ("ja", "と、*かかる時間*で答えるのが正解です。")],
             point_head=("How long には", "*時間の長さ*"),
             trap=[("ja", "ビーは、ロング、の*同じ音*のワナ。シーは、エアポートからの*連想*で、場所を答えています。")],
             trap_head=("long や airport は", "*ワナ*"),
             app=dict(q=("f", "How often do you go to the gym?"), ov="au_m",
                      opts=["Twice a week.", "It's near the station.", "For two hours."], ans=0)),
})


COLORS = {"blue": (46, 98, 232), "green": (30, 150, 90), "orange": (226, 116, 28)}


def set_color(name):
    """3色(青=Part 2/緑=英検/オレンジ=Part 3・4)。見出しの枠・札・正解の色が変わる"""
    global BLUE, LIGHT
    c = COLORS[name]
    BLUE = c
    LIGHT = tuple(int(255 - (255 - v) * 0.12) for v in c)
    sr.BLUE = c
    # 部品の中に直接書かれた青(うすい青の地・札など)も、1コマずつ同じ色の系統に置きかえる(2026-11-30 ユーザー:青が混ざってチカチカ)
    gr.FRAME_FILTER = None if name == "blue" else recolor(c)


def recolor(c):
    """青い色合い(色相 200〜255°)の画素だけ、色相を c に合わせる。明るさ・あざやかさはそのまま → 濃い/中/うすいの3段階が同じ色の系統になる"""
    import colorsys
    import numpy as np
    th = int(colorsys.rgb_to_hsv(*[v / 255 for v in c])[0] * 255)

    def f(im):
        hsv = np.array(im.convert("HSV"))
        h, sat = hsv[..., 0], hsv[..., 1]
        m = (h >= 140) & (h <= 182) & (sat > 10)
        hsv[..., 0] = np.where(m, th, h)
        return Image.fromarray(hsv, "HSV").convert("RGB")
    return f


def _wrapw(text, f, maxw):
    out, cur = [], ""
    for w in text.split(" "):
        if f.getlength((cur + " " + w).strip()) > maxw and cur:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def dlg_card(base, t, lines, y, size=38, d=0.1, title="スクリプト", on=None):
    """会話のスクリプト。lines=[(話者の札, 英文)]。on=光らせる行の番号"""
    f, fl = gr.serif(size, 600), gr.jp(int(size * 0.62))
    tx = max(140, 56 + max(int(fl.getlength(lab)) + 26 for lab, _ in lines) + 16)  # 札の幅に合わせて英文を右へ
    maxw = sr.CARD_W - tx - 30
    rows = [(lab, _wrapw(txt, f, maxw)) for lab, txt in lines]
    lh = int(size * 1.45)
    h = 96 + sum(lh * len(r) + 14 for _, r in rows) + 10
    lay, g = sr._card(sr.CARD_W, h, title)
    yy = 92
    for i, (lab, ls) in enumerate(rows):
        hot = on is not None and i == on
        pw = int(fl.getlength(lab)) + 26
        g.rounded_rectangle([56, yy + 6, 56 + pw, yy + 6 + int(size * 0.95)], 14, fill=(BLUE if hot or on is None else (200, 200, 205)) + (255,))
        g.text((56 + pw / 2, yy + 6 + size * 0.47), lab, font=fl, fill=(255, 255, 255, 255), anchor="mm")
        for j, ln in enumerate(ls):
            g.text((tx, yy + lh * j), ln, font=f, fill=(INK if on is None or hot else (175, 175, 180)) + (255,))
        yy += lh * len(ls) + 14
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)
    return y + h + 40


def opt_card(base, t, question, opts, y, size=36, d=0.2, ans=None, glow=None):
    """設問+選択肢(本番の問題用紙のように画面に出す)。ans を渡すと正解が色つき"""
    fq, fo = gr.serif(size + 2, 700), gr.serif(size, 600)
    maxw = sr.CARD_W - 150
    ql = _wrapw(question, fq, maxw)
    ol = [_wrapw(o, fo, maxw - 70) for o in opts]
    lh = int(size * 1.42)
    h = 92 + lh * len(ql) + 18 + sum(lh * len(o) + 22 for o in ol) + 6
    lay, g = sr._card(sr.CARD_W, h, None, fill=(234, 241, 255), line=(200, 214, 245))
    g.rounded_rectangle([20, 20, 32, h + 20], 6, fill=BLUE + (255,))
    g.text((64, 40), "設問と選択肢", font=gr.jp(30), fill=BLUE + (255,))
    yy = 88
    for ln in ql:
        g.text((64, yy), ln, font=fq, fill=INK + (255,)); yy += lh
    yy += 18
    gl = glow is not None and t >= glow
    for i, ls in enumerate(ol):
        ok = ans is not None and i == ans
        bh = lh * len(ls) + 10
        g.rounded_rectangle([50, yy - 4, sr.CARD_W - 10, yy + bh], 14, fill=(LIGHT if ok else (255, 255, 255)) + (255,),
                            outline=(BLUE if ok or gl else (222, 226, 236)) + (255,), width=3 if ok or gl else 2)
        g.text((70, yy + 2), f"({'ABCD'[i]})", font=gr.serif(size, 700), fill=BLUE + (255,))
        col = (165, 165, 170) if ans is not None and not ok else INK
        for j, ln in enumerate(ls):
            g.text((140, yy + 2 + lh * j), ln, font=fo, fill=col + (255,))
        yy += bh + 12
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)
    return y + h + 40


def speakers_card(base, t, labels, active, y=640, d=0.1):
    """音声だけの画面(会話):ヘッドホン+話者の札。話している人が光る"""
    lay, g = sr._card(sr.CARD_W, 330, None)
    headphones(g, sr.CARD_W / 2 + 20, 120, 62, BLUE + (255,))
    n = len(labels)
    for i, lab in enumerate(labels):
        cx = sr.CARD_W / 2 + 20 + (i - (n - 1) / 2) * 230
        on = active == i
        g.rounded_rectangle([cx - 95, 215, cx + 95, 300], 42, fill=(BLUE if on else (244, 244, 247)) + (255,),
                            outline=(BLUE if on else (225, 225, 230)) + (255,), width=3)
        g.text((cx, 257), lab, font=gr.jp(40), fill=((255, 255, 255) if on else (165, 165, 170)) + (255,), anchor="mm")
    sr.appear(base, lay, sr.CARD_X - 20, y, t, d)
    return y + 370


def fit_size(fn, bottom, sizes):
    scratch = Image.new("RGBA", (W, gr.H))
    for z in sizes:
        if fn(scratch, 10.0, z) <= bottom:
            return z
    return sizes[-1]


def build_dialog(Q):
    set_color(Q["color"])
    S = []
    sr.scene(S, lambda bb, t: sr.hook(bb, t, "1回で、", "聞き取れる?"), [], default=gr.HOOK)
    labels = []
    for _, lab, _ in Q["dialog"]:
        if lab not in labels: labels.append(lab)
    parts = [("ja", Q.get("intro", "会話を聞いて、答えてね。")), ("gap", "0.4")]
    marks = []
    for v, lab, txt in Q["dialog"]:
        marks.append((0.08 + say_dur(parts), labels.index(lab), sr.dur(v, txt)))
        parts += [(v, txt), ("gap", "0.25")]
    tq = 0.08 + say_dur(parts)
    parts += [("gap", "0.3"), (Q["qv"], Q["question"]), ("gap", "0.4"), ("ja", "どれが正解?解くなら、ここで止めてね。")]
    oz = fit_size(lambda bb, t, z: opt_card(bb, t, Q["question"], Q["opts"], 1040, size=z), 1500, range(40, 27, -1))

    def listen(bb, t):
        sr.headline(bb, t, Q["part"], "*聞き取れる?*")
        act = next((i for s0, i, d in marks if s0 <= t < s0 + d + 0.25), None)
        speakers_card(bb, t, labels, act)
        opt_card(bb, t, Q["question"], Q["opts"], 1040, size=oz, d=0.3, glow=tq)
        phrase_sub(bb, t, Q.get("intro", "会話を聞いて、答えてね。"), sr.dur("ja", parts[0][1]), y=1590)
    sr.scene(S, listen, parts, ("00", "音声"))
    # 正解:スクリプト+正解の選択肢
    lines = [(lab, txt) for _, lab, txt in Q["dialog"]]
    a = Q["ans"]
    dz = fit_size(lambda bb, t, z: opt_card(bb, t, Q["question"], Q["opts"], dlg_card(bb, t, lines, 620, size=z) - 20, size=z - 2, ans=a),
                  1530, range(38, 25, -1))
    p2 = [("ja", f"正解は、{['エー', 'ビー', 'シー', 'ディー'][a]}。"), (Q["qv"], Q["opts"][a]), ("ja", Q["ans_say"])]

    def answer(bb, t):
        sr.headline(bb, t, "正解は", f"*({'ABCD'[a]})*")
        opt_card(bb, t, Q["question"], Q["opts"], dlg_card(bb, t, lines, 620, size=dz) - 20, size=dz - 2, ans=a, d=0.25)
    sr.scene(S, answer, p2, ("01", "正解"))
    for no, (l1, l2), ps, hi in [("02", Q["point_head"], Q["point"], Q.get("point_line")), ("03", Q["trap_head"], Q["trap"], None)]:
        tot = say_dur(ps)

        def content(bb, t, l1=l1, l2=l2, ps=ps, tot=tot, hi=hi):
            sr.headline(bb, t, l1, l2)
            y = dlg_card(bb, t, lines, 620, size=dz, on=hi)
            opt_card(bb, t, Q["question"], Q["opts"], y - 20, size=dz - 2, ans=a, d=0.2)
            phrase_sub(bb, t, text_of(ps), tot, y=1610)
        sr.scene(S, content, ps, (no, "ポイント" if no == "02" else "ワナ"))
    # 応用問題(音声だけ・答えはコメント)
    ap = Q["app"]
    alabels = []
    for _, lab, _ in ap["dialog"]:
        if lab not in alabels: alabels.append(lab)
    pa = [("ja", "最後に*応用問題*。同じ発想で、聞き取れるかな?"), ("gap", "0.4")]
    am = []
    for v, lab, txt in ap["dialog"]:
        am.append((0.08 + say_dur(pa), alabels.index(lab), sr.dur(v, txt)))
        pa += [(v, txt), ("gap", "0.25")]
    pa += [("gap", "0.3"), (ap["qv"], ap["question"])]
    end_t = 0.08 + say_dur(pa)
    pa += [("gap", "0.3"), ("ja", "どれが正解?答えと解説は、コメント欄にあるよ。")]
    az = fit_size(lambda bb, t, z: opt_card(bb, t, ap["question"], ap["opts"], 1040, size=z), 1380, range(40, 27, -1))

    def app(bb, t):
        sr.headline(bb, t, "同じ発想で、", "*聞き取れる?*")
        act = next((i for s0, i, d in am if s0 <= t < s0 + d + 0.25), None)
        speakers_card(bb, t, alabels, act)
        y = opt_card(bb, t, ap["question"], ap["opts"], 1040, size=az, d=0.3)
        if t >= end_t:
            sr.cta(bb, t, d=end_t + 0.2, y=min(y + 30, 1500))
            phrase_sub(bb, t - end_t, "どれが正解?*答えと解説は、コメント欄にあるよ。*", sr.dur("ja", pa[-1][1]), y=1640)
        elif t < am[0][0]:
            phrase_sub(bb, t, "最後に*応用問題*。同じ発想で、聞き取れるかな?", sr.dur("ja", pa[0][1]), y=1640)
    sr.scene(S, app, pa, ("Q", "応用問題"))
    return "seidoku", S


def render(no):
    sys.modules["grammar_lessons"] = types.SimpleNamespace(LESSONS=[{"no": no}])
    gr.lesson = build
    OUT.mkdir(parents=True, exist_ok=True)
    out, _ = gr.render(0, no, OUT / f"listening_{no:03d}.mp4")
    r = subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                       capture_output=True, text=True).stdout.strip()
    print(r)
    return out


import daily as _dy  # scripts_daily/mimitore_*.py の台本
QS.update(_dy.load("mimitore")["QS"])


if __name__ == "__main__":
    for a in sys.argv[1:] or ["1"]:
        render(int(a))
