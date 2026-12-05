"""@seidoku.lab の台本の続き(No.4〜)。1週間ずつここに足す(seidoku_reel.py / seidoku_post.py は読まなくてよい)。
LESSONS の書き方は seidoku_reel.py の No.1 と同じ。TEXTS は投稿のキャプションとコメント(毎回書き下ろす)。
英文はオリジナル(本は構文パターンの参考だけ)。台本の英単語はカタカナで書き、DISP に表示用の英字を足す。
"""
DISP = {"デュー・トゥー": "Due to", "ザ・ファースト・トレイン": "the first train", "ワズ・キャンセルド": "was canceled", "オブ・ザ・デイ": "of the day", "エブリ・スチューデント": "Every student", "ワズ・アラウド": "was allowed", "イン・ザ・クラス": "in the class", "フー・フィニッシュト": "who finished", "シー・エクスプレインド": "She explained", "イン・ザ・ミーティング": "in the meeting", "ラーニング": "Learning", "キャン・プロテクト": "can protect", "ザ・タイム": "the time", "ユー・ニード": "you need", "ウィッチ・ランゲージ": "Which language", "マターズ": "matters", "マター": "matter", "ザン": "than", "ハウ・オフン": "how often", "イット": "It", "トゥー・リメンバー": "to remember", "リメンバー": "remember", "リメイン・アンクリア": "remain unclear", "リメインズ": "remains", "ルールズ": "rules", "イントロデュースト": "introduced",
        "ジ・アビリティ": "the ability", "トゥー・ラーフ": "to laugh", "シームズ・トゥー・ビー": "seems to be", "トゥー": "to",
        "オルゾウ": "although", "ウィッチ・ミステイクス": "which mistakes", "ア・ウーマン": "a woman", "フーズ": "whose", "ハウ": "How"}

LESSONS = [
    dict(no=4, theme="How の長いS+過去分詞の修飾+remain C",
         hook=("文頭の How、", "訳せる?"),
         en="How the new rules introduced last spring will affect small shops remains unclear.",
         lines=[[("(How the new rules", "S")],
                [("introduced last spring", "P")],
                [("will affect small shops)", "S")],
                [("remains", "V"), (" unclear.", "C")]],
         labels={"S": "S(どのように〜か)", "P": "過去分詞(〜された)", "V": "V(〜のままだ)"},
         steps=[
             ("01", "How", "文頭の How は", "*どのように〜か*", {"S"},
              "いちばん最初のハウは、*「どのように、か」*。文の動詞はリメインズ。その手前までが、*長い主語*です。"),
             ("02", "過去分詞", "名詞のうしろの過去分詞", "*〜された*", {"S", "P"},
              "ルールズのうしろの、イントロデュースト。名詞のうしろの過去分詞は、*「された」*と前の名詞を説明します。去年の春に導入された、ルール。"),
             ("03", "remain", "remain C は", "*Cのままだ*", {"S", "P", "V", "C"},
              "リメイン・アンクリアは、*「はっきりしないままだ」*。"),
         ],
         ja=["去年の春に導入された新しいルールが、", "小さな店に*どのように影響するか*は、", "*まだはっきりしない*。"],
         ja_say="きょねんの春に導入された新しいルールが、小さな店に、どのように影響するかは、まだはっきりしない。",
         q=dict(en=["How the plan announced yesterday", "will change our commute", "remains unclear."],
                chs=[["昨日発表された計画が、通勤を", "どう変えるかは、まだはっきりしない"],
                     ["その計画が昨日、通勤をどう変えると", "発表したかは、不明のままだ"]],
                answer=1)),
    dict(no=5, theme="名詞+to不定詞+seem to be+although 中の疑問形容詞 which",
         hook=("この which、", "訳せる?"),
         en="The ability to laugh at small mistakes seems to be useful everywhere, although which mistakes people find funny depends on the culture.",
         lines=[[("The ability", "S"), (" (to laugh at", "T")],
                [("small mistakes)", "T"), (" seems to be", "V")],
                [("useful everywhere,", "C"), (" [although", "M")],
                [("which mistakes", "W"), (" people find funny", "M")],
                [("depends on the culture].", "M")]],
         labels={"T": "不定詞(〜する)", "V": "V(〜のようだ)", "W": "疑問形容詞(どの〜)"},
         steps=[
             ("01", "to", "名詞のうしろの to は", "*〜する* 能力", {"S", "T"},
              "ジ・アビリティのうしろの、トゥー・ラーフ。名詞のうしろのトゥーは、*「する」*と説明する形。小さな失敗を笑う、能力です。"),
             ("02", "seem", "seem to be C は", "*Cのようだ*", {"S", "T", "V", "C"},
              "シームズ・トゥー・ビーは、*「のようだ」*。どこでも役に立つように思える、となります。"),
             ("03", "which", "although の中の which は", "*どの〜か*", {"S", "T", "V", "C", "M", "W"},
              "オルゾウのうしろの、ウィッチ・ミステイクス。これは*「どの失敗を、か」*。どの失敗をおかしいと思うかは、*文化次第*です。"),
         ],
         ja=["小さな失敗を*笑う能力*は、", "どこでも役に立つ*ようだ*。", "もっとも、*どの失敗*を", "おかしいと思うかは、文化次第だ。"],
         ja_say="小さな失敗を笑う能力は、どこでも役に立つようだ。もっとも、どの失敗をおかしいと思うかは、文化しだいだ。",
         q=dict(en=["The chance to travel abroad", "seems exciting, although which", "country people choose depends", "on their budget."],
                chs=[["海外へ旅する機会はわくわくするものだ。", "もっとも、どの国を選ぶかは予算次第だ"],
                     ["海外へ旅する機会はわくわくするが、", "その国の人々は予算で選ばれる"]],
                answer=1)),
    dict(no=6, theme="That の長いS+whose の関係詞節",
         hook=("この長い主語、", "どこまで?"),
         en="That the town's first doctor was a woman whose letters were later turned into a popular novel is rarely mentioned in history books.",
         lines=[[("(That the town's first doctor", "S")],
                [("was a woman", "S"), (" [whose letters were later", "R")],
                [("turned into a popular novel]", "R"), (")", "S")],
                [("is rarely mentioned", "V"), (" in history books.", "X")]],
         labels={"S": "S(〜ということ)", "R": "whose(その〜が)", "V": "V(めったに〜されない)"},
         steps=[
             ("01", "That", "That のうしろに SV。", "*〜ということ* が S", {"S"},
              "ザットのうしろに、主語と動詞。*「ということ」*のザットで、長い主語のはじまりです。"),
             ("02", "whose", "名詞+whose は", "*その〜が*", {"S", "R"},
              "ア・ウーマンのうしろのフーズは、*「その女性の」*。その女性の手紙が、のちに人気の小説になった、と説明しています。"),
             ("03", "動詞", "2つ目の動詞", "*is の手前* までが S", {"S", "R", "V"},
              "ふたつめの動詞、イズの手前までが主語。歴史の本では*めったにふれられない*、という文です。"),
         ],
         ja=["町で最初の医者が、", "のちに手紙が*人気の小説になった*", "女性だったということは、", "歴史の本では*めったに触れられない*。"],
         ja_say="町で最初の医者が、のちに手紙が人気の小説になった女性だった、ということは、歴史の本では、めったにふれられない。",
         q=dict(en=["That the winner was a student", "whose paintings had never been", "shown is rarely reported."],
                chs=[["優勝者が、絵を一度も展示されたことの", "ない学生だったことは、ほぼ報じられない"],
                     ["あの優勝者は学生で、その絵は一度も", "展示されず、ほとんど報じられない"]],
                answer=1)),
]

LESSONS += [{'no': 7, 'theme': '動名詞の長いS+関係詞の省略', 'hook': ('文頭の -ing、', '訳せる?'), 'en': 'Learning to say no to small requests at work can protect the time you need for important tasks.', 'lines': [[('(Learning to say no', 'S')], [('to small requests at work)', 'S')], [('can protect', 'V'), (' the time', 'O')], [('[you need for important tasks].', 'R')]], 'labels': {'S': 'S(〜すること)', 'R': '関係詞の省略'}, 'steps': [('01', '-ing', '文頭の -ing は', '*〜すること*', {'S'}, 'いちばん最初のラーニング。文の頭のイング形は、*「すること」*。ここから、*長い主語*が始まります。'), ('02', '動詞', 'can protect が', '*文の動詞*', {'V', 'S', 'O'}, '動詞は、キャン・プロテクト。その手前までが*主語*。断れるようになることが、時間を守る、という文です。'), ('03', '省略', '名詞のすぐあとに SV', '*関係詞の省略*', {'V', 'S', 'R', 'O'}, 'ザ・タイムのすぐあとに、ユー・ニード。名詞のあとに主語と動詞が続くのは、*関係詞の省略*。大事な仕事に必要な時間、です。')], 'ja': ['職場の小さな頼みに', '*ノーと言えるようになること*は、', '大事な仕事に*必要な時間*を', '守ってくれる。'], 'ja_say': '職場の小さな頼みに、ノーと言えるようになることは、大事な仕事に必要な時間を、守ってくれる。', 'q': {'en': ['Writing down three good things', 'every night can change the way', 'you see your day.'], 'chs': [['毎晩、よかったことを3つ書くことで、', '1日の見え方が変わることがある'], ['毎晩3つの良いことを書いている人は、', '1日を見る方法を変えられる']], 'answer': 1}}, {'no': 8, 'theme': 'Which の長いS+matter(重要である)+how often', 'hook': ('文頭の Which、', '訳せる?'), 'en': 'Which language you learn first matters less than how often you actually use it.', 'lines': [[('(Which language you learn first)', 'S')], [('matters less', 'V')], [('than [how often you actually', 'M')], [('use it].', 'M')]], 'labels': {'S': 'S(どの〜を…か)', 'V': 'V(重要である)'}, 'steps': [('01', 'Which', '文頭の Which は', '*どの〜を…か*', {'S'}, 'いちばん最初のウィッチ・ランゲージ。*どの言語を、か*、というカタマリで、*長い主語*になります。'), ('02', 'matter', 'matter は動詞で', '*重要である*', {'V', 'S'}, '動詞は、マターズ。マターは、動詞だと*「重要である」*。どの言語を最初に学ぶかは、それほど重要ではない、となります。'), ('03', 'how often', 'than のあとは', '*どれくらい〜か*', {'M', 'V', 'S'}, 'ザンのあとの、ハウ・オフン。実際に*どれくらい使うか*、ほど重要ではない、という比べ方です。')], 'ja': ['*どの言語*を最初に学ぶかは、', '実際に*どれくらい使うか*ほど', '*重要ではない*。'], 'ja_say': 'どの言語を最初に学ぶかは、実際にどれくらい使うかほど、重要ではない。', 'q': {'en': ['Who you study with can matter', 'as much as what you study.'], 'chs': [['だれと勉強するかは、何を勉強するかと', '同じくらい大事なことがある'], ['一緒に勉強する人は、勉強する内容と', '同じくらい問題を起こす']], 'answer': 1}}, {'no': 9, 'theme': '形式主語の It+to 不定詞+that 節', 'hook': ('この It、', '何を指す?'), 'en': 'It is important to remember that small daily habits often matter more than long weekend study sessions.', 'lines': [[('It', 'I'), (' is important', 'V')], [('(to remember', 'S')], [('[that small daily habits often', 'O')], [('matter more than long', 'O')], [('weekend study sessions]', 'O'), (').', 'S')]], 'labels': {'I': '形式主語', 'S': '真主語(〜すること)', 'O': 'O(〜ということ)'}, 'steps': [('01', 'It', '文頭の It は', '*形式主語*', {'I'}, 'いちばん最初の It。これは、*あとの内容を指す* It、形式主語です。「それは」とは訳しません。'), ('02', 'to', '本当の主語は', '*to 以下*', {'I', 'V', 'S'}, '本当の主語は、*トゥー・リメンバー*以下。覚えておくことは、大切だ、となります。'), ('03', 'that', 'remember のあとの that は', '*〜ということ*', {'I', 'V', 'S', 'O'}, 'リメンバーのあとのザットは、*「ということ」*。毎日の小さな習慣は、週末の長い勉強より大事なことが多い、ということです。')], 'ja': ['*毎日の小さな習慣*は、', '週末の長い勉強より大事なことが多い', 'ということを、*覚えておくことが大切だ*。'], 'ja_say': '毎日の小さな習慣は、週末の長い勉強より、大事なことが多い。ということを、覚えておくことが、大切だ。', 'q': {'en': ['It is easy to forget that most', 'experts were once beginners too.'], 'chs': [['ほとんどの専門家も、かつては初心者だった', 'ということは、忘れやすい'], ['それは簡単だ。ほとんどの専門家が', '初心者だったことを忘れるのは']], 'answer': 1}}]

LESSONS += [{'no': 10, 'theme': '文頭の群前置詞(M S V)', 'hook': ('文頭の Due to、', '主語はどこ?'), 'en': 'Due to the heavy snow that fell overnight, the first train of the day was canceled.', 'lines': [[('[Due to the heavy snow', 'M')], [('that fell overnight],', 'M')], [('the first train', 'S'), (' (of the day)', 'P')], [('was canceled.', 'V')]], 'labels': {'M': 'M(〜が原因で)', 'P': 'M(名詞を説明)', 'V': 'V(〜された)'}, 'steps': [('01', 'Due to', 'Due to は2語で', '*1つの前置詞*', {'M'}, 'いちばん最初の、デュー・トゥー。2語で、*ひとつの前置詞*。原因で、という*修飾のカタマリ*です。'), ('02', '主語', 'カンマのあとに', '*本当の主語*', {'M', 'V', 'S'}, 'カタマリは、カンマまで。そのあとの、ザ・ファースト・トレインが、*本当の主語*。動詞は、ワズ・キャンセルドです。'), ('03', 'of', '名詞のうしろの of は', '*名詞を説明*', {'P', 'M', 'V', 'S'}, 'オブ・ザ・デイは、*その日の*、と、前の名詞を説明しています。主語は、*その日の始発電車*です。')], 'ja': ['*夜のうちに降った大雪のせいで*、', 'その日の始発電車は', '*運休になった*。'], 'ja_say': '夜のうちに降った大雪のせいで、その日の始発電車は、運休になった。', 'q': {'en': ['Thanks to the new app, many', 'customers can now order', 'lunch in seconds.'], 'chs': [['新しいアプリのおかげで、多くの客が', '今では数秒で昼食を注文できる'], ['新しいアプリに感謝して、多くの客は', '今すぐ昼食を注文できる']], 'answer': 1}}, {'no': 11, 'theme': '主語と動詞の間の修飾(S M V)', 'hook': ('主語と動詞の間、', '見抜ける?'), 'en': 'Every student in the class who finished the test early was allowed to leave.', 'lines': [[('Every student', 'S'), (' (in the class)', 'M')], [('(who finished the test early)', 'R')], [('was allowed', 'V'), (' to leave.', 'X')]], 'labels': {'M': 'M(前置詞句)', 'R': 'M(関係詞節)', 'V': 'V(許された)'}, 'steps': [('01', '主語', '主語は', '*Every student*', {'S'}, '主語は、エブリ・スチューデント。でも、動詞のワズ・アラウドまで、*あいだが長い*です。'), ('02', 'M', 'あいだの2つは', '*主語の説明*', {'S', 'R', 'M'}, 'イン・ザ・クラスは、*クラスの*。フー・フィニッシュト、は、*早く終えた*。どちらも、*主語を説明する*カタマリです。'), ('03', '動詞', '動詞は', '*was allowed*', {'S', 'R', 'V', 'M'}, 'だから、文の動詞は、*ワズ・アラウド*。帰ることを、*許された*、という文です。')], 'ja': ['テストを*早く終えた*', 'クラスの生徒は全員、', '*帰ってよいことになった*。'], 'ja_say': 'テストを早く終えた、クラスの生徒は全員、帰ってよいことになった。', 'q': {'en': ['The woman from the bank who', 'called me yesterday is', 'coming at three.'], 'chs': [['昨日電話をくれた銀行の女性が、', '3時に来る'], ['銀行から来た女性は昨日電話して、', '3時に来るように言った']], 'answer': 1}}, {'no': 12, 'theme': '動詞と目的語の間の修飾(S V M O)', 'hook': ('この that、', '何の目的語?'), 'en': 'She explained in the meeting that the project would take another month.', 'lines': [[('She', 'S'), (' explained', 'V')], [('[in the meeting]', 'M')], [('(that the project would', 'O')], [('take another month).', 'O')]], 'labels': {'M': 'M(会議で)', 'O': 'O(〜ということ)'}, 'steps': [('01', '動詞', 'explain は', '*何を?* が必要', {'V', 'S'}, 'シー・エクスプレインド。説明した、と聞いたら、*何を?*と、目的語を待ちます。'), ('02', 'M', 'in the meeting は', '*目的語になれない*', {'M', 'V', 'S'}, 'でも、すぐあとのイン・ザ・ミーティングは、前置詞のカタマリ。*目的語にはなれません*。会議で、という修飾です。'), ('03', 'that', 'that 以下が', '*目的語*', {'S', 'O', 'V', 'M'}, 'だから、ザット以下が*目的語*。プロジェクトに、*もう1か月かかる*ということを、説明した。')], 'ja': ['彼女は会議で、', 'プロジェクトに*もう1か月かかる*', '*ということを*説明した。'], 'ja_say': '彼女は会議で、プロジェクトに、もう1か月かかる、ということを、説明した。', 'q': {'en': ['He mentioned at lunch that he', 'was moving to Osaka.'], 'chs': [['彼は昼食のときに、大阪へ引っ越す', 'ことを話した'], ['彼は、大阪へ引っ越す昼食のことを', '話した']], 'answer': 1}}]

TEXTS = {
    4: dict(
        caption="""文頭の How、「どうやって」で止まってない?🤔
How のカタマリが主語、名詞のうしろの過去分詞、remain C(Cのままだ)。長文で主語を見失わないための読み方を1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文解釈 #英語長文 #大学受験 #英検準1級 #精読""",
        comment="""✅ 正解は 1
How the plan announced yesterday will change our commute remains unclear.
昨日発表された計画が通勤をどう変えるかは、まだはっきりしない。

━━ 詳しい解説 ━━
① 文頭の How のカタマリが S なら「どのように〜か」。文の動詞は remains、その手前までが S。

② the plan announced yesterday:名詞のうしろの過去分詞 → 「昨日発表された計画」。

③ remain unclear =「はっきりしないままだ」(remain C =「Cのままだ」)。

✗ 2 は announced を文の動詞(〜と発表した)と読んだワナ。will change があるので、announced は名詞を説明する過去分詞。

📝 動画の英文
How the new rules introduced last spring will affect small shops remains unclear.
去年の春に導入された新しいルールが、小さな店にどのように影響するかは、まだはっきりしない。"""),
    5: dict(
        caption="""この which、関係代名詞じゃないって気づける?🤔
名詞+to 不定詞、seem to be C、although の中の「どの〜か」の which。難関大の長文で差がつく1文です。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #大学受験英語 #英検準1級 #英語の勉強""",
        comment="""✅ 正解は 1
The chance to travel abroad seems exciting, although which country people choose depends on their budget.
海外へ旅する機会はわくわくするものだ。もっとも、どの国を選ぶかは予算次第だ。

━━ 詳しい解説 ━━
① The chance to travel abroad:名詞のうしろの to 不定詞 →「海外へ旅する機会」。

② seems exciting =「わくわくするようだ」(seem C)。

③ although のうしろの which country people choose が S、depends が V。
which country =「どの国を〜か」(疑問形容詞)。depend on =「〜次第だ」。
文の途中の although は「もっとも〜」と訳すと自然。

✗ 2 は which を関係代名詞と読み、country people を「その国の人々」とつなげたワナ。

📝 動画の英文
The ability to laugh at small mistakes seems to be useful everywhere, although which mistakes people find funny depends on the culture.
小さな失敗を笑う能力は、どこでも役に立つようだ。もっとも、どの失敗をおかしいと思うかは、文化次第だ。"""),
    6: dict(
        caption="""この長い主語、どこまでかわかる?🤔
That 節の主語の中に whose の関係詞節。2つ目の動詞 is を見つければ、長い主語の終わりが見える。英文解釈の練習に。
正しい訳は 1 か 2 か、コメントで👇

#英文解釈 #関係代名詞 #英語長文 #大学受験 #英検準1級""",
        comment="""✅ 正解は 1
That the winner was a student whose paintings had never been shown is rarely reported.
優勝者が、絵を一度も展示されたことのない学生だったことは、ほとんど報じられない。

━━ 詳しい解説 ━━
① That のうしろに the winner was(SV)→ 名詞節の that「〜ということ」。

② a student whose paintings 〜:whose =「その〜が」。「絵が一度も展示されたことのない学生」。

③ 2つ目の動詞 is の手前までが長い S。is rarely reported =「めったに報じられない」。

✗ 2 は That を「あの」と読んだワナ。That のうしろに SV が続いたら、名詞節の that。

📝 動画の英文
That the town's first doctor was a woman whose letters were later turned into a popular novel is rarely mentioned in history books.
町で最初の医者が、のちに手紙が人気の小説になった女性だったということは、歴史の本ではめったに触れられない。"""),
    7: {'caption': '文頭の Learning、「学んでいる」と訳してない?🤔\n文の頭の -ing は「〜すること」で長い主語に。名詞のすぐあとの SV(関係詞の省略)まで、英文解釈の基本を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #動名詞 #大学受験 #英検準1級 #精読', 'comment': '✅ 正解は 1\nWriting down three good things every night can change the way you see your day.\n毎晩、よかったことを3つ書くことで、1日の見え方が変わることがある。\n\n━━ 詳しい解説 ━━\n① 文頭の Writing は動名詞「書くこと」。動詞 can change の手前までが長い S。\n\n② the way you see your day:名詞 the way のすぐあとに you see(SV)→ 関係詞の省略。「1日の見え方」。\n\n✗ 2 は Writing を「書いている人」と読んだワナ。文頭の -ing のあとに動詞が来たら、-ing のカタマリが主語。\n\n📝 動画の英文\nLearning to say no to small requests at work can protect the time you need for important tasks.\n職場の小さな頼みにノーと言えるようになることは、大事な仕事に必要な時間を守ってくれる。'},
    8: {'caption': '文頭の Which、「どれ?」と聞いてない?🤔\nWhich language you learn first(どの言語を最初に学ぶか)が主語。matter は動詞で「重要である」。長文で迷わない読み方を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #大学受験英語 #英語長文 #英検準1級 #英語の勉強', 'comment': '✅ 正解は 1\nWho you study with can matter as much as what you study.\nだれと勉強するかは、何を勉強するかと同じくらい大事なことがある。\n\n━━ 詳しい解説 ━━\n① 文頭の Who you study with =「だれと勉強するか」(疑問詞のカタマリ)が S。\n\n② matter は動詞で「重要である」。can matter as much as 〜 =「〜と同じくらい重要でありうる」。\n\n③ what you study =「何を勉強するか」。\n\n✗ 2 は matter を「問題」と読み、Who を「〜する人」と読んだワナ。\n\n📝 動画の英文\nWhich language you learn first matters less than how often you actually use it.\nどの言語を最初に学ぶかは、実際にどれくらい使うかほど重要ではない。'},
    9: {'caption': 'この It、「それは」と訳してない?🤔\n文頭の It が to 以下を指す「形式主語」。remember のあとの that 節まで、和訳問題で差がつく形を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #形式主語 #大学受験 #英検2級 #和訳', 'comment': '✅ 正解は 1\nIt is easy to forget that most experts were once beginners too.\nほとんどの専門家も、かつては初心者だったということは、忘れやすい。\n\n━━ 詳しい解説 ━━\n① It is easy to 〜:It は to 以下を指す形式主語。「〜するのは簡単だ」。\n\n② forget のあとの that は「〜ということ」。to forget that 〜 =「〜ということを忘れる」。\n\n✗ 2 は It を「それは」と訳したワナ。It is 形容詞 to 〜 / that 〜 の形なら、It はあとの内容を指す。\n\n📝 動画の英文\nIt is important to remember that small daily habits often matter more than long weekend study sessions.\n毎日の小さな習慣は、週末の長い勉強より大事なことが多い、ということを覚えておくのが大切だ。'},
    10: {'caption': '文頭の Due to、主語だと思ってない?🔍\nDue to は2語で1つの前置詞。カンマまでが修飾のカタマリで、本当の主語はそのあと。M S V の文を1文で練習しよう。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #英文解釈 #大学受験 #英検準1級 #群前置詞', 'comment': '✅ 正解は 1\nThanks to the new app, many customers can now order lunch in seconds.\n新しいアプリのおかげで、多くの客が今では数秒で昼食を注文できる。\n\n━━ 詳しい解説 ━━\n① Thanks to は2語で1つの前置詞「〜のおかげで」。カンマまでが M。\n② 本当の S は many customers、V は can order。\n③ in seconds =「数秒で」。\n\n✗ 2 は Thanks を「感謝して」と読んだワナ。Thanks to 〜, のあとに SV が来たら「〜のおかげで」。\n\n📝 動画の英文\nDue to the heavy snow that fell overnight, the first train of the day was canceled.\n夜のうちに降った大雪のせいで、その日の始発電車は運休になった。'},
    11: {'caption': '主語と動詞の間が長いと、迷子になる?🔍\n前置詞のカタマリと who のカタマリは、どちらも主語の説明。S M V の文で、本当の動詞を見つける練習です。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #関係代名詞 #英語長文 #大学受験英語 #英文法', 'comment': '✅ 正解は 1\nThe woman from the bank who called me yesterday is coming at three.\n昨日電話をくれた銀行の女性が、3時に来る。\n\n━━ 詳しい解説 ━━\n① S は The woman。from the bank(銀行の)と who called me yesterday(昨日電話をくれた)は、どちらも S を説明する M。\n② 文の V は is coming。called は who のカタマリの中の動詞。\n\n✗ 2 は called を文の動詞と読んだワナ。who のあとの動詞は、カタマリの中の動詞。\n\n📝 動画の英文\nEvery student in the class who finished the test early was allowed to leave.\nテストを早く終えたクラスの生徒は全員、帰ってよいことになった。'},
    12: {'caption': 'explained のあと、何を説明したの?🔍\n動詞と目的語の間に M が入ると、目的語を見失いがち。前置詞のカタマリは目的語になれない、が見抜くコツです。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #英文解釈 #大学受験 #英検準1級 #精読', 'comment': '✅ 正解は 1\nHe mentioned at lunch that he was moving to Osaka.\n彼は昼食のときに、大阪へ引っ越すことを話した。\n\n━━ 詳しい解説 ━━\n① mentioned(話した)は「何を?」が必要な動詞。\n② at lunch は前置詞のカタマリで M(目的語にはなれない)。\n③ だから that 以下が O「〜ということ」。\n\n✗ 2 は at lunch that … を「〜する昼食」とつなげたワナ。V と O の間の M を見抜こう。\n\n📝 動画の英文\nShe explained in the meeting that the project would take another month.\n彼女は会議で、プロジェクトにもう1か月かかるということを説明した。'},
}

# ---------- 12/2 分(No.13〜15・オリジナル:同格の that/文頭の分詞構文/what の長いS) ----------
DISP.update({"ザ・ニュース": "The news", "ウォーリード": "worried", "ピープル": "people", "フー・ドライブ": "who drive",
             "ビルト": "Built", "ザ・ステーション": "the station", "サーブズ": "serves", "スティル": "still",
             "ワット": "What", "サプライズド": "surprised", "ワズ": "was", "ハウ・クワイエット": "how quiet", "アバウト・ザ・シティ": "about the city"})
LESSONS += [
    {'no': 13, 'theme': '同格の that(名詞の中身を言う that)', 'hook': ('この that、', '関係代名詞?'),
     'en': 'The news that the old bridge would be closed for a year worried people who drive to work every day.',
     'lines': [[('The news', 'S')], [('(that the old bridge would be', 'A')], [('closed for a year)', 'A')], [('worried', 'V'), (' people', 'O')], [('(who drive to work every day).', 'R')]],
     'labels': {'A': '同格(ニュースの中身)', 'R': 'M(関係詞節)'},
     'steps': [('01', 'that', 'news のあとの that は', '*ニュースの中身*', {'S', 'A'}, 'ザ・ニュースのすぐあとのザット。ここは*ニュースの中身*を言う、同格のザットです。古い橋が1年閉鎖される、というニュース。'),
               ('02', '動詞', '文の動詞は', '*worried*', {'S', 'A', 'V', 'O'}, 'そこまでが長い主語。動詞は*ウォーリード*。ニュースが、人々を*心配させた*、という文です。'),
               ('03', 'who', 'people のあとの who は', '*人の説明*', {'S', 'A', 'V', 'O', 'R'}, 'ピープルのあとのフー・ドライブは、*毎日車で通勤する*人々、という説明です。')],
     'ja': ['古い橋が*1年間閉鎖される*という', 'ニュースは、毎日車で通勤する人々を', '*心配させた*。'],
     'ja_say': '古い橋が、1年間閉鎖されるというニュースは、毎日、車で通勤する人々を、心配させた。',
     'q': {'en': ['The idea that robots will take', 'all our jobs is not supported', 'by the data.'],
           'chs': [['ロボットが全部の仕事を奪うその考えは、', 'データを支持していない'], ['ロボットが仕事を全部奪うという考えは、', 'データに裏づけられていない']], 'answer': 2}},
    {'no': 14, 'theme': '文頭の分詞構文(過去分詞で始まる文)', 'hook': ('文頭の Built、', '主語はどこ?'),
     'en': 'Built more than a hundred years ago, the station still serves thousands of passengers every day.',
     'lines': [[('[Built more than a hundred', 'M')], [('years ago],', 'M')], [('the station', 'S'), (' still', 'X')], [('serves', 'V'), (' thousands of', 'O')], [('passengers every day.', 'O')]],
     'labels': {'M': 'M(〜されて)'},
     'steps': [('01', 'Built', '文頭の過去分詞は', '*〜されて*', {'M'}, 'いちばん最初のビルト。文の頭の過去分詞は、*されて*、と訳します。100年以上前に*建てられて*、という修飾のカタマリです。'),
               ('02', '主語', 'カンマのあとに', '*本当の主語*', {'M', 'S'}, 'カタマリはカンマまで。そのあとの*ザ・ステーション*が本当の主語。建てられたのは、この駅です。'),
               ('03', '動詞', '動詞は', '*serves*', {'M', 'S', 'V', 'O'}, '動詞は*サーブズ*。駅が、毎日、なんぜんにんもの乗客の*役に立っている*、という文です。')],
     'ja': ['*100年以上前に建てられた*', 'その駅は、今も毎日', '*何千人もの乗客*に使われている。'],
     'ja_say': '100年以上前に建てられた、その駅は、今も毎日、なんぜんにんもの乗客に、使われている。',
     'q': {'en': ['Written in simple English, the', 'guide is easy for children', 'to read.'],
           'chs': [['やさしい英語で書かれているので、', 'そのガイドは子どもにも読みやすい'], ['やさしい英語で書いて、ガイドは', '子どもに読むのを簡単にした']], 'answer': 1}},
    {'no': 15, 'theme': 'what の長いS+how 形容詞の C', 'hook': ('文頭の What、', '「何?」じゃない?'),
     'en': 'What surprised me most about the city was how quiet the streets were at night.',
     'lines': [[('(What surprised me most', 'S')], [('about the city)', 'S')], [('was', 'V')], [('[how quiet the streets', 'C')], [('were at night].', 'C')]],
     'labels': {'S': 'S(〜するもの・こと)', 'C': 'C(どれほど〜か)'},
     'steps': [('01', 'What', '文頭の What は', '*〜すること*', {'S'}, 'いちばん最初のワット。ここは、なに、ではなく、*すること*という意味。私をいちばん驚かせたこと、が*長い主語*です。'),
               ('02', '動詞', '動詞は', '*was*', {'S', 'V'}, '動詞は*ワズ*。驚かせたことは、〜だった、とつながります。'),
               ('03', 'how', 'how のあとは', '*どれほど〜か*', {'S', 'V', 'C'}, 'ハウ・クワイエットは、*どれほど静かか*。夜の通りが、*どれほど静かだったか*、が答えです。')],
     'ja': ['その街でいちばん驚いたのは、', '夜の通りが*どれほど静かか*', 'ということだった。'],
     'ja_say': 'その街で、いちばん驚いたのは、夜の通りが、どれほど静かか、ということだった。',
     'q': {'en': ['What matters is not how fast', 'you read but how much', 'you understand.'],
           'chs': [['何が問題なのか、どれだけ速く読むか、', 'どれだけ理解するかではない'], ['大事なのは、どれだけ速く読むかではなく、', 'どれだけ理解するかだ']], 'answer': 2}},
]
TEXTS.update({
    13: {'caption': 'news のあとの that、関係代名詞だと思ってない?🔍\nニュースの「中身」を言う同格の that。長い主語のあとの動詞 worried を見つければ、文の骨組みが見えます。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #同格のthat #大学受験 #英検準1級 #精読',
         'comment': '✅ 正解は 2\nThe idea that robots will take all our jobs is not supported by the data.\nロボットが仕事を全部奪うという考えは、データに裏づけられていない。\n\n━━ 詳しい解説 ━━\n① The idea that 〜:that のうしろが完全な文(robots will take all our jobs)→ 同格の that「〜という考え」。\n② 文の V は is not supported(支持されていない=裏づけがない)。\n\n✗ 1 は is not supported by を「〜を支持していない」と能動で読んだワナ。\n\n📝 動画の英文\nThe news that the old bridge would be closed for a year worried people who drive to work every day.\n古い橋が1年間閉鎖されるというニュースは、毎日車で通勤する人々を心配させた。'},
    14: {'caption': '文頭の Built、「建てた」と訳してない?🔍\n文の頭の過去分詞は「〜されて」。カンマまでが修飾で、本当の主語はそのあと。分詞構文を1文で練習しよう。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #分詞構文 #英語長文 #大学受験英語 #英検2級',
         'comment': '✅ 正解は 1\nWritten in simple English, the guide is easy for children to read.\nやさしい英語で書かれているので、そのガイドは子どもにも読みやすい。\n\n━━ 詳しい解説 ━━\n① 文頭の Written 〜, は過去分詞の分詞構文「〜で書かれているので」。書かれたのは主語の the guide。\n② be easy for 人 to read =「人にとって読みやすい」。\n\n✗ 2 は Written を「書いて」と能動で読んだワナ。文頭の過去分詞は「〜されて」。\n\n📝 動画の英文\nBuilt more than a hundred years ago, the station still serves thousands of passengers every day.\n100年以上前に建てられたその駅は、今も毎日何千人もの乗客に使われている。'},
    15: {'caption': '文頭の What、「何?」と聞いてない?🔍\nWhat 〜 most が長い主語、was のあとの how quiet は「どれほど静かか」。英語長文によく出る形を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #関係代名詞what #英語長文 #大学受験 #英検準1級',
         'comment': '✅ 正解は 2\nWhat matters is not how fast you read but how much you understand.\n大事なのは、どれだけ速く読むかではなく、どれだけ理解するかだ。\n\n━━ 詳しい解説 ━━\n① What matters =「大事なこと」(関係代名詞 what のカタマリ)が S。\n② not A but B =「A ではなく B」。how fast / how much =「どれだけ速く/どれだけ多く」。\n\n✗ 1 は What を疑問詞「何が?」と読んだワナ。\n\n📝 動画の英文\nWhat surprised me most about the city was how quiet the streets were at night.\nその街でいちばん驚いたのは、夜の通りがどれほど静かかということだった。'},
})

# ---------- 12/3 分(No.16〜18・オリジナル:強調構文/関係副詞 where/so 〜 that) ----------
DISP.update({"イット・ワズ": "It was", "ノット・ザ・プライス": "not the price", "バット・ザ・ロング・ウェイト": "but the long wait",
             "ザ・カフェ": "The café", "ウェア": "where", "ハズ・ターンド・イントゥー": "has turned into", "メット": "met",
             "ソー・ディフィカルト": "so difficult", "フュー・スチューデンツ": "few students", "ザ・レクチャー": "The lecture"})
LESSONS += [
    {'no': 16, 'theme': '強調構文 It was 〜 that', 'hook': ('It was 〜 that、', '訳せる?'),
     'en': 'It was not the price but the long wait that made customers leave the shop.',
     'lines': [[('It was', 'E'), (' not the price', 'F')], [('but the long wait', 'F')], [('that', 'E'), (' made customers', 'X')], [('leave the shop.', 'X')]],
     'labels': {'E': '強調構文', 'F': '強調される部分', 'X': '起きたこと'},
     'steps': [('01', 'It was', 'It was と that で', '*強調構文*', {'E'}, 'いちばん最初のイット・ワズと、うしろのザット。この組み合わせは、*強調構文*。あいだの部分を、強く言います。'),
               ('02', 'not A but B', 'はさまれたのは', '*not A but B*', {'E', 'F'}, 'はさまれているのは、ノット・ザ・プライスと、バット・ザ・ロング・ウェイト。*値段ではなく、長い待ち時間*です。'),
               ('03', 'that', 'that のあとが', '*起きたこと*', {'E', 'F', 'X'}, 'ザットのあとが、起きたこと。客が店を出ていったのは、*値段ではなく、長い待ち時間のせい*、となります。')],
     'ja': ['客が店を出ていったのは、', '*値段ではなく*、', '*長い待ち時間*のせいだった。'],
     'ja_say': '客が店を出ていったのは、値段ではなく、長い待ち時間のせいだった。',
     'q': {'en': ['It is small habits that', 'change your life.'],
           'chs': [['それは小さな習慣で、', 'あなたの人生を変える'], ['人生を変えるのは、', '小さな習慣だ']], 'answer': 2}},
    {'no': 17, 'theme': '関係副詞 where の長いS', 'hook': ('この where、', 'どこ?'),
     'en': 'The café where we first met has turned into a bookstore.',
     'lines': [[('The café', 'S'), (' (where we', 'R')], [('first met)', 'R')], [('has turned into', 'V')], [('a bookstore.', 'C')]],
     'labels': {'R': 'M(〜した場所)', 'C': 'C(〜に)'},
     'steps': [('01', 'where', 'café のあとの where は', '*〜した場所*', {'S', 'R'}, 'ザ・カフェのすぐあとのウェア。ここは、どこ、ではなく、*〜した場所*。わたしたちが初めて会ったカフェ、です。'),
               ('02', '動詞', '文の動詞は', '*has turned into*', {'S', 'R', 'V', 'C'}, '動詞は、ハズ・ターンド・イントゥー。意味は、*変わった*。カフェが、本屋に変わった、という文です。'),
               ('03', 'met', 'met は', '*カタマリの中*', {'S', 'R', 'V', 'C'}, 'メットは、ウェアのカタマリの中の動詞。文の動詞と、*まちがえない*ようにしましょう。')],
     'ja': ['わたしたちが*初めて会った*カフェは、', '*本屋に変わった*。'],
     'ja_say': 'わたしたちが、初めて会ったカフェは、本屋に変わった。',
     'q': {'en': ['The town where I grew up', 'has no train station.'],
           'chs': [['わたしが育った町には、', '駅がない'], ['わたしはその町で育ち、', '駅を持っていない']], 'answer': 1}},
    {'no': 18, 'theme': 'so 〜 that と few', 'hook': ('so 〜 that、', '訳せる?'),
     'en': 'The lecture was so difficult that few students could follow it.',
     'lines': [[('The lecture', 'S'), (' was', 'V')], [('so difficult', 'C')], [('[that few students', 'T')], [('could follow it].', 'T')]],
     'labels': {'C': 'C(とても〜なので)', 'T': '結果'},
     'steps': [('01', 'so', 'so 〜 that は', '*とても〜なので*', {'S', 'V', 'C', 'T'}, 'ソー・ディフィカルトと、うしろのザット。*とても難しかったので*、その結果、とつながります。'),
               ('02', 'few', 'few は', '*ほとんど〜ない*', {'S', 'V', 'C', 'T'}, 'フュー・スチューデンツは、*ほとんどいない*。少しいる、ではありません。'),
               ('03', '結果', 'that のあとは', '*結果*', {'S', 'V', 'C', 'T'}, 'だから、ついていけた学生は、*ほとんどいなかった*。ザットのあとが、難しさの*結果*です。')],
     'ja': ['講義は*とても難しかったので*、', 'ついていけた学生は', '*ほとんどいなかった*。'],
     'ja_say': '講義は、とても難しかったので、ついていけた学生は、ほとんどいなかった。',
     'q': {'en': ['The box was so heavy that', 'I couldn\'t lift it alone.'],
           'chs': [['その箱は、ひとりで持ち上げられない', 'ほど重くはなかった'], ['その箱はとても重かったので、', 'ひとりでは持ち上げられなかった']], 'answer': 2}},
]
TEXTS.update({
    16: {'caption': 'It was 〜 that、「それは〜だった」と訳してない?🔍\n強調構文は、It was と that のあいだを強く言う形。not A but B と組み合わせた、和訳問題で差がつく1文です。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #強調構文 #大学受験 #英検準1級 #和訳',
         'comment': '✅ 正解は 2\nIt is small habits that change your life.\n人生を変えるのは、小さな習慣だ。\n\n━━ 詳しい解説 ━━\n① It is 〜 that … の強調構文。あいだの small habits を強く言う。\n② that のあとの change your life が「起きること」。\n\n✗ 1 は It を「それは」と訳したワナ。It is と that を取っても文が成り立てば強調構文。\n\n📝 動画の英文\nIt was not the price but the long wait that made customers leave the shop.\n客が店を出ていったのは、値段ではなく、長い待ち時間のせいだった。'},
    17: {'caption': 'この where、「どこ?」と訳してない?🔍\n名詞のすぐあとの where は「〜した場所」。カタマリの中の met と、文の動詞 has turned into を見分けよう。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #関係副詞 #英語長文 #大学受験英語 #英検2級',
         'comment': '✅ 正解は 1\nThe town where I grew up has no train station.\nわたしが育った町には、駅がない。\n\n━━ 詳しい解説 ━━\n① The town のすぐあとの where I grew up は「わたしが育った」(場所の説明)。\n② 文の V は has。grew は where のカタマリの中の動詞。\n\n✗ 2 は grew up を文の動詞と読んだワナ。\n\n📝 動画の英文\nThe café where we first met has turned into a bookstore.\nわたしたちが初めて会ったカフェは、本屋に変わった。'},
    18: {'caption': 'few students、「少しの学生」と訳してない?🔍\nso 〜 that は「とても〜なので」、few は「ほとんど〜ない」。2つあわせて、意味が逆にならない読み方を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #英文法 #大学受験 #英検2級 #英語の勉強',
         'comment': '✅ 正解は 2\nThe box was so heavy that I couldn\'t lift it alone.\nその箱はとても重かったので、ひとりでは持ち上げられなかった。\n\n━━ 詳しい解説 ━━\n① so heavy that 〜 =「とても重かったので〜」。that のあとは結果。\n② couldn\'t lift it alone =「ひとりでは持ち上げられなかった」。\n\n✗ 1 は否定の位置を取り違えたワナ。so 〜 that の that 以下は「結果」。\n\n📝 動画の英文\nThe lecture was so difficult that few students could follow it.\n講義はとても難しかったので、ついていけた学生はほとんどいなかった。'},
})

DISP.update({"ザ・フォトズ": "The photos", "テイクン": "taken", "ワー・シェアド": "were shared", "ウィズ・オール・ザ・ペアレンツ": "with all the parents",
             "ザ・ファクト": "The fact", "ヒー・ネバー・アスクト・フォー・ヘルプ": "he never asked for help", "サプライズド": "surprised",
             "ウィズ・ハー・アイズ・クローズド": "with her eyes closed", "ハー・アイズ": "her eyes", "クローズド": "closed", "ウィズ": "with"})
LESSONS += [
    {'no': 19, 'theme': '名詞のうしろの過去分詞', 'hook': ('この taken、', '動詞?'),
     'en': 'The photos taken during the school trip were shared with all the parents.',
     'lines': [[('The photos', 'S'), (' (taken', 'P')], [('during the school trip)', 'P')], [('were shared', 'V')], [('with all the parents.', 'M')]],
     'labels': {'P': 'M(〜された)', 'V': 'V(〜された)'},
     'steps': [('01', 'taken', '名詞のあとの taken は', '*〜された*', {'S', 'P'}, 'ザ・フォトズのすぐあとのテイクン。名詞のうしろの過去分詞は、*撮られた*、と、前の名詞を説明します。'),
               ('02', '動詞', '文の動詞は', '*were shared*', {'S', 'P', 'V'}, '文の動詞は、ワー・シェアド。テイクンは、カタマリの中。*文の動詞とまちがえない*ように。'),
               ('03', 'with', 'with のあとは', '*だれに?*', {'S', 'P', 'V', 'M'}, 'ウィズ・オール・ザ・ペアレンツで、*保護者全員に*。写真が、保護者みんなに共有された、という文です。')],
     'ja': ['*修学旅行中に撮られた*写真は、', '保護者全員に', '*共有された*。'],
     'ja_say': '修学旅行中に撮られた写真は、保護者全員に、共有された。',
     'q': {'en': ['The cake made by my sister', 'was gone in ten minutes.'],
           'chs': [['姉が作ったケーキは、', '10分でなくなった'], ['姉はケーキを作り、', '10分で出かけた']], 'answer': 1}},
    {'no': 20, 'theme': '同格の that', 'hook': ('fact のあとの that、', '訳せる?'),
     'en': 'The fact that he never asked for help surprised his new boss.',
     'lines': [[('The fact', 'S'), (' [that he never', 'D')], [('asked for help]', 'D')], [('surprised', 'V')], [('his new boss.', 'O')]],
     'labels': {'D': '同格(という)'},
     'steps': [('01', 'that', 'fact のあとの that は', '*という*', {'S', 'D'}, 'ザ・ファクトのすぐあとのザット。ここは、*という*、と、事実の中身を説明する、*同格のザット*です。'),
               ('02', '中身', 'that のあとは', '*完全な文*', {'S', 'D'}, 'ザットのあとは、ヒー・ネバー・アスクト・フォー・ヘルプ。主語も目的語もそろった、*完全な文*。だから、関係代名詞ではありません。'),
               ('03', '動詞', '文の動詞は', '*surprised*', {'S', 'D', 'V', 'O'}, '文の動詞は、サプライズド。彼が一度も助けを求めなかったという事実が、*新しい上司を驚かせた*、となります。')],
     'ja': ['彼が*一度も助けを求めなかった*', 'という事実は、', '*新しい上司を驚かせた*。'],
     'ja_say': '彼が、一度も助けを求めなかったという事実は、新しい上司を、驚かせた。',
     'q': {'en': ['The news that the shop would', 'close made everyone sad.'],
           'chs': [['その店が閉まるという知らせに、', 'みんなが悲しんだ'], ['その店が閉めた知らせは、', 'みんなを悲しませなかった']], 'answer': 1}},
    {'no': 21, 'theme': '付帯状況の with', 'hook': ('この with、', '「いっしょに」?'),
     'en': 'She listened to the old song with her eyes closed.',
     'lines': [[('She', 'S'), (' listened to', 'V')], [('the old song', 'O')], [('(with her eyes', 'W')], [('closed).', 'W')]],
     'labels': {'W': 'M(OをCのままで)'},
     'steps': [('01', 'with', '文の最後の with は', '*付帯状況*', {'S', 'V', 'O', 'W'}, 'ウィズ・ハー・アイズ・クローズド。このウィズは、*付帯状況*。動作をしているときの、ようすを表します。'),
               ('02', 'O C', 'with の中は', '*目が・閉じられて*', {'W'}, 'ウィズの中は、ハー・アイズが、クローズド。*目が閉じられた状態*で、という関係です。'),
               ('03', '訳', 'まとめると', '*目を閉じて*', {'S', 'V', 'O', 'W'}, 'まとめると、彼女は、*目を閉じて*、その古い歌を聞いた。ウィズを、いっしょに、と訳さないのがコツです。')],
     'ja': ['彼女は*目を閉じて*、', 'その*古い歌*を聞いた。'],
     'ja_say': '彼女は、目を閉じて、その古い歌を聞いた。',
     'q': {'en': ['He was sitting on the sofa', 'with the TV on.'],
           'chs': [['彼はテレビをつけたまま、', 'ソファに座っていた'], ['彼はテレビといっしょに、', 'ソファの上に座っていた']], 'answer': 1}},
]
TEXTS.update({
    19: {'caption': 'この taken、文の動詞だと思ってない?🔍\n名詞のすぐうしろの過去分詞は「〜された」と前の名詞を説明する。本当の動詞の見つけ方を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #分詞 #後置修飾 #大学受験 #英検2級',
         'comment': '✅ 正解は 1\nThe cake made by my sister was gone in ten minutes.\n姉が作ったケーキは、10分でなくなった。\n\n━━ 詳しい解説 ━━\n① made by my sister が The cake を後ろから説明 =「姉が作った(姉によって作られた)ケーキ」。\n② 文の動詞は was gone(なくなった)。\n\n✗ 2 は made を文の動詞と読んだワナ。\n\n📝 動画の英文\nThe photos taken during the school trip were shared with all the parents.\n修学旅行中に撮られた写真は、保護者全員に共有された。'},
    20: {'caption': 'fact のあとの that、関係代名詞だと思ってない?🔍\nthat のあとが完全な文なら「〜という」の同格。長い主語のあとの動詞を見つけて、1文で訳そう。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #同格のthat #英語長文 #大学受験英語 #英検準1級',
         'comment': '✅ 正解は 1\nThe news that the shop would close made everyone sad.\nその店が閉まるという知らせに、みんなが悲しんだ。\n\n━━ 詳しい解説 ━━\n① The news that 〜 =「〜という知らせ」。that のあと(the shop would close)は完全な文 → 同格。\n② 文の動詞は made。make 人 sad =「人を悲しませる」。\n\n✗ 2 は時制と否定を取り違えたワナ。\n\n📝 動画の英文\nThe fact that he never asked for help surprised his new boss.\n彼が一度も助けを求めなかったという事実は、新しい上司を驚かせた。'},
    21: {'caption': 'with her eyes closed、「目といっしょに」?🔍\nwith + 名詞 + 状態 は「〜を…したままで」の付帯状況。英検・大学受験の和訳で差がつく形。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #付帯状況 #英文法 #大学受験 #英検2級',
         'comment': '✅ 正解は 1\nHe was sitting on the sofa with the TV on.\n彼はテレビをつけたまま、ソファに座っていた。\n\n━━ 詳しい解説 ━━\n① with the TV on =「テレビが on の状態で」→「テレビをつけたまま」。\n② with + 名詞 + 状態(形容詞・分詞・副詞)は付帯状況。\n\n✗ 2 は with を「いっしょに」と訳したワナ。\n\n📝 動画の英文\nShe listened to the old song with her eyes closed.\n彼女は目を閉じて、その古い歌を聞いた。'},
})

DISP.update({"ノット・オンリー": "Not only", "ディッド": "did", "ザ・ニュー・ルール": "the new rule", "セーブ": "save", "バット・イット・オールソー": "but it also",
             "ザ・モア": "The more", "ザ・イージャー": "the easier", "イット・ビカムズ": "it becomes", "トゥー・シェア・ユア・アイディアズ": "to share your ideas",
             "フィーリング": "Feeling", "シー・ディサイディッド": "she decided"})
LESSONS += [
    {'no': 22, 'theme': '否定語が文頭の倒置 Not only', 'hook': ('Not only did、', '訳せる?'),
     'en': 'Not only did the new rule save money, but it also reduced waste.',
     'lines': [[('Not only', 'N'), (' did', 'A')], [('the new rule', 'S'), (' save', 'V')], [('money,', 'O'), (' but it also', 'B')], [('reduced waste.', 'B')]],
     'labels': {'N': '否定語が文頭', 'A': '倒置', 'B': '〜もまた'},
     'steps': [('01', 'Not only', '否定語が文頭で', '*語順が入れかわる*', {'N', 'A'}, 'いちばん最初のノット・オンリー。否定の言葉が文の頭に来ると、*疑問文と同じ語順*になります。だから、ディッドが前に出ています。'),
               ('02', '主語', '本当の主語は', '*the new rule*', {'N', 'A', 'S', 'V', 'O'}, '主語は、ザ・ニュー・ルール。ディッドとセーブで、*お金を節約した*、という意味です。'),
               ('03', 'but also', 'but also で', '*〜だけでなく…も*', {'N', 'A', 'S', 'V', 'O', 'B'}, 'バット・イット・オールソー。新しいルールは、お金を節約した*だけでなく*、ごみも*減らした*、となります。')],
     'ja': ['新しいルールは、*お金を節約した*だけでなく、', '*ごみも減らした*。'],
     'ja_say': '新しいルールは、お金を節約しただけでなく、ごみも、減らした。',
     'q': {'en': ['Not only is the app free,', 'but it is also easy to use.'],
           'chs': [['そのアプリは無料なだけでなく、', '使いやすくもある'], ['そのアプリは無料ではないが、', '使いやすい']], 'answer': 1}},
    {'no': 23, 'theme': 'The 比較級, the 比較級', 'hook': ('The more 〜, the …、', '訳せる?'),
     'en': 'The more you practice speaking, the easier it becomes to share your ideas.',
     'lines': [[('The more', 'T'), (' you practice', 'T')], [('speaking,', 'T')], [('the easier', 'U'), (' it becomes', 'U')], [('(to share your ideas).', 'R')]],
     'labels': {'T': '〜すればするほど', 'U': 'ますます…', 'R': '真主語(〜すること)'},
     'steps': [('01', 'The more', 'The more で始まると', '*〜すればするほど*', {'T'}, 'いちばん最初のザ・モア。ザと、比べる形で始まる文は、*すればするほど*。話す練習をすればするほど、です。'),
               ('02', '後半', 'カンマのあとは', '*ますます…*', {'T', 'U'}, 'カンマのあとの、ザ・イージャー。*ますます簡単になる*、と、前半とセットです。'),
               ('03', 'it', 'it の中身は', '*to 以下*', {'T', 'U', 'R'}, 'イット・ビカムズのイットは、うしろの、トゥー・シェア・ユア・アイディアズ。*考えを伝えること*が、ますます簡単になる、です。')],
     'ja': ['話す練習を*すればするほど*、', '自分の考えを伝えることが', '*ますます簡単になる*。'],
     'ja_say': '話す練習を、すればするほど、自分の考えを伝えることが、ますます、簡単になる。',
     'q': {'en': ['The longer you wait,', 'the harder it gets.'],
           'chs': [['待てば待つほど、', 'ますます難しくなる'], ['長く待ったので、', '難しくなった']], 'answer': 1}},
    {'no': 24, 'theme': '文頭の分詞構文(理由)', 'hook': ('文頭の Feeling、', '訳せる?'),
     'en': 'Feeling tired after the long meeting, she decided to go home early.',
     'lines': [[('[Feeling tired', 'M')], [('after the long meeting],', 'M')], [('she', 'S'), (' decided', 'V')], [('to go home early.', 'O')]],
     'labels': {'M': 'M(分詞構文)', 'O': 'O(〜すること)'},
     'steps': [('01', '-ing', '文頭の -ing は', '*分詞構文*', {'M'}, 'いちばん最初のフィーリング。カンマまでのカタマリは、*分詞構文*。ようすや理由を、文に足します。'),
               ('02', '主語', 'カンマのあとに', '*本当の主語*', {'M', 'S', 'V', 'O'}, 'カンマのあとの、シー・ディサイディッド。*彼女は、決めた*、が文の中心です。'),
               ('03', '理由', 'ここでは', '*〜したので*', {'M', 'S', 'V', 'O'}, '疲れていたのは、彼女。だから、長い会議のあとで*疲れていたので*、早く帰ることにした、とやくします。')],
     'ja': ['長い会議のあとで*疲れていたので*、', '彼女は*早く帰ることにした*。'],
     'ja_say': '長い会議のあとで、疲れていたので、彼女は、早く帰ることにした。',
     'q': {'en': ['Not knowing what to say,', 'he just smiled.'],
           'chs': [['なんと言えばいいかわからず、', '彼はただほほえんだ'], ['彼は言うことを知らなかったが、', '笑わなかった']], 'answer': 1}},
]
TEXTS.update({
    22: {'caption': 'Not only did、「〜しなかった」と否定で訳してない?🔍\n否定語が文頭に来ると語順が入れかわる(倒置)。not only A but also B とあわせて、難関大・英検準1級で差がつく1文。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #倒置 #難関大 #英検準1級 #英語長文',
         'comment': '✅ 正解は 1\nNot only is the app free, but it is also easy to use.\nそのアプリは無料なだけでなく、使いやすくもある。\n\n━━ 詳しい解説 ━━\n① Not only が文頭 → is the app と疑問文の語順(倒置)。\n② not only A but also B =「A だけでなく B も」。\n\n✗ 2 は Not を「〜ではない」と否定で読んだワナ。\n\n📝 動画の英文\nNot only did the new rule save money, but it also reduced waste.\n新しいルールは、お金を節約しただけでなく、ごみも減らした。'},
    23: {'caption': 'The more 〜, the easier…、「もっと」と訳してない?🔍\nThe 比較級, the 比較級 は「〜すればするほど、ますます…」。後半の it が何を指すかもあわせて1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #比較 #英文法 #大学受験 #英検2級',
         'comment': '✅ 正解は 1\nThe longer you wait, the harder it gets.\n待てば待つほど、ますます難しくなる。\n\n━━ 詳しい解説 ━━\n① The longer 〜 =「長く〜すればするほど」。\n② the harder it gets =「ますます難しくなる」。2つでセット。\n\n✗ 2 は「〜したので」と理由で読んだワナ。\n\n📝 動画の英文\nThe more you practice speaking, the easier it becomes to share your ideas.\n話す練習をすればするほど、自分の考えを伝えることがますます簡単になる。'},
    24: {'caption': '文頭の Feeling tired、主語はだれ?🔍\nカンマまでの -ing は分詞構文。主語は後ろの she。理由「〜なので」で訳すと自然になる1文。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #分詞構文 #大学受験英語 #英検準1級 #和訳',
         'comment': '✅ 正解は 1\nNot knowing what to say, he just smiled.\nなんと言えばいいかわからず、彼はただほほえんだ。\n\n━━ 詳しい解説 ━━\n① Not knowing 〜 は分詞構文の否定 =「〜を知らないので/わからず」。\n② what to say =「何を言うべきか」。主語は he。\n\n✗ 2 は just smiled を「笑わなかった」と取り違えたワナ。\n\n📝 動画の英文\nFeeling tired after the long meeting, she decided to go home early.\n長い会議のあとで疲れていたので、彼女は早く帰ることにした。'},
})

DISP.update({"ヒー・ミスト": "He missed", "ザ・ラスト・トレイン": "the last train", "ウィッチ": "which", "ウィッチ・メント": "which meant",
             "ノー・マター・ハウ": "No matter how", "シー・オールウェイズ・メイクス": "she always makes",
             "ウィズアウト・ユア・ヘルプ": "Without your help", "クッド・ノット・ハブ・フィニッシュト": "could not have finished"})
LESSONS += [
    {'no': 25, 'theme': 'カンマ which(前の内容全体)', 'hook': ('この , which、', '何を指す?'),
     'en': 'He missed the last train, which meant he had to walk home.',
     'lines': [[('He', 'S'), (' missed', 'V')], [('the last train,', 'O')], [('[which meant', 'W')], [('he had to walk home].', 'W')]],
     'labels': {'W': 'M(そのせいで〜)'},
     'steps': [('01', 'SVO', 'まずは', '*He missed the last train*', {'S', 'V', 'O'}, 'ヒー・ミストで、彼は乗りおくれた。ザ・ラスト・トレイン、*終電に*、です。'),
               ('02', ', which', 'カンマのあとの which は', '*前の内容全体*', {'S', 'V', 'O', 'W'}, 'カンマのあとのウィッチ。これは、電車ではなく、*終電に乗りおくれたこと全体*を指します。'),
               ('03', 'meant', 'which meant で', '*そのせいで*', {'S', 'V', 'O', 'W'}, 'ウィッチ・メントは、*そのせいで*。歩いて家に帰らなければならなかった、とつなげます。')],
     'ja': ['彼は*終電に乗りおくれ*、', 'そのせいで、', '*歩いて家に帰らなければならなかった*。'],
     'ja_say': '彼は、終電に乗りおくれ、そのせいで、歩いて家に、帰らなければならなかった。',
     'q': {'en': ['She passed the exam,', 'which surprised everyone.'],
           'chs': [['彼女は試験に受かり、', 'そのことにみんなが驚いた'], ['彼女は、みんなを驚かせた', '試験に受かった']], 'answer': 1}},
    {'no': 26, 'theme': 'No matter how(どんなに〜でも)', 'hook': ('No matter how、', '訳せる?'),
     'en': 'No matter how busy she is, she always makes time for her family.',
     'lines': [[('[No matter how busy', 'N')], [('she is],', 'N')], [('she', 'S'), (' always makes', 'V')], [('time', 'O'), (' for her family.', 'M')]],
     'labels': {'N': 'M(どんなに〜でも)'},
     'steps': [('01', 'No matter how', 'No matter how は', '*どんなに〜でも*', {'N'}, 'いちばん最初のノー・マター・ハウ。*どんなに忙しくても*、という、ゆずる意味のカタマリです。'),
               ('02', '主語', 'カンマのあとに', '*本当の主語*', {'N', 'S', 'V', 'O'}, 'カンマのあとの、シー・オールウェイズ・メイクス。彼女は、いつも、時間をつくる、が文の中心です。'),
               ('03', 'やく', 'まとめると', '*家族との時間をつくる*', {'N', 'S', 'V', 'O', 'M'}, 'どんなに忙しくても、彼女は、*家族との時間を、いつもつくる*、となります。')],
     'ja': ['*どんなに忙しくても*、', '彼女はいつも', '*家族との時間をつくる*。'],
     'ja_say': 'どんなに、忙しくても、彼女はいつも、家族との時間を、つくる。',
     'q': {'en': ['No matter what happens,', 'I will be on your side.'],
           'chs': [['なにが起きても、', 'わたしはあなたの味方だ'], ['なにも起きなければ、', 'あなたのそばにいる']], 'answer': 1}},
    {'no': 27, 'theme': 'Without 〜 + 仮定法過去完了', 'hook': ('Without、', '「〜なしで」?'),
     'en': 'Without your help, I could not have finished the project on time.',
     'lines': [[('[Without your help],', 'W')], [('I', 'S'), (' could not have', 'V')], [('finished', 'V'), (' the project', 'O')], [('on time.', 'M')]],
     'labels': {'W': 'M(もし〜がなかったら)', 'V': 'V(仮定法過去完了)'},
     'steps': [('01', 'Without', '文頭の Without は', '*もし〜がなかったら*', {'W'}, 'いちばん最初のウィズアウト・ユア・ヘルプ。ここでは、*もし、あなたの助けがなかったら*、という仮定です。'),
               ('02', 'could have', 'could not have done は', '*過去の仮定*', {'W', 'S', 'V'}, 'クッド・ノット・ハブ・フィニッシュト。過去のことを、もし、そうだったら、と考える形。*終えられなかっただろう*、です。'),
               ('03', '本当は', '本当は', '*助けがあった*', {'W', 'S', 'V', 'O', 'M'}, 'つまり本当は、助けがあったから、*期限までに終えられた*。感謝を伝える文です。')],
     'ja': ['*あなたの助けがなかったら*、', 'その仕事を期限までに', '*終えられなかっただろう*。'],
     'ja_say': 'あなたの助けが、なかったら、その仕事を、期限までに、終えられなかっただろう。',
     'q': {'en': ['Without this map, we would', 'have gotten lost.'],
           'chs': [['この地図がなかったら、', 'わたしたちは道に迷っていただろう'], ['この地図なしで、', 'わたしたちは道に迷った']], 'answer': 1}},
]
TEXTS.update({
    25: {'caption': 'カンマのあとの which、「どの」と訳してない?🔍\n, which は前の内容全体を受けて「そしてそのことは」。which meant は「そのせいで」とつなぐと自然な1文に。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #関係代名詞 #非制限用法 #大学受験 #英検2級',
         'comment': '✅ 正解は 1\nShe passed the exam, which surprised everyone.\n彼女は試験に受かり、そのことにみんなが驚いた。\n\n━━ 詳しい解説 ━━\n① , which は前の内容(彼女が試験に受かったこと)全体を指す。\n② which surprised everyone =「そのことがみんなを驚かせた」。\n\n✗ 2 は which を exam だけにかけたワナ。\n\n📝 動画の英文\nHe missed the last train, which meant he had to walk home.\n彼は終電に乗りおくれ、そのせいで歩いて家に帰らなければならなかった。'},
    26: {'caption': 'No matter how busy、「忙しくない」と訳してない?🔍\nNo matter how 〜 は「どんなに〜でも」の譲歩。カンマのあとの本当の主語を見つけて1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #譲歩 #英語長文 #大学受験英語 #英検準1級',
         'comment': '✅ 正解は 1\nNo matter what happens, I will be on your side.\nなにが起きても、わたしはあなたの味方だ。\n\n━━ 詳しい解説 ━━\n① No matter what 〜 =「なにが〜しても」。\n② be on one\'s side =「〜の味方である」。\n\n✗ 2 は No を「〜ない」の否定で読み、side を「そば」としたワナ。\n\n📝 動画の英文\nNo matter how busy she is, she always makes time for her family.\nどんなに忙しくても、彼女はいつも家族との時間をつくる。'},
    27: {'caption': 'Without your help、「助けなしで終えた」?🔍\n文頭の Without は「もし〜がなかったら」の仮定になることがある。could not have done とセットで、本当は何があったかまで読もう。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #仮定法 #仮定法過去完了 #難関大 #英検準1級',
         'comment': '✅ 正解は 1\nWithout this map, we would have gotten lost.\nこの地図がなかったら、わたしたちは道に迷っていただろう。\n\n━━ 詳しい解説 ━━\n① Without 〜 =「もし〜がなかったら」(仮定)。\n② would have gotten lost =「迷っていただろう」(過去の仮定)。本当は地図があって迷わなかった。\n\n✗ 2 は「実際に迷った」と読んだワナ。\n\n📝 動画の英文\nWithout your help, I could not have finished the project on time.\nあなたの助けがなかったら、その仕事を期限までに終えられなかっただろう。'},
})

DISP.update({"ザ・スチューデント": "The student", "フーズ": "whose", "ウォン・ザ・プライズ": "won the prize", "オンリー・フィフティーン": "only fifteen",
             "イット・ワズ・ノット・アンティル": "It was not until", "アイ・リアライズド": "I realized", "ハウ・カインド・マイ・ペアレンツ・ワー": "how kind my parents were",
             "ア・テン・ミニット・ウォーク": "A ten-minute walk", "ウィル・テイク・ユー・トゥー": "will take you to"})
LESSONS += [
    {'no': 28, 'theme': '関係代名詞 whose の長いS', 'hook': ('この whose、', '「だれの」?'),
     'en': 'The student whose essay won the prize was only fifteen.',
     'lines': [[('The student', 'S'), (' (whose essay', 'R')], [('won the prize)', 'R')], [('was', 'V'), (' only fifteen.', 'C')]],
     'labels': {'R': 'M(その〜が)', 'C': 'C(15歳)'},
     'steps': [('01', 'whose', '名詞のあとの whose は', '*その〜が*', {'S', 'R'}, 'ザ・スチューデントのすぐあとのフーズ。*その生徒の作文が*、と、前の名詞の持ち物を説明します。'),
               ('02', '動詞', '文の動詞は', '*was*', {'S', 'R', 'V', 'C'}, 'ウォン・ザ・プライズは、カタマリの中。文の動詞は、ワズ。*作文が賞をとった生徒は、15歳だった*。'),
               ('03', 'only', 'only fifteen は', '*まだ15歳*', {'S', 'R', 'V', 'C'}, 'オンリー・フィフティーンは、*まだ15歳*。若さにおどろく、という気持ちがこもっています。')],
     'ja': ['作文が*賞をとった*生徒は、', '*まだ15歳*だった。'],
     'ja_say': '作文が、賞をとった生徒は、まだ、15歳だった。',
     'q': {'en': ['I met a woman whose', 'father is a famous chef.'],
           'chs': [['父親が有名なシェフだという', '女性に会った'], ['わたしは女性に会い、', '有名なシェフの父になった']], 'answer': 1}},
    {'no': 29, 'theme': 'It was not until 〜 that(〜して初めて)', 'hook': ('not until、', '訳せる?'),
     'en': 'It was not until I moved abroad that I realized how kind my parents were.',
     'lines': [[('It was not until', 'E')], [('I moved abroad', 'E')], [('that', 'E'), (' I realized', 'X')], [('how kind my parents were.', 'X')]],
     'labels': {'E': '〜して初めて', 'X': '気づいたこと'},
     'steps': [('01', 'not until', 'It was not until 〜 that は', '*〜して初めて*', {'E'}, 'イット・ワズ・ノット・アンティル。この形は、*してはじめて*、とやくすのがコツです。'),
               ('02', 'that', 'that のあとが', '*起きたこと*', {'E', 'X'}, 'ザットのあとの、アイ・リアライズド。海外に引っ越して、*はじめて気づいた*、という流れです。'),
               ('03', 'how', 'how kind は', '*どれほど優しいか*', {'E', 'X'}, 'ハウ・カインド・マイ・ペアレンツ・ワー。*両親がどれほどやさしいか*に、気づいた、です。')],
     'ja': ['*海外に引っ越して初めて*、', '両親が*どれほど優しいか*に', '気づいた。'],
     'ja_say': '海外に引っ越して、はじめて、両親が、どれほど、やさしいかに、気づいた。',
     'q': {'en': ['It was not until he lost', 'his job that he saved money.'],
           'chs': [['仕事を失って初めて、', '彼は貯金をするようになった'], ['彼は仕事を失わないように、', 'お金をためた']], 'answer': 1}},
    {'no': 30, 'theme': '無生物主語 take 人 to', 'hook': ('この主語、', '人じゃない?'),
     'en': 'A ten-minute walk will take you to the station.',
     'lines': [[('A ten-minute walk', 'S')], [('will take', 'V'), (' you', 'O')], [('to the station.', 'M')]],
     'labels': {'S': 'S(〜すれば)', 'M': 'M(駅に)'},
     'steps': [('01', '主語', '主語は', '*人ではない*', {'S'}, '主語は、ア・テン・ミニット・ウォーク。*10分の歩き*という、人ではない主語です。'),
               ('02', 'take', 'take you to は', '*連れていく*', {'S', 'V', 'O', 'M'}, 'ウィル・テイク・ユー・トゥー。*あなたを連れていく*。10分の歩きが、駅まで連れていく、が直訳です。'),
               ('03', 'やく', '自然な日本語では', '*10分歩けば着く*', {'S', 'V', 'O', 'M'}, '自然な日本語では、主語を*もし、の条件*にして、*10分歩けば、駅に着きます*、とやくします。')],
     'ja': ['*10分歩けば*、', '駅に着きます。'],
     'ja_say': '10分、歩けば、駅に、着きます。',
     'q': {'en': ['This photo always reminds', 'me of my school days.'],
           'chs': [['この写真を見ると、いつも', '学生時代を思い出す'], ['この写真は、いつも', '学校の日を知らせてくれる']], 'answer': 1}},
]
TEXTS.update({
    28: {'caption': 'この whose、「だれの?」と疑問で訳してない?🔍\n名詞のすぐあとの whose は「その〜が」。カタマリの中の won と、文の動詞 was を見分けて1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #関係代名詞 #whose #大学受験 #英検2級',
         'comment': '✅ 正解は 1\nI met a woman whose father is a famous chef.\n父親が有名なシェフだという女性に会った。\n\n━━ 詳しい解説 ━━\n① a woman whose father 〜 =「その父親が〜である女性」。\n② 文の動詞は met、is は whose のカタマリの中。\n\n✗ 2 は whose 以下を「わたし」の話と読んだワナ。\n\n📝 動画の英文\nThe student whose essay won the prize was only fifteen.\n作文が賞をとった生徒は、まだ15歳だった。'},
    29: {'caption': 'It was not until 〜 that、「〜まで…ない」で止まってない?🔍\n「〜して初めて…した」と訳すと自然。how kind の名詞節もあわせて、難関大の和訳で差がつく1文。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文解釈 #強調構文 #notuntil #難関大 #英検準1級',
         'comment': '✅ 正解は 1\nIt was not until he lost his job that he saved money.\n仕事を失って初めて、彼は貯金をするようになった。\n\n━━ 詳しい解説 ━━\n① It was not until A that B =「A して初めて B した」。\n② 仕事を失う前は貯金していなかった、という流れ。\n\n✗ 2 は not を「〜しないように」と読んだワナ。\n\n📝 動画の英文\nIt was not until I moved abroad that I realized how kind my parents were.\n海外に引っ越して初めて、両親がどれほど優しいかに気づいた。'},
    30: {'caption': 'A ten-minute walk が主語、どう訳す?🔍\n人ではない主語(無生物主語)は「〜すれば」「〜のおかげで」と条件・原因に直すと自然。英語らしい発想を1文で。\n正しい訳は 1 か 2 か、コメントで👇\n\n#英文読解 #無生物主語 #和訳のコツ #大学受験英語 #英検準1級',
         'comment': '✅ 正解は 1\nThis photo always reminds me of my school days.\nこの写真を見ると、いつも学生時代を思い出す。\n\n━━ 詳しい解説 ━━\n① remind 人 of 〜 =「人に〜を思い出させる」。\n② 主語の This photo を「この写真を見ると」と条件に直すと自然。\n\n✗ 2 は remind を「知らせる」と読んだワナ。\n\n📝 動画の英文\nA ten-minute walk will take you to the station.\n10分歩けば、駅に着きます。'},
})

import daily as _dy  # scripts_daily/seidoku_*.py の台本(1日分ずつ小さいファイルで足す)
_d = _dy.load("seidoku")
LESSONS += _d["LESSONS"]
DISP.update(_d["DISP"])
TEXTS.update(_d["TEXTS"])
