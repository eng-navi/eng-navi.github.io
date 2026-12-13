# 差がつく英文読解 紹介の回(No.901〜。本編の番号とぶつけない)。2026-12-13 Audible(A8)。英文はオリジナル。
# 前半=What の長いS+not A but B(英文の中身がそのまま後半の研究につながる)→ つなぎ「読めるのに、聞くとわからない」→ 後半は共通(promo_parts.py)
LESSONS = [dict(
    no=901, theme="What の長いS+not A but B+Audible の紹介",
    hook=("What matters is、", "どこまでがS?"),
    en="What matters is not how long you listen but how much of it you actually understand.",
    lines=[[("(What matters)", "S")],
           [("is", "V"), (" not [how long you listen]", "C")],
           [("but [how much of it", "C")],
           [("you actually understand].", "C")]],
    labels={"S": "S(大切なこと)", "C": "C(AではなくB)"},
    steps=[
        ("01", "What", "文頭の What は", "*大切なこと*", {"S"},
         "いちばん最初のワット・マターズ。*大切なこと*、という、長い主語です。"),
        ("02", "not A but B", "not A but B で", "*AではなくB*", {"S", "V", "C"},
         "ノット・ハウ・ロング、バット・ハウ・マッチ。*エーではなくビー*の形。どれだけ長く聞くか、ではなく。"),
        ("03", "how much", "how much of it は", "*どれだけわかるか*", {"S", "V", "C"},
         "ハウ・マッチ・オブ・イット。そのうち、*実際にどれだけわかっているか*、です。"),
    ],
    ja=["*大切なのは*、", "どれだけ長く聞くか*ではなく*、", "そのうち実際に", "*どれだけ理解しているか*だ。"],
    ja_say="大切なのは、どれだけ長く聞くかではなく、そのうち、実際に、どれだけ理解しているかだ。",
    q=dict(en=["What counts is not the price", "but how often you use it."],
           chs=[["大事なのは値段ではなく、", "どれだけよく使うかだ"],
                ["値段を数えるのではなく、", "どれくらい使うかを考えよう"]],
           answer=1),
    promo={
        "scenes": [
            {"head": ("読めるのに、", "*聞くとわからない*"), "title": "研究では", "rail": "研究",
             "rows": ["*南カリフォルニア大学*", "クラッシェン教授", "→ *わかる英語* を、たくさん浴びる"],
             "say": [("ja", "この英文、読めば訳せても、音だけで聞くと、追いつかない。それは*慣れ*の問題です。いまの英文の中身は、研究でも言われていて、*南カリフォルニア大学*の、クラッシェン教授は、わかる英語をたくさん浴びることが、身につく近道、と言っています。")]},
            {"head": ("読める英語を", "*聞いてもわかる* に"), "title": "耳のならし方", "rail": "耳ならし", "size": 42,
             "rows": ["❶ 子ども向けの *やさしい洋書* を選ぶ", "❷ 通勤・家事の *ついで* に聞く", "❸ *1日15分* からでOK"],
             "say": [("ja", "むずかしい英語を聞き流しても、耳はなれません。でも、*やさしい英語*なら、聞き流すだけでも、毎日の積み重ねになります。おすすめは、*子ども向けの洋書*を、オーディブルで。通勤や家事の*ついで*に、1日15分からで大丈夫。いまオーディブルは、キャンペーン中です。")]}],
        "end_say": "1と2、どっち?答えは、コメント欄にあるよ。",
        "hl": {"label": "耳ならし洋書", "account": "seidoku.lab",
               "say": [("ja", "やさしい洋書と、お得なリンクは、プロフィールの*ハイライト*にまとめています。この丸を、タップしてね。")],
               "sub": "やさしい洋書と、お得なリンクは、プロフィールの*ハイライト*に。この丸を、タップしてね。"}},
)]

DISP = {"ワット・マターズ": "What matters", "ノット・ハウ・ロング": "not how long", "バット・ハウ・マッチ": "but how much",
        "ハウ・マッチ・オブ・イット": "how much of it"}

TEXTS = {901: {
    'caption': "What matters is not A but B、主語はどこまで?🔍\n"
               "文頭の What が作る長い S と not A but B。英文の中身は、後半の「わかる英語をたくさん聞く」という研究の話につながります。\n"
               "正しい訳は 1 か 2 か、コメントで👇\n\n"
               "#PR #英文解釈 #notAbutB #洋書 #オーディブル",
    'comment': "✅ 正解は 1\n"
               "What counts is not the price but how often you use it.\n大事なのは値段ではなく、どれだけよく使うかだ。\n\n"
               "━━ 詳しい解説 ━━\n"
               "① What counts =「大事なこと」(count は自動詞で「重要である」)。\n\n"
               "② not A but B =「A ではなく B」。B は how often you use it(どれだけよく使うか)。\n\n"
               "✗ 2 は count を「数える」と読んだワナ。\n\n"
               "📝 動画の英文\nWhat matters is not how long you listen but how much of it you actually understand.\n"
               "大切なのは、どれだけ長く聞くかではなく、そのうち実際にどれだけ理解しているかだ。\n\n"
               "📚 動画で紹介した研究\n・Stephen Krashen(南カリフォルニア大学 名誉教授)インプット仮説\n\n"
               "🎧 やさしい洋書と、オーディブルのお得なリンクは、プロフィールのハイライト「耳ならし洋書」に #PR"}}
