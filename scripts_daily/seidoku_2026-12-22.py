# 差がつく英文読解 No.73〜78(12/22〜12/23)。構文パターンは source/notes.md「難関大の英文解釈の本」040〜045。英文はすべてオリジナル。


def L(no, theme, hook, en, lines, labels, steps, ja, ja_say, qen, ch1, ch2, answer=1):
    chs = [ch1, ch2] if answer == 1 else [ch2, ch1]
    return dict(no=no, theme=theme, hook=hook, en=en, lines=lines, labels=labels, steps=steps, ja=ja, ja_say=ja_say,
                q=dict(en=qen, chs=chs, answer=answer))


LESSONS = [
L(73, "less … than it used to be(かつてほど〜ない)", ("than it used to be、", "どう訳す?"),
  "Writing letters by hand is far less common than it used to be, so a handwritten card now feels special.",
  [[("[Writing letters by hand]", "S")], [("is", "V"), (" far less common", "C")], [("(than it used to be),", "T")],
   [("so a handwritten card", "M")], [("now feels special.", "M")]],
  {"S": "S(手で手紙を書くこと)", "C": "C(ずっと少ない)", "T": "かつてほど〜ない"},
  [("01", "Writing", "文頭の Writing は", "*書くこと*", {"S"}, "ライティング・レターズ・バイ・ハンド。文頭のイングは、*手で手紙を書くこと*、という主語です。"),
   ("02", "far less", "far less common は", "*ずっと少ない*", {"S", "V", "C"}, "イズ・ファー・レス・コモン。比較級を強めて、*ずっと少ない*。"),
   ("03", "used to be", "than it used to be は", "*かつてほど*", {"S", "V", "C", "T", "M"}, "ザン・イット・ユーズド・トゥー・ビー。うしろのビーのあとの、コモンが省かれています。*かつてほど、ふつうのことではない*、とやくします。")],
  ["手で手紙を書くことは、", "*かつてほど*ふつうでは*なくなった*。", "だから今、手書きのカードは", "特別に感じられる。"],
  "手で手紙を書くことは、かつてほど、ふつうのことではなくなった。だからいま、手書きのカードは、とくべつに感じられる。",
  ["This town is less crowded", "than it used to be."],
  ["この町は、", "かつてほど混んでいない"], ["この町は、", "昔よく使われた町より混んでいない"]),
L(74, "(Being) Viewed historically+show oneself C+seldom の倒置", ("Seldom has it、", "なぜこの語順?"),
  "Viewed historically, the city has shown itself able to recover quickly, and seldom has it stayed in ruins for long.",
  [[("(Viewed historically),", "P")], [("the city", "S"), (" has shown itself", "V")], [("able to recover quickly,", "C")],
   [("and seldom has it", "N")], [("stayed in ruins for long.", "N")]],
  {"P": "分詞構文(〜から見ると)", "C": "C(〜できると)", "N": "倒置(めったに〜ない)"},
  [("01", "Viewed", "文頭の Viewed は", "*見ると*", {"P"}, "ビュード・ヒストリカリ。*歴史的に見ると*、という分詞構文です。"),
   ("02", "show itself", "show itself C は", "*〜だと示す*", {"P", "S", "V", "C"}, "ハズ・ショウン・イットセルフ・エイブル。*自分が〜だと、しめしてきた*。その町は、すぐに立ち直れることを、しめしてきた、です。"),
   ("03", "倒置", "seldom has it は", "*めったにない*", {"P", "S", "V", "C", "N"}, "後半は、否定のセルダムが前に出て、*疑問文の語順*になりました。*がれきのままのことは、めったになかった*。")],
  ["*歴史的に見ると*、その町は", "すぐに立ち直れることを*示してきた*。", "がれきのままだったことは、", "*めったになかった*。"],
  "歴史的に見ると、その町は、すぐに立ち直れることを、しめしてきた。がれきのままだったことは、めったになかった。",
  ["Seldom have I seen", "such a clear sky."],
  ["こんなに澄んだ空は、", "めったに見たことがない"], ["こんなに澄んだ空を、", "たまに見たことがある"], answer=2),
L(75, "become fond of+by doing+the way I am+that's all there is to it", ("that's all there is to it、", "どう訳す?"),
  "I became fond of cooking simply by cooking the way I am, and that's all there is to it.",
  [[("I", "S"), (" became fond of cooking", "V")], [("(simply by cooking", "B")], [("the way I am),", "W")],
   [("and that's all", "Z")], [("there is to it.", "Z")]],
  {"V": "V(好きになった)", "B": "M(〜することで)", "W": "ありのままの自分で", "Z": "それだけのこと"},
  [("01", "fond", "become fond of は", "*好きになる*", {"S", "V"}, "アイ・ビケイム・フォンド・オブ・クッキング。*料理が好きになった*。"),
   ("02", "the way", "the way I am は", "*ありのままの自分*", {"S", "V", "B", "W"}, "ザ・ウェイ・アイ・アム。*ありのままの自分で*。バイは手段で、ただ、ありのままの自分で料理することで、です。"),
   ("03", "all", "that's all there is to it は", "*それだけのこと*", {"S", "V", "B", "W", "Z"}, "ザッツ・オール・ゼア・イズ・トゥー・イット。それ以上のことは、なにもない。つまり、*ただそれだけのこと*。")],
  ["ただ*ありのままの自分で*作ることで、", "料理が*好きになった*。", "*それだけのこと*だ。"],
  "ただ、ありのままの自分で作ることで、料理が好きになった。それだけのことだ。",
  ["Just be kind to people.", "That's all there is to it."],
  ["人にやさしくするだけ。", "それだけのことだ"], ["人にやさしくするだけ。", "そこにはすべてがある"]),
L(76, "wonder if SV+but it is still(譲歩→主張)", ("wonder if の if、", "「もし」?"),
  "I sometimes wonder if my old phone is worth fixing, but it is still the one I reach for every morning.",
  [[("I", "S"), (" sometimes wonder", "V")], [("[if my old phone", "O")], [("is worth fixing],", "O")],
   [("but it is still", "B")], [("the one I reach for every morning.", "B")]],
  {"V": "V(〜かなと思う)", "O": "O(〜かどうか)", "B": "それでも(言いたいこと)"},
  [("01", "wonder if", "wonder if は", "*〜かなと思う*", {"S", "V", "O"}, "アイ・ワンダー・イフ。イフは「もし」ではなく、*かどうか*。直す価値があるのかな、と思う。"),
   ("02", "worth", "be worth doing は", "*〜する価値がある*", {"S", "V", "O"}, "イズ・ワース・フィクシング。*直す価値がある*。"),
   ("03", "still", "but it is still は", "*それでも*", {"S", "V", "O", "B"}, "バット・イット・イズ・スティル。前半はゆずって、うしろが*言いたいこと*。*それでも*、毎朝手にとるのは、この古いスマホ。")],
  ["古いスマホは*直す価値があるのかな*と、", "ときどき思う。*それでも*、毎朝手にとるのは", "やっぱりこの一台だ。"],
  "古いスマホは、直す価値があるのかなと、ときどき思う。それでも、毎朝手にとるのは、やっぱりこの一台だ。",
  ["I wonder if she will come", "to the party."],
  ["彼女はパーティーに", "来るのかなと思う"], ["もし彼女がパーティーに来たら、", "驚くだろう"], answer=2),
L(77, "about the 最上級 N (that) there is", ("about the best、", "「〜について」?"),
  "This quiet café is about the best place there is for reading on a rainy afternoon.",
  [[("This quiet café", "S"), (" is", "V")], [("about the best place", "C")], [("(there is)", "R")],
   [("(for reading on", "M")], [("a rainy afternoon).", "M")]],
  {"C": "C(ほぼいちばん)", "R": "関係詞の省略(ある中で)"},
  [("01", "about", "about the best は", "*ほぼいちばん*", {"S", "V", "C"}, "アバウト・ザ・ベスト・プレイス。アバウトは「〜について」ではなく、*ほぼ*。最上級を、少しやわらげます。"),
   ("02", "there is", "there is は", "*ある中で*", {"S", "V", "C", "R"}, "プレイスのあとに、ザットが省かれています。*この世にある場所の中で*。"),
   ("03", "for", "for reading は", "*読むのに*", {"S", "V", "C", "R", "M"}, "フォー・リーディング。雨の午後に、*本を読むのに*。")],
  ["この静かなカフェは、", "雨の午後に本を読むのに", "*まずいちばんいい場所*だ。"],
  "この静かなカフェは、雨の午後に、本を読むのに、まず、いちばんいい場所だ。",
  ["She is about the kindest person", "there is."],
  ["彼女は、だれよりも", "やさしいと言っていい人だ"], ["彼女は、やさしい人について", "話している"]),
L(78, "consider O C(長い O)+as much A as B", ("as much a part of、", "どう訳す?"),
  "Good coaches consider sleep after hard practice as much a part of training as the practice itself.",
  [[("Good coaches", "S"), (" consider", "V")], [("sleep after hard practice", "O")], [("as much a part of training", "C")],
   [("as the practice itself.", "C")]],
  {"O": "O(きつい練習のあとの睡眠)", "C": "C(Bと同じくらいA)"},
  [("01", "consider", "consider O C は", "*OをCと考える*", {"S", "V"}, "コンシダーは、ここでは、*なにかを〜だと考える*、という、つかいかたです。"),
   ("02", "O", "sleep after hard practice が", "*O*", {"S", "V", "O"}, "スリープ・アフター・ハード・プラクティス。*きつい練習のあとの睡眠*、までが目的語です。"),
   ("03", "as much", "as much A as B は", "*Bと同じくらいA*", {"S", "V", "O", "C"}, "アズ・マッチ・ア・パート・オブ・トレーニング。*練習そのものと同じくらい*、トレーニングの一部だ、と考えます。")],
  ["よいコーチは、きつい練習のあとの睡眠を、", "*練習そのものと同じくらい*", "トレーニングの一部だと*考える*。"],
  "よいコーチは、きつい練習のあとの、すいみんを、練習そのものと同じくらい、トレーニングの一部だと、かんがえる。",
  ["She is as much an artist", "as a scientist."],
  ["彼女は科学者であると同時に、", "芸術家でもある"], ["彼女は科学者よりも、", "芸術家として多くの作品を作った"], answer=2),
]

DISP = {
    "ライティング・レターズ・バイ・ハンド": "Writing letters by hand", "文頭のイング": "文頭の -ing", "イズ・ファー・レス・コモン": "is far less common", "ファーは": "far は",
    "ザン・イット・ユーズド・トゥー・ビー": "than it used to be", "うしろのビー": "うしろの be", "コモン": "common",
    "ビュード・ヒストリカリ": "Viewed historically", "ビーイングが": "being が", "ハズ・ショウン・イットセルフ・エイブル": "has shown itself able",
    "セルダム・ハズ・イット": "seldom has it", "否定のセルダム": "否定の seldom",
    "アイ・ビケイム・フォンド・オブ・クッキング": "I became fond of cooking", "ザ・ウェイ・アイ・アム": "the way I am", "バイは": "by は",
    "ザッツ・オール・ゼア・イズ・トゥー・イット": "that's all there is to it",
    "アイ・ワンダー・イフ": "I wonder if", "イフは": "if は", "イズ・ワース・フィクシング": "is worth fixing", "バット・イット・イズ・スティル": "but it is still",
    "アバウト・ザ・ベスト・プレイス": "about the best place", "アバウトは": "about は", "ゼア・イズ": "there is", "プレイスのあと": "place のあと",
    "ザットが": "that が", "フォー・リーディング": "for reading",
    "グッド・コーチズ・コンシダー": "Good coaches consider", "コンシダー・オー・シー": "consider O C", "オーをシー": "O を C",
    "スリープ・アフター・ハード・プラクティス": "sleep after hard practice", "アズ・マッチ・ア・パート・オブ・トレーニング": "as much a part of training",
}

# no: (キャプション1行目, 2行目, ハッシュタグ, ①, ②, ✗の一言)
T = {
73: ("than it used to be、どう訳す?✉️", "うしろの省略を補うと「かつてほど〜ない」。less … than と far(ずっと)の強めも1文で。",
     "#英文解釈 #比較 #省略 #大学受験 #英検準1級",
     "① less crowded than it used to be =「かつてほど混んでいない」(be のあとに crowded の省略)。", "② it は this town を指す。", "2 は used to を「使われた」と読んだワナ。"),
74: ("Seldom has it、なぜ疑問文の語順?🔍", "否定語 seldom が文頭に出ると倒置。Viewed historically(歴史的に見ると)の分詞構文も一緒に。",
     "#英文解釈 #倒置 #分詞構文 #難関大 #英検準1級",
     "① Seldom have I seen 〜 =「〜はめったに見たことがない」(否定語が前に出た倒置)。", "② such a clear sky =「こんなに澄んだ空」。", "1 は seldom を「たまに」と読んだワナ。"),
75: ("that's all there is to it、どう訳す?🍳", "「それだけのことだ」という決まり文句。the way I am(ありのままの自分)と by doing(〜することで)も。",
     "#英文解釈 #英語表現 #関係詞の省略 #大学受験 #英検準1級",
     "① That's all there is to it. =「それだけのことだ」(all のあとの関係詞 that の省略)。", "② Just be kind to people. =「ただ人にやさしくすること」。", "2 は all を「すべてがある」と読んだワナ。"),
76: ("wonder if の if、「もし」と訳してない?🤔", "wonder if SV は「〜かなと思う」。but it is still(それでも)で筆者の言いたいことへ。",
     "#英文解釈 #接続詞 #譲歩 #大学受験 #英検2級",
     "① I wonder if SV =「〜かなと思う」(if =「〜かどうか」)。", "② will come to the party =「パーティーに来る」。", "1 は if を「もし」と読んだワナ。"),
77: ("about the best、「〜について」と訳してない?☕", "about は最上級をやわらげる「ほぼ」。there is(ある中で)は関係詞の省略。",
     "#英文解釈 #最上級 #関係詞の省略 #難関大 #英検準1級",
     "① about the 最上級 N there is =「まずいちばん〜な N」(there is の前に that の省略)。", "② the kindest person =「いちばんやさしい人」。", "2 は about を「〜について」と読んだワナ。"),
78: ("as much a part of、どう訳す?😴", "as much A as B は「B と同じくらい A」。consider O C(O を C と考える)の長い O も見抜く。",
     "#英文解釈 #比較 #第5文型 #難関大 #英検準1級",
     "① as much an artist as a scientist =「科学者であるのと同じくらい芸術家でもある」。", "② much は「多くの作品」ではなく、同じ程度を表す。", "1 は much を「多くの」と読んだワナ。"),
}

TEXTS = {}
for _L in LESSONS:
    _n = _L["no"]
    c1, c2, tags, k1, k2, wana = T[_n]
    q = _L["q"]
    good = "".join(q["chs"][q["answer"] - 1])
    TEXTS[_n] = {"caption": f"{c1}\n{c2}\n正しい訳は 1 か 2 か、コメントで👇\n\n{tags}",
                 "comment": f"✅ 正解は {q['answer']}\n{' '.join(q['en'])}\n{good}。\n\n━━ 詳しい解説 ━━\n{k1}\n\n{k2}\n\n✗ {wana}\n\n📝 動画の英文\n{_L['en']}\n{''.join(_L['ja']).replace('*', '')}"}
