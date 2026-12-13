"""TOEIC Part 3・4 本番形式(横長・30〜40分・1会話3問)。耳トレのオレンジ(投稿済み)の会話の声を使い回し、設問を2つ足して3問にする。

    python3 toeic_total.py test --draft   # 1会話+途中の案内2つ+次の一歩だけ(Kokoro)→ out/yt_explain/toeic_total_test_draft.mp4
    python3 toeic_total.py build          # 本番(23セット69問)→ out/yt_explain/toeic_total.mp4 と .txt・サムネ
    python3 toeic_total.py pick 3 q198 --draft  # 指定したセットの静止画(画面の確認)
    python3 toeic_total.py txt            # 説明欄とサムネだけ作り直す

1会話の流れ(本番形式):問題番号の案内 → 先読みの時間 → 会話の音声1回(英語の間は BGM を下げる)
→ 設問を1つずつ読む+解答時間(カウントダウン)→ 答え合わせ(スクリプトの根拠の文に色・正解・言いかえとワナ)→ スクリプトと和訳でもう一度聞く。
作りは seidoku_total.py と同じ(チャプター名は小さい検索ワード、ctas={i: [声 or (声, 描画)]} で途中の案内)。
英文・設問はすべてオリジナル。新しく声にするのは足した設問と日本語の解説だけ。
"""
import glob
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import grammar_reel as gr
import listening_reel as lr  # 話者の声(uk_m・us_f2 など)と耳トレの台本 QS
import seidoku_reel as sr
import yt_explain as ye

ROOT = Path(__file__).parent
KEY = "toeic_total"
W, H, FPS = ye.W, ye.H, ye.FPS
BLUE, INK, GRAY, LIGHT = ye.BLUE, ye.INK, ye.GRAY, ye.LIGHT
ORANGE = lr.COLORS["orange"]
AB = "ABCD"
AB_SAY = ["エー", "ビー", "シー", "ディー"]
ANSWER_GAP = 6.0  # 解答時間(本番は8秒。動画では6秒+一時停止の案内)


def _j():
    """耳トレの台本の和訳(scripts_daily/mimitore_*.py の J)"""
    J = {}
    for f in sorted(glob.glob(str(ROOT / "scripts_daily" / "mimitore_*.py"))):
        ns = {}
        exec(compile(open(f, encoding="utf-8").read(), f, "exec"), ns)
        J.update(ns.get("J", {}))
    # 古い回(No.3〜27)の和訳は、投稿のコメント(listening_post.TEXTS)の英文の次の行から取る
    import listening_post as lp
    for no in CONV:
        if isinstance(no, int) and no not in J and no in J_FIX: J[no] = (J_FIX[no],)
        elif isinstance(no, int) and no not in J:
            c = lp.TEXTS[no]["comment"].split("\n")
            J[no] = ([c[next(i for i, l in enumerate(c) if txt in l) + 1].strip() for _, _, txt in lr.QS[no]["dialog"]],)
    for k, C in CONV.items():
        if "ja" in C: J[k] = (C["ja"],)
    return J


J_FIX = {6: ["お客様にお知らせします。本日は祝日のため、当店は1時間早く閉店いたします。", "ただし、薬局のカウンターは、通常どおり午後9時まで営業します。"]}


# 足した設問は正解を opts の先頭に書き、_rot で正解の位置を回す(解説の声では記号 A〜D を言わない)
_ROT = [2, 0, 3, 1, 1, 3, 0, 2]
_n = [0]


def Q(q, opts, line, head, say):
    r = _ROT[_n[0] % len(_ROT)]; _n[0] += 1
    o = opts[1:]; o.insert(r, opts[0])
    return dict(q=q, opts=o, ans=r, line=line, head=head, say=say)


ORIG = lambda head: dict(kind="orig", head=head)

# クイズファイ青(2024〜25年の自作の英文)を土台に、1文ずつ・話者を分けて組み直した会話・トーク。設問3つはすべて新しく作る
QZ = {
    "q198": dict(part="TOEIC Part 3|予約の電話", qv="uk_f", chap="レストランの予約時間を変える|Part 3 電話の会話",
                 dialog=[("us_f2", "女性", "I'd like to book a table for four this Friday at seven."),
                         ("uk_m", "男性", "I'm sorry, we're full at seven. Would eight o'clock work for you?"),
                         ("us_f2", "女性", "Yes, that's fine.")],
                 ja=["今週の金曜7時に、4人で予約したいのですが。", "申し訳ありません、7時は満席です。8時はいかがですか。", "はい、それで大丈夫です。"],
                 qs=[Q("Who most likely is the man?", ["A restaurant employee", "A hotel guest", "A travel agent", "A taxi driver"], 1, "話し手",
                       [("ja", "男性のひとこと。"), ("uk_m", "we're full at seven."),
                        ("ja", "*満席です*、と言えるのは、*お店の人*。予約を受ける側です。")]),
                     Q("How many people will be in the woman's group?", ["Four", "Two", "Seven", "Eight"], 0, "人数",
                       [("ja", "最初の女性のひとこと。"), ("us_f2", "a table for four"),
                        ("ja", "*4人*の席。7と8は、*時刻*の数字です。数字が多い会話は、なんの数かを聞き分けよう。")]),
                     Q("What time will the woman most likely arrive?", ["At eight o'clock", "At seven o'clock", "At four o'clock", "At six o'clock"], 1, "時刻",
                       [("ja", "男性の提案と、女性の返事をつなげます。"), ("uk_m", "Would eight o'clock work for you?"), ("us_f2", "Yes, that's fine."),
                        ("ja", "*8時*でオーケー。最初に言った7時は、満席でした。")])]),
    "q210": dict(part="TOEIC Part 3|同僚との会話", qv="uk_m", chap="オフィスの引っ越しはいつ?|Part 3 同僚との会話",
                 dialog=[("us_f2", "女性", "When are we moving to the new office?"),
                         ("au_m", "男性", "At the end of March."),
                         ("au_m", "男性", "The new building is closer to the station, so commuting will be easier.")],
                 ja=["新しいオフィスには、いつ引っ越すの?", "3月の終わりだよ。", "新しいビルは駅に近いから、通勤が楽になるね。"],
                 qs=[Q("What are the speakers discussing?", ["An office move", "A train schedule", "A new employee", "A building repair"], 0, "話題",
                       [("ja", "最初の女性の質問。"), ("us_f2", "When are we moving to the new office?"),
                        ("ja", "話題は、*オフィスの引っ越し*。駅の話は、あとから出てくる理由です。")]),
                     Q("When will the move take place?", ["At the end of March", "At the start of March", "Next week", "At the end of May"], 1, "時期",
                       [("ja", "男性の答え。"), ("au_m", "At the end of March."),
                        ("ja", "*3月の終わり*。はじめ、と、終わり、を聞き分けよう。")]),
                     Q("What does the man say about the new building?", ["It is near the station", "It is larger", "It has a parking lot", "It is less expensive"], 2, "特徴",
                       [("ja", "男性の、最後のひとこと。"), ("au_m", "The new building is closer to the station"),
                        ("ja", "*駅に近い*。だから、通勤が楽になる、という流れです。")])]),
    "q214": dict(part="TOEIC Part 3|会議の準備", qv="us_f2", chap="会議室が狭すぎる|Part 3 会議の準備",
                 dialog=[("uk_f", "女性", "The conference room on the third floor is too small for thirty people."),
                         ("us_m2", "男性", "Then let's book the hall on the first floor instead.")],
                 ja=["3階の会議室は、30人には狭すぎます。", "では、代わりに1階のホールを予約しましょう。"],
                 qs=[Q("What problem does the woman mention?", ["A room is too small", "A room is too expensive", "A meeting is too long", "A hall is closed"], 0, "問題点",
                       [("ja", "女性のひとこと。"), ("uk_f", "is too small for thirty people."),
                        ("ja", "30人には*狭すぎる*。部屋の大きさが問題です。")]),
                     Q("How many people are expected?", ["Thirty", "Thirteen", "Three", "Forty"], 0, "人数",
                       [("ja", "同じ文の、おわり。"), ("uk_f", "for thirty people."),
                        ("ja", "*30人*。30と13は、音がにているので要注意です。")]),
                     Q("What does the man suggest?", ["Using a different space", "Inviting fewer people", "Changing the date", "Meeting online"], 1, "提案",
                       [("ja", "男性のひとこと。"), ("us_m2", "Then let's book the hall on the first floor instead."),
                        ("ja", "代わりに、1階の*ホール*を。それを、*別の場所を使う*と言いかえたのが正解です。")])]),
    "q228": dict(part="TOEIC Part 3|友人との会話", qv="uk_m", chap="シェアサイクルを返せない|Part 3 友人との会話",
                 dialog=[("us_m2", "男性", "The bike-share station near the park is full, so I can't return my bike."),
                         ("uk_f", "女性", "There's another station behind city hall."),
                         ("uk_f", "女性", "It usually has plenty of space.")],
                 ja=["公園の近くのシェアサイクルの駐輪場がいっぱいで、自転車を返せないんだ。", "市役所の裏にも、もう1つ駐輪場があるよ。", "たいてい、空きがたくさんあるよ。"],
                 qs=[Q("What is the man's problem?", ["He cannot return a bike", "He lost his bike", "His bike is broken", "He cannot find the park"], 0, "問題点",
                       [("ja", "男性のひとこと。"), ("us_m2", "so I can't return my bike."),
                        ("ja", "とめる場所が*いっぱい*で、自転車を*返せない*。困りごとは、文の後半です。")]),
                     Q("Where is the other station?", ["Behind city hall", "Near the park", "Next to a train station", "In front of a library"], 1, "場所",
                       [("ja", "女性のひとこと。"), ("uk_f", "There's another station behind city hall."),
                        ("ja", "*市役所のうしろ*。公園の近くは、*いっぱいだった*場所です。")]),
                     Q("What does the woman say about the other station?", ["It usually has space", "It is closed today", "It is far away", "It costs more"], 2, "特徴",
                       [("ja", "女性の、最後のひとこと。"), ("uk_f", "It usually has plenty of space."),
                        ("ja", "*たいてい空いている*。プレンティ・オブは、*たくさんの*、です。")])]),
    "q150": dict(part="TOEIC Part 4|ビルのお知らせ", qv="us_f2", chap="エアコンの修理のお知らせ|Part 4 アナウンス",
                 dialog=[("uk_m", "話し手", "Good morning. This is the building management office."),
                         ("uk_m", "話し手", "The air conditioning on the third floor will be shut down for repairs from one to three this afternoon."),
                         ("uk_m", "話し手", "During that time, the conference rooms on the fifth floor will be available.")],
                 ja=["おはようございます。ビル管理事務所です。", "3階のエアコンは、修理のため、今日の午後1時から3時まで止まります。", "そのあいだは、5階の会議室をお使いいただけます。"],
                 qs=[Q("Who most likely is making the announcement?", ["Building management staff", "A repair worker", "A hotel manager", "A radio host"], 0, "話し手",
                       [("ja", "最初の文。"), ("uk_m", "This is the building management office."),
                        ("ja", "*ビルの管理事務所*から。修理をする人ではありません。")]),
                     Q("What will happen this afternoon?", ["The air conditioning will be turned off", "The building will close", "A party will be held", "The fifth floor will be cleaned"], 1, "予定",
                       [("ja", "ふたつめの文。"), ("uk_m", "The air conditioning on the third floor will be shut down"),
                        ("ja", "エアコンが*止まる*。それを、*切られる*と言いかえたのが正解です。")]),
                     Q("What are listeners told they can do?", ["Use rooms on another floor", "Leave work early", "Work from home", "Get a free drink"], 2, "代わりの案",
                       [("ja", "最後の文。"), ("uk_m", "the conference rooms on the fifth floor will be available."),
                        ("ja", "*5階の会議室*が使える。それを、*別の階の部屋*と言いかえています。")])]),
    "q160": dict(part="TOEIC Part 4|ラジオの交通情報", qv="uk_m", chap="強い風で電車が運休|Part 4 ラジオの交通情報",
                 dialog=[("us_f2", "話し手", "Good evening. This is the traffic update from City Radio."),
                         ("us_f2", "話し手", "Because of strong winds, the Blue Line between Central Station and the airport has been suspended."),
                         ("us_f2", "話し手", "Service is expected to resume early tomorrow morning.")],
                 ja=["こんばんは。シティ・ラジオの交通情報です。", "強い風のため、中央駅と空港のあいだのブルーラインは、運転を見合わせています。", "運転の再開は、明日の朝早くの見込みです。"],
                 qs=[Q("Why has the Blue Line been suspended?", ["Strong winds", "Heavy rain", "A power failure", "Track repairs"], 1, "理由",
                       [("ja", "ふたつめの文の、はじめ。"), ("us_f2", "Because of strong winds"),
                        ("ja", "*強い風*のため。雨の話は、出てきません。")]),
                     Q("Which section is affected?", ["Central Station to the airport", "City Radio to the airport", "Downtown only", "Between two airports"], 0, "区間",
                       [("ja", "同じ文の、おわりのほう。"), ("us_f2", "between Central Station and the airport"),
                        ("ja", "*中央駅と空港のあいだ*。2つの場所の名前を、セットで聞き取ろう。")]),
                     Q("When is service expected to start again?", ["Tomorrow morning", "Tonight", "Tomorrow afternoon", "Next week"], 2, "再開",
                       [("ja", "最後の文。"), ("us_f2", "Service is expected to resume early tomorrow morning."),
                        ("ja", "運転の*再開*は、*あしたの朝*です。")])]),
    "q166": dict(part="TOEIC Part 4|工場見学", qv="uk_f", chap="チョコレート工場の見学|Part 4 ガイドの話",
                 dialog=[("uk_m", "話し手", "Welcome to our factory tour."),
                         ("uk_m", "話し手", "Today, you'll see how we make our chocolate, from the beans to the final package."),
                         ("uk_m", "話し手", "For safety reasons, please wear the hair nets we handed out and don't touch any of the machines.")],
                 ja=["工場見学へようこそ。", "今日は、豆から最後の包装まで、チョコレートの作り方をご覧いただきます。", "安全のため、お配りしたヘアネットをかぶり、機械にはさわらないでください。"],
                 qs=[Q("Where most likely are the listeners?", ["At a factory", "At a café", "At a farm", "At a supermarket"], 0, "場所",
                       [("ja", "最初の文。"), ("uk_m", "Welcome to our factory tour."),
                        ("ja", "*工場の見学*。最初のひとことで、場所が決まります。")]),
                     Q("What product is mentioned?", ["Chocolate", "Coffee", "Bread", "Tea"], 1, "製品",
                       [("ja", "ふたつめの文。"), ("uk_m", "you'll see how we make our chocolate"),
                        ("ja", "*チョコレート*。豆、と聞いて、コーヒーを選ばないように。")]),
                     Q("What are the listeners asked to do?", ["Wear something on their heads", "Take photos", "Wash their hands", "Stay in pairs"], 2, "お願い",
                       [("ja", "最後の文。"), ("uk_m", "please wear the hair nets we handed out"),
                        ("ja", "*ヘアネットをかぶる*。それを、*頭に身につける*と言いかえています。")])]),
    "q172": dict(part="TOEIC Part 4|社内のスピーチ", qv="us_f2", chap="新しいアプリのお祝い|Part 4 社内のスピーチ",
                 dialog=[("au_m", "話し手", "Thank you all for coming today."),
                         ("au_m", "話し手", "I'm happy to announce that our new app was downloaded over fifty thousand times in its first week."),
                         ("au_m", "話し手", "To celebrate, we'll have a team dinner next Friday."),
                         ("au_m", "話し手", "Please let Mary know by Wednesday if you can join.")],
                 ja=["今日は、お集まりいただきありがとうございます。", "うれしいお知らせです。新しいアプリが、最初の1週間で5万回以上ダウンロードされました。",
                     "お祝いに、来週の金曜日、チームで夕食会を開きます。", "参加できる人は、水曜日までにメアリーに知らせてください。"],
                 qs=[Q("What is the speaker happy about?", ["The success of an app", "A new office", "A sales award", "A new team member"], 1, "話題",
                       [("ja", "ふたつめの文。"), ("au_m", "our new app was downloaded over fifty thousand times in its first week."),
                        ("ja", "アプリが*5万回以上*ダウンロード。それを、*アプリの成功*とまとめたのが正解です。")]),
                     Q("What will happen next Friday?", ["A team dinner", "A product launch", "A training session", "A client visit"], 2, "予定",
                       [("ja", "みっつめの文。"), ("au_m", "we'll have a team dinner next Friday."),
                        ("ja", "*チームの夕食会*です。")]),
                     Q("What should listeners do by Wednesday?", ["Contact a coworker", "Download an app", "Pay a fee", "Choose a restaurant"], 3, "お願い",
                       [("ja", "最後の文。"), ("au_m", "Please let Mary know by Wednesday"),
                        ("ja", "*メアリーに知らせる*。名前を、*同僚*と言いかえたのが正解です。金曜と水曜は、なんの曜日かを聞き分けよう。")])]),
}


# 1会話=3問。数字のキー=耳トレのオレンジ(投稿済み・声と解説はキャッシュ)。"q<番号>"=クイズファイ青を土台に会話を組み直したもの
CONV = {
    # ---------- Part 3 ----------
    3: dict(chap="パンフレットの締め切りが早まる|Part 3 3人の会話", qs=[
        Q("What has the client requested?", ["An earlier deadline", "A lower price", "More photos", "A different design"], 0, "依頼",
          [("ja", "最初の女性のひとこと。"), ("uk_f", "the client now wants the brochure by Thursday instead of Friday."),
           ("ja", "金曜から木曜へ、*1日早く*。締め切りが早まった、と言いかえたのが正解です。")]),
        Q("What does Ken say about the photos?", ["They have not been edited", "They were sent to the client", "They are too small", "They were taken on Friday"], 1, "現状",
          [("ja", "男性、ケンのひとこと。"), ("m", "The photos haven't been edited yet."),
           ("ja", "写真は、*まだ編集されていない*。金曜は、もとの締め切りの曜日です。")]),
        ORIG("申し出")]),
    9: dict(chap="コピー機の紙づまり|Part 3 発言の意図", qs=[
        Q("What problem does the man mention?", ["A machine keeps jamming", "A room is locked", "Some handouts are missing", "A meeting was canceled"], 0, "問題点",
          [("ja", "最初の男性のひとこと。"), ("m", "The new copier on the second floor keeps jamming."),
           ("ja", "コピー機が、なんども*紙づまり*。コピー機を、*機械*と言いかえたのが正解です。")]),
        ORIG("発言の意図"),
        Q("What will the man most likely do next?", ["Use a copier in the lobby", "Call a repair person", "Go to lunch", "Move to the second floor"], 2, "次の行動",
          [("ja", "最後の男性のひとこと。"), ("m", "I'll print the handouts there."),
           ("ja", "そこ、とは*ロビー*のこと。ロビーのコピー機を*使う*、が正解。前の文とつなげて聞こう。")])]),
    "q198": QZ["q198"],
    12: dict(chap="くつの返品と交換|Part 3 場所を聞く問題", qs=[
        ORIG("場所"),
        Q("What does the woman offer?", ["An exchange", "A full refund", "Free delivery", "A discount coupon"], 1, "申し出",
          [("ja", "女性のひとこと。"), ("f", "Would you like to exchange them for a larger pair?"),
           ("ja", "大きいサイズとの*交換*をすすめています。返金ではありません。")]),
        Q("What does the man ask about?", ["A different color", "The store's opening hours", "The price of a bag", "A delivery date"], 2, "たずねたこと",
          [("ja", "最後の男性のひとこと。"), ("us_m2", "could you check if you have them in black?"),
           ("ja", "*黒*があるか、を聞いています。それを、*ちがう色*と言いかえたのが正解です。")])]),
    18: dict(chap="注文した品物が届かない|Part 3 問題点を聞く", qs=[
        Q("When did the man place his order?", ["Last week", "Yesterday", "Last month", "This morning"], 0, "時期",
          [("ja", "最初の男性のひとこと。"), ("us_m2", "I ordered a desk lamp from your store last week"),
           ("ja", "注文したのは、*先週*です。")]),
        ORIG("問題点"),
        Q("What does the woman ask for?", ["An order number", "A phone number", "A receipt", "A new address"], 1, "依頼",
          [("ja", "女性のひとこと。"), ("f", "Could you tell me your order number?"),
           ("ja", "*注文番号*をたずねています。電話番号ではありません。")])]),
    21: dict(chap="プロジェクターが動かない|Part 3 次の行動", qs=[
        Q("What is the problem?", ["Some equipment is not working", "A client is late", "A room is too small", "A presentation was canceled"], 0, "問題点",
          [("ja", "最初の女性のひとこと。"), ("uk_f", "The projector in meeting room B isn't working"),
           ("ja", "プロジェクターが*動かない*。それを、*機器*と大きく言いかえたのが正解です。")]),
        Q("What does the man suggest?", ["Using a different room", "Calling a technician", "Starting later", "Canceling the meeting"], 1, "提案",
          [("ja", "男性のひとこと。"), ("us_m2", "Let's move to room C."),
           ("ja", "レッツは、*しよう*、という提案。シー室に移る、を、*別の部屋を使う*と言いかえています。")]),
        ORIG("次の行動")]),
    "q210": QZ["q210"],
    27: dict(chap="図書館で本を借りる|Part 3 職業を聞く問題", qs=[
        Q("What does the man want to do?", ["Borrow some books", "Buy some books", "Return some books", "Apply for a card"], 0, "目的",
          [("ja", "最初の男性のひとこと。"), ("us_m2", "I'd like to check out these three books"),
           ("ja", "図書館のチェックアウトは、*本を借りる*こと。ホテルのチェックアウトとは、意味がちがいます。")]),
        ORIG("職業"),
        Q("What does the man ask about?", ["When the books must be returned", "Where the books are", "How much the books cost", "Who wrote the books"], 2, "たずねたこと",
          [("ja", "最後の男性のひとこと。"), ("us_m2", "When are they due?"),
           ("ja", "デューは、*期限*。いつまでに*返せばいいか*、をたずねています。")])]),
    30: dict(chap="報告書が遅れた理由|Part 3 同僚との会話", qs=[
        Q("What are the speakers mainly discussing?", ["A sales report", "A meeting room", "A computer password", "A vacation plan"], 0, "話題",
          [("ja", "最初の男性のひとこと。"), ("m", "the sales report isn't on the shared drive yet."),
           ("ja", "話題は、*売上の報告書*。最初のひとことで、会話のテーマが決まります。")]),
        ORIG("理由"),
        Q("What does the man suggest?", ["Contacting the IT team", "Buying a new computer", "Working from home", "Changing the deadline"], 2, "提案",
          [("ja", "最後の男性のひとこと。"), ("m", "Let's ask the IT team to take a look."),
           ("ja", "*アイティーチームに見てもらう*。締め切りの話は、出てきません。")])]),
    "q214": QZ["q214"],
    36: dict(chap="メールの返事が遅れたおわび|Part 3 電話の会話", qs=[
        Q("Where does the man work?", ["At a printing company", "At a travel agency", "At a bank", "At a post office"], 0, "職場",
          [("ja", "最初の男性のひとこと。"), ("au_m", "This is Tom from Sunrise Printing."),
           ("ja", "名前のあとに、*会社の名前*。印刷会社のトムです。")]),
        Q("What did the woman send last week?", ["An e-mail", "A package", "Some flyers", "A contract"], 1, "送ったもの",
          [("ja", "女性のひとこと。"), ("f", "I sent you an e-mail last week about our flyers."),
           ("ja", "送ったのは*メール*。チラシは、メールの*話題*です。聞こえた単語のワナに注意。")]),
        ORIG("あやまる理由")]),
    42: dict(chap="プレゼンの日程と心配ごと|Part 3 同僚との会話", qs=[
        dict(q="When will the man give the presentation?", opts=["On Friday", "On Monday", "This afternoon", "Next month"], ans=1, line=0, head="日にち",
             say=[("ja", "最初の女性のひとこと。"), ("us_f2", "the presentation to the clients on Monday?"),
                  ("ja", "プレゼンは、*月曜*です。金曜は、*練習する日*。曜日が2つ出たら、*なんの日か*を聞き分けよう。")]),
        ORIG("言いかえ"),
        dict(q="What does the woman suggest?", opts=["Rehearsing with him", "Changing the date", "Hiring a translator", "Calling the clients"], ans=0, line=2,
             head="提案",
             say=[("ja", "女性の、最後のひとこと。"), ("us_f2", "Why don't we practice together on Friday?"),
                  ("ja", "ワイ・ドント・ウィーは、*しようよ*、という提案。いっしょに*練習*を、リハーサル、と言いかえています。")])]),
    "q228": QZ["q228"],
    # ---------- Part 4 ----------
    6: dict(chap="閉店時間が早まるお知らせ|Part 4 店内アナウンス", qs=[
        ORIG("目的"),
        Q("Why will the store close early?", ["Because of a holiday", "Because of repairs", "Because of bad weather", "Because of a staff meeting"], 0, "理由",
          [("ja", "理由は、最初の文の最後。"), ("uk_m", "because of the holiday."),
           ("ja", "*祝日のため*、です。")]),
        Q("What is said about the pharmacy counter?", ["It will keep its usual hours", "It will close at noon", "It has moved", "It is offering a discount"], 1, "例外",
          [("ja", "ふたつめの文は、*ただし*、の話。"), ("uk_m", "The pharmacy counter, however, will stay open until nine p.m. as usual."),
           ("ja", "薬局は、*いつも通り*夜9時まであいています。それを、*ふだんの営業時間*と言いかえたのが正解です。")])]),
    "q150": QZ["q150"],
    15: dict(chap="カフェの休業と無料のコーヒー|Part 4 お知らせ", qs=[
        Q("On which floor is the café?", ["The third floor", "The first floor", "The second floor", "The top floor"], 0, "階",
          [("ja", "最初の文。"), ("uk_m", "Our café on the third floor is closed today"),
           ("ja", "カフェは*3階*。1階は、*案内所*がある階です。数字が2つ出たら、なんの場所かを聞き分けよう。")]),
        Q("Why is the café closed today?", ["It is being repaired", "It is a holiday", "It is moving", "It ran out of coffee"], 0, "理由",
          [("ja", "同じ文の、おわり。"), ("uk_m", "closed today for repairs."),
           ("ja", "*修理のため*。コーヒーがなくなった、は、聞こえた単語のワナです。")]),
        ORIG("もらえるもの")]),
    24: dict(chap="歯医者の予約の変更|Part 4 電話のメッセージ", qs=[
        ORIG("目的"),
        Q("Why does the appointment need to be changed?", ["The doctor is ill", "The clinic is closed for repairs", "The patient is busy", "A machine is broken"], 1, "理由",
          [("ja", "ふたつめの文の、はじめのほう。"), ("us_f2", "Unfortunately, the doctor is sick"),
           ("ja", "先生が*病気*。正解は、同じ意味の、べつの単語で言いかえています。")]),
        Q("What is the listener asked to do?", ["Return a call", "Come in early", "Send an e-mail", "Bring a document"], 2, "お願い",
          [("ja", "最後のひとこと。"), ("us_f2", "Please call us back to confirm."),
           ("ja", "*折り返しの電話*をしてほしい、です。")])]),
    "q160": QZ["q160"],
    33: dict(chap="搭乗口のアナウンス|Part 4 空港", qs=[
        Q("Where is the flight going?", ["To Singapore", "To Seoul", "To Sydney", "To Shanghai"], 0, "行き先",
          [("ja", "最初の文。"), ("uk_m", "passengers on Flight 208 to Singapore."),
           ("ja", "行き先は、*シンガポール*。便の番号と行き先は、最初のひとことで出ます。")]),
        Q("When will boarding begin?", ["In ten minutes", "In five minutes", "In two hours", "In twenty minutes"], 1, "時間",
          [("ja", "ふたつめの文。"), ("uk_m", "Boarding will begin in ten minutes at Gate 5."),
           ("ja", "搭乗は*10分後*。5は、*ゲートの番号*です。")]),
        ORIG("お願い")]),
    "q166": QZ["q166"],
    39: dict(chap="大雨の天気予報|Part 4 ラジオ", qs=[
        Q("What is the broadcast mainly about?", ["The weather", "Traffic accidents", "A sports event", "Road construction"], 0, "テーマ",
          [("ja", "最初の文。"), ("us_m2", "this is Radio Bay with your weather update."),
           ("ja", "*天気の情報*です。トークの話題は、最初の文でつかもう。")]),
        Q("What might happen this afternoon?", ["Some roads may flood", "A bridge will close", "Trains will be delayed", "The power will go out"], 1, "予想",
          [("ja", "ふたつめの文。"), ("us_m2", "Heavy rain is expected this afternoon, and some roads may flood."),
           ("ja", "大雨で、*道路が水につかる*かもしれない。聞こえた通りの選択肢が正解です。")]),
        ORIG("提案")]),
    "q172": QZ["q172"],
    45: dict(chap="港のツアーの案内|Part 4 ガイドの話", qs=[
        Q("Who most likely is the speaker?", ["A tour guide", "A boat captain", "A restaurant owner", "A museum worker"], 0, "話し手",
          [("ja", "最初の文。"), ("uk_f", "I'm Sophie, your guide today."),
           ("ja", "話し手は、*ツアーのガイド*。船長は、船の話からのワナです。")]),
        Q("Where will the listeners have lunch?", ["Near a lighthouse", "On the boat", "At a hotel", "In a museum"], 1, "場所",
          [("ja", "ふたつめの文の、おわりのほう。"), ("uk_f", "and then have lunch by the lighthouse."),
           ("ja", "お昼は、*灯台のそば*。バイは、ここでは、*そばに*という意味です。")]),
        ORIG("最初にすること")]),
}
DISP = {"オン・マンデー": "on Monday", "フライデー": "Friday", "ワイ・ドント・ウィー": "Why don't we", "パート3とパート4": "Part 3・4",
        "トーイックリスニング": "TOEICリスニング", "クライアンツ": "clients", "ナーバス": "nervous"}
DISP.update({"レッツ": "Let's", "チェックアウト": "check out", "デュー": "due", "アイティー": "IT", "プレンティ・オブ": "plenty of",
             "リジューム": "resume", "バイは": "by は"})

INTRO = ("TOEIC Part 3・4 本番1回分", "*23セット 69問* を通しで",
         "トーイックリスニング、パート3とパート4の、本番1回分です。パート3の会話が13セット、パート4のトークが10セット。"
         "どれも、音声は1回だけ。聞いたあとに、3つの設問に答えます。"
         "答え合わせでは、正解の根拠になる一文に、色をつけて解説します。チャプターから、好きなセットだけ解くこともできます。")
SUMMARY = [("先読み", "音声の前に設問を読む", "When / What / suggest"),
           ("言いかえ", "正解は別の言葉で", "never presented → lacks experience"),
           ("ワナ", "聞こえた単語そのまま", "clients → angry?")]
SUMMARY_SAY = "まとめです。音声の前に、*設問を先読み*する。正解は、*言いかえ*で出てくる。聞こえた単語がそのまま入った選択肢は、*ワナ*をうたがう。この3つで、パート3とパート4は、ぐっと楽になります。"
END_HOOK = "先読みと言いかえが見えてきたら、次は、自分の口で使う番です。"

# 案内(声)。①処方箋=先読みが追いつかない人へ(公式問題集)②自己採点=8会話(24問)のあと
RX = ("音声が始まる前に、設問を読みきれなかった人。それは、耳の力より、*本番の形に慣れていない*だけです。"
      "説明欄の公式問題集で、同じ形を何セットか解くと、*先読みのリズム*が体に入ります。")
RX_AFTER = 2
SCORE_AFTER, SCORE_Q, SCORE_OK = 13, 39, 30
SCORE = (f"パート3は、ここまで。自己採点です。ここまでの{SCORE_Q}問、何問正解できましたか?"
         f"{SCORE_OK}問以上の人は、聞き取る力は、もう十分。次は、*英語で話す練習*へ。"
         "それより少なかった人は、まず、*公式問題集で本番の形*に慣れるのが近道です。どちらも、説明欄にまとめています。")
gr.YOMI.update({"39問": "さんじゅうきゅうもん", "30問": "さんじゅうもん", "69問": "ろくじゅうきゅうもん", "10分後": "じゅっぷんご", "13セット": "じゅうさんセット", "10セット": "じゅっセット", "23セット": "にじゅうさんセット", "1日": "いちにち", "30人": "さんじゅうにん", "4人": "よにん", "5万回": "ごまんかい", "3階": "さんがい", "1階": "いっかい", "5階": "ごかい", "見どころ": "みどころ", "3問": "さんもん", "何問": "なんもん", "1回": "いっかい",
                "一文": "いちぶん", "3つ": "みっつ", "2つ": "ふたつ", "読みきれなかった": "よみきれなかった", "何セット": "なんセット"})


def score_card(b, t, D):
    ye.right_card(b, t, f"自己採点|ここまでの{SCORE_Q}問", [(f"*{SCORE_OK}問以上* → 英語で話す練習へ", 34, False),
                                                       (f"*{SCORE_OK}問未満* → 公式問題集で本番の形に", 34, False)], x=980, y=150, w=880, d=0.3)


# ---------- 画面の部品 ----------
def script_lines(dialog):
    return [(lab, txt) for _, lab, txt in dialog]


def script_card(base, t, lines, x=70, y=150, w=860, on=None, dim=False, active=None, size=36, d=0.1, title="スクリプト"):
    """左:会話のスクリプト。on=根拠の行(青+うすい青の地)、dim=ほかの行を薄く、active=いま読んでいる行(オレンジの線)"""
    f, fl = gr.serif(size, 600), gr.jp(28)
    lh = int(size * 1.45)
    blocks = [(lab, ye.wrap(txt, f, w - 190)) for lab, txt in lines]
    hgt = 100 + sum(len(b) * lh + 26 for _, b in blocks) + 20
    lay, g = ye.card(w, hgt, title)
    yy = 100
    for i, (lab, rows) in enumerate(blocks):
        hit = on is not None and i == on
        col = BLUE if hit else ((185, 185, 185) if dim and not hit else INK)
        bh = len(rows) * lh
        if hit: g.rounded_rectangle([44, yy - 8, w - 4, yy + bh + 4], 14, fill=LIGHT + (255,))
        if active == i: g.rounded_rectangle([40, yy - 4, 48, yy + bh], 4, fill=ORANGE + (255,))
        g.rounded_rectangle([62, yy + 4, 150, yy + 46], 21, fill=((ORANGE if active == i else BLUE) if not (dim and not hit) else (205, 205, 205)) + (255,))
        g.text((106, yy + 25), lab, font=fl, fill=(255, 255, 255, 255), anchor="mm")
        for r in rows:
            g.text((176, yy), r, font=f, fill=col + (255,)); yy += lh
        yy += 26
    ye.appear(base, lay, x, y, t, d)


def listen_card(base, t, labels, act, x=70, y=150, w=860, d=0.1):
    """左:音声のあいだ。話者の丸(話している人が光る)。スクリプトは見せない"""
    lay, g = ye.card(w, 520, "音声")
    n = len(labels)
    for i, lab in enumerate(labels):
        cx = w / 2 + 20 + (i - (n - 1) / 2) * 250
        on = act == i
        r = 92 if on else 80
        g.ellipse([cx - r, 300 - r, cx + r, 300 + r], fill=(ORANGE if on else (240, 240, 240)) + (255,))
        lr.headphones(g, cx, 300, 44, (255, 255, 255) if on else (175, 175, 175))
        g.text((cx, 440), lab, font=gr.jp(36), fill=(ORANGE if on else GRAY) + (255,), anchor="mm")
    ye.appear(base, lay, x, y, t, d)


def questions_card(base, t, qs, first, x=980, y=150, w=880, cur=None, k=None, ans=None, d=0.2):
    """右:3問の設問と選択肢(問題用紙)。cur=いま読んでいる設問、k=解答時間の進み(0〜1)、ans=正解を見せる設問"""
    fq, fo = gr.serif(31, 700), gr.serif(29, 500)
    rows = []
    for j, Q in enumerate(qs):
        rows.append(("q", j, f"{first + j}. {Q['q']}"))
        for a, o in enumerate(Q["opts"]): rows.append(("o", j, a, f"({AB[a]}) {o}"))
    hgt = 90 + len(qs) * (52 + 4 * 42 + 22) + 10
    lay, g = ye.card(w, hgt, "問題用紙")
    yy = 92
    for r in rows:
        j = r[1]
        faint = cur is not None and j != cur
        if r[0] == "q":
            if cur == j: g.rounded_rectangle([40, yy - 6, w, yy + 46], 12, fill=(255, 240, 228, 255))
            g.text((60, yy), ye.wrap(r[2], fq, w - 80)[0], font=fq, fill=((185, 185, 185) if faint else INK) + (255,))
            if cur == j and k is not None:
                g.rounded_rectangle([60, yy + 44, 60 + (w - 100) * (1 - k), yy + 50], 3, fill=ORANGE + (255,))
            yy += 56
        else:
            ok = ans == j and r[2] == qs[j]["ans"]
            if ok: g.rounded_rectangle([76, yy - 4, 76 + fo.getlength(r[3]) + 28, yy + 38], 10, fill=LIGHT + (255,), outline=BLUE + (255,), width=3)
            col = BLUE if ok else ((185, 185, 185) if faint or ans == j else (70, 70, 70))
            g.text((90, yy), r[3], font=fo, fill=col + (255,)); yy += 42
            if r[2] == 3: yy += 22
    ye.appear(base, lay, x, y, t, d)


def answer_card(base, t, n, Q, x=980, y=150, w=880, d=0.15):
    """右:答え合わせの1問(設問+4つ+正解)"""
    fq, fo = gr.serif(34, 700), gr.serif(32, 500)
    ql = ye.wrap(f"{n}. {Q['q']}", fq, w - 100)
    lay, g = ye.card(w, 100 + len(ql) * 50 + 20 + 4 * 58 + 20, f"設問{n}|{Q.get('head', '')}")
    yy = 96
    for l in ql: g.text((60, yy), l, font=fq, fill=INK + (255,)); yy += 50
    yy += 16
    for a, o in enumerate(Q["opts"]):
        ok = a == Q["ans"]
        g.rounded_rectangle([60, yy, w - 20, yy + 50], 14, fill=(LIGHT if ok else (246, 246, 246)) + (255,),
                            outline=(BLUE if ok else (230, 230, 230)) + (255,), width=3 if ok else 2)
        g.text((84, yy + 25), f"({AB[a]}) {o}", font=fo, fill=(BLUE if ok else (170, 170, 170)) + (255,), anchor="lm")
        yy += 58
    ye.appear(base, lay, x, y, t, d)


def ja_card(base, t, rows, active=None, x=980, y=150, w=880, d=0.2):
    f = gr.jp(32, bold=False)
    wr = []
    for r in rows:
        line, out = "", []
        for ch in r:
            if f.getlength(line + ch) > w - 120 and ch not in "、。」?!": out.append(line); line = ch
            else: line += ch
        wr.append(out + [line])
    lay, g = ye.card(w, 100 + sum(len(x) * 50 + 30 for x in wr), "和訳")
    yy = 96
    for i, ls in enumerate(wr):
        if active == i: g.rounded_rectangle([40, yy - 4, 48, yy + len(ls) * 50 - 6], 4, fill=ORANGE + (255,))
        for l in ls: g.text((66, yy), l, font=f, fill=INK + (255,)); yy += 50
        yy += 30
    ye.appear(base, lay, x, y, t, d)


# ---------- 組み立て ----------
def dur(k, x):
    return float(x) if k == "gap" else sr.dur(k, x)


def starts_of(parts):
    """各パーツの始まりの時刻(scene の中)"""
    out, acc = [], 0.08
    for k, x in parts:
        out.append(acc); acc += dur(k, x) + 0.08
    return out


def build(nos, chap_fn=None, ctas=None):
    S, chapters = [], []
    ctas = ctas or {}
    J = _j()

    def scene(content, parts, default=2.0, outro=0.3, chap=None):
        ds = [dur(k, x) for k, x in parts]
        D = max(1.3, 0.08 + sum(x + 0.08 for x in ds) + 0.12) if parts else default
        subs, acc = [], 0.08
        for (k, x), dd in zip(parts, ds):
            if k == "ja": subs.append((acc, x, dd))
            acc += dd + 0.08
        if chap: chapters.append((sum(s0[0] for s0 in S), chap))

        def f(bb, t):
            def draw(b):
                content(b, t, D)
                for st, x, dd in subs:
                    if st <= t < st + dd + 0.5: ye.subtitle(b, t, x, dd, start=st)
            ko = max(0.0, (t - (D - outro)) / outro)
            if ko <= 0: draw(bb); return
            k = gr.ease(ko); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(lay)
            lay = lay.filter(ImageFilter.GaussianBlur(10 * k)); lay.putalpha(lay.split()[3].point(lambda v: int(v * (1 - k))))
            bb.alpha_composite(lay.crop((0, int(60 * k), W, H)), (0, 0))
        S.append((D, f, parts))
        return D

    l1, l2, say = INTRO
    label = "TOEIC L&R リスニング"
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, l1, l2, y=280, s1=64, s2=110), ye.step_pill(b, t, "L", label, x=(W - pw) / 2, y=600)),
          [("ja", say)], chap="はじめに")
    qn = 1
    for i, no in enumerate(nos, 1):
        C = CONV[no]
        Q0 = C if "dialog" in C else lr.QS[no]
        nv = Q0["qv"]  # ナレーター=耳トレで設問を読んだ声
        qs = []
        for x in C["qs"]:
            if x.get("kind") == "orig":
                qs.append(dict(q=Q0["question"], opts=Q0["opts"], ans=Q0["ans"], line=Q0["point_line"], head=x["head"],
                               say=Q0["point"] + Q0["trap"], orig=True))
            else:
                qs.append(x)
        labels = []
        for _, lab, _ in Q0["dialog"]:
            if lab not in labels: labels.append(lab)
        lines = script_lines(Q0["dialog"])
        first, last = qn, qn + len(qs) - 1
        tag = f"Q{first}-{last}"
        kind = "トーク" if "Part 4" in Q0["part"] else "会話"
        # 1) 先読み
        pre = [("ja", f"問題{first}から{last}。{kind}を聞く前に、設問を先に読もう。"), ("gap", "3.5")]
        scene(lambda b, t, D, qs=qs, first=first, tag=tag, labels=labels: (
            ye.step_pill(b, t, tag, "先読み"), listen_card(b, t, labels, None),
            questions_card(b, t, qs, first)),
            pre, chap=chap_fn(first, last, C) if chap_fn else f"問題{first}〜{last} {C['chap']}")
        # 2) 音声(会話1回 → 設問を読む+解答時間)
        parts = [(nv, f"Questions {first} through {last} refer to the following {'talk' if kind == 'トーク' else 'conversation'}."), ("gap", "0.5")]
        for v, lab, txt in Q0["dialog"]:
            parts += [(v, txt), ("gap", "0.3")]
        qmark = []
        for j, Q in enumerate(qs):
            parts += [("gap", "0.4"), (nv, f"Question {first + j}."), ("gap", "0.2"), (nv, Q["q"])]
            qmark.append(len(parts) - 3)
            parts += [("gap", f"{ANSWER_GAP}")]
        st = starts_of(parts)
        spk = [(st[p], labels.index(Q0["dialog"][m][1]), dur(*parts[p])) for m, p in enumerate(range(2, 2 + 2 * len(Q0["dialog"]), 2))]
        qwin = [(st[p], st[p + 4] if p + 4 < len(st) else None) for p in qmark]  # 設問 j の読み始め〜次の設問

        def listen(b, t, D, qs=qs, first=first, tag=tag, spk=spk, qwin=qwin, st=st, qmark=qmark, labels=labels):
            act = next((ix for s0, ix, d in spk if s0 <= t < s0 + d + 0.2), None)
            cur = next((j for j, (a, z) in enumerate(qwin) if a <= t and (z is None or t < z)), None)
            k = None
            if cur is not None:
                p = qmark[cur]; s_ans = st[p + 3]  # 解答時間の始まり
                if t >= s_ans: k = min(1.0, (t - s_ans) / ANSWER_GAP)
            ye.step_pill(b, t, tag, "音声は1回だけ")
            listen_card(b, t, labels, act, d=0)
            questions_card(b, t, qs, first, cur=cur, k=k, d=0)
        scene(listen, parts)
        # 3) 答え合わせ(1問ずつ)
        for j, Q in enumerate(qs):
            n = first + j
            p = [("ja", f"設問{n}。正解は、{AB_SAY[Q['ans']]}。")] + list(Q["say"])
            scene(lambda b, t, D, Q=Q, n=n, tag=tag, lines=lines: (
                ye.step_pill(b, t, tag, f"答え合わせ {n}"), script_card(b, t, lines, on=Q["line"], dim=True, d=0.0),
                answer_card(b, t, n, Q)), p)
        # 4) スクリプトと和訳でもう一度
        ja = J[no][0]
        p = [("ja", "スクリプトと和訳です。もう一度、聞いてみよう。"), ("gap", "0.3")]
        for v, lab, txt in Q0["dialog"]:
            p += [(v, txt), ("gap", "0.3")]
        st2 = starts_of(p)
        win = [(st2[2 + 2 * m], dur(*p[2 + 2 * m])) for m in range(len(Q0["dialog"]))]
        last_ans = lambda b, t, D, tag=tag, ja=ja, full=True, lines=lines: (ye.step_pill(b, t, tag, "スクリプトと和訳"), script_card(b, 99, lines, d=0.0),
                                                              full and ja_card(b, 99, ja))
        scene(lambda b, t, D, tag=tag, ja=ja, win=win, lines=lines: (
            ye.step_pill(b, t, tag, "スクリプトと和訳"),
            script_card(b, t, lines, active=next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None), d=0.0),
            ja_card(b, t, ja, active=next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None))), p)
        for say in ctas.get(i, []):
            say, extra = say if isinstance(say, tuple) else (say, None)
            scene(lambda b, t, D, last_ans=last_ans, extra=extra: (last_ans(b, 99, D, full=not extra), ye.next_badge(b, t), extra and extra(b, t, D)),
                  [("ja", say)], chap="自己採点" if extra else None)
        qn = last + 1
    scene(lambda b, t, D: ye.summary_card(b, t, SUMMARY, y=50, title="まとめ|Part 3・4 の解き方"), [("ja", SUMMARY_SAY)], chap="まとめ")
    scene(lambda b, t, D: (ye.summary_card(b, 99, SUMMARY, y=50, title="まとめ|Part 3・4 の解き方"), ye.next_steps(b, t, D, y=830)),
          [("ja", END_HOOK + ye.END_FLOW)], chap="次の一歩")
    return S, chapters


def render(S, out):
    """ye.render と同じ+英語の声のあいだは BGM を下げる(gr.DUCK_GAIN)"""
    ye.OUT.mkdir(parents=True, exist_ok=True)
    if gr.DRAFT: out = out.with_name(out.stem + "_draft.mp4")
    clips, speak, acc = [], [], 0.0
    for D, f, parts in S:
        t = acc + 0.08
        for k, x in parts:
            if k == "gap": t += float(x) + 0.08; continue
            mp3, dd = gr.tts(k, x); clips.append((t, mp3))
            if k != "ja": speak.append((t, t + dd))
            t += dd + 0.08
        acc += D
    total = acc
    starts, a = [], 0.0
    for D, _, _ in S: starts.append(a); a += D
    tr = gr.TRACKS[0]
    # BGM は先に1本の wav にして、英語の声のあいだを下げておく(区間が数百あると ffmpeg の式が長すぎて止まるため)
    import numpy as np, soundfile as sf
    bgm_wav = ye.OUT / f"{out.stem}_bgm.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(ROOT / "assets" / "bgm" / tr["file"]), "-t", f"{total}",
                    "-ac", "2", "-ar", "44100", str(bgm_wav)], check=True)
    a, sr0 = sf.read(bgm_wav)
    env = np.ones(len(a))
    for s, e in speak:
        env[int(max(0, s - 0.3) * sr0):int((e + 0.3) * sr0)] = gr.DUCK_GAIN
    k = int(0.04 * sr0); env = np.convolve(env, np.ones(k) / k, mode="same")  # 切りかえを少しなめらかに
    fo = int(sr0); env[-fo:] *= np.linspace(1, 0, fo)
    sf.write(bgm_wav, a * 0.07 * env[:, None], sr0)
    # 声も先に1本に混ぜる(1本ずつ -18 LUFS にそろえる処理は今までと同じ。入力が数百あると ffmpeg がメモリ不足で止まるため)
    ncache = ROOT / "cache" / "loudnorm18"; ncache.mkdir(parents=True, exist_ok=True)
    mix_a = a * 0.07 * env[:, None]
    for t0, mp3 in clips:
        nw = ncache / (Path(mp3).stem + ".wav")
        if not nw.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", "loudnorm=I=-18:TP=-3:LRA=7,aresample=44100",
                            "-ac", "2", "-ar", "44100", str(nw)], check=True)
        v, _ = sf.read(nw)
        if v.ndim == 1: v = np.stack([v, v], 1)
        i0 = int(t0 * sr0); i1 = min(len(mix_a), i0 + len(v))
        mix_a[i0:i1] += v[:i1 - i0]
    sf.write(bgm_wav, mix_a, sr0, subtype="FLOAT")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-i", str(bgm_wav),
           "-filter_complex", "[1:a]alimiter=limit=0.9[a]", "-map", "0:v", "-map", "[a]", "-t", f"{total}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-c:a", "aac", "-b:a", "160k", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    base = ye.bg()
    for fi in range(int(total * FPS)):
        tg = fi / FPS
        k = max(i for i, s0 in enumerate(starts) if s0 <= tg)
        fr = base.copy(); S[k][1](fr, tg - starts[k])
        fr.convert("RGB").save(p.stdin, "JPEG", quality=90)
    p.stdin.close(); p.wait()
    out.with_suffix(".voice.json").write_text(json.dumps(gr.MANIFEST, ensure_ascii=False, indent=1)); gr.MANIFEST.clear()
    print(out, f"{total:.1f}s")
    return out


META = dict(
    title="TOEIC Part 3・4 本番形式 1回分69問|会話とトークを1回だけ聞いて解く通し練習【TOEICリスニング】",
    title_b="TOEICリスニング Part3 Part4 模試 23セット|先読み・言いかえ・ワナを1問ずつ解説【聞き流しにも】",
    topic="TOEIC Part 3・4 のリスニング",
    thumb=("Part 3・4", "本番1回分 通しで解く", "69", "問を解説"),
    overview="TOEIC L&R リスニングの Part 3(会話13セット)と Part 4(トーク10セット)を、本番と同じ形で1回分まとめました🎧\n"
             "音声は1回だけ → 設問の読み上げと解答時間 → 答え合わせ(根拠の一文に色)→ スクリプトと和訳でもう一度。\n\n"
             "Part 3 が終わったところで自己採点があります。チャプターから、好きなセットだけ解くこともできます。\n"
             "英文・設問はすべてオリジナルです。",
    moment="答え合わせを聞けば分かるのに、本番だと先読みが追いつかない…。\n"
           "それは耳の力より、本番の形に慣れているかどうかの差です💡",
    hashtags="#TOEICリスニング #TOEICPart3 #TOEIC模試",
    tags="TOEIC,TOEICリスニング,Part3,Part4,TOEIC Part3,TOEIC Part4,本番形式,模試,先読み,言いかえ,TOEIC600点,TOEIC730点,聞き流し,英語リスニング,ビジネス英語",
)


def write_txt(chapters, total):
    import yt_cta, yt_thumb
    # 声の案内と同じ順(公式問題集 → スピーク → PROGRIT)。この動画だけの選び方を足す
    yt_cta.TAKE["toeic_total"] = ["toeic_official_13"]; yt_cta.MATSU["toeic_total"] = ["progrit"]; yt_cta.UME["toeic_total"] = ["speak"]
    for d in (yt_cta.TAKE_LEAD, yt_cta.AFTER, *[v for v in vars(yt_cta).values() if isinstance(v, dict) and "listening" in v and "toeic_total" not in v]):
        if "listening" in d and "toeic_total" not in d: d["toeic_total"] = d["listening"]
    V = META
    chap = "\n".join(f"{stamp(t)} {c}" for t, c in chapters)
    desc = (f"🎧 リスニングの復習・音声つきのページ(無料)はこちら👇\nhttps://eng-navi.github.io/listening/?utm_source=youtube\n\n"
            f"{V['overview'].strip()}\n\n"
            f"{yt_cta.flow('toeic_total', V['topic'], seed='yt_long_' + KEY, area='toeic_total', moment=V['moment'])}\n\n▼ チャプター\n{chap}\n\n"
            f"{gr.TRACKS[0]['credit']}\n\n{V['hashtags']}")
    txt = ye.OUT / f"{KEY}.txt"
    txt.write_text(f"タイトル:\n{V['title']}\n\nタイトル案B(ずらし):\n{V['title_b']}\n\n説明欄:\n{desc}\n\n"
                   f"タグ(任意。パソコンの YouTube Studio →「すべて表示」→「タグ」欄に。説明欄には貼らない=キーワードの詰め込みになる):\n{V['tags']}\n\n固定コメント(投稿後にコメントして「固定」):\n{yt_cta.pinned(V['topic'])}\n")
    yt_thumb.make(*V["thumb"], yt_thumb.pick(KEY), ye.OUT / f"{KEY}_thumb.jpg")
    print(txt, stamp(total))


def stamp(x):
    h, m, s = int(x // 3600), int(x % 3600 // 60), int(x % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


CHAP = lambda first, last, C: f"問題{first}〜{last} {C['chap']}"


def main(cmd):
    ye.DISP.update(DISP)
    if cmd == "test":  # 1会話+案内2つ+まとめ・次の一歩
        S, chapters = build([42], ctas={1: [RX, (SCORE, score_card)]})
        out = render(S, ye.OUT / f"{KEY}_test.mp4")
    elif cmd == "frames":  # 画面の確認用に静止画を書き出す(声は作る)
        S, _ = build([42], ctas={1: [RX, (SCORE, score_card)]})
        d = ye.OUT / "toeic_total_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            for frac in (0.5, 0.92):
                fr = ye.bg(); f(fr, D * frac); fr.convert("RGB").save(d / f"s{i:02d}_{int(frac * 100)}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    elif cmd == "txt":  # 説明欄とサムネだけ(本番の書き出しのあと、長さはチャプターから)
        S, chapters = build(list(CONV), chap_fn=CHAP, ctas={RX_AFTER: [RX], SCORE_AFTER: [(SCORE, score_card)]})
        write_txt(chapters, sum(x[0] for x in S)); return
    elif cmd == "pick":  # 指定したセットだけの画面確認(静止画)
        nos = [int(x) if x.isdigit() else x for x in sys.argv[2:] if not x.startswith("--")]
        S, _ = build(nos)
        d = ye.OUT / "toeic_total_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            fr = ye.bg(); f(fr, D * 0.92); fr.convert("RGB").save(d / f"p{i:02d}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    else:
        S, chapters = build(list(CONV), chap_fn=CHAP, ctas={RX_AFTER: [RX], SCORE_AFTER: [(SCORE, score_card)]})
        out = render(S, ye.OUT / f"{KEY}.mp4")
        if not gr.DRAFT: write_txt(chapters, sum(x[0] for x in S))
    print("chapters:", *[f"{stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
