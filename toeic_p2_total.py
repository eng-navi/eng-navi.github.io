"""TOEIC Part 2 本番形式(横長・30〜40分・応答問題)。耳トレの青(投稿済み)の声と解説を使い回す。

    python3 toeic_p2_total.py test --draft    # 1問+途中の案内2つ+まとめ・次の一歩だけ(Kokoro)→ out/yt_explain/toeic_p2_total_test_draft.mp4
    python3 toeic_p2_total.py frames --draft  # テスト版の静止画 → out/yt_explain/toeic_p2_total_frames/
    python3 toeic_p2_total.py pick 52 --draft # 指定した問題の静止画
    python3 toeic_p2_total.py build           # 本番 → out/yt_explain/toeic_p2_total.mp4 と .txt・サムネ(ROUNDS を埋めてから)
    python3 toeic_p2_total.py txt             # 説明欄とサムネだけ作り直す

作りは toeic_total.py / eiken_total.py と同じ(画面の部品・render・案内の入れ方はそのまま使う)。ちがうのは Part 2 の本番の形:
問題用紙には何もない(Mark your answer だけ)→「No.n」→ 質問1回 → (A)(B)(C) の応答を1回ずつ → 解答時間5秒(本番と同じ)。
先読みの場面はない。色は耳トレの青。答え合わせは耳トレのリールの声(正解・ポイント・ワナ)をそのまま使う。

本番(2026-12-16):耳トレの青の本編17+応用17(応用は答えがコメント欄だけ → 解説を書き足した)
+クイズファイ青の短い質問に応答3つを足して6問 = 40問 = 20問×2回(各回のあとに自己採点)。
"""
import sys

import grammar_reel as gr
import listening_reel as lr
import toeic_total as tt
import yt_explain as ye

KEY = "toeic_p2_total"
W, H = ye.W, ye.H
BLUE, INK, GRAY, LIGHT = ye.BLUE, ye.INK, ye.GRAY, ye.LIGHT
P2 = lr.COLORS["blue"]
tt.ORANGE = P2  # 話している人・読んでいる行の色を青に
AB = "ABC"
AB_SAY = ["エー", "ビー", "シー"]
ANSWER_GAP = 5.0  # Part 2 の本番は5秒
NARR = "uk_m"     # 「No. n.」を読む声
PER_ROUND = 20

# キー=耳トレの番号(青・投稿済み)。"a52" のような応用は、リールでは答えがコメント欄だけ → 解説を書き足した。chap=チャプター名(小さい検索ワード)
# (応用 52 は本編7と応用7に質問が似ているので使わず、応用1を入れた)
MAIN_CHAP = {
    4: "Would you like me to|申し出への答え", 7: "Who の質問|担当者はだれ?", 10: "When の質問|時刻を言わない答え",
    13: "Why の質問|Because のない答え", 16: "Where の質問|予備の紙はどこ?", 19: "Why don't we|提案への答え",
    22: "A or B の質問|どちらかを選ぶ", 25: "否定疑問文|Yes / No の答え方", 28: "How long の質問|かかる時間",
    31: "What time の質問|時刻で答える", 34: "Could you のお願い|引き受ける答え", 37: "Have you finished|遠回しの答え",
    40: "Do you know who|わからないという答え", 43: "質問ではない文|次の行動で答える", 46: "付加疑問文 wasn't it?|確認の質問",
    49: "Which の質問|どれかを答える", 52: "Where の質問|会議のメモはどこ?",
}


def A(src, chap, q_ja, ja, say, point, trap, order=(0, 1, 2)):
    """応用問題(lr.QS[src]["app"])に、和訳と答え合わせの解説を足す。ja=元の順の和訳。order=応答の並べかえ(正解が C の回を増やす)。
    point の "@" は正解の応答の英文に置きかわる"""
    ap = lr.QS[src]["app"]
    opts = [(ap["opts"][i], ja[i]) for i in order]
    return P(chap, ap["q"], q_ja, ap["ov"], opts, list(order).index(ap["ans"]), say, point, trap)


def P(chap, q, q_ja, ov, opts, ans, say, point, trap):
    return dict(chap=chap, q=q, q_ja_rows=[q_ja], ov=ov, opts=opts, ans=ans, ja_say=say,
                point=[(ov, opts[ans][0]) if x == "@" else ("ja", x) for x in point], trap=[("ja", x) for x in trap])


C_LAST, C_FIRST = (0, 2, 1), (1, 2, 0)  # 2番目の正解を C に/1番目の正解を C に
APPS = {
    "a1": A(1, "When の質問|まだ確認中という答え", "大阪からの荷物は、いつ届きますか。",
            ["航空便で送られました。", "仕入れ先から、まだ確認がとれていません。", "はい、無事に届きました。"],
            "仕入れ先から、まだ確認がとれていません。",
            ["ウェンと聞かれても、日にちで答えるとは限りません。", "@", "*まだわからない*、と伝える、遠回しの答えです。"],
            ["エーは、シップメントと*似た音*のワナ。シーは、ウェンの質問に*イエス*で答えているので、ばつ。"]),
    "a4": A(4, "A or B の質問|タクシーか電車か", "空港まで、タクシーと電車、どちらで行きましょうか。",
            ["飛行機は正午に出ます。", "この時間は、電車のほうが早いですよ。", "はい、それにします。"],
            "この時間は、電車のほうが、早いですよ。",
            ["電車か、タクシーか。*どちらか*を聞く質問です。", "@", "電車をすすめて、早いという*理由*まで伝えています。"],
            ["エーは、空港からの*連想*のワナ。シーは、どちらかを聞かれているのに、*イエス*で答えているワナです。"]),
    "a7": A(7, "Where should I|置く場所を答える", "この箱は、どこに置けばいいですか。",
            ["ドアのそばに置いておいてください。", "10箱くらいです。", "明日の朝です。"],
            "ドアのそばに、置いておいてください。",
            ["ウェアは、*場所*を聞いています。", "@", "ドアのそば、と*場所*で答えています。"],
            ["ビーは、ボックスの*同じ音*を使った、*数*の答え。シーは、*時*の答え。ウェンの質問なら合います。"]),
    "a10": A(10, "Who will の質問|名前を言わない答え", "明日の講習会は、だれが進行しますか。",
             ["9時です。", "営業チームのだれかです。", "先週、中止になりました。"],
             "営業チームの、だれかです。",
             ["だれが進行するか、*ひと*を聞いています。", "@", "名前がわからなくても、営業チームのだれか、と*ひと*で答えています。"],
             ["エーは、*時刻*の答え。ビーは、あしたの話なのに、先週のこと。*時*がずれています。"], C_LAST),
    "a13": A(13, "Why don't we|理由ではなく提案", "空港まで、タクシーで行きませんか。",
             ["6時に出発します。", "いいですね、雨も降っていますし。", "去年、飛行機でそこへ行きました。"],
             "いいですね。雨も、降っていますし。",
             ["ワイで始まっていても、理由ではなく、*提案*です。", "@", "*グッド・アイディア*と賛成して、雨だから、と理由を足しています。"],
             ["エーは、出発の*時刻*の答え。シーは、空港から飛行機を*連想*させるワナです。"]),
    "a16": A(16, "Where is the nearest|道案内の答え", "いちばん近いバス停は、どこですか。",
             ["10分おきです。", "すぐそこの角を曲がったところです。", "タクシーに乗ります、ありがとう。"],
             "すぐそこの角を、まがったところです。",
             ["ウェアの質問。*場所*を待ちます。", "@", "角をまがったところ。*すぐ近く*、という意味で、よく使う言いかたです。"],
             ["エーは、バスからの*連想*で、*回数*の答え。シーは、タクシーという、*別の乗り物*を出したワナです。"]),
    "a19": A(19, "Why don't you|さそいへの答え", "いっしょに、お昼を食べませんか。",
             ["おなかがすいていたからです。", "ありがとう、ぜひ。", "新しいレストランで。"],
             "ありがとう、ぜひ。",
             ["ワイ・ドント・ユーは、*さそい*の言葉です。", "@", "アイド・ラブ・トゥーは、*ぜひ、そうしたい*。さそいを受けています。"],
             ["エーは、ワイに*ビコーズ*で答えるワナ。ビーは、ランチからの*連想*で、場所を答えています。"], C_LAST),
    "a22": A(22, "Monday or Tuesday|都合を答える", "会うのは、月曜と火曜、どちらにしましょうか。",
             ["はい、会いましょう。", "わたしは火曜のほうが都合がいいです。", "駅です。"],
             "わたしは、火曜のほうが、都合がいいです。",
             ["月曜か、火曜か。*どちらか*を選ぶ質問です。", "@", "ワークス・ベターは、*都合がいい*、という意味。火曜を選んでいます。"],
             ["エーは、どちらかを聞かれているのに、*イエス*で答えるワナ。ビーは、*場所*の答えです。"], C_LAST),
    "a25": A(25, "Isn't this の質問|否定疑問文", "これは、あなたの上着ではありませんか。",
             ["はい、見つけてくれてありがとう。", "今日はとても寒いです。", "Mサイズにします。"],
             "はい、見つけてくれて、ありがとう。",
             ["否定の形で聞かれても、自分のものなら、*イエス*です。", "@", "見つけてくれたことへの*お礼*まで言えています。"],
             ["ビーは、上着から、寒さを*連想*させるワナ。シーは、*お店での会話*。買いものの場面に、すりかえたワナです。"]),
    "a28": A(28, "How often の質問|回数を答える", "ジムには、どのくらいの頻度で行きますか。",
             ["週に2回です。", "駅の近くです。", "2時間です。"],
             "しゅうに、にかいです。",
             ["ハウ・オフンは、*回数*を聞いています。", "@", "しゅうに、にかい。きちんと、*回数*で答えています。"],
             ["エーは、*場所*の答え。ビーは、*時間の長さ*。ハウ・ロングと聞きまちがえると、選んでしまいます。"], C_FIRST),
    "a31": A(31, "What time should we|出発の時刻", "コンサートには、なんじに出ればいいですか。",
             ["6時半ごろです。", "市民ホールです。", "チケットを買いました。"],
             "ろくじはんごろです。",
             ["ワット・タイムは、*時刻*を聞いています。", "@", "アラウンドは、*だいたい*、の意味。時刻で答えています。"],
             ["ビーは、コンサートの*場所*。シーは、チケットの話。どちらも、コンサートからの*連想*のワナです。"]),
    "a34": A(34, "Would you mind の答え方|Not at all", "窓を閉めてもらえますか。",
             ["いいですよ。", "窓側の席をお願いします。", "わたしは気にしませんでした。"],
             "いいですよ。",
             ["マインドは、気にする、という意味。直訳すると、*閉めたら、気にしますか*、という聞きかたです。", "@", "*まったく気にしない*。つまり、いいですよ、と引き受けています。"],
             ["エーは、ウィンドウの*同じ音*のワナ。ビーは、マインドの*同じ音*で、*過去の話*になっています。"], C_FIRST),
    "a37": A(37, "Did you 〜 yet?|まだ途中という答え", "招待状は、もう送りましたか。",
             ["はい、彼らが招待してくれました。", "まだリストを確認しているところです。", "郵便局です。"],
             "まだ、リストを、確認しているところです。",
             ["もう送ったかどうかの質問に、イエスもノーも使わずに答えます。", "@", "リストを*確認中*。つまり、*まだ送っていない*、という答えです。"],
             ["エーは、インビテーションと*似た音*のワナ。イエスで始まっても、話がずれています。シーは、送る、から郵便局を*連想*させています。"]),
    "a40": A(40, "Do you know where|わからないときの答え", "予備の電池が、どこにあるか知っていますか。",
             ["わかりません。ジェニーに聞いてください。", "はい、新しいものです。", "2時間ほどです。"],
             "わかりません。ジェニーに、聞いてください。",
             ["場所を知っているか、と聞かれています。", "@", "知らないときは、*知っていそうな人*を教える。パート2の定番の答えです。"],
             ["ビーは、イエスで始まるけれど、*場所に答えていない*ワナ。シーは、電池がもつ*時間*を連想させています。"]),
    "a43": A(43, "質問ではない文|Let me check", "招待客のリストに、わたしの名前が見つかりません。",
             ["もう一度確認させてください。", "お客さまは早く着きました。", "長い名簿です。"],
             "もういちど、確認させてください。",
             ["質問ではなく、*困りごと*を伝える文です。", "@", "レット・ミー・チェック。*これからすること*で答えるのが、自然です。"],
             ["エーは、ゲストの*同じ音*。ビーは、リストとネームの*同じ音*。聞こえた単語だけで選ばせるワナです。"], C_FIRST),
    "a46": A(46, "付加疑問文 haven't you?|経験の確認", "パリには、前に行ったことがありますよね。",
             ["実は、2回あります。", "フランスの首都です。", "わたしが払います。"],
             "じつは、にかいあります。",
             ["文の最後の、短いひとことは、*確認*。パリに、いったことがあるかを聞いています。", "@", "イエスと言わなくても、*回数*で、いったことがある、と伝わります。"],
             ["ビーは、パリの*説明*をしているだけ。シーは、話の中身が、まったくちがいます。"]),
    "a49": A(49, "Which room の質問|部屋番号を答える", "面接は、どの部屋でありますか。",
             ["3階の305号室です。", "とてもうまくいきました。", "はい、準備はできています。"],
             "さんがいの、さんまるご号室です。",
             ["ウィッチ・ルームは、*どの部屋*か。", "@", "*部屋の番号*と、階まで答えています。"],
             ["エーは、面接の*感想*。ビーは、ウィッチの質問に*イエス*で答えているワナです。"], C_FIRST),
}
# クイズファイ青の質問(147・149・151・189・201・215)+応答3つ(オリジナル)。145 は本編7と同じ質問なので使わない
QZ = {
    "q147": P("Has 〜 been approved yet?|遠回しの No", ("us_m2", "Has the new marketing plan been approved yet?"), "新しいマーケティング計画は、もう承認されましたか。", "uk_f",
              [("The market is very busy.", "市場はとても混んでいます。"), ("Yes, we planted some trees.", "はい、木を何本か植えました。"), ("The director wants some changes first.", "部長が、先に変更を求めています。")], 2,
              "部長が、先に、変更をもとめています。",
              ["もう承認されたか、という質問です。", "@", "先に変更がいる。つまり、*まだ承認されていない*、という遠回しの答えです。"],
              ["エーは、マーケティングと*似た音*の、マーケット。ビーは、プランと*似た音*の、プランテッドを使ったワナです。"]),
    "q149": P("Weren't 〜 supposed to|予定の変更", ("f", "Weren't the new chairs supposed to arrive this morning?"), "新しいいすは、今朝届く予定ではありませんでしたか。", "au_m",
              [("You can sit over here.", "こちらに座っていいですよ。"), ("Yes, I arrived by train.", "はい、わたしは電車で着きました。"), ("They're coming tomorrow instead.", "かわりに、明日届きます。")], 2,
              "かわりに、あした、届きます。",
              ["届くはずでは、と*予定を確認*する質問です。", "@", "届くのは、けさではなく、あした。*予定が変わった*、と答えています。"],
              ["エーは、いすから、座ることを*連想*させるワナ。ビーは、アライブの*同じ音*で、ひとの話にすりかわっています。"]),
    "q151": P("質問ではない文|忘れ物をしたとき", ("uk_m", "I think I left my umbrella in the lobby."), "ロビーに、かさを忘れてきたと思います。", "us_f2",
              [("Turn left at the corner.", "角を左に曲がってください。"), ("The lobby was renovated last year.", "ロビーは去年改装されました。"), ("I'll ask the front desk for you.", "受付に聞いてみますね。")], 2,
              "受付に、聞いてみますね。",
              ["質問ではなく、*困りごと*を伝える文です。", "@", "受付に聞いてみる、と*手助け*を申し出ています。"],
              ["エーは、レフトの*同じ音*のワナ。忘れた、のレフトと、ひだり、のレフトです。ビーは、ロビーの*同じ音*のワナです。"]),
    "q189": P("How do you get to|通勤手段の質問", ("us_f2", "How do you usually get to work?"), "ふだん、どうやって通勤していますか。", "us_m2",
              [("I usually work until six.", "ふだんは6時まで働いています。"), ("About thirty minutes.", "30分くらいです。"), ("I take the subway.", "地下鉄に乗っています。")], 2,
              "地下鉄に、乗っています。",
              ["ゲット・トゥー・ワークは、*通勤する*。どうやって、という*手段*の質問です。", "@", "地下鉄、と*乗り物*で答えています。"],
              ["エーは、質問の単語を、*そのままくり返した*ワナ。ビーは、*かかる時間*の答え。ハウ・ロングなら合います。"]),
    "q201": P("Whose の質問|持ち主を答える", ("au_m", "Whose jacket is this on the chair?"), "このいすの上の上着は、だれのですか。", "f",
              [("It's cold outside.", "外は寒いです。"), ("Yes, I bought it last week.", "はい、先週買いました。"), ("I think it's Daniel's.", "ダニエルのだと思います。")], 2,
              "ダニエルのだと、思います。",
              ["だれのジャケットか、*持ち主*を聞いています。", "@", "人の名前を出して、*持ち主*を答えています。"],
              ["エーは、上着から、寒さを*連想*させるワナ。ビーは、フーズの質問に、*イエス*で答えているワナです。"]),
    "q215": P("Is it possible to|席の変更をたのむ", ("uk_f", "Is it possible to change my seat to an aisle seat?"), "席を、通路側に変えてもらうことはできますか。", "m",
              [("I don't have any change.", "小銭がありません。"), ("The island was beautiful.", "その島はきれいでした。"), ("Let me see if any are available.", "空きがあるか、確認しますね。")], 2,
              "あきがあるか、確認しますね。",
              ["できますか、という形の、*お願い*です。", "@", "レット・ミー・シー。イエスもノーも言わずに、*まず確認する*、という答えです。"],
              ["エーは、チェンジの*同じ音*で、意味は*小銭*。ビーは、通路の、アイルと*似た音*の、アイランド。島の話です。"]),
}
# 20問×2回。正解は A・B・C に散らす(1回目 6・7・7/2回目 7・6・7)。本編とその応用は別の回に置く
ROUNDS = [
    [4, "a43", 7, "a31", "q147", 10, "a34", 13, "a37", 16, "a46", 19, "q149", "a40", 22, "a49", 25, "a1", "q189", 28],
    [31, "a10", 37, "a7", "a19", 34, "a16", "q151", 40, "a22", 49, "a25", "q201", 43, "a13", "a28", 46, "a4", "q215", 52],
]
CONV = {k: (APPS.get(k) or QZ.get(k) or dict(chap=MAIN_CHAP[k])) for r in ROUNDS for k in r}
Q_OF = lambda k: APPS.get(k) or QZ.get(k) or lr.QS[k]

DISP = {"パート2": "Part 2", "ナンバー": "No.", "ウェア": "Where", "ウェン": "When", "ミーティング": "meeting", "イエス": "Yes",
        "トーイックリスニング": "TOEICリスニング",
        "ウェア": "Where", "ビコーズ": "Because", "ワイ・ドント・ウィー": "Why don't we", "ワイ・ドント・ユー": "Why don't you", "ワイ": "Why", "ノー": "No", "レフト": "left",
        "ウィッチ・バス": "Which bus", "ウィッチ・ルーム": "Which room", "ウィッチ": "Which", "ハウ・ロング": "How long", "ハウ・オフン": "How often", "フーズ": "Whose", "フー": "Who",
        "レット・ミー・チェック": "Let me check", "レット・ミー・シー": "Let me see", "ゲスト": "guest", "リストとネーム": "listとname", "ワット・タイム": "What time",
        "アラウンド・ザ・コーナー": "around the corner", "アラウンド": "around", "マーケティング": "marketing", "マーケット": "market", "プランテッド": "planted", "プラン": "plan",
        "ウッジュー・マインド": "Would you mind", "ノット・アット・オール": "Not at all", "ウィンドウ": "window", "マインド": "mind", "インビテーション": "invitation", "ヘブント・ユー": "haven't you",
        "ショート": "short", "インステッド": "instead", "アライブ": "arrive", "カンファレンス": "conference", "ネクスト・ウィーク": "next week", "シップメント": "shipment",
        "ゲット・トゥー・ワーク": "get to work", "ユージュアリー": "usually", "ワークス・ベター": "works better", "ワーク": "work", "ロング": "long", "エアポート": "airport", "ストア": "store", "オープン": "open",
        "サムワン": "someone", "バジェット": "budget", "ボックス": "box", "アイド・ラブ・トゥー": "I'd love to", "クッジュー": "Could you", "シュア": "Sure", "チェアーズ": "chairs", "ヘルプ": "help",
        "マネージャー": "manager", "ライブラリー": "library", "フロア": "floor", "グッド・アイディア": "Good idea", "トゥワイス": "twice", "ワズント・イット": "wasn't it", "ムーブド": "moved",
        "チェンジ": "change", "アイランド": "island", "アイル": "aisle"}

INTRO = ("TOEIC Part 2 本番形式", "*応答問題* を1回だけ聞いて解く",
         "トーイックリスニング、パート2の応答問題を、本番と同じ形で解きます。"
         "問題用紙には、なにも書かれていません。質問と、3つの応答が、1回だけ読まれます。"
         "答え合わせでは、正解の理由と、ワナを解説します。")
SUMMARY = [("最初のひとこと", "疑問詞を聞きのがさない", "Where → 場所"),
           ("同じ音のワナ", "質問の単語をくり返す", "meeting → meeting?"),
           ("遠回しの答え", "Yes / No がなくても正解", "Let me check.")]
SUMMARY_SAY = ("まとめです。*最初のひとこと*、疑問詞を聞きのがさない。質問と*同じ音*がくり返される応答は、ワナをうたがう。"
               "正解は、イエスやノーを使わない、*遠回しの答え*のことも多い。この3つで、パート2は、ぐっと楽になります。")
END_HOOK = "質問に、さっと答えを選べるようになったら、次は、自分の口で返す番です。"
DEAL_SAY = "いまスピークは、*お得なキャンペーン中*です。"  # 12/16 確認(deal_check.py)。細かい条件は説明欄

# 案内(声)。①処方箋(公式問題集)=2問目のあと ②自己採点=20問(1回分)ごと
RX = ("最初のひとことを聞きのがして、あとの応答で迷った人。それは、耳の力より、*本番の速さに慣れていない*だけです。"
      "説明欄の公式問題集で、パート2を、くり返し解いてみると、*最初のひとことに集中するリズム*が体に入ります。")
RX_AFTER = 3  # Who の質問(最初のひとことが決め手)の直後
SCORE_Q, SCORE_OK = PER_ROUND, 16
SCORE = (f"ここで、1回分です。自己採点です。{SCORE_Q}問中、何問正解できましたか?"
         f"{SCORE_OK}問以上の人は、聞き取る力は、もう十分。次は、*英語で話す練習*へ。"
         "それより少なかった人は、まず、*公式問題集で本番の形*に慣れるのが近道です。どちらも、説明欄にまとめています。")
gr.YOMI.update({"20問中": "にじゅうもんちゅう", "16問": "じゅうろくもん", "1回分": "いっかいぶん", "何問": "なんもん", "何回分": "なんかいぶん",
                "1回": "いっかい", "3つ": "みっつ", "第2回": "だいにかい", "聞きのがして": "ききのがして", "聞きのがさない": "ききのがさない"})
gr.YOMI.update({"早いですよ": "はやいですよ", "早い": "はやい", "上着": "うわぎ", "正午": "しょうご", "空港": "くうこう", "地下鉄": "ちかてつ", "小銭": "こぜに", "角を": "かどを",
                "面接": "めんせつ", "持ち主": "もちぬし", "忘れた": "わすれた", "困りごと": "こまりごと", "火曜": "かよう", "月曜": "げつよう", "受付": "うけつけ", 
                "都合": "つごう", "ご号室": "ごごうしつ",})
gr.YOMI["1回"] = gr.YOMI.pop("1回")  # 「1回分」「何回分」を先に置きかえる


def score_card(b, t, D):
    ye.right_card(b, t, f"自己採点|{SCORE_Q}問(1回分)", [(f"*{SCORE_OK}問以上* → 英語で話す練習へ", 34, False),
                                                    (f"*{SCORE_OK}問未満* → 公式問題集で本番の形に", 34, False)], x=980, y=150, w=880, d=0.3)


def sheet_card(base, t, n, read=None, k=None, ans=None, x=980, y=150, w=880, d=0.2):
    """右:問題用紙(Part 2 は Mark your answer だけ)。read=いま読まれている応答、k=解答時間の進み、ans=正解を塗る"""
    lay, g = ye.card(w, 520, "問題用紙")
    g.text((60, 96), f"No. {n}", font=gr.serif(56, 700), fill=INK + (255,))
    g.text((60, 180), "Mark your answer on your answer sheet.", font=gr.serif(34, 500), fill=GRAY + (255,))
    for a in range(3):
        cx = w / 2 + 20 + (a - 1) * 220
        on, ok = read == a, ans == a
        fill = BLUE if ok else (P2 if on else (244, 244, 244))
        g.ellipse([cx - 70, 330 - 70, cx + 70, 330 + 70], fill=fill + (255,),
                  outline=((210, 210, 210) if not (on or ok) else fill) + (255,), width=3)
        g.text((cx, 330), AB[a], font=gr.serif(64, 700), fill=((255, 255, 255) if on or ok else (150, 150, 150)) + (255,), anchor="mm")
    if k is not None:
        g.rounded_rectangle([60, 450, 60 + (w - 100) * (1 - k), 460], 5, fill=P2 + (255,))
    ye.appear(base, lay, x, y, t, d)


def lines_of(Q0):
    return [("Q", Q0["q"][1])] + [(AB[a], o) for a, (o, _) in enumerate(Q0["opts"])]


def ja_rows(Q0):
    return ["".join(Q0["q_ja_rows"])] + [f"({AB[a]}) {j.replace('でです。', 'です。')}" for a, (_, j) in enumerate(Q0["opts"])]


def build(nos, chap_fn=None, ctas=None):
    from PIL import Image, ImageFilter
    S, chapters = [], []
    ctas = ctas or {}
    dur, starts_of = tt.dur, tt.starts_of

    def scene(content, parts, chap=None):
        # tt.build の scene と同じ(字幕・ぼけて上へ消える)
        ds = [dur(k, x) for k, x in parts]
        D = max(1.3, 0.08 + sum(x + 0.08 for x in ds) + 0.12)
        subs, acc = [], 0.08
        for (k, x), dd in zip(parts, ds):
            if k == "ja": subs.append((acc, x, dd))
            acc += dd + 0.08
        if chap: chapters.append((sum(s0[0] for s0 in S), chap))
        outro = 0.3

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

    l1, l2, say = INTRO
    label = "TOEIC リスニング"
    pw = 140 + int(gr.jp(34).getlength(label))
    scene(lambda b, t, D: (ye.header(b, t, l1, l2, y=280, s1=64, s2=110), ye.step_pill(b, t, "L", label, x=(W - pw) / 2, y=600)),
          [("ja", say)], chap="はじめに")
    labels = ["質問", "応答"]
    for i, no in enumerate(nos, 1):
        C, Q0 = CONV[no], Q_OF(no)
        n = (i - 1) % PER_ROUND + 1
        rnd = (i - 1) // PER_ROUND + 1
        tag = f"No.{n}"
        ov, (qv, qtext) = Q0["ov"], Q0["q"]
        # 1) 音声(No.n → 質問 → A・B・C → 解答時間)。応答の声は耳トレのリールと同じ「A. 〜」(キャッシュを使う)
        parts = ([("ja", f"ここから、第{rnd}回。"), ("gap", "0.4")] if n == 1 and i > 1 else []) + [(NARR, f"No. {n}."), ("gap", "0.4"), (qv, qtext), ("gap", "0.6")]
        for a, (o, _) in enumerate(Q0["opts"]):
            parts += [(ov, f"{AB[a]}. {o}"), ("gap", "0.5")]
        parts += [("gap", f"{ANSWER_GAP - 0.5}")]
        st = starts_of(parts)
        o0 = len(parts) - 1 - 6  # 最初の応答の位置
        q_at = st[o0 - 2]
        spk = [(st[o0 + 2 * a], a, dur(*parts[o0 + 2 * a])) for a in range(3)]
        ans_at = st[-1]

        def listen(b, t, D, n=n, tag=tag, spk=spk, q_at=q_at, ans_at=ans_at):
            rd = next((a for s0, a, d in spk if s0 <= t < s0 + d + 0.2), None)
            act = 1 if rd is not None else (0 if q_at <= t < spk[0][0] else None)
            k = min(1.0, (t - ans_at) / ANSWER_GAP) if t >= ans_at else None
            ye.step_pill(b, t, tag, "音声は1回だけ")
            tt.listen_card(b, t, labels, act, d=0)
            sheet_card(b, t, n, read=rd, k=k, d=0)
        scene(listen, parts, chap=chap_fn(i, n, C) if chap_fn else f"第{rnd}回 No.{n} {C['chap']}")
        # 2) 答え合わせ(耳トレのリールの声をそのまま:正解は〜 → 正解の応答 → 訳 → ポイント → ワナ)
        lines = lines_of(Q0)
        p = [("ja", f"正解は、{AB_SAY[Q0['ans']]}。"), (ov, Q0["opts"][Q0["ans"]][0]), ("ja", Q0["ja_say"])] + list(Q0["point"]) + list(Q0["trap"])
        scene(lambda b, t, D, Q0=Q0, n=n, tag=tag, lines=lines: (
            ye.step_pill(b, t, tag, "答え合わせ"), tt.script_card(b, t, lines, on=Q0["ans"] + 1, dim=True, size=40, d=0.0),
            sheet_card(b, t, n, ans=Q0["ans"], d=0.0)), p)
        # 3) スクリプトと和訳でもう一度(声はキャッシュ)
        ja = ja_rows(Q0)
        p = [("ja", "スクリプトと和訳です。もう一度、聞いてみよう。"), ("gap", "0.3"), (qv, qtext), ("gap", "0.4")]
        for a, (o, _) in enumerate(Q0["opts"]):
            p += [(ov, f"{AB[a]}. {o}"), ("gap", "0.4")]
        st2 = starts_of(p)
        win = [(st2[2 + 2 * m], dur(*p[2 + 2 * m])) for m in range(4)]
        cur = lambda t, win=win: next((m for m, (s0, d) in enumerate(win) if s0 <= t < s0 + d + 0.2), None)
        scene(lambda b, t, D, tag=tag, ja=ja, lines=lines, cur=cur: (
            ye.step_pill(b, t, tag, "スクリプトと和訳"), tt.script_card(b, t, lines, active=cur(t), size=40, d=0.0),
            tt.ja_card(b, t, ja, active=cur(t))), p)
        last = lambda b, full, tag=tag, ja=ja, lines=lines: (ye.step_pill(b, 99, tag, "スクリプトと和訳"), tt.script_card(b, 99, lines, size=40, d=0.0),
                                                             full and tt.ja_card(b, 99, ja))
        for say in ctas.get(i, []):
            say, extra = say if isinstance(say, tuple) else (say, None)
            scene(lambda b, t, D, last=last, extra=extra: (last(b, not extra), ye.next_badge(b, t), extra and extra(b, t, D)),
                  [("ja", say)], chap="自己採点" if extra else None)
    scene(lambda b, t, D: ye.summary_card(b, t, SUMMARY, y=50, title="まとめ|Part 2 の解き方"), [("ja", SUMMARY_SAY)], chap="まとめ")
    scene(lambda b, t, D: (ye.summary_card(b, 99, SUMMARY, y=50, title="まとめ|Part 2 の解き方"), ye.next_steps(b, t, D, y=830)),
          [("ja", END_HOOK + ye.END_FLOW + DEAL_SAY)], chap="次の一歩")
    return S, chapters


META = dict(
    title="TOEIC Part 2 本番形式 40問|応答問題を1回だけ聞いて解く通し練習【聞き流しでも復習できる】",
    title_b="TOEICリスニング Part2 応答問題 2回分|疑問詞・同じ音のワナ・遠回しの答えを1問ずつ解説",
    topic="TOEIC Part 2 の応答問題",
    thumb=("Part 2", "応答問題を本番形式で", "40", "問を解説"),
    overview="TOEIC L&R リスニングの Part 2(応答問題)を、本番と同じ形で40問まとめました🎧 聞き流しでも復習できます。\n"
             "問題用紙はなし → 質問と3つの応答は1回だけ → 解答時間5秒 → 答え合わせ(正解の理由とワナ)→ スクリプトと和訳でもう一度。\n\n"
             "20問(1回分)ごとに自己採点があります。チャプターから、好きな問題だけ解くこともできます。\n"
             "英文はすべてオリジナルです。",
    moment="答え合わせを聞けば分かるのに、本番だと最初のひとことを聞きのがして迷ってしまう…。\n"
           "それは耳の力より、本番の速さに慣れているかどうかの差です💡",
    hashtags="#TOEICリスニング #TOEICPart2 #TOEIC対策",
    tags="TOEIC,TOEICリスニング,Part2,TOEIC Part2,応答問題,本番形式,模試,疑問詞,ひっかけ,TOEIC600点,TOEIC730点,聞き流し,英語リスニング,ビジネス英語",
)


PINNED = ("📌 20問中、何問正解できましたか?(1回目・2回目の点数を、ぜひコメントで教えてください)\n"
          "リスニングの復習用に、音声つきの問題を無料のサイトにまとめています。\nhttps://eng-navi.github.io/listening/?utm_source=youtube\n"
          "本番の形にもっと慣れたい人は公式問題集、次は自分の口で返したい人はスピーク(AI英会話アプリ)が、次の一歩にちょうどいいです。"
          "スピークは{deal}(PR・{md}時点)。どちらも説明欄にあります。")


def write_txt(chapters, total):
    import yt_cta, yt_thumb
    # 声の案内と同じ順(公式問題集 → スピーク → PROGRIT)
    yt_cta.TAKE[KEY] = ["toeic_official_13"]; yt_cta.MATSU[KEY] = ["progrit"]; yt_cta.UME[KEY] = ["speak"]
    for d in (yt_cta.TAKE_LEAD, yt_cta.AFTER, *[v for v in vars(yt_cta).values() if isinstance(v, dict) and "listening" in v and KEY not in v]):
        if "listening" in d and KEY not in d: d[KEY] = d["listening"]
    V = META
    chap = "\n".join(f"{tt.stamp(t)} {c}" for t, c in chapters)
    desc = (f"🎧 リスニングの復習・音声つきのページ(無料)はこちら👇\nhttps://eng-navi.github.io/listening/?utm_source=youtube\n\n"
            f"{V['overview'].strip()}\n\n"
            f"{yt_cta.flow(KEY, V['topic'], seed='yt_long_' + KEY, area=KEY, moment=V['moment'])}\n\n▼ チャプター\n{chap}\n\n"
            f"{gr.TRACKS[0]['credit']}\n\n{V['hashtags']}")
    txt = ye.OUT / f"{KEY}.txt"
    txt.write_text(f"タイトル:\n{V['title']}\n\nタイトル案B(ずらし):\n{V['title_b']}\n\n説明欄:\n{desc}\n\n"
                   f"タグ(任意。パソコンの YouTube Studio →「すべて表示」→「タグ」欄に。説明欄には貼らない=キーワードの詰め込みになる):\n{V['tags']}\n\n固定コメント(投稿後にコメントして「固定」):\n{PINNED.format(deal=yt_cta.deals()['speak'].split('(')[0], md=yt_cta.deals()['speak'].split('(')[1].split('時点')[0])}\n")
    yt_thumb.make(*V["thumb"], yt_thumb.pick(KEY), ye.OUT / f"{KEY}_thumb.jpg")
    print(txt, tt.stamp(total))


ALL = [k for r in ROUNDS for k in r]
CTAS = {RX_AFTER: [RX], **{PER_ROUND * r: [(SCORE, score_card)] for r in range(1, len(ROUNDS) + 1)}}


def main(cmd):
    ye.DISP.update(DISP)
    test = ([52], {1: [RX, (SCORE, score_card)]})
    if cmd in ("frames", "pick"):
        nos = test[0] if cmd == "frames" else [int(x) if x.isdigit() else x for x in sys.argv[2:] if not x.startswith("--")]
        S, _ = build(nos, ctas=test[1] if cmd == "frames" else None)
        d = ye.OUT / f"{KEY}_frames"; d.mkdir(parents=True, exist_ok=True)
        for i, (D, f, _) in enumerate(S):
            for frac in ((0.5, 0.92) if cmd == "frames" else (0.92,)):
                fr = ye.bg(); f(fr, D * frac); fr.convert("RGB").save(d / f"s{i:02d}_{int(frac * 100)}.jpg", quality=80)
        gr.MANIFEST.clear(); print(d); return
    if cmd == "test":
        S, chapters = build(test[0], ctas=test[1])
        out = tt.render(S, ye.OUT / f"{KEY}_test.mp4")
    elif cmd == "voice":  # 声だけ作る(映像の前に読みチェックするため)
        import json
        S, _ = build(ALL, ctas=CTAS)
        gr.MANIFEST.clear()
        for _, _, parts in S:
            for k, x in parts:
                if k != "gap": gr.tts(k, x.replace("*", ""))
        vj = ye.OUT / f"{KEY}_pre.voice.json"
        vj.write_text(json.dumps(gr.MANIFEST, ensure_ascii=False)); print(vj, len(gr.MANIFEST)); return
    elif cmd == "txt":
        S, chapters = build(ALL, ctas=CTAS)
        write_txt(chapters, sum(x[0] for x in S)); return
    else:
        S, chapters = build(ALL, ctas=CTAS)
        out = tt.render(S, ye.OUT / f"{KEY}.mp4")
        if not gr.DRAFT: write_txt(chapters, sum(x[0] for x in S))
    print("chapters:", *[f"{tt.stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    import subprocess
    print(subprocess.run([str(tt.ROOT / ".venv-tts/bin/python"), str(tt.ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
