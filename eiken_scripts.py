"""英検リールの新形式(eiken_easy.py)の台本の続き。1週間ずつここに足す(eiken_easy.py は読まなくてよい)。
書き方:signal=(大きく出す語, 意味)、steps=根拠の場面(hl=本文で黄色にする語句、hl_ja=和訳で黄色、dim=薄くする文)、
answer_say / trap_say、app=応用問題(同じ発想・ちがう合図/場面。答えを本問と同じ語にしない)、caption、comment。
台本の *語* は字幕で黄緑。英単語はカタカナで書き、eiken_easy.DISP に表示用の英字を足す。
"""
DISP = {"オン・ジ・アザー・ハンド": "On the other hand", "フォー・インスタンス": "For instance", "ディスパイト": "Despite", "イン・ショート": "In short", "アイロニカリー": "Ironically", "サプライジングリー": "Surprisingly", "オルゾウ": "Although", "モアオーバー": "Moreover", "ネバーザレス": "Nevertheless", "ウォーン": "warn", "アンレス": "unless"}

MORE = {
    8: dict(
        signal=("Although", "〜だけれども"),
        signal_say="ポイントは、*オルゾウ*。前と後ろが*逆の関係*になる合図です。",
        steps=[
            dict(tag="前半", hl={2: "employees worked fewer hours"}, hl_ja={2: "働く時間は減った"}, dim={1, 3},
                 say="2文目の前半。社員の*働く時間は減った*。ふつうなら、成果も減りそうですよね。"),
            dict(tag="根拠", hl={3: "feeling less tired"}, hl_ja={3: "疲れにくくなった"}, dim={1, 2},
                 say="3文目。*疲れにくくなって*、集中できた。つまり、成果は*落ちていない*。"),
        ],
        answer_say="だから*正解は1*。生産性は、変わらないか、上がった。予想と*逆の内容*です。",
        trap_say="2の、プロジェクトが遅れた、は*予想どおり*の結果なので、ばつ。",
        app=dict(sents=[("The new park has fewer trees than the old one.", 1),
                        ("Even though it has less shade, ( ① ).", 2),
                        ("Its playground and water fountains have become popular with children.", 3)],
                 chs=[("more families visit it than before", "以前より多くの家族が訪れている"), ("fewer people use it in summer", "夏に使う人が減った")], ans=1),
        caption="""Although のあと、何が来る?🤔
「時間が減った → 成果も減った」は予想どおりの流れ。Although(〜だけれども)のあとは予想と逆。英検準1級・2級の長文で使える読み方です。
解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇

#英検準1級 #英検2級 #長文読解 #英検対策 #英語学習""",
        comment="""✅ 応用問題の正解は 1

The new park has fewer trees than the old one. Even though it has less shade, more families visit it than before. Its playground and water fountains have become popular with children.
新しい公園は、前の公園より木が少ない。日陰は少ないけれども、以前より多くの家族が訪れている。遊び場と噴水が子どもたちに人気になっているのだ。

━━ 解説 ━━
Even though(〜だけれども)は Although と同じ「予想と逆」の合図。
「日陰が少ない → 人が減る」が予想どおりなので、空所はその逆 → 1。
❸ の「遊び場と噴水が人気」も 1 の根拠。
2「夏に使う人が減った」は予想どおりの流れなので×。

━━ 動画の問題の全文 ━━
Several companies have tested a four-day work week. Although employees worked fewer hours, their productivity stayed the same or improved. Many reported feeling less tired, which helped them focus better while they were at work.
いくつかの会社が、週4日勤務を試した。社員の働く時間は減ったけれども、生産性は変わらないか、むしろ上がった。多くの人が疲れにくくなったと答え、それが仕事中の集中につながったのだ。

📝 単語
productivity 生産性 / improve 良くなる / report 報告する / focus 集中する / even though 〜だけれども / shade 日陰 / fountain 噴水"""),
    9: dict(
        signal=("A → B", "同じ向き?逆向き?"),
        signal_say="空所は、*つなぎの言葉*。前と後ろが、*同じ向き*か、*逆向き*かを見ます。",
        steps=[
            dict(tag="❶ はメリット", hl={1: "far less greenhouse gas"}, hl_ja={1: "はるかに少ない温室効果ガス"}, dim={2, 3},
                 say="1文目。牛肉より、*温室効果ガスがずっと少ない*。メリットです。"),
            dict(tag="❷ もメリット", hl={2: "much less land and water"}, hl_ja={2: "土地と水もずっと少ない"}, dim={1, 3},
                 say="2文目。作るのに必要な*土地と水も少ない*。これも*メリット*。"),
        ],
        answer_say="メリットにメリットを*足す*ので、*正解は1*。モアオーバー、さらに。",
        trap_say="2の、ネバーザレスは、前と*逆の内容*をつなぐ言葉なので、ばつ。",
        app=dict(sents=[("Cycling to work saves money on gas.", 1),
                        ("( ① ), it is a simple way to get regular exercise.", 2)],
                 chs=[("In addition", "さらに"), ("On the other hand", "一方で")], ans=1),
        caption="""つなぎの言葉の空所、どう選ぶ?🤔
前と後ろが「同じ向き」なら Moreover、「逆向き」なら Nevertheless。英検準1級の長文で毎回出る、つなぎ言葉の選び方を1問で。
解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇

#英検準1級 #英検 #英語長文 #つなぎ言葉 #英検対策""",
        comment="""✅ 応用問題の正解は 1

Cycling to work saves money on gas. In addition, it is a simple way to get regular exercise.
自転車通勤はガソリン代の節約になる。さらに、定期的に運動する簡単な方法でもある。

━━ 解説 ━━
❶「ガソリン代の節約」(メリット)→ ❷「手軽な運動になる」(メリット)。
同じ向き(メリット+メリット)なので、付け足しの In addition(さらに)→ 1。
2 On the other hand(一方で)は逆向きのときに使うので×。

付け足し:Moreover / In addition / Furthermore / Also
逆向き:Nevertheless / However / On the other hand

━━ 動画の問題の全文 ━━
Plant-based meat produces far less greenhouse gas than beef. Moreover, it requires much less land and water to make. For these reasons, some experts believe it could play a key role in fighting climate change.
植物由来の肉は、牛肉よりもはるかに少ない温室効果ガスしか出さない。さらに、作るのに必要な土地と水もずっと少ない。これらの理由から、気候変動との戦いで大きな役割を果たすと考える専門家もいる。

📝 単語
plant-based 植物由来の / greenhouse gas 温室効果ガス / require 必要とする / moreover さらに / nevertheless それにもかかわらず / regular 定期的な"""),
    10: dict(
        signal=("warn", "警告する"),
        signal_say="ポイントは、*ウォーン*。科学者が*警告*しているので、このままだと*悪い結果*になる、という流れです。",
        steps=[
            dict(tag="原因", hl={2: "Rising sea temperatures"}, hl_ja={2: "海水温の上昇"}, dim={1, 3},
                 say="2文目。*海水温の上昇*で、サンゴが死んでしまう。これが原因です。"),
            dict(tag="結果", hl={3: "many reefs may disappear"}, hl_ja={3: "多くのサンゴ礁が消えるかもしれない"}, dim={1, 2},
                 say="3文目。多くのサンゴ礁が*消えるかもしれない*。空所には、その*条件*が入ります。"),
        ],
        answer_say="原因を止めない限り、なので*正解は1*。アンレスは、*しない限り*、という意味です。",
        trap_say="2の、魚が離れていく、は*本文にない理由*なので、ばつ。",
        app=dict(sents=[("Many small bookstores are struggling because more people buy books online.", 1),
                        ("Owners warn that ( ① ), more shops will close next year.", 2)],
                 chs=[("if sales do not recover", "売り上げが回復しなければ"), ("because readers love paper books", "読者は紙の本が好きなので")], ans=1),
        caption="""「警告」の文の空所、何が入る?🤔
warn(警告する)の文は「このままだと悪い結果に」の流れ。原因を止めない限り=unless を選ぶ、英検準1級の長文読解のコツです。
解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇

#英検準1級 #英検対策 #英語長文 #環境問題 #英語学習""",
        comment="""✅ 応用問題の正解は 1

Many small bookstores are struggling because more people buy books online. Owners warn that if sales do not recover, more shops will close next year.
ネットで本を買う人が増え、多くの小さな書店が苦しんでいる。店主たちは、売り上げが回復しなければ、来年はさらに多くの店が閉まると警告している。

━━ 解説 ━━
warn(警告する)の文は「このままだと悪い結果になる」の形。
❶ の原因(ネットで買う人が増えた)が続く → 売り上げが戻らなければ → 閉店、の条件で 1。
2「紙の本が好きなので」は閉店の理由にならず、本文の流れとも合わないので×。

━━ 動画の問題の全文 ━━
Coral reefs are home to about a quarter of all ocean species. Rising sea temperatures, however, cause corals to lose their color and eventually die. Scientists warn that unless ocean warming is slowed, many reefs may disappear within this century.
サンゴ礁には、海の生き物全体の約4分の1がすんでいる。しかし、海水温の上昇によってサンゴは色を失い、やがて死んでしまう。科学者たちは、海の温暖化を遅らせない限り、今世紀中に多くのサンゴ礁が消えるかもしれないと警告している。

📝 単語
coral reef サンゴ礁 / species 種 / eventually やがて / warn 警告する / unless 〜しない限り / struggle 苦しむ / recover 回復する"""),
    11: {'signal': ('In short', '要するに'), 'signal_say': 'ポイントは、*イン・ショート*。要するに、と*前の内容をまとめる*合図です。', 'steps': [{'tag': '❶ 切り替えが速い', 'hl': {1: 'switch between tasks more quickly'}, 'hl_ja': {1: '作業の切り替えが速い'}, 'dim': {2, 3}, 'say': '1文目。バイリンガルの子どもは、*作業の切り替えが速い*。'}, {'tag': '❷ 無視が得意', 'hl': {2: 'ignoring information that is not relevant'}, 'hl_ja': {2: '関係のない情報を無視する'}, 'dim': {1, 3}, 'say': '2文目。*関係のない情報を無視する*のも得意。どちらも、*注意をコントロールする力*です。'}], 'answer_say': 'それをまとめた、*正解は1*。脳の、注意をコントロールする力をきたえる。', 'trap_say': '2の、ほかの教科の学習がおくれる、は*本文にない*ので、ばつ。', 'app': {'sents': [('Workers who take short walks during the day report feeling less stressed.', 1), ('They also tend to come up with more creative ideas.', 2), ('Overall, a brief walk may ( ① ).', 3)], 'chs': [('improve both mood and thinking', '気分と考える力の両方を良くする'), ('make people work fewer hours', '働く時間を減らす')], 'ans': 1}, 'caption': 'In short のあとは、何が来る?🤔\n要するに=前の内容のまとめ。❶と❷の共通点を一言で言いかえた選択肢を選ぶのが、英検準1級の長文のコツです。\n解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇\n\n#英検準1級 #英検 #長文読解 #英検対策 #バイリンガル', 'comment': "✅ 応用問題の正解は 1\n\nWorkers who take short walks during the day report feeling less stressed. They also tend to come up with more creative ideas. Overall, a brief walk may improve both mood and thinking.\n日中に短い散歩をする人は、ストレスが減ったと答えている。さらに、より創造的なアイデアを思いつきやすい。全体として、少しの散歩は気分と考える力の両方を良くするのかもしれない。\n\n━━ 解説 ━━\nOverall(全体として)も In short と同じ「まとめ」の合図。\n❶ ストレスが減る(気分)+❷ アイデアが出る(考える力)→ 両方をまとめた 1。\n2「働く時間が減る」は本文にないので×。\n\n━━ 動画の問題の全文 ━━\nStudies show that bilingual children often switch between tasks more quickly than other children. They are also better at ignoring information that is not relevant. In short, learning two languages may train the brain's ability to control attention.\n研究によると、バイリンガルの子どもは、ほかの子どもより作業の切り替えが速いことが多い。また、関係のない情報を無視するのも得意だ。要するに、2つの言語を学ぶことは、注意をコントロールする脳の力をきたえるのかもしれない。\n\n📝 単語\nbilingual 2か国語を話す / switch 切り替える / relevant 関係のある / in short 要するに / attention 注意 / overall 全体として"},
    12: {'signal': ('Ironically', '皮肉なことに'), 'signal_say': 'ポイントは、*アイロニカリー*。皮肉なことに、と*目的と逆の結果*になる合図です。', 'steps': [{'tag': '目的', 'hl': {1: 'help them use their phones less'}, 'hl_ja': {1: 'スマホを使う時間を減らす'}, 'dim': {2, 3}, 'say': '1文目。アプリの目的は、スマホを*使う時間を減らす*こと。'}, {'tag': '根拠', 'hl': {3: 'check them several times a day'}, 'hl_ja': {3: '1日に何度も'}, 'dim': {1, 2}, 'say': '3文目。そのアプリを、*1日に何度も*確認している。つまり、かえって*スマホを見ている*。'}], 'answer_say': '目的と逆の結果なので、*正解は1*。かえって、スマホをもっと見るようになる。', 'trap_say': '2の、値段が高すぎる、は*本文にない*ので、ばつ。', 'app': {'sents': [('Many people buy large planners to organize their busy schedules.', 1), ('Paradoxically, the planners sometimes ( ① ).', 2), ('Filling in every page takes so much time that users fall further behind.', 3)], 'chs': [('leave people with even less free time', 'かえって自由な時間を減らす'), ('are hard to find in stores', '店で見つけにくい')], 'ans': 1}, 'caption': 'Ironically(皮肉なことに)のあと、何が来る?🤔\n「目的と逆の結果」を読む合図。スマホを減らすアプリの話で、英検準1級・2級の長文によく出る流れを1問で。\n解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇\n\n#英検準1級 #英検2級 #英語長文 #英検対策 #スマホ依存', 'comment': '✅ 応用問題の正解は 1\n\nMany people buy large planners to organize their busy schedules. Paradoxically, the planners sometimes leave people with even less free time. Filling in every page takes so much time that users fall further behind.\n多くの人が、忙しい予定を整理するために大きな手帳を買う。逆説的だが、その手帳がかえって自由な時間を減らすこともある。全ページを埋めるのに時間がかかりすぎて、さらに予定が遅れてしまうのだ。\n\n━━ 解説 ━━\nParadoxically(逆説的に)も Ironically と同じ「目的と逆の結果」の合図。\n目的=予定を整理する → 結果=❸ 時間がかかりすぎて遅れる → 1。\n2「店で見つけにくい」は本文にないので×。\n\n━━ 動画の問題の全文 ━━\nMany people download apps that are designed to help them use their phones less. Ironically, these apps can make people look at their phones even more. Users often check them several times a day to see how much time they have spent on other apps.\nスマホを使う時間を減らすためのアプリをダウンロードする人は多い。皮肉なことに、こうしたアプリはかえってスマホを見る時間を増やすことがある。利用者は、ほかのアプリにどれだけ時間を使ったかを見るために、1日に何度もそのアプリを確認することが多いのだ。\n\n📝 単語\nbe designed to do 〜するために作られている / ironically 皮肉なことに / paradoxically 逆説的に / planner 手帳 / fall behind 遅れる'},
    13: {'signal': ('Surprisingly', '意外にも'), 'signal_say': 'ポイントは、*サプライジングリー*。意外にも、と*予想と逆*の内容が来る合図です。', 'steps': [{'tag': '予想', 'hl': {1: 'expected plastic waste to fall sharply'}, 'hl_ja': {1: '大きく減ると期待していた'}, 'dim': {2, 3}, 'say': '1文目。担当者は、プラスチックごみが*大きく減る*と予想していた。'}, {'tag': '根拠', 'hl': {3: 'they now had to buy bags instead'}, 'hl_ja': {3: '代わりに袋を買う必要が出た'}, 'dim': {1, 2}, 'say': '3文目。家で使う袋を、*代わりに買う*ようになった。だから、ゴミ袋の売上は。'}], 'answer_say': '予想と逆の、*正解は1*。目立って増えた。', 'trap_say': '2の、ゼロになった、は*予想どおり*の方向なので、ばつ。', 'app': {'sents': [('The town expected fewer visitors after the old festival was canceled.', 1), ('Unexpectedly, the number of tourists ( ① ).', 2), ('Many came to enjoy the quiet streets and local cafés instead.', 3)], 'chs': [('actually increased that year', 'その年はむしろ増えた'), ('fell to its lowest level', '過去最低まで減った')], 'ans': 1}, 'caption': 'Surprisingly のあと、増えた?減った?🤔\n「意外にも」は予想と逆の合図。レジ袋禁止でゴミ袋の売上はどうなった?英検準1級の長文で差がつく読み方を1問で。\n解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇\n\n#英検準1級 #長文読解 #英検対策 #環境問題 #英語学習', 'comment': '✅ 応用問題の正解は 1\n\nThe town expected fewer visitors after the old festival was canceled. Unexpectedly, the number of tourists actually increased that year. Many came to enjoy the quiet streets and local cafés instead.\n昔からの祭りが中止になり、町は観光客が減ると予想していた。意外にも、その年の観光客はむしろ増えた。多くの人が、代わりに静かな町並みや地元のカフェを楽しみに来たのだ。\n\n━━ 解説 ━━\nUnexpectedly(予想外にも)も Surprisingly と同じ「予想と逆」の合図。\n予想=❶ 減る → 空所はその逆=増えた(1)。❸ の「多くの人が来た」も根拠。\n2 は予想どおりの方向なので×。\n\n━━ 動画の問題の全文 ━━\nWhen a city banned free plastic bags, officials expected plastic waste to fall sharply. Surprisingly, sales of thicker plastic trash bags rose noticeably. People had been reusing shopping bags at home, so they now had to buy bags instead.\nある市が無料のレジ袋を禁止したとき、担当者はプラスチックごみが大きく減ると期待していた。意外にも、厚手のゴミ袋の売上は目立って増えた。人々は買い物袋を家で使い回していたため、代わりに袋を買う必要が出たのだ。\n\n📝 単語\nban 禁止する / sharply 大きく / surprisingly 意外にも / noticeably 目立って / unexpectedly 予想外に / cancel 中止する'},
    14: {'signal': ('On the other hand', '一方で'), 'signal_say': 'ポイントは、*オン・ジ・アザー・ハンド*。一方で、と*プラスからマイナス*に切りかわる合図です。', 'steps': [{'tag': '❶ はプラス', 'hl': {1: 'take courses that their local schools do not offer'}, 'hl_ja': {1: '地元の学校にない授業を受けられる'}, 'dim': {2, 3}, 'say': '1文目。地方の生徒も、*受けたい授業*を受けられる。プラスの話です。'}, {'tag': '根拠', 'hl': {3: 'find it hard to stay focused'}, 'hl_ja': {3: '集中しにくい'}, 'dim': {1, 2}, 'say': '3文目。先生がいないと、*集中しにくい*。これは、*マイナス*の話です。'}], 'answer_say': 'だから*正解は1*。オンライン学習には、*欠点もある*。', 'trap_say': '2の、学校が建てられている、は*本文にない話*なので、ばつ。', 'app': {'sents': [('Working from home saves time on commuting.', 1), ('On the other hand, ( ① ).', 2), ('Some people feel lonely without talking to coworkers.', 3)], 'chs': [('it can have some downsides', 'いくつか欠点もある'), ('more offices are opening', 'オフィスが増えている')], 'ans': 1}, 'caption': 'On the other hand のあとは、プラス?マイナス?🤔\nメリットのあとに「一方で」が来たら、空所はデメリット。英検準1級・2級の長文で毎回使える読み方を1問で。\n解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇\n\n#英検準1級 #英検2級 #英語長文 #英検対策 #オンライン学習', 'comment': '✅ 応用問題の正解は 1\n\nWorking from home saves time on commuting. On the other hand, it can have some downsides. Some people feel lonely without talking to coworkers.\n在宅勤務は通勤の時間を節約できる。一方で、いくつか欠点もある。同僚と話さないと孤独を感じる人もいる。\n\n━━ 解説 ━━\n❶ プラス(時間の節約)→ On the other hand → ❸ マイナス(孤独)。空所は「欠点」の 1。\n2 は本文にない話なので×。\n\n━━ 動画の問題の全文 ━━\nOnline classes allow students in rural areas to take courses that their local schools do not offer. On the other hand, online learning also has drawbacks. Without a teacher in the room, some students find it hard to stay focused.\nオンライン授業によって、地方の生徒も地元の学校にない授業を受けられる。一方で、オンライン学習には欠点もある。教室に先生がいないと、集中しにくいと感じる生徒もいる。\n\n📝 単語\nrural 地方の / offer 提供する / on the other hand 一方で / drawback 欠点 / focused 集中した / downside 欠点'},
    15: {'signal': ('For instance', 'たとえば'), 'signal_say': 'ポイントは、*フォー・インスタンス*。たとえば、と*前に書いた内容の、具体例*を出す合図です。', 'steps': [{'tag': '❶ まとめ', 'hl': {1: 'a wide range of benefits'}, 'hl_ja': {1: 'さまざまな利点'}, 'dim': {2, 3}, 'say': '1文目。木を植えると、*さまざまな利点*がある。だから、例も*プラス*の話です。'}, {'tag': '根拠', 'hl': {3: 'several degrees cooler in summer'}, 'hl_ja': {3: '夏に数度涼しくなる'}, 'dim': {1, 2}, 'say': '3文目。並木のある通りは、*夏に数度涼しい*。つまり、*気温を下げる*。'}], 'answer_say': 'だから*正解は1*。木は、*気温を下げる*のに役立つ。', 'trap_say': '2の、道路が混む、は*マイナス*の話。利点の例にならないので、ばつ。', 'app': {'sents': [('Learning to cook at home has many advantages.', 1), ('For example, it ( ① ).', 2), ('People who cook for themselves often spend less on eating out.', 3)], 'chs': [('can help you save money', 'お金の節約に役立つ'), ('takes more time than ordering food', '出前より時間がかかる')], 'ans': 1}, 'caption': 'For instance のあと、何が来る?🤔\n「たとえば」は前の文の具体例。前が「利点」なら、例もプラス。英検の長文で迷わない読み方を1問で解説します。\n解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇\n\n#英検 #英検準1級 #長文読解 #英検対策 #英語学習', 'comment': '✅ 応用問題の正解は 1\n\nLearning to cook at home has many advantages. For example, it can help you save money. People who cook for themselves often spend less on eating out.\n家で料理を覚えることには多くの利点がある。たとえば、お金の節約に役立つ。自炊する人は、外食に使うお金が少ないことが多い。\n\n━━ 解説 ━━\nFor example も For instance と同じ「前の文の例」。❶「利点」→ 例もプラス → ❸「外食費が少ない」で 1。\n2 はマイナスの内容なので×。\n\n━━ 動画の問題の全文 ━━\nPlanting trees in cities brings a wide range of benefits. For instance, trees help lower temperatures. Streets lined with trees can be several degrees cooler in summer, and the shade reduces the need for air conditioning.\n都市に木を植えると、さまざまな利点がある。たとえば、木は気温を下げるのに役立つ。並木のある通りは夏に数度涼しくなることがあり、日陰のおかげで冷房の必要も減る。\n\n📝 単語\na wide range of さまざまな / benefit 利点 / for instance たとえば / lined with 〜が並んだ / shade 日陰 / advantage 利点'},
    16: {'signal': ('Despite', '〜にもかかわらず'), 'signal_say': 'ポイントは、*ディスパイト*。にもかかわらず、と*前の流れと逆*の内容が来る合図です。', 'steps': [{'tag': '流れ', 'hl': {1: 'Many small bookstores have closed'}, 'hl_ja': {1: '多くの小さな書店が閉店'}, 'dim': {2, 3}, 'say': '1文目。多くの小さな書店が、*閉店している*。これが、前の流れです。'}, {'tag': '根拠', 'hl': {3: 'giving customers a reason to visit'}, 'hl_ja': {3: '客が店に足を運ぶ理由'}, 'dim': {1, 2}, 'say': '3文目。講演や読書会で、*客が来る理由*を作っている。つまり、*うまくいっている*。'}], 'answer_say': 'だから*正解は1*。実はうまくいっている。流れと*逆の内容*です。', 'trap_say': '2の、本を売るのをやめた、は、読書会を開く店と*合わない*ので、ばつ。', 'app': {'sents': [('Fewer young people watch TV these days.', 1), ('Despite this, some TV shows ( ① ).', 2), ('Their clips are shared millions of times on social media.', 3)], 'chs': [('are still very popular', '今でもとても人気だ'), ('have been canceled', '打ち切られた')], 'ans': 1}, 'caption': 'Despite のあと、流れはどうなる?🤔\n「〜にもかかわらず」は前の流れと逆の合図。書店が減る中でうまくいっている店の話で、英検準1級の長文読解のコツを1問で。\n解きたい人は一時停止してね⏸ 応用問題の答えはコメント欄に👇\n\n#英検準1級 #英検 #英語長文 #英検対策 #読書', 'comment': '✅ 応用問題の正解は 1\n\nFewer young people watch TV these days. Despite this, some TV shows are still very popular. Their clips are shared millions of times on social media.\n最近はテレビを見る若者が減っている。それにもかかわらず、今でもとても人気の番組もある。その切り抜きは SNS で何百万回もシェアされている。\n\n━━ 解説 ━━\nDespite this(これにもかかわらず)は、前の流れ(テレビ離れ)と逆の合図 → 人気がある 1。❸ の「何百万回もシェア」も根拠。\n2 は前の流れと同じ向きなので×。\n\n━━ 動画の問題の全文 ━━\nMany small bookstores have closed as more people buy books online. Despite this trend, some independent shops are actually doing well. They host author talks and reading clubs, giving customers a reason to visit in person.\nネットで本を買う人が増え、多くの小さな書店が閉店している。この流れにもかかわらず、実はうまくいっている個人経営の店もある。作家の講演や読書会を開き、客が店に足を運ぶ理由を作っているのだ。\n\n📝 単語\nindependent 個人経営の / despite 〜にもかかわらず / trend 流れ / host 開く / in person 直接'},
}
