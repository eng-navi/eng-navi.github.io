# やさしい英文読解 No.70〜78(12/22〜12/24)。ポイントは source/notes.md「やさしい英文解釈の本 Part2」の残り(C2-L4後半・C2-L5・C3-L3・C4-L1・C2-Ex)。英文はすべてオリジナル。
MUSIC = "Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)"


def L(no, theme, hook, en, lines, labels, steps, ja, ja_say, qen, ch1, ch2, answer=1):
    chs = [ch1, ch2] if answer == 1 else [ch2, ch1]
    return dict(no=no, theme=theme, hook=hook, en=en, lines=lines, labels=labels, steps=steps, ja=ja, ja_say=ja_say,
                q=dict(en=qen, chs=chs, answer=answer))


LESSONS = [
L(70, "result in+名詞+doing(名詞が〜すること)", ("schools closing、", "closing はだれ?"), "The heavy snow resulted in many schools closing.",
  [[("The heavy snow", "S"), (" resulted in", "V")], [("many schools closing.", "O")]], {"V": "V(〜という結果になった)", "O": "O(学校が休校になること)"},
  [("01", "result in", "resulted in は", "*〜という結果になった*", {"S", "V"}, "まずは主語と動詞。大雪は、*〜という結果になった*。"),
   ("02", "名詞+doing", "schools closing は", "*学校が休校になること*", {"S", "V", "O"}, "メニー・スクールズ・クロージング。スクールズが、クロージングの*主語*。*多くの学校が休校になること*。"),
   ("03", "やく", "モノが主語なら", "*〜で…になった*", {"S", "V", "O"}, "モノが主語なので、*大雪で、多くの学校が休校になった*、とやくすと自然です。")],
  ["*大雪で*、", "*多くの学校が休校になった*。"], "おおゆきで、おおくの学校が、きゅうこうになった。",
  ["The new rule led to", "people waiting longer."], ["新しい規則のせいで、", "人々の待ち時間が長くなった"], ["新しい規則は、", "長く待っている人々を案内した"]),
L(71, "独立分詞構文(名詞+being 〜, S V)", ("The weather being、", "主語はどれ?"), "The weather being perfect, we ate lunch outside.",
  [[("(The weather being perfect),", "P")], [("we", "S"), (" ate", "V"), (" lunch", "O")], [("(outside).", "M")]], {"P": "M(天気がよかったので)", "O": "O(昼ごはん)"},
  [("01", "being", "The weather being は", "*主語つきの分詞*", {"P"}, "ザ・ウェザー・ビーイング。ビーイングの前に、*自分の主語*、ウェザーがついています。"),
   ("02", "SV", "うしろに", "*S V がある*", {"P", "S", "V", "O"}, "うしろに、ウィー・エイト。*主語と動詞*がそろっているので、前のカタマリは*飾り*です。"),
   ("03", "やく", "まとめると", "*天気がよかったので*", {"P", "S", "V", "O", "M"}, "*天気が最高だったので、わたしたちは外でお昼を食べた*、です。")],
  ["*天気が最高だったので*、", "わたしたちは外で昼ごはんを食べた。"], "てんきが、さいこうだったので、わたしたちは、そとで、ひるごはんを食べた。",
  ["The store being closed,", "we went home."], ["店が閉まっていたので、", "わたしたちは家に帰った"], ["閉まっている店にいて、", "わたしたちは家に帰れなかった"], answer=2),
L(72, "with+名詞+doing(〜が…している状態で)", ("with her cat sleeping、", "どう訳す?"), "She was reading with her cat sleeping on her lap.",
  [[("She", "S"), (" was reading", "V")], [("(with her cat sleeping", "W")], [("on her lap).", "W")]], {"V": "V(読んでいた)", "W": "M(ネコが寝ている状態で)"},
  [("01", "SV", "まずは", "*彼女は読んでいた*", {"S", "V"}, "シー・ワズ・リーディング。彼女は、*本を読んでいた*。"),
   ("02", "with", "with+名詞+doing は", "*〜が…している状態で*", {"S", "V", "W"}, "ウィズ・ハー・キャット・スリーピング。キャットが、スリーピングの*主語*。*ネコが寝ている状態で*。"),
   ("03", "やく", "まとめると", "*ネコを寝かせたまま*", {"S", "V", "W"}, "オン・ハー・ラップは、*ひざの上で*。彼女は、*ひざの上でネコを寝かせたまま*、本を読んでいた、です。")],
  ["彼女は、*ひざの上でネコを寝かせたまま*、", "本を読んでいた。"], "彼女は、ひざのうえで、ネコをねかせたまま、本を読んでいた。",
  ["He fell asleep", "with the TV running."], ["彼はテレビを", "つけっぱなしにして眠ってしまった"], ["彼はテレビと", "いっしょに走って眠った"]),
L(73, "keep O done(O を〜された状態にしておく)", ("keep the door locked、", "locked はなに?"), "Please keep the door locked at night.",
  [[("Please keep", "V"), (" the door", "O")], [("locked", "C"), (" (at night).", "M")]], {"V": "V(〜にしておく)", "O": "O(ドア)", "C": "C(かぎがかかった状態)"},
  [("01", "keep", "keep O C は", "*OをCにしておく*", {"V", "O"}, "プリーズ・キープ・ザ・ドア。キープは、*オーをシーの状態にしておく*。"),
   ("02", "done", "locked は", "*かぎをかけられた*", {"V", "O", "C"}, "ロックト。ドアは、*かぎをかけられる*側。だから過去分詞です。"),
   ("03", "やく", "まとめると", "*かぎをかけておく*", {"V", "O", "C", "M"}, "*夜は、ドアにかぎをかけておいてください*、です。")],
  ["夜は、", "*ドアにかぎをかけておいて*ください。"], "よるは、ドアに、かぎをかけておいてください。",
  ["Keep your phone", "turned off during the test."], ["テスト中は、", "スマホの電源を切っておいて"], ["テスト中は、", "スマホの向きを変えないで"], answer=2),
L(74, "with+名詞+done(〜が…された状態で)", ("with his eyes closed、", "なぜ ed?"), "He listened to the music with his eyes closed.",
  [[("He", "S"), (" listened to", "V"), (" the music", "O")], [("(with his eyes closed).", "W")]], {"V": "V(聞いた)", "O": "O(音楽)", "W": "M(目を閉じて)"},
  [("01", "SVO", "まずは", "*彼は音楽を聞いた*", {"S", "V", "O"}, "ヒー・リッスンド・トゥー・ザ・ミュージック。彼は、*音楽を聞いた*。"),
   ("02", "with", "with+名詞+done は", "*〜が…された状態で*", {"S", "V", "O", "W"}, "ウィズ・ヒズ・アイズ・クローズド。目は、*閉じられる*側。だから過去分詞。"),
   ("03", "やく", "まとめると", "*目を閉じて*", {"S", "V", "O", "W"}, "*目を閉じたまま*。彼は、*目を閉じて音楽を聞いた*、です。")],
  ["彼は*目を閉じて*、", "音楽を聞いた。"], "彼は、めをとじて、おんがくを聞いた。",
  ["She sat there", "with her arms folded."], ["彼女は腕を組んで、", "そこに座っていた"], ["彼女はたたんだ服を持って、", "そこに座っていた"]),
L(75, "知覚動詞+O+原形(始めから終わりまで)", ("build、", "なぜ原形?"), "I watched the kids build a snowman.",
  [[("I", "S"), (" watched", "V"), (" the kids", "O")], [("build a snowman.", "C")]], {"V": "V(見ていた)", "O": "O(子どもたち)", "C": "C(作るのを)"},
  [("01", "知覚動詞", "watch O do は", "*Oが〜するのを見る*", {"S", "V", "O"}, "アイ・ウォッチト・ザ・キッズ。ウォッチは*知覚動詞*。だれかが〜するのを、見る。"),
   ("02", "原形", "build は", "*原形*", {"S", "V", "O", "C"}, "ビルド・ア・スノーマン。トゥーのない*原形*。*子どもたちが作る*、の関係です。"),
   ("03", "全部", "原形は", "*始めから終わりまで*", {"S", "V", "O", "C"}, "原形は、*始めから終わりまで*全部見たイメージ。*子どもたちが雪だるまを作るのを見ていた*、です。")],
  ["わたしは、*子どもたちが雪だるまを作る*のを", "見ていた。"], "わたしは、子どもたちが、ゆきだるまを作るのを、見ていた。",
  ["I heard someone", "call my name."], ["だれかがわたしの名前を", "呼ぶのが聞こえた"], ["だれかに電話して、", "わたしの名前を聞いた"], answer=2),
L(76, "知覚動詞+O+doing(動きの途中)", ("saw a man running、", "だれの動き?"), "I saw a man running after the bus.",
  [[("I", "S"), (" saw", "V"), (" a man", "O")], [("running after the bus.", "C")]], {"V": "V(見た)", "O": "O(男の人)", "C": "C(追いかけているところ)"},
  [("01", "知覚動詞", "see O doing は", "*Oが〜しているのを見る*", {"S", "V", "O"}, "動詞は、見た。*見る・聞く*などは知覚動詞です。だんせいを、見た。"),
   ("02", "途中", "running は", "*〜している途中*", {"S", "V", "O", "C"}, "ランニング・アフター・ザ・バス。イングは、*動きの途中*を切りとったイメージ。"),
   ("03", "やく", "run after は", "*追いかける*", {"S", "V", "O", "C"}, "うしろは、*バスを追いかけている*。*だんせいが、バスを追いかけているのを見た*、です。")],
  ["*男の人がバスを追いかけている*のを", "見た。"], "だんせいが、バスを、おいかけているのを、見た。",
  ["We saw the sun", "going down."], ["わたしたちは、", "太陽が沈んでいくのを見た"], ["わたしたちは、", "太陽を見に下へ行った"]),
L(77, "知覚動詞+O+done(〜されるのを)", ("the old tree cut down、", "cut は過去形?"), "I saw the old tree cut down.",
  [[("I", "S"), (" saw", "V"), (" the old tree", "O")], [("cut down.", "C")]], {"V": "V(見た)", "O": "O(古い木)", "C": "C(切りたおされるのを)"},
  [("01", "知覚動詞", "see O done は", "*Oが〜されるのを見る*", {"S", "V", "O"}, "アイ・ソー・ジ・オールド・ツリー。わたしは、古い木を、見た。"),
   ("02", "される", "cut は", "*過去分詞*", {"S", "V", "O", "C"}, "カット・ダウン。木は、*切られる*側。カットは、ここでは*過去分詞*です。"),
   ("03", "やく", "まとめると", "*切りたおされるのを見た*", {"S", "V", "O", "C"}, "*わたしは、その古い木が切りたおされるのを見た*、です。")],
  ["わたしは、*その古い木が切り倒される*のを", "見た。"], "わたしは、その古い木が、きりたおされるのを、見た。",
  ["I heard my name", "called at the station."], ["駅で、わたしの名前が", "呼ばれるのが聞こえた"], ["駅で、わたしの名前を", "呼んでいる友だちに電話した"], answer=2),
L(78, "前置詞+名詞+doing(名詞が〜すること)", ("her son becoming、", "だれがなる?"), "My mother dreams of her son becoming a doctor.",
  [[("My mother", "S"), (" dreams of", "V")], [("her son becoming a doctor.", "O")]], {"V": "V(夢見ている)", "O": "O(息子が医者になること)"},
  [("01", "dream of", "dream of は", "*〜を夢見る*", {"S", "V"}, "マイ・マザー・ドリームズ・オブ。母は、*〜を夢見ている*。"),
   ("02", "名詞+doing", "her son becoming は", "*息子がなること*", {"S", "V", "O"}, "サンが、ビカミングの*主語*。*息子が〜になること*。"),
   ("03", "やく", "まとめると", "*息子が医者になること*", {"S", "V", "O"}, "*母は、息子が医者になることを夢見ている*、です。")],
  ["母は、*息子が医者になること*を", "夢見ている。"], "母は、むすこが、いしゃになることを、ゆめみている。",
  ["I don't like", "people talking loudly on the train."], ["電車で人が大声で話すのは", "好きじゃない"], ["電車で人と大声で話すのは", "好きじゃない"]),
]

DISP = {
    "ザ・ヘビー・スノー、リザルト・イン": "The heavy snow, result in", "メニー・スクールズ・クロージング": "many schools closing",
    "スクールズが、クロージング": "schools が、closing",
    "ザ・ウェザー・ビーイング": "The weather being", "ビーイングの前": "being の前", "ウェザーがついて": "weather がついて", "ウィー・エイト": "we ate",
    "シー・ワズ・リーディング": "She was reading", "ウィズ・ハー・キャット・スリーピング": "with her cat sleeping", "キャットが、スリーピング": "cat が、sleeping",
    "オン・ハー・ラップ": "on her lap",
    "プリーズ・キープ・ザ・ドア": "Please keep the door", "キープは": "keep は", "オーをシー": "O を C", "ロックト": "locked",
    "ヒー・リッスンド・トゥー・ザ・ミュージック": "He listened to the music", "ウィズ・ヒズ・アイズ・クローズド": "with his eyes closed",
    "アイ・ウォッチト・ザ・キッズ": "I watched the kids", "ウォッチは": "watch は", "ビルド・ア・スノーマン": "build a snowman", "トゥーのない": "to のない",
    "アイ・ソー・ア・マン": "I saw a man", "ソーは": "saw は", "ランニング・アフター・ザ・バス": "running after the bus", "イングは": "-ing は", "ラン・アフター": "run after",
    "アイ・ソー・ジ・オールド・ツリー": "I saw the old tree", "カット・ダウン": "cut down", "カットは": "cut は",
    "マイ・マザー・ドリームズ・オブ": "My mother dreams of", "ハー・サン・ビカミング": "her son becoming", "サンが、ビカミング": "son が、becoming",
}

# no: (キャプション1行目, 2行目, ハッシュタグ, ①, ②, ✗の一言)
T = {
70: ("resulted in many schools closing、closing はだれ?🔍", "result in / lead to のうしろの〈名詞+doing〉は「名詞が〜すること」。モノが主語なら「〜で…になった」と訳す。",
     "#英文読解 #動名詞 #意味上の主語 #英文法 #英検2級",
     "① lead to 〜 =「〜につながる」。people が wait する人(意味上の主語)。", "② モノが主語 →「新しい規則のせいで、待ち時間が長くなった」。", "2 は waiting を people の説明と読み、led を「案内した」と訳したワナ。"),
71: ("The weather being perfect、主語はどれ?☀️", "being の前に名詞がついたら「独立分詞構文」。うしろに S V があれば「〜なので」とつなぐ。",
     "#英文読解 #分詞構文 #独立分詞構文 #英文法 #英検2級",
     "① The store being closed =「店が閉まっていたので」(store は being の主語)。", "② うしろの we went home が文の S V。", "1 は being を「〜にいて」と読んだワナ。"),
72: ("with her cat sleeping、どう訳す?🐈", "with+名詞+doing は「名詞が〜している状態で」。「〜したまま」と訳すと自然(付帯状況)。",
     "#英文読解 #付帯状況 #分詞 #英文法 #英検2級",
     "① with the TV running =「テレビがついている状態で」→「つけっぱなしで」。", "② run は機械が「動いている」の意味。", "2 は running を「走る」と読んだワナ。"),
73: ("keep the door locked、locked はなに?🔐", "keep O done は「O を〜された状態にしておく」。O が「される」側なら過去分詞。",
     "#英文読解 #過去分詞 #第5文型 #英文法 #英語やり直し",
     "① keep O turned off =「O の電源を切っておく」(スマホは切られる側)。", "② during the test =「テストのあいだ」。", "1 は turned を「向きを変える」と読んだワナ。"),
74: ("with his eyes closed、closed はなぜ ed?👀", "with+名詞+done は「名詞が〜された状態で」。目は「閉じられる」側なので過去分詞。",
     "#英文読解 #付帯状況 #過去分詞 #英文法 #英検準2級",
     "① with one's arms folded =「腕を組んで」(腕は組まれる側)。", "② sit there =「そこに座っている」。", "2 は folded を「たたんだ服」と読んだワナ。"),
75: ("watched the kids build…、build はなぜ原形?⛄", "知覚動詞 see / watch / hear+O+原形 は「O が〜するのを見る・聞く」。原形は始めから終わりまで全部。",
     "#英文読解 #知覚動詞 #原形不定詞 #英文法 #英検準2級",
     "① hear O do =「O が〜するのが聞こえる」。someone が call する人。", "② call one's name =「名前を呼ぶ」。", "1 は call を「電話する」と読んだワナ。"),
76: ("saw a man running、running はだれの動き?🚌", "see O doing は「O が〜しているのを見る」。doing は動きの途中を切りとったイメージ。",
     "#英文読解 #知覚動詞 #現在分詞 #英文法 #英語やり直し",
     "① see O doing =「O が〜しているのを見る」(太陽が沈んでいく途中)。", "② go down =「(太陽が)沈む」。", "2 は going を「わたしたちが行く」と読んだワナ。"),
77: ("saw the old tree cut down、cut は過去形?🌳", "see / hear+O+done は「O が〜されるのを見る・聞く」。O が「される」側なら過去分詞。",
     "#英文読解 #知覚動詞 #過去分詞 #英文法 #英検2級",
     "① hear O done =「O が〜されるのが聞こえる」(名前は呼ばれる側)。", "② at the station =「駅で」。", "1 は called を「電話した」と読んだワナ。"),
78: ("her son becoming、becoming はだれ?🩺", "前置詞のうしろの〈名詞+doing〉は「名詞が〜すること」。名詞が動名詞の意味上の主語。",
     "#英文読解 #動名詞 #意味上の主語 #英文法 #英検2級",
     "① people talking loudly =「人が大声で話すこと」(people が talk する人)。", "② don't like 〜 =「〜が好きじゃない」。", "2 は話しているのを「わたし」と読んだワナ。"),
}

TEXTS = {}
for _L in LESSONS:
    _n = _L["no"]
    c1, c2, tags, k1, k2, wana = T[_n]
    q = _L["q"]
    good = "".join(q["chs"][q["answer"] - 1])
    bad = 3 - q["answer"]
    TEXTS[_n] = {"caption": f"{c1}\n{c2}\n正しい訳は 1 か 2 か、コメントで👇\n\n{tags}\n\n{MUSIC}",
                 "comment": f"✅ 正解は {q['answer']}\n{' '.join(q['en'])}\n{good}。\n\n━━ 解説 ━━\n{k1}\n{k2}\n\n✗ {wana if wana.startswith(str(bad)) else f'{bad} は' + wana}\n\n📝 動画の英文\n{_L['en']}\n{''.join(_L['ja']).replace('*', '')}"}
