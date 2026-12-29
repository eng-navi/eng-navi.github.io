"""@quizify_english の青い「リスニング問題」リールを作る。1本に2問(短い1文=Part 2 風、会話・トーク=Part 3/4 風)。

1問ごとに カウントダウン(3・2・1)→ マイクの画面で英語を1回 → 日本語訳 A/B(片方はすり替えたひっかけ)。
答えは説明欄(キャプションの後半)に、元の投稿と同じ形で入れる(answer_text)。間と配置は 2024年の元動画(77・78 / 143・144)を 0.01 秒単位で測った値。

  .venv-tts/bin/python quizify_listening.py [番号...]   → out/quizify/listening_<最初の番号>.mp4 と .txt(説明欄の全文)

カウントダウンの音は元動画(本人のアカウント)から切り出したもの(assets/quizify/countdown.wav)。
"""
import math
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

import manga_reel as mr
import quizify_black as qb

OUT, SR, W, H, FPS = qb.OUT, qb.SR, qb.W, qb.H, qb.FPS
COUNTDOWN = qb.ROOT / "assets" / "quizify" / "countdown.wav"

# 声(ElevenLabs の標準の声)。本番の TOEIC と同じく国も混ぜ、順番に回す(同じ声が続かないように)。
# 1本の中では男女を分け、1問目が男性の回と女性の回を交互にする。元動画は1問目男性・2問目女性
MALE = [("nPczCjzI2devNBz1zQrb", "Brian", "🇺🇸", "アメリカ英語"), ("JBFqnCBsd6RMkjVDRZzb", "George", "🇬🇧", "イギリス英語"),
        ("IKne3meq5aSn9XLyUdCD", "Charlie", "🇦🇺", "オーストラリア英語"), ("cjVigY5qzO86Huf0OWal", "Eric", "🇺🇸", "アメリカ英語"),
        ("onwK4e9ZLuTAKqWW03F9", "Daniel", "🇬🇧", "イギリス英語"), ("iP95p4xoKVk53GoZ742B", "Chris", "🇺🇸", "アメリカ英語")]
FEMALE = [("Xb7hH8MSUJpSbSDYk0k2", "Alice", "🇬🇧", "イギリス英語"), ("EXAVITQu4vr4xnSDxMaL", "Sarah", "🇺🇸", "アメリカ英語"),
          ("pFZP5JQG7iQjIQuC4Bku", "Lily", "🇬🇧", "イギリス英語"), ("XrExE9yKIg1WjnnlVkGX", "Matilda", "🇺🇸", "アメリカ英語"),
          ("hpp4J3VqNfWAUOO0d1Us", "Bella", "🇺🇸", "アメリカ英語")]
SPEED = 1.0
for v in MALE + FEMALE:
    qb.LEVEL[v[0]] = 0.2  # 元動画の声は -13dB 前後と大きめ


def voice_for(no, k):
    """番号と何問目か(0・1)から声を決める。2問で1本(145・146 のように奇数から始まる)なので、何本目か = (no - 1) // 2。"""
    reel = (no - 1) // 2
    male_first = reel % 2 == 0
    pool = MALE if (k == 0) == male_first else FEMALE
    return pool[reel % len(pool)]


# 間(秒)
CD = 2.50          # カウントダウン → マイクの画面
VOICE_IN = (0.25, 0.16)  # マイクの画面 → 声(1問目・2問目)
OPT_AFTER = 0.30   # 声の終わり → 訳の画面
Q2_AT = 8.90       # 2問目のカウントダウンが始まる時刻(元動画は 8.83・9.00)
OPT_FADE = 0.30    # 2問目の訳はふわっと出る
PER_CHAR = 0.077   # 最後の訳を見せる長さ(長いほうの訳の1文字あたり)。最短 4 秒

LEFT, RIGHT = (186, 238, 219), (146, 188, 247)  # 横のグラデーション(左ミント → 右水色)
INK = (33, 33, 33)
NUM = qb.font("EBGaramond-Italic%5Bwght%5D.ttf", 54, [500])
TITLE = qb.font("KiwiMaru-Medium.ttf", 75)
OPT = qb.font("KiwiMaru-Medium.ttf", 26)
FOOT = qb.font("KiwiMaru-Medium.ttf", 31)
DIGIT = qb.font("OpenSans%5Bwdth,wght%5D.ttf", 58, [600, 100])

# 1本ずつ:紹介文(毎回書き下ろし)、ハッシュタグ、2問(短い1文=Part 2 風、会話・トーク=Part 3/4 風)
# 問題:番号, 声(None なら順番に回す), 英文, 訳A, 訳B, 正解(A/B), 語句(説明欄に載せる「語句：意味」)
# 英文は TOEIC の問題集から場面・流れ・問われる語句だけを借りてオリジナルで書き、場面も変えている
REELS = [
    dict(intro="🎧 1回だけ聞いて、正しい訳を選べる?\n今日は「担当者を聞く質問」と「予定変更の電話」です。",
         tags="#TOEICリスニング #TOEIC600点 #英語耳",
         items=[
             (145, None, "Who's in charge of ordering office supplies?",
              "事務用品の注文を担当しているのは誰ですか。", "事務用品の配達を担当しているのは誰ですか。", "A",
              ["be in charge of A：Aを担当している", "order：注文する", "office supplies：事務用品"]),
             (146, None, "Hi, Tom. My train is delayed because of a signal problem, so I won't get to the office by ten. "
              "Could we push the client meeting back by an hour? If that doesn't work, please start without me.",
              "トム、事故で電車が止まっていて、9時までに会社に着けそうにないんだ。顧客との打ち合わせを1時間早めてもらえるかな？無理なら、中止にして。",
              "トム、信号トラブルで電車が遅れていて、10時までに会社に着けそうにないんだ。顧客との打ち合わせを1時間遅らせてもらえるかな？無理なら、僕抜きで始めて。",
              "B",
              ["delayed：遅れている", "signal problem：信号トラブル", "get to A：Aに着く", "push back：(予定を)遅らせる",
               "client：顧客", "work：うまくいく、都合がつく", "without A：Aなしで"]),
         ]),
    dict(intro="🎧 聞き取れたら上級者!\n今日は「承認されたか確認する質問」と「同僚へのお願い」です。",
         tags="#TOEIC #リスニング対策 #ビジネス英語",
         items=[
             (147, None, "Has the new marketing plan been approved yet?",
              "新しいマーケティング計画はもう提出されましたか。", "新しいマーケティング計画はもう承認されましたか。", "B",
              ["marketing plan：マーケティング計画", "approve：承認する", "yet：(疑問文で)もう"]),
             (148, None, "Hi, Ben. Could you check the sales report before I send it to the director? "
              "I think some numbers in the second table are wrong. Also, could you pick up the cake for tomorrow's welcome lunch?",
              "ベン、部長に送る前に売上報告書を確認してもらえる？2つ目の表の数字がいくつか間違っていると思うの。それと、明日の歓迎ランチのケーキを受け取ってきてもらえる？",
              "ベン、部長に送る前に売上報告書を書き直してもらえる？最初の表の数字がいくつか抜けていると思うの。それと、明日の歓迎ディナーのケーキを受け取ってきてもらえる？",
              "A",
              ["sales report：売上報告書", "director：部長、取締役", "table：表", "pick up：受け取る", "welcome lunch：歓迎ランチ"]),
         ]),
    dict(intro="🎧 1回で聞き取れるか、試してみよう。\n今日は「届くはずの物」と「ビルからのお知らせ」です。",
         tags="#TOEICリスニング #英語学習 #スキマ時間",
         items=[
             (149, None, "Weren't the new chairs supposed to arrive this morning?",
              "新しい椅子は今朝届く予定ではなかったのですか。", "新しい机は今朝届く予定ではなかったのですか。", "A",
              ["be supposed to do：…することになっている", "arrive：届く、到着する"]),
             (150, None, "Good morning. This is the building management office. The air conditioning on the third floor "
              "will be shut down for repairs from one to three this afternoon. During that time, the conference rooms on the fifth floor will be available.",
              "おはようございます。ビル管理事務所です。3階の照明は、点検のため今日の午後1時から3時まで止まります。その間は、5階の休憩室をお使いいただけます。",
              "おはようございます。ビル管理事務所です。3階のエアコンは、修理のため今日の午後1時から3時まで止まります。その間は、5階の会議室をお使いいただけます。",
              "B",
              ["building management office：ビル管理事務所", "air conditioning：エアコン", "shut down：止める、停止する",
               "repair：修理", "conference room：会議室", "available：利用できる"]),
         ]),
    dict(intro="🎧 似ている訳にだまされないで!\n今日は「忘れ物」と「売上についての会議」です。",
         tags="#TOEIC #英語リスニング #社会人の勉強",
         items=[
             (151, None, "I think I left my umbrella in the lobby.",
              "ロビーに傘を忘れてきたと思います。", "受付に傘を忘れてきたと思います。", "A",
              ["leave：置き忘れる(過去形は left)", "lobby：ロビー"]),
             (152, None, "Let's start with this year's sales. Sales of our shampoo have dropped by ten percent since spring. "
              "Customer surveys show that many people find the bottle hard to open. So we need a new design by the end of the month.",
              "まずは今年の売上から始めましょう。当社のシャンプーの売上は、春から10パーセント落ちています。顧客アンケートでは、ボトルが開けにくいという声が多いです。そこで、今月末までに新しいデザインが必要です。",
              "まずは今年の売上から始めましょう。当社のシャンプーの売上は、夏から20パーセント落ちています。顧客アンケートでは、ボトルが重いという声が多いです。そこで、来月末までに新しいデザインが必要です。",
              "A",
              ["sales：売上", "drop：落ちる、下がる", "survey：アンケート、調査", "find A hard to do：Aが…しにくいと感じる",
               "by the end of the month：月末までに"]),
         ]),
    dict(intro="🎧 When と Where、聞き分けられる?\n今日は「いつ届くか」と「歯医者からの電話」です。",
         tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (153, None, "When can you send me the final draft?",
              "最終稿をどこに送ればいいですか。", "最終稿をいつ送ってもらえますか。", "B",
              ["final draft：最終稿", "send A B：AにBを送る"]),
             (154, None, "Hello, this is Green Dental Clinic calling for Mr. Park. Dr. Wilson will be at a conference on Thursday, "
              "so we need to change your appointment. Could you come in on Friday at the same time instead?",
              "もしもし、グリーン歯科です。パーク様でしょうか。ウィルソン先生が木曜日に学会に出席するため、ご予約を変更させていただく必要があります。代わりに金曜日の同じ時間にお越しいただけますか？",
              "もしもし、グリーン歯科です。パーク様でしょうか。ウィルソン先生が木曜日に出張するため、ご予約を取り消させていただく必要があります。代わりに金曜日の午前中にお越しいただけますか？",
              "A",
              ["dental clinic：歯科医院", "conference：学会、会議", "appointment：予約", "come in：来院する、来る", "instead：代わりに"]),
         ]),
    dict(intro="🎧 選ぶ質問、聞き取れる?\n今日は「どちらの席がいいか」と「美術館の案内」です。",
         tags="#TOEIC #リスニング #旅行英語",
         items=[
             (155, None, "Would you prefer a window seat or an aisle seat?",
              "窓側の席と前方の席、どちらがよろしいですか。", "窓側の席と通路側の席、どちらがよろしいですか。", "B",
              ["prefer：…のほうを好む", "window seat：窓側の席", "aisle seat：通路側の席"]),
             (156, None, "Welcome to the City Art Museum. Our special exhibition of travel photography is on the third floor "
              "and runs until the end of this month. Please note that flash photography is not allowed in the gallery.",
              "市立美術館へようこそ。旅行写真の特別展は3階で、今月末まで開催しています。展示室内でのフラッシュ撮影は禁止されていますのでご注意ください。",
              "市立美術館へようこそ。旅行写真の特別展は2階で、来月末まで開催しています。展示室内での撮影はすべて禁止されていますのでご注意ください。",
              "A",
              ["special exhibition：特別展", "photography：写真(撮影)", "run：(展示などが)続く、開催される",
               "note that ~：…に注意する", "allow：許可する", "gallery：展示室"]),
         ]),
    dict(intro="🎧 始まる?終わる?ちゃんと聞き取れるかな。\n今日は「研修の時間」と「送別のあいさつ」です。",
         tags="#TOEICリスニング #ビジネス英語 #英語学習",
         items=[
             (157, None, "Isn't the training session supposed to end at four?",
              "研修は4時に始まる予定ではなかったのですか。", "研修は4時に終わる予定ではなかったのですか。", "B",
              ["training session：研修", "be supposed to do：…することになっている"]),
             (158, None, "Before we close the meeting, I'd like to thank Emma Hill, who will move to our Singapore office next month. "
              "Over the past six years, she has trained more than fifty new employees. Please join us for her farewell party on Friday evening.",
              "会議を終える前に、来月シンガポール支社へ異動するエマ・ヒルさんにお礼を言いたいと思います。この6年間で、彼女は50人以上の新入社員を指導してくれました。金曜日の夜の送別会にぜひご参加ください。",
              "会議を終える前に、来月シドニー支社へ異動するエマ・ヒルさんにお礼を言いたいと思います。この5年間で、彼女は15人以上の新入社員を採用してくれました。金曜日の昼の送別会にぜひご参加ください。",
              "A",
              ["move to A：Aへ移る、異動する", "over the past ~ years：この…年間で", "train：指導する、研修する",
               "employee：社員", "farewell party：送別会"]),
         ]),
    dict(intro="🎧 open と closed、聞き間違えないで!\n今日は「新しいお店」と「ラジオの交通情報」です。",
         tags="#TOEIC #英語リスニング #スキマ時間",
         items=[
             (159, None, "I heard the new café on the first floor is open.",
              "1階の新しいカフェが開店したそうですね。", "1階の新しいカフェが閉店したそうですね。", "A",
              ["I heard ~：…だと聞いた", "first floor：1階", "open：営業している"]),
             (160, None, "Good evening. This is the traffic update from City Radio. Because of strong winds, the Blue Line "
              "between Central Station and the airport has been suspended. Service is expected to resume early tomorrow morning.",
              "こんばんは。シティ・ラジオの交通情報です。大雨のため、中央駅と空港の間のブルーラインは運転を見合わせています。運転再開は明日の昼の見込みです。",
              "こんばんは。シティ・ラジオの交通情報です。強風のため、中央駅と空港の間のブルーラインは運転を見合わせています。運転再開は明日の早朝の見込みです。",
              "B",
              ["traffic update：交通情報", "strong wind：強風", "suspend：一時停止する、見合わせる", "service：運行",
               "be expected to do：…する見込みである", "resume：再開する"]),
         ]),
    dict(intro="🎧 1回だけ聞いて、正しい訳を選べる?\n今日は「場所をたずねる質問」と「会議室の予約」です。", tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (161, None, "Where should I put these boxes?",
              "この箱はどこに置けばいいですか。", "この箱はいつ運べばいいですか。", "A",
              ["put：置く", "box：箱"]),
             (162, None, "Hi, this is Lisa from the sales team. I'd like to book the large conference room for Thursday afternoon. "
              "We're expecting about twenty visitors from a client company. Could you also set up a projector for us?",
              "営業チームのリサです。木曜日の午後に大会議室を予約したいのですが。取引先から20人ほど来客があります。プロジェクターの準備もお願いできますか。",
              "営業チームのリサです。金曜日の午前に小会議室を予約したいのですが。取引先から10人ほど来客があります。マイクの準備もお願いできますか。",
              "A",
              ["book：予約する", "conference room：会議室", "expect：(来客などを)見込む", "client：取引先、顧客", "set up：準備する、設置する", "projector：プロジェクター"]),
         ]),
    dict(intro="🎧 聞き取れたら上級者!\n今日は「提案への返事」と「店内アナウンス」です。", tags="#TOEIC #リスニング対策 #スキマ時間",
         items=[
             (163, None, "Why don't we take a short break?",
              "少し休憩しませんか。", "少し早く帰りませんか。", "A",
              ["Why don't we ~?：〜しませんか", "take a break：休憩する"]),
             (164, None, "Attention, shoppers. Our store will close in thirty minutes. Please bring your items to the registers on the first floor. "
              "Also, all winter coats are twenty percent off until the end of the day.",
              "お客様にお知らせします。当店はあと1時間で閉店いたします。商品は2階のレジへお持ちください。また、冬物の靴は本日に限り半額です。",
              "お客様にお知らせします。当店はあと30分で閉店いたします。商品は1階のレジへお持ちください。また、冬物のコートは本日中20パーセント引きです。",
              "B",
              ["Attention, shoppers.：お客様にお知らせします", "close：閉店する", "register：レジ", "item：商品", "~ percent off：〜パーセント引き"]),
         ]),
    dict(intro="🎧 似ている訳にだまされないで!\n今日は「誰の担当か」と「工場見学の案内」です。", tags="#TOEICリスニング #ビジネス英語 #英語学習",
         items=[
             (165, None, "Who's going to lead the training session?",
              "研修を担当するのは誰ですか。", "研修に参加するのは誰ですか。", "A",
              ["lead：(会などを)担当する、進める", "training session：研修"]),
             (166, None, "Welcome to our factory tour. Today, you'll see how we make our chocolate, from the beans to the final package. "
              "For safety reasons, please wear the hair nets we handed out and don't touch any of the machines.",
              "工場見学へようこそ。今日は、豆から最後の包装まで、チョコレートの作り方をご覧いただきます。安全のため、お配りした帽子をかぶり、機械には触れないでください。",
              "工場見学へようこそ。今日は、豆から最後の包装まで、チョコレートの作り方をご覧いただきます。安全のため、お配りしたヘアネットをつけ、機械には一切触れないでください。",
              "B",
              ["factory tour：工場見学", "package：包装", "for safety reasons：安全のため", "hair net：ヘアネット", "hand out：配る", "machine：機械"]),
         ]),
    dict(intro="🎧 1回で聞き取れるか、試してみよう。\n今日は「会議の長さ」と「配達業者からの留守電」です。", tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (167, None, "How long will the meeting last?",
              "会議はどのくらい続きますか。", "会議はいつ始まりますか。", "A",
              ["How long ~?：どのくらいの時間〜", "last：続く"]),
             (168, None, "Hello, this is Ken from Quick Delivery. We tried to deliver your package this morning, but no one was home. "
              "We'll try again tomorrow between two and four. If that time doesn't work, please call us back at this number.",
              "クイック配送のケンです。今朝お荷物をお届けにうかがいましたが、ご不在でした。明日の2時から4時の間に再度うかがいます。ご都合が悪ければ、この番号に折り返しお電話ください。",
              "クイック配送のケンです。今朝お荷物をお届けにうかがいましたが、ご不在でした。明日の午前10時から12時の間に再度うかがいます。ご都合が悪ければ、メールでご連絡ください。",
              "A",
              ["deliver：配達する", "package：荷物", "try again：もう一度試みる", "work：(時間などが)都合がよい", "call A back：Aに折り返し電話する"]),
         ]),
    dict(intro="🎧 申し出の言い方、聞き取れる?\n今日は「〜しましょうか?」と「駅のアナウンス」です。", tags="#TOEIC #リスニング #英語学習",
         items=[
             (169, None, "Would you like me to print the report?",
              "報告書を提出しましょうか。", "報告書を印刷しましょうか。", "B",
              ["Would you like me to ~?：〜しましょうか", "print：印刷する"]),
             (170, None, "Attention, passengers. The six-fifteen express to Riverside has been delayed by twenty minutes due to maintenance work. "
              "It will now depart from platform three instead of platform five. We apologize for the inconvenience.",
              "乗客の皆様にお知らせします。6時15分発リバーサイド行きの急行は、点検作業のため10分遅れております。発車は5番線から3番線に変更となります。ご迷惑をおかけして申し訳ございません。",
              "乗客の皆様にお知らせします。6時15分発リバーサイド行きの急行は、点検作業のため20分遅れております。発車は5番線ではなく3番線からとなります。ご迷惑をおかけして申し訳ございません。",
              "B",
              ["passenger：乗客", "express：急行", "be delayed：遅れている", "maintenance work：点検作業", "depart：出発する", "instead of A：Aの代わりに", "inconvenience：不便、迷惑"]),
         ]),
    dict(intro="🎧 否定の疑問文、意外と聞き取りにくい!\n今日は「お昼の注文」と「社内のお祝いのお知らせ」です。", tags="#TOEICリスニング #ビジネス英語 #スキマ時間",
         items=[
             (171, None, "Didn't you already order lunch?",
              "もうお昼を注文しませんでしたか。", "もうお昼を食べませんでしたか。", "A",
              ["Didn't you ~?：〜しなかったのですか", "already：もう、すでに", "order：注文する"]),
             (172, None, "Thank you all for coming today. I'm happy to announce that our new app was downloaded over fifty thousand times in its first week. "
              "To celebrate, we'll have a team dinner next Friday. Please let Mary know by Wednesday if you can join.",
              "お集まりいただきありがとうございます。新しいアプリが最初の1週間で5万回以上ダウンロードされました。お祝いに来週の金曜日、チームで夕食会を開きます。参加できる方は水曜日までにメアリーへ。",
              "お集まりいただきありがとうございます。新しいアプリが最初の1か月で5千回以上ダウンロードされました。お祝いに来週の木曜日、チームで昼食会を開きます。参加できる方は火曜日までにメアリーへ。",
              "A",
              ["announce：発表する、知らせる", "download：ダウンロードする", "celebrate：祝う", "let A know：Aに知らせる", "join：参加する"]),
         ]),
    # ---- 11/16〜(TOEIC Part 3・4 の型:今後の行動・詳細・意図・図表・同僚/B to B/B to C/アナウンス。英文はオリジナル)----
    dict(intro="🎧 1回だけ聞いて、正しい訳を選べる?\n今日は「担当者の確認」と「倉庫の片づけの相談」です。", tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (173, None, "Who's responsible for the new website?",
              "新しいウェブサイトを担当しているのは誰ですか。", "新しいウェブサイトを作ったのは誰ですか。", "A",
              ["be responsible for A：Aを担当している", "website：ウェブサイト"]),
             (174, None, "The heater in the storage room stopped working, and some boxes got damp. "
              "Let's empty the room tomorrow morning and have it checked. I'll e-mail everyone this afternoon.",
              "倉庫のヒーターが動かなくなって、箱がいくつか湿ってしまったよ。明日の夜、部屋を空にして点検してもらおう。今日の午後、みんなに電話しておくね。",
              "倉庫のヒーターが動かなくなって、箱がいくつか湿ってしまったよ。明日の朝、部屋を空にして点検してもらおう。今日の午後、みんなにメールしておくね。",
              "B",
              ["storage room：倉庫、保管室", "stop working：動かなくなる", "damp：湿った", "empty：空にする", "have A checked：Aを点検してもらう"]),
         ]),
    dict(intro="🎧 理由を聞く質問、聞き取れる?\n今日は「早退の理由」と「車に乗せてほしいお願い」です。", tags="#TOEIC #リスニング対策 #スキマ時間",
         items=[
             (175, None, "Why is the café closed today?",
              "今日カフェが混んでいるのはなぜですか。",
              "今日カフェが閉まっているのはなぜですか。",
              "B",
              ["Why ~?：なぜ〜", "closed：閉まっている"]),
             (176, None, "Are you heading downtown? Could you give me a ride? I need to pick up some posters from the print shop before it closes. "
              "If you can't, I'll take a taxi.",
              "繁華街へ行く?乗せてもらえないかな。閉まる前に印刷所でポスターを受け取らないといけなくて。無理ならタクシーで行くよ。",
              "繁華街へ行く?乗せてもらえないかな。閉まる前に郵便局でポスターを送らないといけなくて。無理ならバスで行くよ。",
              "A",
              ["head：向かう", "downtown：繁華街へ", "give A a ride：Aを車に乗せる", "pick up：受け取る", "print shop：印刷所"]),
         ]),
    dict(intro="🎧 言い換えに気づける?\n今日は「会議の時間」と「新しいアプリの広告」です。", tags="#TOEICリスニング #ビジネス英語 #英語学習",
         items=[
             (177, None, "How long will the meeting take?",
              "会議はどれくらい時間がかかりますか。", "会議はいつ始まりますか。", "A",
              ["How long ~?：どれくらい(の時間)", "take：(時間が)かかる"]),
             (178, None, "Tired of planning meals every night? Our new app suggests three healthy recipes each day and orders the ingredients for you. "
              "It's free for the first month, and setting it up only takes five minutes.",
              "毎晩の献立づくりに疲れていませんか。新しいアプリが毎日3つのヘルシーなレシピを提案し、料理も届けます。最初の1年は無料で、設定はたった5分です。",
              "毎晩の献立づくりに疲れていませんか。新しいアプリが毎日3つのヘルシーなレシピを提案し、材料も注文します。最初の1か月は無料で、設定はたった5分です。",
              "B",
              ["be tired of A：Aにうんざりしている", "suggest：提案する", "recipe：レシピ", "ingredient：材料", "set up：設定する"]),
         ]),
    dict(intro="🎧 時間をしっかり聞き取ろう!\n今日は「空いている時間」と「研修の打ち合わせ」です。", tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (179, None, "When are you free this afternoon?",
              "今日の午後、どこにいますか。",
              "今日の午後、いつ空いていますか。",
              "B",
              ["When ~?：いつ〜", "free：空いている、暇な"]),
             (180, None, "Hi, Lisa. Could we meet this afternoon to plan the training for the new staff? "
              "I'm visiting a client until three, so how about three thirty? I'll book the small meeting room.",
              "リサ、今日の午後、新人研修の計画を立てる打ち合わせをしない?3時まで取引先に行っているから、3時半はどう?小さい会議室を予約しておくよ。",
              "リサ、今日の午後、新人研修の計画を立てる打ち合わせをしない?4時まで取引先に行っているから、4時半はどう?大きい会議室を予約しておくよ。",
              "A",
              ["plan：計画する", "training：研修", "new staff：新しい職員", "client：取引先", "book：予約する"]),
         ]),
    dict(intro="🎧 申し出の表現、聞き取れる?\n今日は「手伝いの申し出」と「停電の連絡」です。", tags="#TOEIC #リスニング #英語学習",
         items=[
             (181, None, "Would you like me to carry those boxes?",
              "その箱を私が運びましょうか。", "その箱をどこに置けばいいですか。", "A",
              ["Would you like me to ~?：(私が)〜しましょうか", "carry：運ぶ"]),
             (182, None, "Hello, this is Ben from City Power. We know there's a power outage at your school. "
              "Our crew is on the way and should fix it within two hours. Please keep the backup lights on until then.",
              "シティ電力のベンです。そちらの病院で停電が起きているのは把握しています。作業員が向かっていて、2日以内に直る見込みです。それまで予備の照明をつけておいてください。",
              "シティ電力のベンです。そちらの学校で停電が起きているのは把握しています。作業員が向かっていて、2時間以内に直る見込みです。それまで予備の照明をつけておいてください。",
              "B",
              ["power outage：停電", "crew：作業員", "on the way：向かっている途中", "within：〜以内に", "backup：予備の"]),
         ]),
    dict(intro="🎧 似ている訳にだまされないで!\n今日は「どちらの色がいいか」と「電子レンジ選び」です。", tags="#TOEICリスニング #ビジネス英語 #スキマ時間",
         items=[
             (183, None, "Would you prefer the blue chair or the gray one?",
              "青いいすとグレーのいす、どちらが安いですか。",
              "青いいすとグレーのいす、どちらがいいですか。",
              "B",
              ["prefer：〜のほうを好む", "A or B：AかBか"]),
             (184, None, "We just got a new microwave designed for office kitchens. It comes in black and white. "
              "I'll take the white one. It'll match the fridge we already have.",
              "オフィスのキッチン用に作られた新しい電子レンジが入りました。黒と白があります。白いほうにします。今ある冷蔵庫と合うので。",
              "オフィスのキッチン用に作られた新しい電子レンジが入りました。黒と白があります。黒いほうにします。今ある食器棚と合うので。",
              "A",
              ["microwave：電子レンジ", "design A for B：AをB向けに作る", "come in A：Aの色・型がある", "match：〜と合う", "fridge：冷蔵庫"]),
         ]),
    dict(intro="🎧 アナウンスの冒頭がカギ!\n今日は「遅れの理由」と「フェリーの到着のお知らせ」です。", tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (185, None, "Why was the flight delayed?",
              "なぜ飛行機は遅れたのですか。", "なぜ飛行機は欠航したのですか。", "A",
              ["Why ~?：なぜ〜", "flight：(飛行機の)便", "delayed：遅れた"]),
             (186, None, "On behalf of Blue Bay Ferries, we apologize for our late arrival. A small engine problem was fixed in about fifteen minutes. "
              "Passengers transferring to the airport bus, please use the exit on your left.",
              "ブルーベイ・フェリーを代表し、到着の遅れをおわびします。エンジンの小さな問題は約50分で直りました。空港バスに乗り継ぐ方は、右側の出口をご利用ください。",
              "ブルーベイ・フェリーを代表し、到着の遅れをおわびします。エンジンの小さな問題は約15分で直りました。空港バスに乗り継ぐ方は、左側の出口をご利用ください。",
              "B",
              ["on behalf of A：Aを代表して", "apologize for A：Aをわびる", "arrival：到着", "transfer to A：Aに乗り継ぐ", "exit：出口"]),
         ]),
    dict(intro="🎧 結論が変わるパターンに注意!\n今日は「どこで買えるか」と「配達用の車選び」です。", tags="#TOEIC #リスニング対策 #スキマ時間",
         items=[
             (187, None, "Where can I buy a train ticket?",
              "電車の切符はいくらですか。",
              "電車の切符はどこで買えますか。",
              "B",
              ["Where ~?：どこで〜", "ticket：切符"]),
             (188, None, "Let's buy the van with the longest range for our deliveries. Oh, wait. That model is sold out for months. "
              "Then we'll get the second-best one instead.",
              "配達用に、いちばん走行距離の長いバンを買おう。あ、待って。そのモデルは何か月も売り切れだ。それなら代わりに2番目にいいのにしよう。",
              "配達用に、いちばん値段の安いバンを買おう。あ、待って。そのモデルは何か月も売り切れだ。それなら代わりに2番目にいいのにしよう。",
              "A",
              ["range：(電気自動車の)走行距離", "delivery：配達", "sold out：売り切れの", "second-best：2番目によい", "instead：代わりに"]),
         ]),
    dict(intro="🎧 How の質問、聞き取れる?\n今日は「行き方」と「新製品の発売のお知らせ」です。", tags="#TOEICリスニング #ビジネス英語 #英語学習",
         items=[
             (189, None, "How do you usually get to work?",
              "ふだん、どうやって通勤していますか。", "ふだん、何時に出勤していますか。", "A",
              ["How ~?：どうやって〜", "get to work：職場に着く、通勤する"]),
             (190, None, "Attention, shoppers. Our new line of winter jackets goes on sale today. "
              "Members get twenty percent off until Sunday. You'll find them on the third floor, next to the shoes.",
              "お買い物中の皆様にお知らせです。冬のジャケットの新作が今日発売です。会員の方は日曜日まで30%引きです。2階の靴売り場の隣にございます。",
              "お買い物中の皆様にお知らせです。冬のジャケットの新作が今日発売です。会員の方は日曜日まで20%引きです。3階の靴売り場の隣にございます。",
              "B",
              ["Attention, shoppers.：お買い物中の皆様にお知らせです", "line：(商品の)シリーズ", "go on sale：発売される", "percent off：〜%引き", "next to A：Aの隣に"]),
         ]),
    dict(intro="🎧 1回で聞き取れるか、試してみよう。\n今日は「会議の場所」と「意図を問う発言」です。", tags="#TOEICリスニング #TOEIC対策 #英語耳",
         items=[
             (191, None, "Isn't the meeting in Room B today?",
              "今日の会議はB室ですよね、何時からですか。",
              "今日の会議はB室ではないのですか。",
              "B",
              ["Isn't ~?：〜ではないのですか", "room：部屋、会議室"]),
             (192, None, "To use the new system, just scan your card and choose your floor. It only takes a few seconds. "
              "If the screen shows an error, please call the front desk.",
              "新しいシステムを使うには、カードをかざして階を選ぶだけです。ほんの数秒で済みます。画面にエラーが出たら、受付に電話してください。",
              "新しいシステムを使うには、カードをかざして部屋を選ぶだけです。ほんの数分で済みます。画面にエラーが出たら、受付に電話してください。",
              "A",
              ["system：システム", "scan：読み取る、かざす", "choose：選ぶ", "error：エラー", "front desk：受付"]),
         ]),
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「店の場所」と「配送の遅れ」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(193, None, "Where's the nearest post office?", 'いちばん近い郵便局はどこですか。', 'いちばん近い郵便局は何時に開きますか。', 'A', ['nearest：いちばん近い', 'post office：郵便局']), (194, None, "Thank you for calling. Your order was shipped this morning, but because of the snow, it will arrive two days later than planned. We're sorry for the delay.", 'お電話ありがとうございます。ご注文の品は今朝発送しましたが、雨のため、予定より1日遅れて届きます。遅れて申し訳ありません。', 'お電話ありがとうございます。ご注文の品は今朝発送しましたが、雪のため、予定より2日遅れて届きます。遅れて申し訳ありません。', 'B', ['order：注文(品)', 'ship：発送する', 'because of A：Aのため', 'than planned：予定より', 'delay：遅れ'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「依頼への返事」と「社内のお知らせ」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語耳', 'items': [(195, None, 'Could you send me the report by noon?', '正午までに報告書を送ってもらえますか。', '正午に報告書を見せてもらえますか。', 'A', ['Could you ~?：〜してもらえますか', 'by noon：正午までに', 'report：報告書']), (196, None, 'Attention, everyone. The elevators will be closed for repairs on Saturday from nine to five. Please use the stairs on the east side of the building.', '皆さんにお知らせです。土曜日の9時から5時まで、エレベーターは修理のため止まります。建物の西側の階段を使ってください。', '皆さんにお知らせです。土曜日の9時から5時まで、エレベーターは修理のため止まります。建物の東側の階段を使ってください。', 'B', ['attention：お知らせです', 'repair：修理', 'stairs：階段', 'east side：東側'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「予定の確認」と「レストランでの会話」です。', 'tags': '#TOEICリスニング #TOEIC対策 #リスニング', 'items': [(197, None, 'When does the training session start?', '研修はいつ終わりますか。', '研修はいつ始まりますか。', 'B', ['training session：研修(会)', 'start：始まる']), (198, None, "Woman: I'd like to book a table for four this Friday at seven. Man: I'm sorry, we're full at seven. Would eight o'clock work for you? Woman: Yes, that's fine.", '女性:今週の金曜7時に4人で予約したいのですが。男性:すみません、7時は満席です。8時はいかがですか。女性:はい、大丈夫です。', '女性:今週の金曜7時に4人で予約したいのですが。男性:すみません、7時は満席です。9時はいかがですか。女性:はい、大丈夫です。', 'A', ['book a table：席を予約する', 'full：満席の', 'Would A work for you?：Aでご都合はいかがですか'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「提案」と「天気予報」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC730点', 'items': [(199, None, "Why don't we take a short break?", 'なぜ休憩しなかったのですか。', '少し休憩しませんか。', 'B', ["Why don't we ~?：〜しませんか", 'take a break：休憩する']), (200, None, "Here's the weekend weather. Saturday will be sunny and warm, perfect for the city marathon. But on Sunday, expect strong winds and heavy rain in the afternoon.", '週末の天気です。土曜日は晴れて暖かく、市民マラソンにぴったりです。ただ日曜日は、午後に強い風と激しい雨になりそうです。', '週末の天気です。土曜日は晴れて暖かく、市民マラソンにぴったりです。ただ日曜日は、午前に強い風と激しい雨になりそうです。', 'A', ['weekend：週末', 'perfect for A：Aにぴったり', 'expect：予想する', 'heavy rain：大雨'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「持ち主をたずねる」と「新しいサービス」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(201, None, 'Whose jacket is this on the chair?', 'このいすの上のジャケットは誰のですか。', 'このいすの上のジャケットはいくらですか。', 'A', ['whose：誰の', 'jacket：ジャケット']), (202, None, 'Starting next month, our store will offer free delivery on all orders over thirty dollars. Customers can also return items within sixty days.', '来月から、当店では13ドル以上のすべてのご注文が配送無料になります。また、60日以内なら商品を返品できます。', '来月から、当店では30ドル以上のすべてのご注文が配送無料になります。また、60日以内なら商品を返品できます。', 'B', ['starting next month：来月から', 'free delivery：配送無料', 'over A：Aを超える', 'return：返品する', 'within A：A以内に'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「選択の質問」と「出張の相談」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語耳', 'items': [(203, None, 'Would you prefer coffee or tea?', 'コーヒーと紅茶、どちらも好きですか。', 'コーヒーと紅茶、どちらがいいですか。', 'B', ['prefer：〜のほうを好む', 'A or B：AかB']), (204, None, "Man: Are you flying to Osaka for the conference? Woman: No, I'm taking the train. It's cheaper, and I can work on my laptop on the way.", '男性:会議には飛行機で大阪へ行くの?女性:いいえ、電車で行きます。安いし、途中でパソコンで仕事ができるから。', '男性:会議には飛行機で大阪へ行くの?女性:いいえ、車で行きます。安いし、途中でパソコンで仕事ができるから。', 'A', ['fly to A：飛行機でAへ行く', 'conference：会議', 'cheaper：より安い', 'on the way：途中で'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「場所の質問」と「イベントの案内」です。', 'tags': '#TOEICリスニング #TOEIC対策 #リスニング', 'items': [(205, None, 'Where did you put the extra chairs?', '余分ないすはいくつありますか。', '余分ないすはどこに置きましたか。', 'B', ['put：置く', 'extra：余分の、予備の']), (206, None, 'Thank you for coming to our food festival. Over forty local restaurants are here today. Tickets for the cooking show are available at the main gate.', 'フードフェスティバルにお越しいただきありがとうございます。今日は14以上の地元のレストランが来ています。料理ショーのチケットは正門でお求めいただけます。', 'フードフェスティバルにお越しいただきありがとうございます。今日は40以上の地元のレストランが来ています。料理ショーのチケットは正門でお求めいただけます。', 'B', ['local：地元の', 'available：手に入る', 'main gate：正門'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「手伝いの申し出」と「留守番電話」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC730点', 'items': [(207, None, 'Do you need any help with those boxes?', 'その箱を運ぶのを手伝いましょうか。', 'その箱はどこで買えますか。', 'A', ['need help with A：Aの手伝いが必要だ', 'box：箱']), (208, None, "Hi, this is Lisa from Green Dental Clinic. I'm calling to remind you of your appointment tomorrow at ten thirty. If you need to change the time, please call us back.", 'こんにちは、グリーン歯科のリサです。明日2時半のご予約の確認でお電話しました。時間を変更する場合は、折り返しお電話ください。', 'こんにちは、グリーン歯科のリサです。明日10時半のご予約の確認でお電話しました。時間を変更する場合は、折り返しお電話ください。', 'B', ['dental clinic：歯科医院', 'remind A of B：AにBを念押しする', 'appointment：予約', 'call back：折り返し電話する'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「理由の質問」と「オフィスの引っ越し」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(209, None, 'Why was the flight delayed?', 'なぜ飛行機は遅れたのですか。', '飛行機はどのくらい遅れたのですか。', 'A', ['why：なぜ', 'delayed：遅れた']), (210, None, 'Woman: When are we moving to the new office? Man: At the end of March. The new building is closer to the station, so commuting will be easier.', '女性:新しいオフィスにはいつ引っ越すの?男性:3月の終わりだよ。新しいビルは駅に近いから、通勤が楽になるね。', '女性:新しいオフィスにはいつ引っ越すの?男性:5月の終わりだよ。新しいビルは駅に近いから、通勤が楽になるね。', 'A', ['move to A：Aに移る', 'at the end of A：Aの終わりに', 'closer to A：Aにより近い', 'commute：通勤する'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「確認の質問」と「ツアーの案内」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語耳', 'items': [(211, None, 'Have you finished the sales report yet?', '売上報告書はもう読みましたか。', '売上報告書はもう書き終わりましたか。', 'B', ['finish：終える', 'sales report：売上報告書', 'yet：もう(疑問文で)']), (212, None, "Welcome aboard. Our boat tour will last about ninety minutes. Please stay seated while we're moving, and feel free to take pictures from the upper deck.", 'ご乗船ありがとうございます。ボートツアーは約19分です。動いている間は座ったままでいてください。写真は上のデッキからご自由にどうぞ。', 'ご乗船ありがとうございます。ボートツアーは約90分です。動いている間は座ったままでいてください。写真は上のデッキからご自由にどうぞ。', 'B', ['welcome aboard：ご乗船ありがとうございます', 'last：続く', 'stay seated：座ったままでいる', 'feel free to do：自由に〜してよい', 'upper deck：上のデッキ'])]},
]

REELS += [
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「いくら?の質問」と「ジムの学生割引」です。', tags='#TOEICリスニング #英語耳 #聞き流し',
         items=[
             (285, None, 'How much is the delivery fee for this order?', 'この注文の配達料はいくらですか。', 'この注文の割引はいくらですか。', 'A',
              ['delivery fee：配達料', 'order：注文', 'How much is ~?：〜はいくらですか']),
             (286, None, "Woman: I'd like to sign up for the gym. Is there a student discount? Man: Yes, students get twenty percent off. Just show your ID at the front desk.",
              '女性:ジムに入会したいのですが、学生割引はありますか。男性:はい、学生は30%引きです。受付で学生証を見せてください。',
              '女性:ジムに入会したいのですが、学生割引はありますか。男性:はい、学生は20%引きです。受付で学生証を見せてください。', 'B',
              ['sign up for A：Aに申し込む', '~ percent off：〜%引き', 'front desk：受付']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「道をたずねる質問」と「雪の交通情報」です。', tags='#TOEIC #リスニング #英語耳',
         items=[
             (287, None, 'Could you tell me where the nearest post office is?', 'いちばん近い銀行がどこか教えてもらえますか。', 'いちばん近い郵便局がどこか教えてもらえますか。', 'B',
              ['Could you tell me ~?：〜を教えてもらえますか', 'nearest：いちばん近い', 'post office：郵便局']),
             (288, None, 'Good morning. Because of heavy snow, the Route 9 bridge is closed until noon. Drivers heading downtown should take the river road instead.',
              'おはようございます。大雪のため、9号線の橋は正午まで通行止めです。中心街へ向かう方は、川沿いの道をご利用ください。',
              'おはようございます。大雪のため、9号線の橋は夕方まで通行止めです。中心街へ向かう方は、川沿いの道をご利用ください。', 'A',
              ['because of A：Aのため', 'head downtown：中心街へ向かう', 'instead：代わりに']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どのバス?の質問」と「駐車場の相談」です。', tags='#TOEICリスニング #TOEIC600点 #英語学習',
         items=[
             (289, None, 'Which bus goes to City Hall?', 'どのバスが市役所に行きますか。', 'どのバスが市立病院に行きますか。', 'A',
              ['Which A ~?：どのAが〜', 'go to A：Aに行く', 'City Hall：市役所']),
             (290, None, "Man: Is there any parking near the concert hall? Woman: There's a lot behind the hall, but it fills up fast. You'd better take the subway.",
              '男性:コンサートホールの近くに駐車場はありますか。女性:ホールの裏にありますが、すぐいっぱいになります。バスで行ったほうがいいですよ。',
              '男性:コンサートホールの近くに駐車場はありますか。女性:ホールの裏にありますが、すぐいっぱいになります。地下鉄で行ったほうがいいですよ。', 'B',
              ['parking (lot)：駐車場', 'fill up：いっぱいになる', "You'd better ~：〜したほうがいい"]),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「〜しなかった?の質問」と「工場見学」です。', tags='#TOEIC #英語耳 #リスニング対策',
         items=[
             (291, None, "Didn't you order the blue chairs?", '青い机を注文しませんでしたか。', '青いいすを注文しませんでしたか。', 'B',
              ["Didn't you ~?：〜しなかったのですか", 'order：注文する', 'chair：いす']),
             (292, None, 'Welcome to our chocolate factory. Please wear these hairnets during the tour. At the end, you can taste three kinds of chocolate in our shop.',
              'チョコレート工場へようこそ。見学中はこのヘアネットをつけてください。最後に、お店で3種類のチョコレートを味見できます。',
              'チョコレート工場へようこそ。見学中はこのヘアネットをつけてください。最後に、お店で5種類のチョコレートを味見できます。', 'A',
              ['during the tour：見学中', 'at the end：最後に', 'taste：味見する']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「なぜ?の質問」と「本の貸し出し延長」です。', tags='#TOEICリスニング #英語耳 #TOEIC',
         items=[
             (293, None, 'Why is the elevator out of service today?', 'なぜ今日はエスカレーターが止まっているのですか。', 'なぜ今日はエレベーターが止まっているのですか。', 'B',
              ['out of service：運転休止中', 'Why ~?：なぜ〜', 'elevator：エレベーター']),
             (294, None, "Woman: Can I renew this book online? Man: Yes, you can renew it twice on our website, but not if someone else has reserved it.",
              '女性:この本はネットで延長できますか。男性:はい、ウェブサイトで2回まで延長できます。ただし、ほかの人が予約していたらできません。',
              '女性:この本はネットで延長できますか。男性:はい、ウェブサイトで1回まで延長できます。ただし、ほかの人が予約していたらできません。', 'A',
              ['renew：(貸し出しを)延長する', 'twice：2回', 'reserve：予約する']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どっちがいい?の質問」と「美容院の留守番電話」です。', tags='#TOEIC #TOEICリスニング #英語学習',
         items=[
             (295, None, 'Would you rather sit by the window or near the door?', '窓ぎわと通路側、どちらに座りたいですか。', '窓ぎわと入り口の近く、どちらに座りたいですか。', 'B',
              ['Would you rather ~?：どちらかといえば〜したいですか', 'by the window：窓ぎわに', 'near the door：入り口の近くに']),
             (296, None, "Hi, this is Amy from Bloom Hair Salon. Your stylist is sick tomorrow, so we'd like to move your appointment to Thursday at two. Please call us back.",
              'ブルーム美容院のエイミーです。明日は担当の美容師が体調不良のため、ご予約を木曜日の2時に変更させてください。折り返しお電話ください。',
              'ブルーム美容院のエイミーです。明日は担当の美容師が体調不良のため、ご予約を火曜日の2時に変更させてください。折り返しお電話ください。', 'A',
              ['stylist：美容師', 'move A to B：AをBに変える', 'call A back：Aに折り返し電話する']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「もう届いた?の質問」と「駅のアナウンス」です。', tags='#TOEICリスニング #聞き流し #英語耳',
         items=[
             (297, None, 'Has the package from Tokyo arrived yet?', '大阪からの荷物はもう届きましたか。', '東京からの荷物はもう届きましたか。', 'B',
              ['package：荷物、小包', 'arrive：届く', 'yet：(疑問文で)もう']),
             (298, None, 'Attention, passengers. The next train to Riverside will arrive on Platform 4 instead of Platform 2. We apologize for the change.',
              'お客さまにお知らせします。リバーサイド行きの次の電車は、2番線ではなく4番線に到着します。変更をおわびいたします。',
              'お客さまにお知らせします。リバーサイド行きの次の電車は、2番線ではなく3番線に到着します。変更をおわびいたします。', 'A',
              ['platform：(駅の)〜番線', 'instead of A：Aではなく', 'apologize for A：Aをおわびする']),
         ]),
]
REELS += [
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「選ぶ質問」と「会場の相談」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(213, None, 'Should we hold the training session on Monday or Tuesday?', '研修は月曜と火曜のどちらにしましょうか。', '研修は月曜と木曜のどちらにしましょうか。', 'A', ['hold：〜を開く、行う', 'training session：研修']), (214, None, "Woman: The conference room on the third floor is too small for thirty people. Man: Then let's book the hall on the first floor instead.", '女性:3階の会議室は30人には狭すぎます。男性:では、代わりに1階のホールを予約しましょう。', '女性:3階の会議室は13人には狭すぎます。男性:では、代わりに1階のホールを予約しましょう。', 'A', ['conference room：会議室', 'too small for A：Aには狭すぎる', 'book：〜を予約する', 'instead：代わりに'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「可能かどうかの質問」と「遅れのおわび」です。', 'tags': '#TOEICリスニング #TOEIC600点 #リスニング', 'items': [(215, None, 'Is it possible to change my seat to an aisle seat?', '席を窓側に替えてもらうことはできますか。', '席を通路側に替えてもらうことはできますか。', 'B', ['Is it possible to do?：〜することはできますか', 'aisle seat：通路側の席']), (216, None, "Good morning, everyone. I'm sorry for the late start. The train I was on stopped for twenty minutes because of heavy snow. Let's begin with the sales results from last month.", 'おはようございます。開始が遅れてすみません。乗っていた電車が大雪で20分止まりました。では先月の売上結果から始めましょう。', 'おはようございます。開始が遅れてすみません。乗っていた電車が大雨で20分止まりました。では先月の売上結果から始めましょう。', 'A', ['late start：開始の遅れ', 'because of A：Aのせいで', 'heavy snow：大雪', 'sales results：売上結果'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どのくらいの質問」と「ジムの案内」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC対策', 'items': [(217, None, 'How long will the repairs take?', '修理にはどのくらい時間がかかりますか。', '修理にはいくらかかりますか。', 'A', ['How long ～?：どのくらいの時間', 'repair：修理']), (218, None, 'Welcome to City Fitness. The pool is closed this week for cleaning, but the gym on the second floor is open as usual. Towels are available at the front desk for free.', 'シティ・フィットネスへようこそ。プールは今週清掃のため閉まっていますが、2階のジムは通常どおり開いています。タオルは受付で無料で借りられます。', 'シティ・フィットネスへようこそ。プールは今週清掃のため閉まっていますが、3階のジムは通常どおり開いています。タオルは受付で無料で借りられます。', 'A', ['closed for A：Aのため閉まっている', 'as usual：いつもどおり', 'available：利用できる', 'for free：無料で'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「誰の質問」と「注文のトラブル」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語学習', 'items': [(219, None, 'Who is in charge of the new project?', '新しいプロジェクトの担当者は誰ですか。', '新しいプロジェクトの締め切りはいつですか。', 'A', ['be in charge of A：Aを担当している', 'project：計画、事業']), (220, None, "Man: The printer paper we ordered hasn't arrived yet. Woman: I'll call the supplier right away and ask when it will be delivered.", '男性:注文したプリンター用紙がまだ届いていません。女性:すぐに業者に電話して、いつ届くか聞いてみます。', '男性:注文したプリンター用紙がまだ届いていません。女性:明日業者に電話して、いつ届くか聞いてみます。', 'A', ['order：〜を注文する', 'arrive：届く', 'supplier：供給業者', 'right away：すぐに', 'deliver：〜を配達する'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「否定の質問」と「お店のお知らせ」です。', 'tags': '#TOEICリスニング #リスニング #英語耳', 'items': [(221, None, "Didn't you get the e-mail about the schedule change?", '予定変更についてのメールを受け取りませんでしたか。', '予定変更についての手紙を受け取りませんでしたか。', 'A', ["Didn't you ～?：〜しなかったのですか", 'schedule change：予定の変更']), (222, None, 'Attention, shoppers. Our store will close one hour early today, at eight P.M., because of a power inspection. We apologize for any inconvenience.', 'お客さまにお知らせします。本日は電気設備の点検のため、1時間早い午後8時に閉店いたします。ご不便をおかけして申し訳ありません。', 'お客さまにお知らせします。本日は電気設備の点検のため、1時間早い午後7時に閉店いたします。ご不便をおかけして申し訳ありません。', 'A', ['Attention, shoppers：お客さまにお知らせします', 'close early：早く閉まる', 'inspection：点検', 'inconvenience：不便'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「提案の質問」と「出張の相談」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(223, None, "Why don't we take a short break?", '少し休憩しませんか。', '少し散歩しませんか。', 'A', ["Why don't we ～?：〜しませんか", 'take a break：休憩する']), (224, None, "Woman: Are you flying to Osaka for the client meeting? Man: No, I'm taking the bullet train. It's faster from the city center.", '女性:取引先との会議で大阪へは飛行機で行くの?男性:いや、新幹線で行くよ。都心からだとその方が速いんだ。', '女性:取引先との会議で大阪へは飛行機で行くの?男性:いや、夜行バスで行くよ。都心からだとその方が速いんだ。', 'A', ['fly to A：飛行機でAへ行く', 'client：取引先、顧客', 'bullet train：新幹線', 'city center：都心'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「場所の質問」と「留守番電話」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語耳', 'items': [(225, None, 'Where can I find the paper towels?', 'ペーパータオルはどこにありますか。', 'ペーパータオルはいつ届きますか。', 'A', ['Where can I find A?：Aはどこにありますか', 'paper towel：ペーパータオル']), (226, None, "Hi, this is Lisa from Green Dental Clinic. I'm calling to remind you of your appointment tomorrow at three. If you need to reschedule, please call us back before noon.", 'こんにちは、グリーン歯科のリサです。明日3時のご予約の確認でお電話しました。日時の変更が必要な場合は、正午までに折り返しお電話ください。', 'こんにちは、グリーン歯科のリサです。明日3時のご予約の確認でお電話しました。日時の変更が必要な場合は、夕方までに折り返しお電話ください。', 'A', ['remind A of B：AにBを思い出させる', 'appointment：予約', 'reschedule：日時を変更する', 'call back：折り返し電話する'])]},
]
REELS += [
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どちらかを選ぶ質問」と「自転車の返却」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(227, None, 'Would you like the receipt by e-mail or on paper?', 'レシートはメールと紙のどちらがよろしいですか。', 'レシートはメールとファックスのどちらがよろしいですか。', 'A', ['receipt：レシート、領収書', 'by e-mail：メールで', 'on paper：紙で']), (228, None, "Man: The bike-share station near the park is full, so I can't return my bike. Woman: There's another station behind city hall. It usually has plenty of space.", '男性:公園の近くの自転車シェアの駐輪場がいっぱいで、自転車を返せないんだ。女性:図書館の裏にも駐輪場があるよ。たいてい空いているよ。', '男性:公園の近くの自転車シェアの駐輪場がいっぱいで、自転車を返せないんだ。女性:市役所の裏にも駐輪場があるよ。たいてい空いているよ。', 'B', ['bike-share：自転車シェア', 'full：いっぱいの', 'return：〜を返す', 'city hall：市役所', 'plenty of A：たくさんのA'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「いつの質問」と「美術館の案内」です。', 'tags': '#TOEICリスニング #TOEIC600点 #リスニング', 'items': [(229, None, 'When does the photography workshop start?', '写真のワークショップはいつ終わりますか。', '写真のワークショップはいつ始まりますか。', 'B', ['photography：写真撮影', 'workshop：講習会']), (230, None, 'Welcome to the Harbor History Museum. Audio guides are available in five languages at the counter next to the gift shop. Please return them before you leave.', 'ハーバー歴史博物館へようこそ。音声ガイドは5か国語で、売店のとなりのカウンターで借りられます。お帰りの前にご返却ください。', 'ハーバー歴史博物館へようこそ。音声ガイドは5か国語で、入口のとなりのカウンターで借りられます。お帰りの前にご返却ください。', 'A', ['audio guide：音声ガイド', 'available：利用できる', 'gift shop：売店', 'return：〜を返す'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜ですよね?の質問」と「鍵のあずけ先」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC対策', 'items': [(231, None, "The new copier is easier to use, isn't it?", '新しいコピー機は使いやすいですよね。', '新しいコピー機は安いですよね。', 'A', ["～, isn't it?：〜ですよね", 'copier：コピー機', 'easy to use：使いやすい']), (232, None, "Woman: I'll be away for a week. Could you water my plants while I'm gone? Man: Sure. Just leave the key in my mailbox.", '女性:1週間留守にするの。いない間、植物に水をあげてくれる?男性:いいよ。鍵は玄関マットの下に置いておいて。', '女性:1週間留守にするの。いない間、植物に水をあげてくれる?男性:いいよ。鍵はうちの郵便受けに入れておいて。', 'B', ['be away：留守にする', 'water：〜に水をやる', 'while I am gone：私がいない間', 'mailbox：郵便受け'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「誰の質問」と「料理教室の留守電」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語学習', 'items': [(233, None, "Who's giving the welcome speech at the ceremony?", '式典で歓迎のあいさつをするのは誰ですか。', '式典で閉会のあいさつをするのは誰ですか。', 'A', ["Who's ～?：誰が〜しますか(Who is の短縮)", 'welcome speech：歓迎のあいさつ', 'ceremony：式典']), (234, None, "Hello, this is Mike from Sunny Kitchen Cooking School. Saturday's bread class has been moved to Sunday at ten. Please remember to bring an apron. Call us if the new time doesn't work for you.", 'こんにちは、サニーキッチン料理教室のマイクです。土曜日のパン教室は日曜日の10時に変更になりました。エプロンを忘れずにお持ちください。新しい時間のご都合が悪ければお電話ください。', 'こんにちは、サニーキッチン料理教室のマイクです。土曜日のパン教室は日曜日の10時に変更になりました。タオルを忘れずにお持ちください。新しい時間のご都合が悪ければお電話ください。', 'A', ['be moved to A：Aに変更される', 'remember to do：忘れずに〜する', 'apron：エプロン', "work for A：Aにとって都合がよい"])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どのくらいの間隔?」と「ケーキの注文」です。', 'tags': '#TOEICリスニング #リスニング #英語耳', 'items': [(235, None, 'How often does the shuttle bus run?', 'シャトルバスは何時に出ますか。', 'シャトルバスはどのくらいの間隔で走っていますか。', 'B', ['How often ～?：どのくらいの頻度で', 'shuttle bus：シャトルバス', 'run：(乗り物が)運行する']), (236, None, "Man: I'd like to order a cake for twenty people for Friday. Woman: Sure. Chocolate or strawberry? Man: Strawberry, please. And could you write \"Happy Retirement\" on it?", '男性:金曜日に20人分のケーキを注文したいのですが。女性:かしこまりました。チョコレートといちご、どちらにしますか。男性:いちごでお願いします。それと「定年退職おめでとう」と書いてもらえますか。', '男性:金曜日に20人分のケーキを注文したいのですが。女性:かしこまりました。チョコレートといちご、どちらにしますか。男性:いちごでお願いします。それと「お誕生日おめでとう」と書いてもらえますか。', 'A', ['order：〜を注文する', 'for twenty people：20人分の', 'retirement：退職'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「まだ〜してないの?」と「花火大会のお知らせ」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(237, None, "Haven't you been to the new aquarium yet?", '新しい動物園にはまだ行っていないのですか。', '新しい水族館にはまだ行っていないのですか。', 'B', ["Haven't you ～?：〜していないのですか", 'aquarium：水族館']), (238, None, "Attention, visitors. Tonight's fireworks show will start at seven thirty, thirty minutes later than planned, because of strong wind. Food stands near the east gate will stay open until nine.", 'ご来場の皆さまにお知らせします。今夜の花火は強風のため、予定より30分遅れて7時半に始まります。東門の近くの屋台は9時まで営業しています。', 'ご来場の皆さまにお知らせします。今夜の花火は強風のため、予定より30分遅れて7時半に始まります。西門の近くの屋台は9時まで営業しています。', 'A', ['fireworks show：花火大会', 'than planned：予定より', 'food stand：屋台', 'stay open：営業を続ける'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜しない?の提案」と「レンタカーの受付」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語耳', 'items': [(239, None, "Why don't we split the cost of the gift?", 'プレゼントの費用を割り勘にしませんか。', '食事の費用を割り勘にしませんか。', 'A', ["Why don't we ～?：〜しませんか", 'split：〜を分ける', 'cost：費用']), (240, None, "Woman: I'd like to rent a car for three days. Man: I'm sorry, we only have a small car left. Is that OK? Woman: That's fine. I'm traveling alone.", '女性:3日間車を借りたいのですが。男性:申し訳ありません、小さい車しか残っていません。よろしいですか。女性:大丈夫です。家族で旅行するので。', '女性:3日間車を借りたいのですが。男性:申し訳ありません、小さい車しか残っていません。よろしいですか。女性:大丈夫です。ひとり旅なので。', 'B', ['rent：〜を借りる', 'left：残っている', 'travel alone：ひとりで旅行する'])]},
]



def background():
    x = np.linspace(0, 1, W)[None, :, None]
    row = np.array(LEFT)[None, None, :] * (1 - x) + np.array(RIGHT)[None, None, :] * x
    return Image.fromarray(np.repeat(row, H, axis=0).astype(np.uint8))


BG = background()
NO_BREAK_START = "、。?!)」ーぁぃぅぇぉっゃゅょァィゥェォッャュョ"


def wrap_chars(d, text, f, width, track):
    """1文字ずつ詰めて折り返す(元動画と同じ)。句読点や小さい字は行頭に来ないようにする。"""
    lines, cur = [], ""
    for ch in text:
        if cur and qb.spaced_width(d, cur + ch, f, track) > width and ch not in NO_BREAK_START:
            lines.append(cur)
            cur = ""
        cur += ch
    return lines + [cur] if cur else lines


def bold(d, xy, text, f, track):
    """字間をあけて、少し太く(1px ずらして重ねる)書く。"""
    for dx in (0, 0.7):
        qb.spaced(d, (xy[0] + dx, xy[1]), text, f, INK, track)


def mic(d, cx, cy):
    w = (255, 255, 255)
    d.ellipse([cx - 131, cy - 131, cx + 131, cy + 131], outline=w, width=7)
    d.rounded_rectangle([cx - 28, cy - 84, cx + 28, cy + 22], radius=28, outline=w, width=8)
    d.line([(cx - 28, cy - 22), (cx + 28, cy - 22)], fill=w, width=7)
    d.arc([cx - 58, cy - 44, cx + 58, cy + 56], 0, 180, fill=w, width=8)
    d.line([(cx, cy + 56), (cx, cy + 84)], fill=w, width=8)
    d.line([(cx - 38, cy + 86), (cx + 38, cy + 86)], fill=w, width=8)


def countdown(img, t):
    """白い円盤に 3・2・1。まわりの細い輪が回る。下に影。"""
    cx, cy = 190, 971
    n = 3 if t < 0.5 else 2 if t < 1.5 else 1
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([cx - 52, cy - 46, cx + 52, cy + 58], fill=(20, 40, 50, 190))
    img.paste(shadow.filter(ImageFilter.GaussianBlur(5)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], fill=(246, 246, 246))
    d.arc([cx - 50, cy - 50, cx + 50, cy + 50], 15, 165, fill=(120, 130, 135), width=5)
    a = (t * 360) % 360
    d.arc([cx - 70, cy - 70, cx + 70, cy + 70], a, a + 300, fill=(255, 255, 255), width=3)
    d.text((cx, cy + 2), str(n), font=DIGIT, fill=INK, anchor="mm")


def frame(item, stage, t=0.0, fade=1.0):
    no, _, _, opt_a, opt_b = item[:5]
    img = BG.copy()
    d = ImageDraw.Draw(img)
    d.text((110, 176), str(no), font=NUM, fill=INK, anchor="ls")
    for dx in (0, 1):  # 元動画の文字は少し太いので、1px ずらして重ねる
        d.text((86 + dx, 450), "リスニング問題", font=TITLE, fill=INK, anchor="ls")
    foot_y = 988
    if stage == "count":
        countdown(img, t)
        return img
    if stage == "mic":
        mic(d, 360, 711)
    else:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        a_lines = wrap_chars(ld, f"A) {opt_a}", OPT, 540, 2.5)
        b_lines = wrap_chars(ld, f"B) {opt_b}", OPT, 540, 2.5)
        y = 591 if len(a_lines) == 1 else 568
        for line in a_lines:
            bold(ld, (104, y), line, OPT, 2.5)
            y += 37.5
        y += 128 - 37.5 + 24
        for line in b_lines:
            bold(ld, (104, y), line, OPT, 2.5)
            y += 37.5
        foot_y = max(988, int(y - 37.5 + 131 + 33))
        if fade < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * fade)))
        img.paste(layer, (0, 0), layer)
    bold(d, (104, foot_y), "→ 答えは【説明・コメント欄】", FOOT, 5.0)
    return img


def build(items, out):
    cd, _ = sf.read(COUNTDOWN, dtype="float32")
    if cd.ndim > 1:
        cd = cd.mean(axis=1)
    scenes, track = [], np.zeros(int(SR * 60), np.float32)

    def put(a, t):
        i = int(t * SR)
        track[i:i + len(a)] += a[:len(track) - i]

    t = 0.0
    for k, item in enumerate(items):
        vid = item[1] or voice_for(item[0], k)[0]
        voice = qb.tts(vid, item[2], SPEED)
        if k == 1:
            t = max(t, Q2_AT)
        put(cd, t)
        scenes.append((t, item, "count"))
        t += CD
        scenes.append((t, item, "mic"))
        t += VOICE_IN[k]
        put(voice, t)
        t += len(voice) / SR + OPT_AFTER
        scenes.append((t, item, "opt" if k == 0 else "opt_fade"))
        if k == 0:
            t += 2.9  # 2問目まで最低これだけ見せる
    end = scenes[-1][0] + max(4.0, PER_CHAR * max(len(items[-1][3]), len(items[-1][4])))
    track = track[:int(end * SR)]
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        sf.write(wav.name, track, SR)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-i", wav.name, "-map", "0:v", "-map", "1:a", "-t", f"{end:.2f}", "-c:v", "libx264",
                              "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)],
                             stdin=subprocess.PIPE)
        still = {}
        for i in range(int(round(end * FPS))):
            now = i / FPS
            start, item, stage = [s for s in scenes if s[0] <= now + 1e-6][-1]
            if stage == "count":
                img = frame(item, "count", now - start)
            elif stage == "opt_fade" and now - start < OPT_FADE:
                img = frame(item, "opt", fade=(now - start) / OPT_FADE)
            else:
                key = (item[0], stage)
                if key not in still:
                    still[key] = frame(item, "opt" if stage.startswith("opt") else stage)
                img = still[key]
            p.stdin.write(img.tobytes())
        p.stdin.close()
        p.wait()
    print(f"✓ {out}({end:.2f}秒)")
    for start, item, stage in scenes:
        print(f"  {start:6.2f}  {item[0]} {stage}")


def accent_line(items):
    """説明欄の前半に添える「今回の音声」。"""
    return "🔊 今回の音声:" + " / ".join(f"{no} {voice_for(no, k)[2]} {voice_for(no, k)[3]}" if not item[1] else str(no)
                                      for k, item in enumerate(items) for no in [item[0]])


def answer_text(items):
    """説明欄(キャプション)の後半に入れる答え。元の投稿と同じ形。空行には全角スペースを入れる(Instagram が空行を詰めるため)。"""
    sp = "\u3000\u3000"
    out = [sp, "--------------------------------------"]
    for no, _, en, a, b, ans, words in items:
        out += [f"【{no}】", en, a if ans == "A" else b, sp, *words, sp, f" {sp}", f"{ans}が正解。",
                "--------------------------------------"]
    return "\n".join(out)


def caption(reel):
    """説明欄の全文:紹介文 → 今回の音声 → ハッシュタグ → 答え(元の投稿と同じ形)。"""
    return "\n".join([reel["intro"], accent_line(reel["items"]), "\u3000\u3000", reel["tags"], answer_text(reel["items"])])


REELS += [
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どこにある?の質問」と「ホテルの延泊」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(241, None, 'Where can I find the printer ink?', 'プリンターのインクはどこにありますか。', 'プリンターの紙はどこにありますか。', 'A', ['Where can I find ～?：〜はどこにありますか', 'printer ink：プリンターのインク', 'find：見つける']), (242, None, "Man: I'd like to stay one more night. Is my room still available? Woman: Let me check. Yes, you can keep the same room. Man: Great. Then I'll check out on Sunday.", '男性:もう1泊したいのですが。部屋はまだ空いていますか。女性:確認します。はい、同じお部屋のままで大丈夫です。男性:よかった。では土曜にチェックアウトします。', '男性:もう1泊したいのですが。部屋はまだ空いていますか。女性:確認します。はい、同じお部屋のままで大丈夫です。男性:よかった。では日曜にチェックアウトします。', 'B', ['stay one more night：もう1泊する', 'available：空いている', 'check out：チェックアウトする'])]},
]

REELS += [
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜できますか?の質問」と「会議室の機械トラブル」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(243, None, 'Is it possible to change my seat to an aisle seat?', '席を通路側に変えることはできますか。', '席を窓側に変えることはできますか。', 'A', ['Is it possible to ～?：〜できますか', 'aisle seat：通路側の席', 'change A to B：AをBに変える']), (244, None, "Woman: The projector in Room B isn't working again. Man: I'll call the technician. Can we use Room C for now? Woman: Sure, I'll move everyone there.", '女性:B会議室のプロジェクターがまた動きません。男性:技術者に電話します。今はD会議室を使えますか。女性:ええ、みんなをそちらへ移します。', '女性:B会議室のプロジェクターがまた動きません。男性:技術者に電話します。今はC会議室を使えますか。女性:ええ、みんなをそちらへ移します。', 'B', ["isn't working：動かない、故障している", 'technician：技術者', 'for now：今のところは'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どちらにする?の質問」と「空港のアナウンス」です。', 'tags': '#TOEICリスニング #TOEIC600点 #リスニング', 'items': [(245, None, 'Should I send the documents by mail or bring them in person?', '書類はファクスで送りますか、それとも直接持っていきますか。', '書類は郵送しますか、それとも直接持っていきますか。', 'B', ['A or B?：AですかBですか', 'by mail：郵送で', 'in person：直接、本人が']), (246, None, 'Attention, passengers on Flight 208 to Sydney. Your departure gate has changed to Gate 14. Please show your boarding pass and ID at the gate.', 'シドニー行き208便をご利用のお客様にお知らせします。出発ゲートは14番に変更になりました。ゲートで搭乗券と身分証をご提示ください。', 'シドニー行き208便をご利用のお客様にお知らせします。出発ゲートは40番に変更になりました。ゲートで搭乗券と身分証をご提示ください。', 'A', ['departure gate：出発ゲート', 'boarding pass：搭乗券', 'ID：身分証'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜できた?の質問」と「雑誌の締め切り」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC対策', 'items': [(247, None, 'Did you get a chance to read my report?', '私の報告書を読む時間はありましたか。', '私の報告書を書く時間はありましたか。', 'A', ['get a chance to do：〜する機会がある', 'report：報告書', 'Did you ～?：〜しましたか']), (248, None, "Man: The article about local cafés is almost done. Woman: Great, but the deadline was moved up to Thursday. Man: Then I'll ask Ken to take the photos.", '男性:地元のカフェの記事はほぼできました。女性:よかった。でも、締め切りが金曜に早まったの。男性:では、写真はケンに頼みます。', '男性:地元のカフェの記事はほぼできました。女性:よかった。でも、締め切りが木曜に早まったの。男性:では、写真はケンに頼みます。', 'B', ['article：記事', 'move up：(予定を)早める', 'deadline：締め切り'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「困りごとを伝える文」と「修理店の留守番電話」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語学習', 'items': [(249, None, "I can't log in to the company website.", '会社のウェブサイトが見つかりません。', '会社のウェブサイトにログインできません。', 'B', ['log in to A：Aにログインする', "can't ～：〜できない", 'company website：会社のウェブサイト']), (250, None, "Hello, this is Bright Auto Repair. Your car is ready to be picked up. We're open until seven tonight, and the total is 180 dollars.", 'こちらはブライト自動車修理です。お車の引き取りの準備ができました。今夜7時まで営業しており、合計は180ドルです。', 'こちらはブライト自動車修理です。お車の引き取りの準備ができました。今夜9時まで営業しており、合計は180ドルです。', 'A', ['be ready to be picked up：引き取りの準備ができている', 'until ～：〜まで', 'total：合計'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「誰が担当?の質問」と「新しい職場の初日」です。', 'tags': '#TOEICリスニング #TOEIC対策 #リスニング', 'items': [(251, None, "Who's in charge of ordering office supplies?", '事務用品の配達の担当は誰ですか。', '事務用品の注文の担当は誰ですか。', 'B', ['be in charge of A：Aを担当している', 'order：注文する', 'office supplies：事務用品']), (252, None, "Woman: Welcome to the team! This is your desk. Man: Thanks. I've never used this design software before, though. Woman: Don't worry. Lisa will show you how it works this afternoon.", '女性:チームへようこそ!ここがあなたの席です。男性:ありがとうございます。ただ、このデザインソフトは使ったことがないんです。女性:大丈夫。今日の午後、リサが使い方を教えてくれます。', '女性:チームへようこそ!ここがあなたの席です。男性:ありがとうございます。ただ、このデザインソフトは使ったことがないんです。女性:大丈夫。明日の午後、リサが使い方を教えてくれます。', 'A', ["I've never used A：Aを使ったことがない", 'show you how it works：使い方を教える', 'though：(文末で)でも'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どのくらいかかる?の質問」と「映画祭のお知らせ」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC600点', 'items': [(253, None, 'How long does it take to get to the stadium by bus?', 'スタジアムまでバスでどのくらいかかりますか。', 'スタジアムまで電車でどのくらいかかりますか。', 'A', ['How long does it take to ～?：〜するのにどのくらいかかりますか', 'get to A：Aに着く', 'by bus：バスで']), (254, None, 'The Riverside Film Festival opens this Saturday. Critics are praising the opening film for its beautiful music. The first show starts at six thirty.', 'リバーサイド映画祭が今週の土曜に始まります。批評家たちはオープニング作品の美しい音楽をほめています。最初の上映は7時半に始まります。', 'リバーサイド映画祭が今週の土曜に始まります。批評家たちはオープニング作品の美しい音楽をほめています。最初の上映は6時半に始まります。', 'B', ['critic：批評家', 'praise A for B：AをBのことでほめる', 'show：上映'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「誰か知ってる?の質問」と「残りわずかのチケット」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(255, None, 'Do you know who won the design contest?', 'デザインコンテストに誰が応募したか知っていますか。', 'デザインコンテストで誰が優勝したか知っていますか。', 'B', ['Do you know who ～?：誰が〜か知っていますか', 'win：(賞・試合に)勝つ、優勝する', 'contest：コンテスト']), (256, None, "Man: Are the concert tickets still on sale? Woman: Yes, but there are only a few left. Man: Then I'll buy two right now.", '男性:コンサートのチケットはまだ売っていますか。女性:はい、でも残りわずかです。男性:じゃあ、今すぐ2枚買います。', '男性:コンサートのチケットはまだ売っていますか。女性:はい、でも残りわずかです。男性:じゃあ、明日2枚買います。', 'A', ['on sale：販売中', 'only a few left：残りわずか', 'right now：今すぐ'])]},
]

REELS += [
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜しませんか?のさそい」と「転職した友だち」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(257, None, 'Would you like to join us for dinner after the workshop?', '研修のあとの夕食に、いっしょに行きませんか。', '研修の前の夕食に、いっしょに行きませんか。', 'A', ['Would you like to ～?：〜しませんか', 'join A：Aに加わる', 'workshop：研修会']), (258, None, "Woman: I heard you changed jobs last month. Man: Yes, I'm working at a design firm now. It's much closer to my home. Woman: That must save you a lot of time.", '女性:先月、転職したんだってね。男性:うん、今は建築事務所で働いてるよ。家からずっと近いんだ。女性:それなら時間がかなり浮くね。', '女性:先月、転職したんだってね。男性:うん、今はデザイン事務所で働いてるよ。家からずっと近いんだ。女性:それなら時間がかなり浮くね。', 'B', ['change jobs：転職する', 'design firm：デザイン事務所', 'save A time：Aの時間を節約する'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「まだ〜していないの?の質問」と「見積もりの相談」です。', 'tags': '#TOEICリスニング #TOEIC600点 #ビジネス英語', 'items': [(259, None, "Haven't you visited the new branch office yet?", '新しい本社には、まだ行っていないんですか。', '新しい支店には、まだ行っていないんですか。', 'B', ["Haven't you ～ yet?：まだ〜していないのですか", 'branch office：支店', 'visit：訪れる']), (260, None, "Man: The price for the new office chairs is higher than we expected. Woman: Let's ask another supplier for a quote. Man: Good idea. I'll call one this afternoon.", '男性:新しいオフィスチェアの値段が、思ったより高いです。女性:別の業者に見積もりを頼みましょう。男性:いいですね。今日の午後に電話します。', '男性:新しいオフィスチェアの値段が、思ったより高いです。女性:別の業者に見積もりを頼みましょう。男性:いいですね。明日の午後に電話します。', 'A', ['supplier：供給業者、仕入れ先', 'quote：見積もり', 'than we expected：思ったより'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どこで買える?の質問」と「数量限定のプレゼント」です。', 'tags': '#TOEICリスニング #英語耳 #リスニング', 'items': [(261, None, 'Where can I buy a ticket for the airport bus?', '空港バスの切符は、どこで買えますか。', '空港行きの電車の切符は、どこで買えますか。', 'A', ['Where can I ～?：どこで〜できますか', 'airport bus：空港バス', 'ticket：切符']), (262, None, 'Our spring sale starts tomorrow at ten. Every shopper will get a free reusable bag, but we only have three hundred of them, so come early!', '春のセールは明日10時に始まります。お客様全員に無料のエコバッグを差し上げますが、30個しかありませんので、お早めにどうぞ!', '春のセールは明日10時に始まります。お客様全員に無料のエコバッグを差し上げますが、300個しかありませんので、お早めにどうぞ!', 'B', ['shopper：買い物客', 'reusable bag：エコバッグ', 'come early：早めに来る'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜が切れています、の文」と「遅れた理由」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(263, None, 'The copy machine on the second floor is out of paper.', '3階のコピー機の紙が切れています。', '2階のコピー機の紙が切れています。', 'B', ['copy machine：コピー機', 'be out of A：Aを切らしている', 'floor：階']), (264, None, "Woman: Sorry I'm late. My train stopped for twenty minutes because of a power outage. Man: No worries. We haven't started yet. Woman: Thanks. I'll get my laptop ready.", '女性:遅れてごめんなさい。停電で電車が20分止まってしまって。男性:大丈夫。まだ始めていませんよ。女性:ありがとう。ノートパソコンを準備しますね。', '女性:遅れてごめんなさい。停電で電車が30分止まってしまって。男性:大丈夫。まだ始めていませんよ。女性:ありがとう。ノートパソコンを準備しますね。', 'A', ['power outage：停電', 'No worries：気にしないで', 'get A ready：Aを準備する'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜ですよね?の確認」と「銀行の留守番電話」です。', 'tags': '#TOEICリスニング #TOEIC600点 #英語耳', 'items': [(265, None, "The meeting room is free this afternoon, isn't it?", '今日の午後、会議室は空いていますよね。', '明日の午後、会議室は空いていますよね。', 'A', ["～, isn't it?：〜ですよね", 'free：空いている', 'meeting room：会議室']), (266, None, 'Thank you for calling Green Valley Bank. Our offices are closed for the holiday. You can check your balance and send us questions through our website at any time.', 'グリーンバレー銀行にお電話いただきありがとうございます。祝日のため窓口はお休みです。ウェブサイトから、いつでも口座の開設やご質問の送信ができます。', 'グリーンバレー銀行にお電話いただきありがとうございます。祝日のため窓口はお休みです。ウェブサイトから、いつでも残高の確認やご質問の送信ができます。', 'B', ['balance：残高', 'through A：Aを通じて', 'at any time：いつでも'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「誰の番?の質問」と「ラジオのゲスト紹介」です。', 'tags': '#TOEICリスニング #TOEIC対策 #リスニング', 'items': [(267, None, 'Whose turn is it to clean the kitchen this week?', '今週キッチンを使うのは、誰の番ですか。', '今週キッチンを掃除するのは、誰の番ですか。', 'B', ['Whose turn is it to ～?：〜するのは誰の番ですか', 'turn：順番', 'clean：掃除する']), (268, None, 'Tonight\'s guest is Maria Lopez. She directed the award-winning film "Silent River," and her new movie opens next Friday.', '今夜のゲストはマリア・ロペスさんです。受賞作「サイレント・リバー」を監督し、新作は来週の金曜に公開されます。', '今夜のゲストはマリア・ロペスさんです。受賞作「サイレント・リバー」に出演し、新作は来週の金曜に公開されます。', 'A', ['direct：監督する', 'award-winning：賞を取った', 'open：公開される'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「オンラインで参加できる?の質問」と「初めての実演」です。', 'tags': '#TOEICリスニング #英語学習 #TOEIC600点', 'items': [(269, None, "Can I join tomorrow's meeting online?", '明日の会議に、オンラインで参加できますか。', '今日の会議に、オンラインで参加できますか。', 'A', ['Can I ～?：〜してもいいですか', 'join A online：Aにオンラインで参加する', "tomorrow's meeting：明日の会議"]), (270, None, "Woman: Ken, can you give the product demo at the trade show? Man: Me? I've never spoken in front of a big crowd. Woman: Don't worry. We'll practice together next week.", '女性:ケン、展示会で製品の実演をしてくれる?男性:ぼくが?大勢の前で話したことがないんだ。女性:心配しないで。今週いっしょに練習しよう。', '女性:ケン、展示会で製品の実演をしてくれる?男性:ぼくが?大勢の前で話したことがないんだ。女性:心配しないで。来週いっしょに練習しよう。', 'B', ['product demo：製品の実演', 'trade show：展示会', 'in front of A：Aの前で'])]},
]

REELS += [
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜してもらえますか?の依頼」と「図書館のお知らせ」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語耳', 'items': [(271, None, 'Would you mind turning down the music?', '音楽の音を小さくしてもらえますか。', '音楽の音を大きくしてもらえますか。', 'A', ['Would you mind ～ing?：〜してもらえますか', 'turn down A：Aの音を小さくする', 'turn up A：Aの音を大きくする']), (272, None, 'Attention, library visitors. We will be closing in fifteen minutes. If you would like to borrow any books, please bring them to the front desk now.', '図書館をご利用の皆さまにお知らせします。あと50分で閉館します。本を借りたい方は、今すぐ受付までお持ちください。', '図書館をご利用の皆さまにお知らせします。あと15分で閉館します。本を借りたい方は、今すぐ受付までお持ちください。', 'B', ['in fifteen minutes：15分後に', 'borrow：借りる', 'front desk：受付'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「なぜ〜?の質問」と「誕生日のサプライズ」です。', 'tags': '#TOEICリスニング #TOEIC600点 #リスニング', 'items': [(273, None, 'Why did they cancel the outdoor concert?', 'なぜ屋外コンサートは延期になったのですか。', 'なぜ屋外コンサートは中止になったのですか。', 'B', ['cancel：中止する', 'outdoor：屋外の', 'postpone：延期する']), (274, None, "Woman: Tomorrow is Mark's birthday. Shall we get him a cake? Man: He doesn't eat sweets. How about a plant for his desk? Woman: Perfect. I'll pick one up after work.", '女性:明日はマークの誕生日ね。ケーキを買おうか。男性:彼は甘いものを食べないよ。机に置く植物はどう?女性:いいね。仕事のあとに買ってくる。', '女性:明日はマークの誕生日ね。ケーキを買おうか。男性:彼は甘いものを食べないよ。机に置く時計はどう?女性:いいね。仕事のあとに買ってくる。', 'A', ['Shall we ～?：〜しましょうか', 'How about A?：Aはどうですか', 'pick up A：Aを買ってくる、受け取る'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「もう〜した?の質問」と「動物園の案内」です。', 'tags': '#TOEICリスニング #英語耳 #英語学習', 'items': [(275, None, 'Have you booked a hotel for the conference yet?', '会議のためのホテルは、もう予約しましたか。', '会議のためのホテルは、もうキャンセルしましたか。', 'A', ['Have you ～ yet?：もう〜しましたか', 'book：予約する', 'conference：会議']), (276, None, "Welcome to Hillside Zoo. The penguin show starts at eleven by the main pond. Please don't feed the animals, and keep your ticket with you all day.", 'ヒルサイド動物園へようこそ。ペンギンのショーは11時に大きな池のそばで始まります。動物の写真を撮らないでください。チケットは1日お持ちください。', 'ヒルサイド動物園へようこそ。ペンギンのショーは11時に大きな池のそばで始まります。動物にえさをあげないでください。チケットは1日お持ちください。', 'B', ['feed：〜にえさをあげる', 'pond：池', 'keep A with you：Aを持っておく'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「どちらのもの?の質問」と「なくした傘」です。', 'tags': '#TOEICリスニング #TOEIC対策 #リスニング', 'items': [(277, None, 'Which of these laptops belongs to you?', 'このノートパソコンのうち、どれが新しいものですか。', 'このノートパソコンのうち、どれがあなたのものですか。', 'B', ['which of A：Aのうちどれ', 'belong to A：Aのものである', 'laptop：ノートパソコン']), (278, None, "Man: Excuse me, I think I left my umbrella on the bus this morning. Woman: What color is it? Man: It's dark green with a wooden handle.", '男性:すみません、今朝バスに傘を忘れたようなのですが。女性:何色ですか。男性:濃い緑色で、木の持ち手がついています。', '男性:すみません、今朝電車に傘を忘れたようなのですが。女性:何色ですか。男性:濃い緑色で、木の持ち手がついています。', 'A', ['leave A on B：AをBに置き忘れる', 'dark green：濃い緑色', 'handle：持ち手'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「〜しておいたほうがいい?の質問」と「配達の留守番電話」です。', 'tags': '#TOEICリスニング #TOEIC600点 #ビジネス英語', 'items': [(279, None, 'Should I print the agenda before the meeting?', '会議の前に、議題を印刷しておきましょうか。', '会議の前に、議題を変更しておきましょうか。', 'A', ['Should I ～?：〜しましょうか', 'agenda：議題、予定表', 'print：印刷する']), (280, None, "Hi, this is Jason from Oak Furniture. Your new sofa will arrive on Wednesday, but our truck can't enter your street. Could you call me to choose a meeting point?", 'オーク家具のジェイソンです。新しいソファは火曜日に届きますが、トラックがお宅の前の通りに入れません。待ち合わせ場所を決めるため、お電話いただけますか。', 'オーク家具のジェイソンです。新しいソファは水曜日に届きますが、トラックがお宅の前の通りに入れません。待ち合わせ場所を決めるため、お電話いただけますか。', 'B', ['furniture：家具', 'enter：〜に入る', 'meeting point：待ち合わせ場所'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「誰が〜した?の質問」と「社員食堂の新メニュー」です。', 'tags': '#TOEICリスニング #TOEIC対策 #英語学習', 'items': [(281, None, 'Who left the lights on in the storage room?', '倉庫の電気をつけっぱなしにしたのは誰ですか。', '倉庫のカギをあけっぱなしにしたのは誰ですか。', 'A', ['leave A on：Aをつけたままにする', 'light：電気、明かり', 'storage room：倉庫、物置']), (282, None, 'Woman: Have you tried the new curry in the cafeteria? Man: Not yet. Is it spicy? Woman: A little, but it sells out by twelve thirty, so go early.', '女性:食堂の新しいカレー、もう食べた?男性:まだ。辛いの?女性:少しね。でも1時半には売り切れるから、早めに行って。', '女性:食堂の新しいカレー、もう食べた?男性:まだ。辛いの?女性:少しね。でも12時半には売り切れるから、早めに行って。', 'B', ['cafeteria：社員食堂、食堂', 'spicy：辛い', 'sell out：売り切れる'])]},
    {'intro': '🎧 1回で聞き取れるか、試してみよう。\n今日は「何時まで?の質問」と「山のツアーガイド」です。', 'tags': '#TOEICリスニング #英語耳 #TOEIC600点', 'items': [(283, None, 'How late is the pharmacy open tonight?', '今夜、薬局は何時に開きますか。', '今夜、薬局は何時まで開いていますか。', 'B', ['How late ～?：何時まで〜', 'pharmacy：薬局', 'open：開いている']), (284, None, "Before we start walking, please check your shoes and fill your water bottles. The trail is about six kilometers long, and we'll stop for lunch at the waterfall.", '歩き始める前に、靴を確認して水筒に水を入れてください。道は約6キロで、滝のところで昼食の休憩をとります。', '歩き始める前に、靴を確認して水筒に水を入れてください。道は約6キロで、湖のところで昼食の休憩をとります。', 'A', ['fill A：Aをいっぱいにする', 'trail：(山などの)道', 'waterfall：滝'])]},
]

REELS += [
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どこに置く?の質問」と「プールのお知らせ」です。', tags='#TOEICリスニング #英語耳 #TOEIC対策',
         items=[
             (299, None, 'Where should I put these boxes?', 'この箱は、どこに置けばいいですか。', 'この箱は、どこに送ればいいですか。', 'A',
              ['Where should I ~?：どこに〜すればいいですか', 'put：置く', 'box：箱']),
             (300, None, 'Attention, swimmers. The pool will close thirty minutes early today for cleaning. The sauna and showers will stay open until nine.',
              '水泳中のみなさまにお知らせします。本日、プールは清掃のため15分早く閉まります。サウナとシャワーは9時までご利用いただけます。',
              '水泳中のみなさまにお知らせします。本日、プールは清掃のため30分早く閉まります。サウナとシャワーは9時までご利用いただけます。', 'B',
              ['Attention, ~：〜のみなさまにお知らせします', 'for cleaning：清掃のため', 'stay open：開いたままである']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「最終電車の質問」と「サイズ交換のお願い」です。', tags='#TOEIC #リスニング #英語学習',
         items=[
             (301, None, 'What time does the last train leave?', '最終電車は何時に出ますか。', '始発電車は何時に出ますか。', 'A',
              ['last train：最終電車', 'leave：出発する', 'first train：始発電車']),
             (302, None, "Man: Hi, I bought this jacket yesterday, but it's too small. Can I exchange it? Woman: Of course. Do you have the receipt? Man: Yes, here it is.",
              '男性:昨日このジャケットを買ったのですが、大きすぎます。交換できますか。女性:もちろんです。レシートはお持ちですか。男性:はい、これです。',
              '男性:昨日このジャケットを買ったのですが、小さすぎます。交換できますか。女性:もちろんです。レシートはお持ちですか。男性:はい、これです。', 'B',
              ['exchange：交換する', 'receipt：レシート、領収書', 'Here it is.：はい、これです']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「支払い方法の質問」と「海岸清掃のお知らせ」です。', tags='#TOEICリスニング #TOEIC600点 #スキマ時間',
         items=[
             (303, None, 'Can I pay by credit card?', 'クレジットカードで払えますか。', 'クレジットカードを作れますか。', 'A',
              ['pay by A：Aで払う', 'credit card：クレジットカード', 'in cash：現金で']),
             (304, None, "Our company's beach cleanup is this Saturday at eight a.m. Please bring gloves and a hat. Lunch will be provided after the event.",
              '会社の海岸清掃は、今週土曜の朝8時からです。手袋と水筒を持ってきてください。終わったあとに昼食が出ます。',
              '会社の海岸清掃は、今週土曜の朝8時からです。手袋と帽子を持ってきてください。終わったあとに昼食が出ます。', 'B',
              ['cleanup：清掃', 'gloves：手袋', 'be provided：用意される、出される']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「歩く?タクシー?の質問」と「コピー機の紙づまり」です。', tags='#TOEICリスニング #ビジネス英語 #英語耳',
         items=[
             (305, None, 'Should we walk or take a taxi to the station?', '駅まで歩く?それともタクシーにする?', '駅まで歩く?それともバスにする?', 'A',
              ['A or B：AかBか', 'take a taxi：タクシーに乗る', 'Should we ~?：〜しようか']),
             (306, None, "Woman: The copy machine is jammed again. Man: I'll call the repair company. They usually come within an hour. Woman: Thanks. I need forty copies by three.",
              '女性:コピー機がまた紙づまりしています。男性:修理会社に電話します。たいてい1時間以内に来てくれます。女性:ありがとう。3時までに40部必要なんです。',
              '女性:コピー機がまた紙づまりしています。男性:修理会社に電話します。たいてい1時間以内に来てくれます。女性:ありがとう。2時までに40部必要なんです。', 'A',
              ['be jammed：(紙が)つまっている', 'within an hour：1時間以内に', 'copy：(コピーの)1部']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「働いてどのくらい?の質問」と「ホテルのチェックアウト」です。', tags='#TOEIC #リスニング対策 #英語学習',
         items=[
             (307, None, 'How long have you worked here?', 'ここまで通勤に、どのくらいかかりますか。', 'ここで働いて、どのくらいになりますか。', 'B',
              ['How long have you ~?：どのくらい〜していますか', 'work here：ここで働く', 'How long does it take?：どのくらいかかりますか']),
             (308, None, 'Thank you for staying at Lakeview Hotel. Checkout is at eleven. If you need a late checkout, please call the front desk by nine.',
              'レイクビューホテルにお泊まりいただき、ありがとうございます。チェックアウトは11時です。遅めのチェックアウトをご希望の方は、10時までにフロントにお電話ください。',
              'レイクビューホテルにお泊まりいただき、ありがとうございます。チェックアウトは11時です。遅めのチェックアウトをご希望の方は、9時までにフロントにお電話ください。', 'B',
              ['checkout：チェックアウト', 'late checkout：遅めのチェックアウト', 'front desk：フロント']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「〜しませんでした?の質問」と「送別会のさそい」です。', tags='#TOEICリスニング #TOEIC対策 #スキマ時間',
         items=[
             (309, None, "Didn't you order more paper last week?", '先週、紙を追加で注文しませんでしたか。', '先週、インクを追加で注文しませんでしたか。', 'A',
              ["Didn't you ~?：〜しませんでしたか", 'order：注文する', 'more A：追加のA']),
             (310, None, "Man: Are you coming to Tom's farewell party on Friday? Woman: I'd love to, but I have a dentist appointment. Could you give him this card for me?",
              '男性:金曜のトムの送別会、来る?女性:行きたいけど、病院の予約があるの。このカードを代わりに渡してくれる?',
              '男性:金曜のトムの送別会、来る?女性:行きたいけど、歯医者の予約があるの。このカードを代わりに渡してくれる?', 'B',
              ['farewell party：送別会', "I'd love to, but ~：ぜひ行きたいけど〜", 'appointment：(医者などの)予約']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「〜してもらえますか?のお願い」と「バラ園のツアー」です。', tags='#TOEIC #リスニング #英語耳',
         items=[
             (311, None, 'Would you mind closing the window?', '窓を閉めてもらえますか。', '窓を開けてもらえますか。', 'A',
              ['Would you mind -ing?：〜してもらえますか', 'close：閉める', 'Not at all.：いいですよ(返事)']),
             (312, None, 'Welcome to the rose garden. Our tour takes about forty minutes. Please stay on the path, and feel free to take photos.',
              'バラ園へようこそ。ツアーは約14分です。道から外れないようにしてください。写真はご自由にどうぞ。',
              'バラ園へようこそ。ツアーは約40分です。道から外れないようにしてください。写真はご自由にどうぞ。', 'B',
              ['forty：40(fourteen=14 とまぎらわしい)', 'stay on the path：道から外れない', 'feel free to do：自由に〜してよい']),
         ]),
]


REELS += [
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「だれが進める?の質問」と「歯医者の留守電」です。', tags='#TOEICリスニング #TOEIC対策 #英語耳',
         items=[
             (313, None, 'Who is leading the meeting this afternoon?', '今日の午後の会議は、だれが進めますか。', '今日の午後の会議は、どこで開きますか。', 'A',
              ['Who ~?：だれが〜', 'lead a meeting：会議を進める', 'this afternoon：今日の午後']),
             (314, None, 'Thank you for calling Green Valley Dental. Our office is closed for the holidays until January fifth. If you need to change an appointment, please leave a message after the tone.',
              'グリーンバレー歯科にお電話ありがとうございます。当院は1月15日まで休診です。予約の変更は、発信音のあとにメッセージを残してください。',
              'グリーンバレー歯科にお電話ありがとうございます。当院は1月5日まで休診です。予約の変更は、発信音のあとにメッセージを残してください。', 'B',
              ['be closed for the holidays：休暇で休み', 'fifth：5日(fifteenth=15日 とまぎらわしい)', 'after the tone：発信音のあとに']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「手伝ってもらえますか?」と「閉店後のお店さがし」です。', tags='#TOEIC #リスニング #スキマ時間',
         items=[
             (315, None, 'Could you help me carry these chairs?', 'このいすを並べるのを、手伝ってもらえますか。', 'このいすを運ぶのを、手伝ってもらえますか。', 'B',
              ['Could you help me do?：〜するのを手伝ってもらえますか', 'carry：運ぶ', 'chair：いす']),
             (316, None, "Woman: Is the bakery on Main Street still open? Man: No, it closed at six. But the supermarket next to the station is open until ten.",
              '女性:メイン通りのパン屋、まだ開いてる?男性:いや、6時に閉まったよ。でも駅の隣のスーパーは10時まで開いてるよ。',
              '女性:メイン通りのパン屋、まだ開いてる?男性:いや、6時に閉まったよ。でも駅の隣のスーパーは9時まで開いてるよ。', 'A',
              ['still open：まだ開いている', 'next to A：Aの隣の', 'until ten：10時まで']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「もう終わった?の質問」と「搭乗ゲートの変更」です。', tags='#TOEICリスニング #ビジネス英語 #TOEIC600点',
         items=[
             (317, None, 'Have you finished the sales report yet?', 'もう売上報告書は終わりましたか。', 'もう売上報告書は送りましたか。', 'A',
              ['Have you ~ yet?：もう〜しましたか', 'finish：終える', 'sales report：売上報告書']),
             (318, None, 'Good morning, passengers. Flight 208 to Sydney will now board at Gate 12 instead of Gate 20. We apologize for the change.',
              '乗客のみなさま、おはようございます。シドニー行き208便は、12番ゲートではなく20番ゲートからのご搭乗となります。変更をおわびいたします。',
              '乗客のみなさま、おはようございます。シドニー行き208便は、20番ゲートではなく12番ゲートからのご搭乗となります。変更をおわびいたします。', 'B',
              ['board：搭乗する', 'instead of A：Aの代わりに', 'passenger：乗客']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「なぜ?の質問」と「レストランの予約」です。', tags='#TOEIC #リスニング対策 #英語学習',
         items=[
             (319, None, 'Why is the elevator out of order?', 'エレベーターは、いつ直りますか。', 'エレベーターは、なぜ故障しているのですか。', 'B',
              ['Why ~?：なぜ〜', 'out of order：故障中', 'When ~?：いつ〜(とまぎらわしい)']),
             (320, None, "Man: I'd like to book a table for four at seven tonight. Woman: I'm sorry, we're full at seven. We have a table at eight thirty. Man: That's fine.",
              '男性:今夜7時に4人で予約したいのですが。女性:申し訳ありません、7時は満席です。8時半ならお席があります。男性:それで大丈夫です。',
              '男性:今夜7時に4人で予約したいのですが。女性:申し訳ありません、7時は満席です。6時半ならお席があります。男性:それで大丈夫です。', 'A',
              ['book a table：席を予約する', 'be full：満席だ', "That's fine.：それで大丈夫です"]),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どこにとめた?の質問」と「料理教室の説明」です。', tags='#TOEICリスニング #英語耳 #スキマ時間',
         items=[
             (321, None, 'Where did you park your car?', '車を、どこにとめましたか。', '車を、どこで買いましたか。', 'A',
              ['Where did you ~?：どこで〜しましたか', 'park：(車を)とめる', 'parking lot：駐車場']),
             (322, None, "Welcome to today's cooking class. First, wash your hands. Then, take an apron from the box by the door. We'll start with the soup.",
              '今日の料理教室へようこそ。まず手を洗ってください。それから、ドアのそばの箱からエプロンを取ってください。サラダから始めます。',
              '今日の料理教室へようこそ。まず手を洗ってください。それから、ドアのそばの箱からエプロンを取ってください。スープから始めます。', 'B',
              ['First, ~ Then, ~：まず〜、それから〜', 'apron：エプロン', 'start with A：Aから始める']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「AかBか?の質問」と「プリンターの故障」です。', tags='#TOEIC #リスニング #TOEIC対策',
         items=[
             (323, None, 'Would you like coffee or tea?', 'コーヒーと紅茶、どちらが安いですか。', 'コーヒーと紅茶、どちらがいいですか。', 'B',
              ['Would you like ~?：〜はいかがですか', 'A or B：AかBか', 'tea：紅茶']),
             (324, None, "Woman: The printer on the third floor isn't working. Man: Use the one on the second floor. It was fixed yesterday. Woman: Great, thanks.",
              '女性:3階のプリンターが動かないんです。男性:2階のを使って。昨日直ったから。女性:よかった、ありがとう。',
              '女性:3階のプリンターが動かないんです。男性:4階のを使って。昨日直ったから。女性:よかった、ありがとう。', 'A',
              ["isn't working：動かない", 'the one：(同じ種類の)もの', 'be fixed：直される']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「いつ開く?の質問」と「旅行会社からの電話」です。', tags='#TOEICリスニング #TOEIC #英語学習',
         items=[
             (325, None, 'When does the store open on Sundays?', '日曜日は、お店は何時に開きますか。', '日曜日は、お店は何時に閉まりますか。', 'A',
              ['When ~?：いつ〜', 'open：開く', 'on Sundays：(毎週)日曜日に']),
             (326, None, 'Hello, this is Mike from Blue Sky Travel. Your tickets to Rome are ready. You can pick them up at our office any time before Friday.',
              'もしもし、ブルースカイ旅行のマイクです。ローマ行きのチケットのご用意ができました。月曜日までに、いつでも事務所に取りに来てください。',
              'もしもし、ブルースカイ旅行のマイクです。ローマ行きのチケットのご用意ができました。金曜日までに、いつでも事務所に取りに来てください。', 'B',
              ['be ready：用意ができている', 'pick up A：Aを受け取る', 'any time：いつでも']),
         ]),
]



REELS += [
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どのくらいの頻度?の質問」と「図書館の閉館案内」です。', tags='#TOEICリスニング #英語耳 #TOEIC対策',
         items=[
             (327, None, 'How often do you visit your parents?', '両親のところには、どのくらいの頻度で行きますか。', '両親のところには、いつ行きますか。', 'A',
              ['How often ~?：どのくらいの頻度で〜', 'visit：訪ねる', 'When ~?：いつ〜(とまぎらわしい)']),
             (328, None, 'Attention, library visitors. The library will close in fifteen minutes. Please bring any books you want to borrow to the front desk now.',
              '図書館をご利用のみなさまにお知らせします。図書館はあと50分で閉館します。借りたい本は、今すぐ受付にお持ちください。',
              '図書館をご利用のみなさまにお知らせします。図書館はあと15分で閉館します。借りたい本は、今すぐ受付にお持ちください。', 'B',
              ['Attention, ~：〜にお知らせします', 'in fifteen minutes：15分後に(fifty=50 とまぎらわしい)', 'front desk：受付']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「だれの?の質問」と「ホテルのチェックイン」です。', tags='#TOEIC #リスニング #スキマ時間',
         items=[
             (329, None, 'Whose jacket is this?', 'このジャケットは、いくらですか。', 'これは、だれのジャケットですか。', 'B',
              ['Whose A ~?：だれのA', 'jacket：ジャケット', "Who's(=Who is)と発音が同じ"]),
             (330, None, "Man: Hi, I have a reservation under the name Brown. Woman: Yes, Mr. Brown. You're in room four-oh-five on the fourth floor. Breakfast is served from seven.",
              '男性:ブラウンの名前で予約しています。女性:はい、ブラウン様。4階の405号室です。朝食は7時からです。',
              '男性:ブラウンの名前で予約しています。女性:はい、ブラウン様。4階の405号室です。朝食は6時からです。', 'A',
              ['have a reservation：予約している', 'under the name A：Aの名前で', 'be served：(食事が)出される']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「〜したほうがいいのでは?」と「今日の天気予報」です。', tags='#TOEICリスニング #TOEIC600点 #英語学習',
         items=[
             (331, None, "Shouldn't we leave now to catch the train?", '電車に間に合うように、もう出たほうがいいのでは。', '電車に間に合うように、もう少し待ったほうがいいのでは。', 'A',
              ["Shouldn't we ~?：〜したほうがいいのでは", 'catch the train：電車に間に合う', 'leave：出発する']),
             (332, None, "Here is today's weather. It will be sunny this morning, but heavy rain is expected in the evening. Take an umbrella if you go out tonight.",
              '今日の天気です。午前中は晴れますが、夕方からは強い風が予想されます。今夜出かけるなら、かさを持っていってください。',
              '今日の天気です。午前中は晴れますが、夕方からは強い雨が予想されます。今夜出かけるなら、かさを持っていってください。', 'B',
              ['be expected：予想される', 'heavy rain：強い雨', 'this morning：今朝、午前中']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どのくらいかかる?の質問」と「配達の遅れの留守電」です。', tags='#TOEIC #リスニング対策 #ビジネス英語',
         items=[
             (333, None, 'How long will the repairs take?', '修理には、いくらかかりますか。', '修理には、どのくらい時間がかかりますか。', 'B',
              ['How long ~ take?：どのくらい時間がかかる', 'repair：修理', 'How much ~?：いくら(とまぎらわしい)']),
             (334, None, "Hi, this is Lisa from Fast Delivery. Your package was supposed to arrive today, but it will be delayed until Thursday. We're sorry for the trouble.",
              'もしもし、ファスト配送のリサです。お荷物は本日届く予定でしたが、木曜日まで遅れます。ご迷惑をおかけしてすみません。',
              'もしもし、ファスト配送のリサです。お荷物は本日届く予定でしたが、火曜日まで遅れます。ご迷惑をおかけしてすみません。', 'A',
              ['be supposed to do：〜するはずだ', 'be delayed：遅れる', 'Thursday：木曜日(Tuesday とまぎらわしい)']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「〜してもらえますか?」と「事務所の引っこし」です。', tags='#TOEICリスニング #ビジネス英語 #英語耳',
         items=[
             (335, None, 'Would you mind closing the window?', '窓を閉めてもらえますか。', '窓を開けてもらえますか。', 'A',
              ['Would you mind doing?：〜してもらえますか', 'close：閉める', 'open：開ける']),
             (336, None, 'Attention, all staff. Our office will move to the new building next month. Please pack your desks by Friday, the twentieth.',
              '社員のみなさんにお知らせです。来週、事務所は新しいビルに移ります。20日の金曜日までに、机の荷物をまとめてください。',
              '社員のみなさんにお知らせです。来月、事務所は新しいビルに移ります。20日の金曜日までに、机の荷物をまとめてください。', 'B',
              ['all staff：社員のみなさん', 'move to A：Aに移る', 'next month：来月(next week とまぎらわしい)']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「どのバス?の質問」と「ジムの入会」です。', tags='#TOEIC #リスニング #TOEIC対策',
         items=[
             (337, None, 'Which bus goes to the airport?', 'どのバスが、空港に行きますか。', 'どのバスが、駅に行きますか。', 'A',
              ['Which A ~?：どのA', 'go to the airport：空港に行く', 'bus stop：バス停']),
             (338, None, "Woman: I'd like to join the gym. Man: Sure. It's forty dollars a month. If you sign up today, the first month is free.",
              '女性:ジムに入会したいのですが。男性:かしこまりました。月14ドルです。今日お申しこみなら、最初の1か月は無料です。',
              '女性:ジムに入会したいのですが。男性:かしこまりました。月40ドルです。今日お申しこみなら、最初の1か月は無料です。', 'B',
              ['join：入会する', 'forty：40(fourteen=14 とまぎらわしい)', 'sign up：申しこむ']),
         ]),
    dict(intro='🎧 1回で聞き取れるか、試してみよう。\n今日は「何時に?の質問」と「電車の遅れの案内」です。', tags='#TOEICリスニング #TOEIC #スキマ時間',
         items=[
             (339, None, 'What time does the concert start?', 'コンサートは、何時に終わりますか。', 'コンサートは、何時に始まりますか。', 'B',
              ['What time ~?：何時に〜', 'start：始まる', 'end：終わる']),
             (340, None, "We're sorry to announce that the nine ten train to Riverside is running about twenty minutes late because of strong winds.",
              '申し訳ございませんが、9時10分発リバーサイド行きの電車は、強風のため約20分遅れています。',
              '申し訳ございませんが、9時10分発リバーサイド行きの電車は、大雪のため約20分遅れています。', 'A',
              ["We're sorry to announce that ~：申し訳ございませんが〜", 'run late：遅れている', 'because of A：Aのため']),
         ]),
]


if __name__ == "__main__":
    import sys
    mr.load_env()
    want = {int(a) for a in sys.argv[1:]}
    for reel in REELS:
        items = reel["items"]
        if want and items[0][0] not in want:
            continue
        out = OUT / f"listening_{items[0][0]}.mp4"
        build(items, out)
        out.with_suffix(".txt").write_text(caption(reel) + "\n")
