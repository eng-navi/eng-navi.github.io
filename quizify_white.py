"""@quizify_english の白い「英単語(初級)」リールを作る。1本に2語(受験・英検で問われるやさしめのコロケーション)。

1語ごとに 英語 → 日本語の意味 → 日本語の例文 → (考える間) → 英語の例文(女性)→ 英語の例文(男性)の順。黒とほぼ同じで、
英語の例文を2回読むのが違い。間と配置は 2024年の元動画(159・161)の4語分を 0.01 秒単位で測った値の平均。

  .venv-tts/bin/python quizify_white.py [番号...]   → out/quizify/white_<最初の番号>.mp4 と .txt(説明欄の全文)

作る前に quizify_words.json(白で使った単語)と照らし合わせ、同じ表現なら止まる。作った表現は「予定」として記録する。
"""
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

import manga_reel as mr
import quizify_black as qb

ROOT, OUT, SR, W, H, FPS = qb.ROOT, qb.OUT, qb.SR, qb.W, qb.H, qb.FPS

# 声。英語1回目と日本語は黒と同じ。2回目は元動画と同じく低い男性(声くらべで本人が選んだ Charlie)
EN_VOICE, EN_SPEED = qb.EN_VOICE, qb.EN_SPEED        # Lily(イギリス・女性)
EN2_VOICE, EN2_SPEED = "IKne3meq5aSn9XLyUdCD", 0.94   # Charlie(男性)。元の読む長さに合わせて少しゆっくり
JA_VOICE, JA_SPEED = qb.JA_VOICE, qb.JA_SPEED        # Nanami(音読さんの「ななみ」)
# 音量(RMS)は黒と同じ。大きくすると山が抑えられて声が割れて聞こえるため
LEVEL = {EN_VOICE: 0.092, EN2_VOICE: 0.092, JA_VOICE: 0.163}

# 間(秒)
LEAD = 0.55        # 動画の頭 → 英語
WORD_MEAN = 0.95   # 英語 → 意味
MEAN_JA = 0.81     # 意味 → 日本語の例文
JA_EN = 1.58       # 日本語の例文 → 英語の例文(考える間)
EN_EN = 1.03       # 英語の例文(女性)→ 英語の例文(男性)
EN_NEXT = 0.90     # 英語の例文(男性)→ 次の英語
TAIL = 0.36        # 最後の英語の例文 → 動画の終わり
SHOW_EARLY = 0.12  # 意味・日本語の例文の画面は声より少し先
EN_EARLY = 0.07    # 英語の例文の画面
NEXT_AFTER = 0.38  # 英語の例文(男性)が終わってから次の画面へ

BG = (241, 244, 241)
INK = (17, 19, 17)
# フォントは元の Canva と同じ:英語 Cardo、日本語 筑紫A丸ゴシック(macOS の標準フォント。ダウンロードして使う)
TSUKUSHI = "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/d9a8a6ae726910080d90232eaf0edb06da712758.asset/AssetData/TsukushiAMaruGothic.ttc"
NUM = qb.font("Cardo-Italic.ttf", 52)
TITLE = ImageFont.truetype(TSUKUSHI, 53, index=1)
MEAN = ImageFont.truetype(TSUKUSHI, 40, index=1)
JA = ImageFont.truetype(TSUKUSHI, 34, index=1)
EN = qb.font("Cardo-Bold.ttf", 44)

# 1本ずつ:紹介文とハッシュタグ(毎回書き下ろし)、2表現。英単語ターゲット1900 の見出し語から、受験・英検で問われる形にして作る(例文はオリジナル)
# 表現:番号, 表現, 画面の意味, 読む意味, 日本語の例文, 英語の例文, 豆知識(説明欄に載せる)
REELS = [
    dict(intro="前置詞までセットで覚えよう✍️\n今日は「関わる」「関係がある」の2つです。", tags="#英単語 #英語学習 #大学受験",
         items=[
             (163, "be involved in A", "〜に関わる、〜に参加する", "に関わる",
              "多くの学生がボランティア活動に関わっている。", "Many students are involved in volunteer work.",
              ["前置詞は in。「〜の中に入り込んでいる」イメージ", "get involved in A で「〜に関わるようになる」", "名詞は involvement(関与)"]),
             (164, "be related to A", "〜に関係がある", "に関係がある",
              "健康は睡眠と深く関係している。", "Health is closely related to sleep.",
              ["前置詞は to。with にしないよう注意", "closely(密接に)と一緒によく使います", "名詞は relation / relationship(関係)"]),
         ]),
    dict(intro="入試の並べかえ問題でよく出る形です📝\n今日は「比べる」「勧める」の2つ。", tags="#英語学習 #英検2級 #共通テスト",
         items=[
             (165, "compare A with B", "AをBと比べる", "AをBと比べる",
              "他人と自分を比べないで。", "Don't compare yourself with others.",
              ["with の代わりに to も使えます", "compare A to B は「AをBにたとえる」の意味にもなります", "名詞は comparison(比較)"]),
             (166, "encourage A to do", "Aに〜するよう勧める、励ます", "Aにするよう勧める",
              "先生は私に留学するよう勧めた。", "My teacher encouraged me to study abroad.",
              ["to のあとは動詞の原形", "反対は discourage A from doing(Aに〜する気をなくさせる)", "名詞は encouragement(励まし)"]),
         ]),
    dict(intro="「人+to+動詞」の形、セットで言えるかな?🗣️\n今日は「許す」「影響を与える」の2つです。", tags="#英単語 #英文法 #大学受験",
         items=[
             (167, "allow A to do", "Aが〜するのを許す", "Aがするのを許す",
              "父は私が夜遅くに出かけるのを許さない。", "My father doesn't allow me to go out late at night.",
              ["let A do と同じ意味。let のあとは to がつきません", "受け身は A is allowed to do(Aは〜してよい)", "名詞は allowance(おこづかい、許容量)"]),
             (168, "have an effect on A", "〜に影響を与える", "に影響を与える",
              "音楽は気分に良い影響を与える。", "Music has a good effect on our mood.",
              ["前置詞は on。good / bad / big などを effect の前に入れられます", "動詞の affect(影響する)と混同しやすいので注意", "形容詞は effective(効果的な)"]),
         ]),
    dict(intro="英作文でそのまま使える表現です✨\n今日は「重要な役割」「似ている」の2つ。", tags="#英作文 #英語学習 #英検",
         items=[
             (169, "play an important role in A", "〜で重要な役割を果たす", "で重要な役割を果たす",
              "睡眠は記憶において重要な役割を果たす。", "Sleep plays an important role in memory.",
              ["role(役割)と roll(転がる)は同じ発音", "important の代わりに key / major もよく使います", "part を使って play an important part in A とも言えます"]),
             (170, "be similar to A", "〜に似ている", "に似ている",
              "私の意見はあなたの意見に似ている。", "My opinion is similar to yours.",
              ["前置詞は to。with にしないよう注意", "yours(あなたのもの)のように、比べるものの形をそろえます", "名詞は similarity(類似点)"]),
         ]),
    dict(intro="to のあとに来る形、まちがえやすいので注意⚠️\n今日は「反対する」「決める」の2つです。", tags="#英文法 #英単語 #大学受験",
         items=[
             (171, "object to A", "〜に反対する", "に反対する",
              "多くの住民が新しい道路の計画に反対した。", "Many residents objected to the new road plan.",
              ["この to は前置詞。動詞を続けるときは object to doing の形", "名詞の object(物、目的)とアクセントの位置が違います", "名詞は objection(反対)"]),
             (172, "decide to do", "〜することに決める", "することに決める",
              "私は毎朝走ることに決めた。", "I decided to run every morning.",
              ["to のあとは動詞の原形。decide doing とは言いません", "decide not to do で「〜しないことに決める」", "名詞は decision(決定)"]),
         ]),
    dict(intro="自己紹介や面接でも使える表現です🙋\n今日は「興味がある」「危険を減らす」の2つ。", tags="#英会話 #英語学習 #英検2級",
         items=[
             (173, "have an interest in A", "〜に興味がある", "に興味がある",
              "彼は日本の歴史に興味を持っている。", "He has an interest in Japanese history.",
              ["be interested in A と同じ意味", "前置詞は in", "interesting(おもしろい)と interested(興味がある)の違いも大切"]),
             (174, "reduce the risk of A", "〜の危険を減らす", "の危険を減らす",
              "運動はけがの危険を減らす。", "Exercise reduces the risk of injury.",
              ["risk of A で「Aの危険」", "反対は increase the risk of A(〜の危険を高める)", "名詞は reduction(減少)"]),
         ]),
    dict(intro="長文読解で意味をまちがえやすい表現です🔍\n今日は「予定である」「避ける」の2つ。", tags="#長文読解 #英単語 #大学受験",
         items=[
             (175, "be due to do", "〜する予定である", "する予定である",
              "会議は3時に始まる予定だ。", "The meeting is due to start at three.",
              ["due to A(Aのせいで)と形が似ているので注意", "締め切りの「〜が期限で」の意味もあります", "The report is due tomorrow.(レポートは明日が締め切り)"]),
             (176, "avoid doing", "〜するのを避ける", "するのを避ける",
              "彼は甘い物を食べるのを避けている。", "He avoids eating sweets.",
              ["avoid のあとは doing。to do は使いません", "同じ仲間:enjoy / finish / mind doing", "形容詞は unavoidable(避けられない)"]),
         ]),
    dict(intro="動名詞か不定詞か、迷いやすい形です🤔\n今日は「〜しようかと考える」「影響を与える」の2つ。", tags="#英文法 #英単語 #大学受験",
         items=[
             (177, "consider doing", "〜しようかと考える", "しようかと考える",
              "私は留学しようかと考えている。", "I'm considering studying abroad.",
              ["consider のあとは doing。to do にしないよう注意", "名詞は consideration(考慮)", "take A into consideration で「Aを考慮に入れる」"]),
             (178, "have an influence on A", "〜に影響を与える", "に影響を与える",
              "その先生は私の人生に大きな影響を与えた。", "The teacher had a great influence on my life.",
              ["前置詞は on", "effect は「結果としての影響」、influence は「人や考え方への影響」のイメージ", "形容詞は influential(影響力のある)"]),
         ]),
    dict(intro="to のあとの形、セットで言えるかな?🗣️\n今日は「〜しがち」「〜することを求められる」の2つです。", tags="#英単語 #英文法 #英検2級",
         items=[
             (179, "tend to do", "〜しがちである、〜する傾向がある", "しがちである",
              "私は週末に夜ふかししがちだ。", "I tend to stay up late on weekends.",
              ["to のあとは動詞の原形", "名詞は tendency(傾向)", "have a tendency to do でも同じ意味"]),
             (180, "be required to do", "〜することを求められる", "することを求められる",
              "乗客はシートベルトを締めることが求められている。", "Passengers are required to wear seat belts.",
              ["require A to do(Aに〜することを求める)の受け身", "名詞は requirement(必要条件)", "TOEIC の注意書きによく出ます"]),
         ]),
    dict(intro="入試・英検でよく問われる形です📝\n今日は「AをBと言う」「〜から利益を得る」の2つ。", tags="#英単語 #大学受験 #共通テスト",
         items=[
             (181, "describe A as B", "AをBと言う、AをBだと説明する", "AをBと言う",
              "多くの人が彼を天才だと言う。", "Many people describe him as a genius.",
              ["as のあとには名詞や形容詞", "regard A as B(AをBとみなす)と同じ形", "名詞は description(説明)"]),
             (182, "benefit from A", "〜から利益を得る、〜で得をする", "から利益を得る",
              "生徒たちは新しいプログラムから恩恵を受けた。", "Students benefited from the new program.",
              ["前置詞は from", "benefit A で「Aのためになる」の形も", "形容詞は beneficial(有益な)"]),
         ]),
    dict(intro="会話でも長文でも使える表現です✨\n今日は「〜に限られる」「何があっても」の2つ。", tags="#英単語 #英会話 #英検2級",
         items=[
             (183, "be limited to A", "〜に限られている", "に限られている",
              "参加者は30人に限られている。", "The number of participants is limited to thirty.",
              ["前置詞は to", "limited edition で「限定版」", "名詞は limit(限度)・limitation(制限)"]),
             (184, "no matter what", "何があっても、たとえ何が〜でも", "何があっても",
              "何があっても、あなたの味方だよ。", "I'll support you no matter what.",
              ["no matter what happens(何が起きても)の happens が省略された形", "no matter how / where / who も同じ仲間", "whatever とほぼ同じ意味"]),
         ]),
    dict(intro="人との関わりで使える熟語です🤝\n今日は「〜に我慢強い」「〜の観点から」の2つ。", tags="#英単語 #英検2級 #大学受験",
         items=[
             (185, "be patient with A", "Aに対して我慢強い、辛抱強い", "に我慢強い",
              "その先生は生徒にとても辛抱強い。", "The teacher is very patient with her students.",
              ["前置詞は with", "名詞の patient は「患者」の意味", "反対は impatient(短気な)"]),
             (186, "in terms of A", "Aの観点から、Aの点では", "の観点から",
              "値段の点では、こちらの方がいい。", "In terms of price, this one is better.",
              ["長文で「〜の面では」と訳すとスムーズ", "term は「言葉、期間、条件」など意味が多い", "in the long term で「長い目で見れば」"]),
         ]),
    dict(intro="TOEICにも出る、使える熟語です💼\n今日は「〜に都合がつく」「〜しようと申し出る」の2つ。", tags="#英単語 #TOEIC #英語学習",
         items=[
             (187, "be available for A", "Aに都合がつく、Aに対応できる", "に都合がつく",
              "明日の打ち合わせに都合はつきますか。", "Are you available for a meeting tomorrow?",
              ["人に使うと「手が空いている」", "物に使うと「手に入る、利用できる」", "名詞は availability(空き状況)"]),
             (188, "offer to do", "〜しようと申し出る", "しようと申し出る",
              "彼は駅まで送ると申し出てくれた。", "He offered to drive me to the station.",
              ["to のあとは動詞の原形", "offer A B で「AにBを提供する」の形も", "名詞で「申し出、提案」"]),
         ]),
    dict(intro="英作文でも使える熟語です✍️\n今日は「きっと〜する」「心に留めておく」の2つ。", tags="#英作文 #英単語 #英検2級",
         items=[
             (189, "be certain to do", "きっと〜する", "きっとする",
              "彼女はきっと試験に合格するだろう。", "She is certain to pass the exam.",
              ["be sure to do とほぼ同じ意味", "be certain of A で「Aを確信している」", "副詞は certainly(確かに)"]),
             (190, "bear A in mind", "Aを心に留めておく", "を心に留めておく",
              "安全が第一だということを心に留めておいて。", "Please bear in mind that safety comes first.",
              ["keep A in mind と同じ意味", "A が長いときは bear in mind that ~ の形になる", "bear には「運ぶ、耐える」などの意味も"]),
         ]),
    # ---- 11/16〜(ターゲット1900 Section 2 の見出し語から、入試で問われる形を。例文はオリジナル)----
    dict(intro="前置詞いる?いらない?ひっかけ注意⚠️\n今日は「気づく」「言及する」の2つです。", tags="#英単語 #英語学習 #大学受験",
         items=[
             (191, "notice A doing", "Aが〜しているのに気づく", "がしているのに気づく",
              "私は男の子が泣いているのに気づいた。", "I noticed a boy crying.",
              ["notice A do(〜するのに気づく)の形もある", "名詞の notice は「通知、掲示」", "at short notice で「急な知らせで」"]),
             (192, "refer to A", "Aに言及する、Aを参照する", "に言及する",
              "その記事は新しい研究に言及している。", "The article refers to a new study.",
              ["前置詞は to", "refer to A as B で「AをBと呼ぶ」", "名詞は reference(言及、参照)"]),
         ]),
    dict(intro="to をつけたら×!入試の定番ミスです✍️\n今日は「近づく」「〜かなと思う」の2つ。", tags="#英語学習 #英検2級 #共通テスト",
         items=[
             (193, "approach A", "Aに近づく", "に近づく",
              "電車が駅に近づいた。", "The train approached the station.",
              ["approach to A は×。前置詞なしで目的語をとる", "名詞の approach は「取り組み方」", "an approach to A なら「Aへの取り組み方」でOK"]),
             (194, "wonder if ~", "〜かなと思う", "かなと思う",
              "明日は雨が降るかなと思う。", "I wonder if it will rain tomorrow.",
              ["if の代わりに why / how なども使える", "wonder at A で「Aに驚く」", "wander(歩き回る)とつづりを区別"]),
         ]),
    dict(intro="問題は solve、質問は answer📝\n今日は「解く」「ふと思いつく」の2つです。", tags="#英単語 #英文法 #大学受験",
         items=[
             (195, "solve a problem", "問題を解く、解決する", "問題を解く",
              "彼女はすぐにその問題を解いた。", "She solved the problem quickly.",
              ["「質問に答える」は answer a question(solve は×)", "名詞は solution(解決法)", "a solution to A で「Aの解決法」"]),
             (196, "It occurs to A that ~", "Aに〜という考えが浮かぶ", "に…という考えが浮かぶ",
              "鍵を忘れたことが、ふと頭に浮かんだ。", "It occurred to me that I had forgotten my key.",
              ["主語は It。人は to のあと", "occur には「起こる」の意味も", "名詞は occurrence(発生)"]),
         ]),
    dict(intro="「主張する」の使い分け、わかる?🤔\n今日は argue と claim の2つです。", tags="#英語学習 #英作文 #英検2級",
         items=[
             (197, "argue that ~", "〜だと主張する", "だと主張する",
              "彼は会議を短くすべきだと主張した。", "He argued that meetings should be shorter.",
              ["「理由を挙げて主張する」感じ", "argue for / against A で「Aに賛成/反対の意見を述べる」", "名詞は argument(論争、論拠)"]),
             (198, "claim that ~", "〜だと(根拠なく)主張する", "だと主張する",
              "彼はその宝石は自分のものだと主張している。", "He claims that the jewel is his.",
              ["「まだ証明されていないこと」を主張するときによく使う", "日本語の「クレーム(苦情)」は complaint", "claim A from B で「BにAを要求する」"]),
         ]),
    dict(intro="英作文で使える2つの表現💡\n今日は「自分の考えを述べる」「結論を出す」です。", tags="#英作文 #英単語 #大学受験",
         items=[
             (199, "express oneself", "自分の考えを述べる", "自分の考えを述べる",
              "英語で自分の考えを述べるのは難しい。", "It is hard to express myself in English.",
              ["oneself は主語に合わせて変える(myself など)", "名詞は expression(表現、表情)", "express には「急行の」の意味も"]),
             (200, "draw a conclusion", "結論を出す", "結論を出す",
              "その結果から結論を出すのはまだ早い。", "It's too early to draw a conclusion from the results.",
              ["動詞は draw(make も使える)", "draw attention to A で「Aに注意を引く」", "from A で「Aから」を加えられる"]),
         ]),
    dict(intro="A と B の位置に注意!並べかえの定番です🔁\n今日は「供給する」「〜のほうを好む」の2つ。", tags="#英単語 #英文法 #共通テスト",
         items=[
             (201, "supply A with B", "AにBを供給する", "AにBを供給する",
              "その農場は町に野菜を供給している。", "The farm supplies the town with vegetables.",
              ["supply B to A と言いかえられる", "名詞の supply は「供給」。反対は demand(需要)", "in short supply で「不足して」"]),
             (202, "prefer A to B", "BよりAを好む", "BよりAを好む",
              "私はコーヒーより紅茶のほうが好きだ。", "I prefer tea to coffee.",
              ["比べる相手は than ではなく to", "prefer to do で「〜するほうを好む」", "名詞は preference(好み)"]),
         ]),
    dict(intro="about や to をつけていない?⚠️\n今日は「〜について話す」「連絡を取る」の2つです。", tags="#英語学習 #英検2級 #大学受験",
         items=[
             (203, "mention A", "Aについて話す、触れる", "について話す",
              "彼は新しい計画について話した。", "He mentioned the new plan.",
              ["mention about A は×。前置詞なしで目的語をとる", "not to mention A で「Aは言うまでもなく」", "Don't mention it. で「どういたしまして」"]),
             (204, "contact A", "Aに連絡を取る", "に連絡を取る",
              "質問があれば私に連絡してください。", "Please contact me if you have any questions.",
              ["contact to A は×", "名詞では contact with A(Aとの接触)", "a contact number で「連絡先の電話番号」"]),
         ]),
    dict(intro="前置詞までセットで覚えよう✍️\n今日は「申し込む」「探す」の2つです。", tags="#英単語 #英語学習 #大学受験",
         items=[
             (205, "apply for A", "Aに申し込む", "に申し込む",
              "彼女はその仕事に申し込んだ。", "She applied for the job.",
              ["apply A to B なら「AをBに適用する」", "名詞は application(申し込み)、applicant(応募者)", "appliance は「(家庭用の)電気器具」"]),
             (206, "search for A", "Aを探す", "を探す",
              "私たちはなくした財布を探した。", "We searched for the lost wallet.",
              ["search A for B は「Bを求めてA(場所)を捜す」", "search the room なら「部屋の中を捜す」", "in search of A で「Aを探して」"]),
         ]),
    dict(intro="to と from、どっちを使う?🧩\n今日は「つなぐ」「苦しむ」の2つです。", tags="#英単語 #英文法 #英検2級",
         items=[
             (207, "connect A to B", "AをBにつなぐ", "AをBにつなぐ",
              "パソコンをプリンターにつないで。", "Please connect the computer to the printer.",
              ["to の代わりに with も使える", "名詞は connection(関連、接続)", "in connection with A で「Aに関連して」"]),
             (208, "suffer from A", "A(病気など)で苦しむ", "で苦しむ",
              "多くの人が花粉症に苦しんでいる。", "Many people suffer from hay fever.",
              ["前置詞は from", "be suffering from A で「(今)Aにかかっている」", "名詞は suffering(苦しみ)"]),
         ]),
    dict(intro="長文でよく出る2つの表現📚\n今日は「利用する」「影響を与える」です。", tags="#英語学習 #共通テスト #大学受験",
         items=[
             (209, "take advantage of A", "Aを利用する", "を利用する",
              "このセールを利用しよう。", "Let's take advantage of this sale.",
              ["「(人)につけこむ」という悪い意味にもなる", "advantage は「利点」。反対は disadvantage", "形容詞は advantageous(有利な)"]),
             (210, "have an impact on A", "Aに影響を与える", "に影響を与える",
              "スマホは私たちの生活に大きな影響を与えた。", "Smartphones have had a big impact on our lives.",
              ["前置詞は on", "have an effect on A とほぼ同じ意味", "impact には「衝突、衝撃」の意味も"]),
         ]),
    {'intro': '提案と性質を表す2つの形📝\n今日は「〜するよう提案する」「〜を受けやすい」です。', 'tags': '#大学受験 #英文法 #英単語', 'items': [(211, 'suggest that S (should) do', 'Sが〜するよう提案する', 'と提案する', '先生は彼が毎日音読するよう提案した。', 'The teacher suggested that he read aloud every day.', ['that節の動詞は原形(または should + 原形)', '× suggest him to do とは言わない', '名詞は suggestion(提案)']), (212, 'be subject to A', 'Aを受けやすい、Aの対象となる', 'を受けやすい', '予定は変更されることがあります。', 'The schedule is subject to change.', ['to の後ろは名詞', 'subject to change は掲示やメールの定番', 'subject には「主題、科目」の意味も'])]},
    {'intro': 'こだわり・原産を表す前置詞🌿\n今日は「〜にこだわる」「〜原産の」です。', 'tags': '#英検2級 #英単語 #前置詞', 'items': [(213, 'be particular about A', 'Aにこだわる、うるさい', 'にこだわる', '父はコーヒーにこだわりがある。', 'My father is particular about his coffee.', ['前置詞は about', 'in particular は「特に」', 'picky(好みがうるさい)に近い']), (214, 'be native to A', 'Aが原産である', '原産である', 'この花は南アメリカ原産だ。', 'This flower is native to South America.', ['前置詞は to', 'native speaker の native と同じ語', 'a native of A で「A出身の人」'])]},
    {'intro': '夢と需要、長文でよく出る2つ💭\n今日は「夢をかなえる」「〜の需要」です。', 'tags': '#共通テスト #大学受験 #英語長文', 'items': [(215, "realize one's dream", '夢を実現する', '夢をかなえる', '彼女はついに歌手になる夢をかなえた。', 'She finally realized her dream of becoming a singer.', ['realize には「気づく」と「実現する」の意味', 'dream of doing で「〜する夢」', '名詞は realization']), (216, 'demand for A', 'Aの需要', 'の需要', '電気自動車の需要が高まっている。', 'Demand for electric cars is growing.', ['前置詞は for', '反対は supply(供給)', '動詞 demand は「強く求める」'])]},
    {'intro': '説明するときに使える2つ🗒️\n今日は「詳しく」「例えば」です。', 'tags': '#英作文 #英検準2級 #英語学習', 'items': [(217, 'in detail', '詳しく', '詳しく', 'その計画を詳しく説明してください。', 'Please explain the plan in detail.', ['detail の前に冠詞はつけない', 'in more detail で「もっと詳しく」', '形容詞は detailed(詳しい)']), (218, 'for instance', '例えば', '例えば', '例えば、毎朝10分だけ英語を聞いてみよう。', 'For instance, try listening to English for just ten minutes every morning.', ['for example と同じ意味', '英作文で例を挙げるときに便利', 'instance は「例、場合」'])]},
    {'intro': '「気づく」と「使える」の2つ🔑\n今日は「〜に気づいている」「〜を利用できる」です。', 'tags': '#英検2級 #英単語 #大学受験', 'items': [(219, 'be aware of A', 'Aに気づいている、Aを知っている', 'に気づいている', '彼はその危険に気づいていなかった。', 'He was not aware of the danger.', ['前置詞は of', 'be aware that SV の形もある', '名詞は awareness(意識)']), (220, 'have access to A', 'Aを利用できる、Aに近づける', 'を利用できる', '生徒は図書館のパソコンを使うことができる。', 'Students have access to the library computers.', ['access は名詞なら to が必要', '動詞なら access A(前置詞なし)', '形容詞は accessible(利用しやすい)'])]},
    {'intro': '価値と見方を表す2つ⚖️\n今日は「〜する価値がある」「AをBとして扱う」です。', 'tags': '#英文法 #大学受験 #英単語', 'items': [(221, 'be worth doing', '〜する価値がある', 'する価値がある', 'この映画は見る価値がある。', 'This movie is worth watching.', ['worth の後ろは動名詞', '主語が doing の目的語になる(watch this movie)', 'worthwhile もほぼ同じ意味']), (222, 'treat A as B', 'AをBとして扱う', 'として扱う', '彼女は私を家族のように扱ってくれた。', 'She treated me as one of her family.', ['as の後ろは名詞・形容詞', 'treat には「おごる」の意味も', '名詞 treatment は「扱い、治療」'])]},
    {'intro': '考え方と予定、どちらも入試頻出🤔\n今日は「AをBとみなす」「〜することになっている」です。', 'tags': '#英検2級 #英文法 #共通テスト', 'items': [(223, 'view A as B', 'AをBとみなす', 'とみなす', '多くの人が失敗を学ぶ機会とみなしている。', 'Many people view failure as a chance to learn.', ['regard A as B / see A as B と同じ形', 'as を忘れやすい', 'view は名詞で「見方、景色」']), (224, 'be supposed to do', '〜することになっている', 'ことになっている', '私たちは駅で会うことになっている。', 'We are supposed to meet at the station.', ['予定・決まりを表す', '否定 be not supposed to do で「〜してはいけない」', 'suppose の受け身の形'])]},
    {'intro': '理科とチャンスの表現🔬\n今日は「実験をする」「〜する機会がある」です。', 'tags': '#英単語 #大学受験 #英検準2級', 'items': [(225, 'perform an experiment', '実験をする', '実験をする', '生徒たちは水を使って実験をした。', 'The students performed an experiment with water.', ['do / conduct an experiment も同じ意味', 'experiment は動詞でも使う', '形容詞は experimental(実験的な)']), (226, 'have an opportunity to do', '〜する機会がある', '機会がある', '海外で働く機会があった。', 'I had an opportunity to work abroad.', ['to do のほか of doing の形も', 'chance よりかたい言い方', 'take the opportunity to do で「機会を利用して〜する」'])]},
    {'intro': '幅広さと理解を表す2つ🧩\n今日は「幅広い〜」「〜を理解する」です。', 'tags': '#英会話 #英検2級 #英語学習', 'items': [(227, 'a wide range of A', '幅広いA', '幅広い', 'その店では幅広い商品を扱っている。', 'The store sells a wide range of products.', ['A は複数形の名詞', 'range は「範囲」', 'a variety of A とほぼ同じ']), (228, 'figure out A', 'Aを理解する、解決する', 'を理解する', 'この機械の使い方がわからない。', "I can't figure out how to use this machine.", ['how to do / why SV などがよく続く', 'understand より口語的', 'figure は名詞で「数字、姿」'])]},
    {'intro': '決意と生き残りの2つ💪\n今日は「〜しようと決心している」「〜を生き延びる」です。', 'tags': '#大学受験 #英単語 #英文法', 'items': [(229, 'be determined to do', '〜しようと固く決心している', '決心している', '彼は試験に合格しようと固く決心している。', 'He is determined to pass the exam.', ['determine to do より強い決意', '名詞は determination(決意)', 'determine は「決める、決定する」']), (230, 'survive A', 'Aを生き延びる、Aより長生きする', 'を生き延びる', 'その木は大きな台風を生き延びた。', 'The tree survived the big typhoon.', ['前置詞はいらない(× survive from)', '名詞は survival(生存)', 'survivor は「生存者」'])]},
]

REELS += [
    dict(intro='くつろぎと道具の2つ📱\n今日は「くつろいだ気分になる」「電子機器」です。', tags='#英検2級 #英単語 #共通テスト',
         items=[
             (303, 'feel relaxed', 'くつろいだ気分になる', 'くつろいだ気分になる', 'お風呂に入ると、くつろいだ気分になる。', 'I feel relaxed after a hot bath.',
              ['relaxed は人の気分、relaxing は「くつろがせる」もの(-ed と -ing の区別がよく出る)', '動詞 relax は「くつろぐ」', 'a relaxing holiday で「のんびりした休日」']),
             (304, 'an electronic device', '電子機器', '電子機器', '試験中は、電子機器の電源を切ってください。', 'Please turn off all electronic devices during the test.',
              ['device は数えられる名詞(devices)', 'a mobile device で「携帯端末」', '動詞 devise(考え出す)とつづりが違う']),
         ]),
    dict(intro='長文で効く2つ🧠\n今日は「概念をつかむ」「この文脈では」です。', tags='#大学受験 #英語長文 #英単語',
         items=[
             (305, 'grasp the concept', '概念をつかむ、理解する', '概念をつかむ', '例を見ると、その概念をつかみやすい。', 'Examples help you grasp the concept.',
              ['grasp は「しっかりつかむ」→「理解する」', 'concept は「考え方、概念」', 'the concept of A で「Aという考え方」']),
             (306, 'in this context', 'この文脈では', 'この文脈では', 'この文脈では、その語は「冷たい」という意味だ。', 'In this context, the word means "unfriendly."',
              ['context は「文脈、状況」', '長文の語彙問題は文脈で意味を決める', 'out of context で「文脈を無視して」']),
         ]),
    dict(intro='長文でよく見る2つ📊\n今日は「都市部で」「Aが〜するのは珍しい」です。', tags='#共通テスト #英語長文 #大学受験',
         items=[
             (307, 'in urban areas', '都市部で', '都市部で', '都市部では、家賃が高い。', 'Rent is high in urban areas.',
              ['反対は in rural areas(農村部で)', 'urban は名詞の前で使う', '名詞 urbanization は「都市化」']),
             (308, 'It is rare for A to do', 'Aが〜するのは珍しい', 'Aがするのは珍しい', '彼が遅刻するのは珍しい。', 'It is rare for him to be late.',
              ['for A は to do の主語', '反対は It is common for A to do', '副詞 rarely は「めったに〜ない」']),
         ]),
    dict(intro='人前に立つ2つ🎤\n今日は「大勢の観客」「技術を身につける」です。', tags='#英検2級 #英単語 #英作文',
         items=[
             (309, 'a large audience', '大勢の観客', '大勢の観客', 'その歌手は、大勢の観客の前で歌った。', 'The singer sang in front of a large audience.',
              ['many audience とは言わない(large / small を使う)', 'audience は観客全体のまとまり', 'speaker と audience はセットで出る']),
             (310, 'master the technique', '技術を身につける', '技術を身につける', 'その技術を身につけるには、何年もかかる。', 'It takes years to master the technique.',
              ['master は動詞で「習得する」', 'technique は「やり方、技術」', 'technology(科学技術)との区別がよく問われる']),
         ]),
    dict(intro='流行と時間の2つ👗\n今日は「流行に乗る」「その前日」です。', tags='#英検2級 #英熟語 #大学受験',
         items=[
             (311, 'follow the trend', '流行に乗る', '流行に乗る', '彼女は、いつも流行に乗っている。', 'She always follows the latest trends.',
              ['the latest trend で「最新の流行」', 'set a trend で「流行を作る」', 'グラフの「傾向」の意味でもよく出る']),
             (312, 'the previous day', 'その前日', 'その前日', '私は、その前日に荷造りをすませていた。', 'I had packed my bags the previous day.',
              ['the day before とほぼ同じ', 'previous は「前の」', '話した時から見た「昨日」は yesterday']),
         ]),
    dict(intro='受け継ぐ・効率の2つ🏯\n今日は「先祖から受け継がれる」「効率のよいやり方」です。', tags='#大学受験 #英単語 #共通テスト',
         items=[
             (313, 'be handed down from our ancestors', '先祖から受け継がれる', '先祖から受け継がれる', 'この祭りは、先祖から受け継がれてきた。', 'This festival has been handed down from our ancestors.',
              ['ancestor は「先祖」、反対は descendant(子孫)', 'hand down は「伝える」', 'pass down もほぼ同じ']),
             (314, 'an efficient way to do', '〜する効率のよいやり方', '効率のよいやり方', '単語を覚える効率のよいやり方を教えて。', 'Tell me an efficient way to learn new words.',
              ['名詞 efficiency は「効率」', 'effective は「効果のある」(区別がよく出る)', 'energy-efficient で「省エネの」']),
         ]),
    dict(intro='からだと量の2つ🩹\n今日は「痛がって」「膨大な量の」です。', tags='#英検2級 #英熟語 #高校英語',
         items=[
             (315, 'be in pain', '痛がっている、苦しんでいる', '痛がっている', 'その犬は、足を痛がっている。', 'The dog is in pain because of its leg.',
              ['pain は「痛み」', 'painful は「痛い」', 'take pains で「苦労する」(複数形に注意)']),
             (316, 'a vast amount of A', '膨大な量のA', '膨大な量の', 'AIは、膨大な量のデータから学ぶ。', 'AI learns from a vast amount of data.',
              ['amount は数えられない名詞に使う', '数えられる名詞なら a vast number of', 'vast は「広大な、膨大な」']),
         ]),
]
REELS += [
    {'intro': '場面にふさわしいか、どこでするか🎤\n今日は「〜にふさわしい」「人前で」です。', 'tags': '#英検2級 #英単語 #大学受験', 'items': [(231, 'be appropriate for A', 'Aにふさわしい、適切な', 'にふさわしい', 'この服は面接にふさわしくない。', 'These clothes are not appropriate for an interview.', ['前置詞は for(to も可)', '反対は inappropriate', 'suitable とほぼ同じ意味']), (232, 'in public', '人前で、公然と', '人前で', '彼は人前で話すのが苦手だ。', 'He is not good at speaking in public.', ['public の前に冠詞はつけない', '反対は in private(内密に)', 'the public は「一般の人々」'])]},
    {'intro': '比べるときに使う2つ⚖️\n今日は「〜とは対照的に」「〜に等しい」です。', 'tags': '#英検2級 #英文法 #共通テスト', 'items': [(233, 'in contrast to A', 'Aとは対照的に', 'とは対照的に', '兄とは対照的に、弟はとても静かだ。', 'In contrast to his older brother, he is very quiet.', ['with も使える(in contrast with A)', '文と文をつなぐ in contrast(対照的に)も頻出', '名詞 contrast は第1音節を強く読む']), (234, 'be equal to A', 'Aに等しい、Aに匹敵する', 'に等しい', '1キロは1000メートルに等しい。', 'One kilometer is equal to 1,000 meters.', ['前置詞は to', '「(仕事などに)対応できる」の意味も', '名詞は equality(平等)'])]},
    {'intro': 'くせと必要なものの2つ⏰\n今日は「〜する癖がある」「〜に不可欠な」です。', 'tags': '#大学受験 #英単語 #英作文', 'items': [(235, 'have a habit of doing', '〜する癖がある', '癖がある', '彼は爪をかむ癖がある。', 'He has a habit of biting his nails.', ['of の後ろは動名詞', '個人の習慣は habit、社会の慣習は custom', 'break a habit で「癖をやめる」']), (236, 'be essential to A', 'Aに不可欠な', 'に不可欠な', '睡眠は健康に不可欠だ。', 'Sleep is essential to good health.', ['for も使う', 'necessary より強い', 'It is essential that S (should) do の形も'])]},
    {'intro': '前に進む・記録する2つ📈\n今日は「進歩する」「〜の記録をつける」です。', 'tags': '#英検2級 #英単語 #英語学習', 'items': [(237, 'make progress', '進歩する', '進歩する', '彼の英語はかなり進歩した。', 'His English has made great progress.', ['progress は数えられない名詞(× a progress)', 'make great / good progress の形', '動詞 progress は発音が変わる']), (238, 'keep track of A', 'Aの記録をつける、把握する', 'を把握する', 'アプリで毎日の出費を記録している。', 'I keep track of my daily spending with an app.', ['反対は lose track of A(見失う)', 'track は「跡、足跡」', '時間を把握する keep track of time'])]},
    {'intro': '詳しい・独立している2つ🧭\n今日は「〜に詳しい」「〜から独立している」です。', 'tags': '#英検2級 #英文法 #大学受験', 'items': [(239, 'be familiar with A', 'Aに詳しい、よく知っている', 'に詳しい', '彼はこの町の歴史に詳しい。', 'He is familiar with the history of this town.', ['人が主語なら with', '物が主語なら be familiar to 人', '入試の前置詞問題で頻出']), (240, 'be independent of A', 'Aから独立している', 'から独立している', '彼女は20歳で親から独立した。', 'She became independent of her parents at twenty.', ['前置詞は of(from も使う)', '反対は be dependent on A', '名詞は independence'])]},
    {'intro': '満足と出席の2つ🎓\n今日は「〜に満足している」「〜に出席する」です。', 'tags': '#英単語 #共通テスト #英検準2級', 'items': [(241, 'be satisfied with A', 'Aに満足している', 'に満足している', '私はその結果に満足している。', 'I am satisfied with the result.', ['前置詞は with', '名詞は satisfaction', 'be content with A もほぼ同じ']), (242, 'attend A', 'Aに出席する', 'に出席する', '全員がその会議に出席した。', 'Everyone attended the meeting.', ['前置詞はいらない(× attend to the meeting)', 'attend to A は「Aに対処する」', '名詞 attendance は「出席」'])]},
    {'intro': '成功と交換の2つ🔁\n今日は「〜に成功する」「AをBと取り替える」です。', 'tags': '#大学受験 #英単語 #英検2級', 'items': [(243, 'succeed in doing', '〜することに成功する', 'に成功する', '彼らはついに山頂に着くことに成功した。', 'They finally succeeded in reaching the top of the mountain.', ['in の後ろは動名詞', 'succeed to A は「Aを継ぐ」', '名詞は success、形容詞は successful']), (244, 'replace A with B', 'AをBと取り替える', 'と取り替える', '古い電球を新しいものと取り替えた。', 'I replaced the old bulb with a new one.', ['with を忘れやすい', 'B replaces A(BがAに取って代わる)の形も', '名詞は replacement'])]},
]
REELS += [
    {'intro': 'やりとげる・挑戦する2つ💪\n今日は「なんとか〜する」「〜しようと試みる」です。', 'tags': '#英検2級 #英単語 #大学受験', 'items': [(245, 'manage to do', 'なんとか〜する', 'なんとかやりとげる', '彼はなんとか終電に間に合った。', 'He managed to catch the last train.', ['「うまくいった」ことまで表す', 'try to do は「やってみる」だけ', 'manage は「管理する」の意味も']), (246, 'make an attempt to do', '〜しようと試みる', 'しようと試みる', '彼女は記録を破ろうと試みた。', 'She made an attempt to break the record.', ['attempt to do だけでも同じ意味', '名詞 attempt は数えられる(an attempt)', '「試みたが失敗した」場面でよく使う'])]},
    {'intro': '頭の中で結びつける2つ🔗\n今日は「AでBを連想する」「AをBだと特定する」です。', 'tags': '#共通テスト #英単語 #英検2級', 'items': [(247, 'associate A with B', 'AでBを連想する、AをBと結びつける', 'を連想する', '私はこの歌を聞くと夏を思い出す。', 'I associate this song with summer.', ['前置詞は with', 'be associated with A で「Aと関係がある」', '名詞 association は「協会、つながり」']), (248, 'identify A as B', 'AをBだと特定する', 'だと特定する', '警察はその男を犯人だと特定した。', 'The police identified the man as the thief.', ['as の後ろは名詞・形容詞', '名詞は identification(身分証明)', 'identity は「正体、自分らしさ」'])]},
    {'intro': '働く・頼る2つ💼\n今日は「生計を立てる」「〜に助言を求める」です。', 'tags': '#英検準2級 #英単語 #英作文', 'items': [(249, 'earn a living', '生計を立てる', '生計を立てる', '彼は絵を描いて生計を立てている。', 'He earns a living by painting.', ['by doing で「〜して」', 'make a living も同じ意味', 'earn は「(働いて)得る」']), (250, 'seek advice from A', 'Aに助言を求める', 'に助言を求める', '彼女は先生に助言を求めた。', 'She sought advice from her teacher.', ['活用は seek-sought-sought', 'advice は数えられない(× an advice)', 'ask A for advice とほぼ同じ'])]},
    {'intro': '立ち止まる・なじむ2つ🌱\n今日は「〜をよく考える」「〜に慣れる」です。', 'tags': '#大学受験 #英単語 #英検2級', 'items': [(251, 'reflect on A', 'Aをよく考える、振り返る', 'をよく考える', '寝る前に一日を振り返る。', 'I reflect on my day before going to bed.', ['on を忘れない', 'reflect A は「Aを反射する、反映する」', '名詞は reflection']), (252, 'adapt to A', 'Aに順応する、慣れる', 'に順応する', '新しい学校にすぐ慣れた。', 'I quickly adapted to my new school.', ['adopt(採用する)と区別', 'adapt oneself to A の形も', '名詞は adaptation'])]},
    {'intro': '返す・取り替える2つ🔄\n今日は「〜に返答する」「AをBと交換する」です。', 'tags': '#英検2級 #英文法 #共通テスト', 'items': [(253, 'respond to A', 'Aに返答する、反応する', 'に返答する', '彼はまだ私のメールに返事をしていない。', "He hasn't responded to my e-mail yet.", ['前置詞は to', 'answer は to がいらない', '名詞は response']), (254, 'exchange A for B', 'AをBと交換する', 'と交換する', 'このシャツを大きいサイズと交換したい。', "I'd like to exchange this shirt for a larger size.", ['前置詞は for', 'replace A with B と前置詞が違う', 'in exchange for A で「Aと引きかえに」'])]},
    {'intro': '人の目にふれる2つ👀\n今日は「注目を集める」「展示されて」です。', 'tags': '#英検準2級 #英単語 #英会話', 'items': [(255, 'attract attention', '注目を集める', '注目を集める', '彼女の赤いドレスは注目を集めた。', 'Her red dress attracted attention.', ['attract A で「Aを引きつける」', '形容詞 attractive は「魅力的な」', 'pay attention to A は「Aに注意を払う」']), (256, 'on display', '展示されて、陳列されて', '展示されて', '古い写真がロビーに展示されている。', 'Old photos are on display in the lobby.', ['display は「展示する」の動詞にも', 'on show とほぼ同じ', 'on sale(販売中)と同じ on の使い方'])]},
    {'intro': '取りのぞく・お金がかからない2つ🧹\n今日は「AをBから取り除く」「無料で」です。', 'tags': '#大学受験 #英単語 #TOEIC', 'items': [(257, 'remove A from B', 'AをBから取り除く', 'を取り除く', '靴の泥を落としてください。', 'Please remove the mud from your shoes.', ['前置詞は from', 'take off より改まった言い方', '名詞は removal']), (258, 'free of charge', '無料で', '無料で', 'このアプリは無料で使える。', 'You can use this app free of charge.', ['for free とほぼ同じ', 'charge は「料金」', 'be in charge of A は「Aを担当している」'])]},
]
ITEMS = [it for r in REELS for it in r["items"]]


def frame(item, stage):
    """stage: word / mean / ja / en"""
    no, word, mean, _, ja, en = item[:6]
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((102, 176), str(no), font=NUM, fill=INK, anchor="ls")
    qb.spaced(d, (100, 449), "英単語（初級）", TITLE, INK, 0)
    if stage in ("word", "mean"):
        lines = qb.wrap(d, word, EN, 580)  # 右に余白を残して、それでも長い表現は2行に
        for i, line in enumerate(lines):
            d.text((103, 620 + i * 70), line, font=EN, fill=INK, anchor="ls")
        if stage == "mean":
            qb.spaced(d, (104, 785 + (len(lines) - 1) * 70), mean, MEAN, INK, 1)
        return im
    for i, line in enumerate(qb.wrap_ja(d, ja, JA, 545, 1)):
        qb.spaced(d, (101, 861 + i * 60), line, JA, INK, 1)
    if stage == "en":
        lines = qb.wrap(d, en, EN, 475)
        top = 658 - (len(lines) - 1) * 35
        for i, line in enumerate(lines):
            d.text((103, top + i * 70), line, font=EN, fill=INK, anchor="ls")
    return im


def build(items, out):
    qb.LEVEL.update(LEVEL)
    voice, cuts = [np.zeros(int(SR * LEAD), np.float32)], []  # cuts: (秒, item, stage)
    t, last_end = LEAD, 0.0
    for k, item in enumerate(items):
        _, word, _, said, ja, en = item[:6]
        parts = [(qb.tts(EN_VOICE, word, EN_SPEED), WORD_MEAN, "word"),
                 (qb.tts(JA_VOICE, said, JA_SPEED), MEAN_JA, "mean"),
                 (qb.tts(JA_VOICE, ja, JA_SPEED), JA_EN, "ja"),
                 (qb.tts(EN_VOICE, en, EN_SPEED), EN_EN, "en"),
                 (qb.tts(EN2_VOICE, en, EN2_SPEED), TAIL if k == len(items) - 1 else EN_NEXT, None)]
        for clip, gap, stage in parts:
            if stage == "word":
                cuts.append((0.0 if k == 0 else last_end + NEXT_AFTER, item, stage))
            elif stage:
                cuts.append((t - (EN_EARLY if stage == "en" else SHOW_EARLY), item, stage))
            voice += [clip, np.zeros(int(SR * gap), np.float32)]
            t += len(clip) / SR
            if stage is None:
                last_end = t
            t += gap
    audio = np.concatenate(voice)
    total = len(audio) / SR
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        sf.write(wav.name, audio, SR)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-i", wav.name, "-t", f"{total:.3f}",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-c:a", "aac", "-b:a", "192k",
                              "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        frames = {}
        for n in range(int(round(total * FPS))):
            cur = max((c for c in cuts if c[0] <= n / FPS), key=lambda c: c[0])
            key = (cur[1][0], cur[2])
            if key not in frames:
                frames = {key: frame(cur[1], cur[2]).tobytes()}
            p.stdin.write(frames[key])
        p.stdin.close()
        p.wait()
    print(f"✓ {out.relative_to(ROOT)}({total:.2f}秒)")
    for c in cuts:
        print(f"  {c[0]:6.2f}  {c[1][0]} {c[2]}")


def caption_text(items, intro, tags):
    """説明欄。黒と同じ形(【番号】表現:意味 → 英文 → 訳 → 💡 豆知識)。空行には全角スペース。紹介文とハッシュタグは毎回書き下ろす。"""
    sp = "　　"
    out = [intro, sp, "--------------------------------------"]
    for no, word, mean, _, ja, en, tips in items:
        out += [f"【{no}】{word}:{mean}", en, ja, sp, "💡 豆知識", *[f"・{t}" for t in tips], "--------------------------------------"]
    return "\n".join(out + [sp, "保存して、あとで復習してね📌", sp, tags])


REELS += [
    {'intro': '証拠と中身の2つ🔍\n今日は「証拠を示す」「Aに含まれている」です。', 'tags': '#英検2級 #英単語 #共通テスト', 'items': [(259, 'provide evidence', '証拠を示す', '証拠を示す', '彼は自分の考えを支える証拠を示した。', 'He provided evidence to support his idea.', ['evidence は数えられない(an はつけない)', 'evidence for A で「Aの証拠」', 'provide A with B の形も大切']), (260, 'be included in A', 'Aに含まれている', 'に含まれている', '朝食は料金に含まれている。', 'Breakfast is included in the price.', ['前置詞は in', '前置詞 including A は「Aを含めて」', 'exclude は反対の「除く」'])]},
]

REELS += [
    {'intro': 'つながる・調べる2つ📋\n今日は「Aと連絡を取り続ける」「調査を行う」です。', 'tags': '#大学受験 #英単語 #英検2級', 'items': [(261, 'maintain contact with A', 'Aと連絡を取り続ける', '連絡を取り続けている', '私は今も先生と連絡を取り続けている。', 'I still maintain contact with my teacher.', ['keep in touch with A とほぼ同じ', 'maintain は「(状態を)保つ」', '名詞 maintenance は「維持・整備」']), (262, 'carry out a survey', '調査を行う', '調査を行った', '私たちは学生に調査を行った。', 'We carried out a survey of students.', ['conduct a survey とも言う', 'survey of A で「Aの調査」', 'carry out は「実行する」(plan・experiment にも)'])]},
    {'intro': '片づけと出世の2つ📈\n今日は「Aを整理する」「AをBに昇進させる」です。', 'tags': '#英検2級 #英単語 #TOEIC', 'items': [(263, 'sort out A', 'Aを整理する、解決する', '整理した', '週末に古い服を整理した。', 'I sorted out my old clothes on the weekend.', ['問題を「解決する」の意味でも出る', 'sort は名詞で「種類」(a sort of A)', 'sort A into B で「AをBに分ける」']), (264, 'promote A to B', 'AをBに昇進させる', 'に昇進した', '彼女はマネージャーに昇進した。', 'She was promoted to manager.', ['受け身 be promoted to A が多い', '「促進する・宣伝する」の意味も大切', '名詞 promotion は「昇進・販売促進」'])]},
    {'intro': 'グラフ問題の2つ📉\n今日は「〜と推定されている」「減少している」です。', 'tags': '#共通テスト #英単語 #大学受験', 'items': [(265, 'It is estimated that SV', '〜と推定されている', 'と推定されている', '3万人が参加したと推定されている。', 'It is estimated that 30,000 people took part.', ['長文でよく出る形', 'estimate A at B で「AをBと見積もる」', '名詞 estimate は「見積もり」']), (266, 'be on the decrease', '減少している', '減少している', '町の人口は減少している。', "The town's population is on the decrease.", ['反対は be on the increase', 'a decrease in A で「Aの減少」', '動詞はアクセントが後ろ(de-CREASE)'])]},
    {'intro': '無視と勝ち負けの2つ⚠️\n今日は「警告を無視する」「Aにはかなわない」です。', 'tags': '#英検2級 #英熟語 #大学受験', 'items': [(267, 'ignore the warning', '警告を無視する', '警告を無視して', '彼は警告を無視して海で泳いだ。', 'He ignored the warning and swam in the sea.', ['ignore は他動詞(前置詞はいらない)', '名詞 ignorance は「無知」(意味がずれる)', 'pay no attention to A とほぼ同じ']), (268, 'be no match for A', 'Aにはかなわない', 'にはかなわない', '私の英語は彼女の英語にはかなわない。', 'My English is no match for hers.', ['match は名詞で「好敵手・試合」', 'be a good match for A は「Aにぴったり」', "can't compete with A とほぼ同じ"])]},
    {'intro': '言葉と秘密の2つ🙊\n今日は「AをBと定義する」「AをBから隠す」です。', 'tags': '#英検2級 #英単語 #高校英語', 'items': [(269, 'define A as B', 'AをBと定義する', 'と定義している', '辞書は友人を、よく知っている人と定義している。', 'The dictionary defines a friend as someone you know well.', ['as の後ろは名詞・形容詞', '名詞 definition は「定義」', '形容詞 definite は「はっきりした」']), (270, 'hide A from B', 'AをBから隠す', '隠した', '私は箱を弟から隠した。', 'I hid the box from my brother.', ['hide – hid – hidden と変化', 'from の後ろは「見せたくない相手」', 'hide-and-seek は「かくれんぼ」'])]},
    {'intro': '確信と思いこみの2つ🤔\n今日は「〜なのは間違いない」「〜だと思いこむ」です。', 'tags': '#大学受験 #英語長文 #英単語', 'items': [(271, 'There is no doubt that SV', '〜なのは間違いない', 'のは間違いない', '彼が来るのは間違いない。', 'There is no doubt that he will come.', ['doubt の b は読まない', 'no doubt だけで「きっと」(副詞)にも', 'doubt that SV は「〜ではないと思う」']), (272, 'assume that SV', '(当然)〜だと思いこむ', 'と思いこんでいた', '私は店が開いているものと思いこんでいた。', 'I assumed that the shop would be open.', ['「仮定する」の意味でも出る', '名詞 assumption は「想定・思いこみ」', '責任を「引き受ける」の意味も(assume responsibility)'])]},
    {'intro': '心の内と外の2つ🫧\n今日は「〜したい願望を持つ」「表面上は」です。', 'tags': '#英検2級 #英熟語 #共通テスト', 'items': [(273, 'have a desire to do', '〜したいという願望を持つ', '願望を持っている', '彼は海外で働きたいという願望を持っている。', 'He has a desire to work abroad.', ['a desire for A で「Aへの願望」', '動詞としても使う(desire to do)', 'wish より強い気持ち']), (274, 'on the surface', '表面上は、見かけは', '表面上は', '表面上は、彼は落ち着いて見えた。', 'On the surface, he looked calm.', ['「本当は違う」という流れで出る', '後ろに but・in fact が続きやすい', 'surface は「表面」(サーフィス)'])]},
]

REELS += [
    {'intro': '仲間と満足の2つ😊\n今日は「私の同僚(の1人)」「Aで満足している」です。', 'tags': '#英検2級 #英熟語 #大学受験', 'items': [(275, 'a colleague of mine', '私の同僚(の1人)', '私の同僚', '私の同僚が、そのレストランをすすめてくれた。', 'A colleague of mine recommended the restaurant.', ['my colleague だと「(特定の)私の同僚」、a colleague of mine は「同僚の1人」', 'a friend of mine と同じ形', 'co-worker とほぼ同じ意味']), (276, 'be content with A', 'Aで満足している、Aに甘んじる', 'で満足している', '彼は小さな部屋で満足している。', 'He is content with a small room.', ['この content は形容詞(アクセントは後ろ)', '名詞 content(中身)はアクセントが前', 'be satisfied with より「これで十分」の感じ'])]},
    {'intro': '苦労と選択の2つ🚶\n今日は「苦労して〜する」「〜するしかない」です。', 'tags': '#大学受験 #英熟語 #共通テスト', 'items': [(277, 'take pains to do', '苦労して〜する、骨を折る', '苦労して', '先生は苦労して、私たちに分かりやすく説明してくれた。', 'The teacher took pains to explain it clearly to us.', ['pains(複数)で「骨折り・苦労」', 'pain(単数)は「痛み」', 'take the trouble to do とほぼ同じ']), (278, 'have no option but to do', '〜するしかない', '歩いて帰るしかなかった', '電車が止まり、歩いて帰るしかなかった。', 'The trains stopped, so I had no option but to walk home.', ['have no choice but to do とほぼ同じ', 'but のあとは to do', 'option は「選択肢」(形容詞 optional=任意の)'])]},
    {'intro': '罪と対立の2つ⚖️\n今日は「罪を犯す」「Aと対立する」です。', 'tags': '#英検2級 #英単語 #高校英語', 'items': [(279, 'commit a crime', '罪を犯す', '罪を犯した', 'その男は罪を犯したことを認めた。', 'The man admitted that he had committed a crime.', ['commit は「(悪いことを)犯す」', 'commit an error(誤りを犯す)も同じ使い方', 'be committed to A は「Aに打ちこむ」(別の意味)']), (280, 'come into conflict with A', 'Aと対立する', 'と対立した', '彼は上司と対立した。', 'He came into conflict with his boss.', ['名詞 conflict は「対立」(アクセントが前)', '動詞 conflict with A は「Aと矛盾する」', 'a conflict of interest で「利益相反」'])]},
    {'intro': '道と生き物の2つ🐦\n今日は「ひどい渋滞」「Aをえさにする」です。', 'tags': '#英検2級 #英熟語 #共通テスト', 'items': [(281, 'heavy traffic', 'ひどい交通渋滞', 'ひどい渋滞', 'ひどい渋滞で会議に遅れた。', 'I was late for the meeting because of heavy traffic.', ['「多い」は many ではなく heavy', '反対は light traffic', 'traffic は数えられない(a はつけない)']), (282, 'feed on A', 'Aをえさにする', 'をえさにしている', 'この鳥は小さな虫をえさにしている。', 'This bird feeds on small insects.', ['feed は「えさを与える」の意味も', 'feed - fed - fed と変化', 'be fed up with A で「Aにうんざりする」'])]},
    {'intro': '人と社会の2つ🌍\n今日は「人類」「社会的地位」です。', 'tags': '#大学受験 #英語長文 #英単語', 'items': [(283, 'the human race', '人類', '人類', '気候の変化は、人類にとって大きな課題だ。', 'Climate change is a big challenge for the human race.', ['race は「競走」のほかに「人種・民族」', 'mankind / humanity とほぼ同じ', '形容詞 racial は「人種の」']), (284, 'social status', '社会的地位', '社会的地位', '社会的地位よりも、幸せのほうが大切だ。', 'Happiness is more important than social status.', ['status はアクセントが前', 'status symbol で「地位の象徴」', 'position / rank とほぼ同じ'])]},
    {'intro': 'がんばりの2つ🏅\n今日は「AにBのほうびを与える」「〜しようと必死になる」です。', 'tags': '#英検2級 #英熟語 #大学受験', 'items': [(285, 'reward A for B', 'BのことでAにほうびを与える', 'ほうびをもらった', '子どもたちは、手伝いのほうびをもらった。', 'The children were rewarded for their help.', ['受け身 be rewarded for A が多い', '名詞 reward は「ほうび・報酬」', '形容詞 rewarding は「やりがいのある」']), (286, 'struggle to do', '〜しようと必死になる', '慣れようと必死だ', '彼は新しい環境に慣れようと必死だ。', 'He is struggling to get used to his new environment.', ['struggle with A で「Aに苦しむ・取り組む」', '名詞 struggle は「奮闘・闘い」', '進行形 be struggling to do でよく出る'])]},
    {'intro': '空と足もとの2つ⛸\n今日は「大気汚染」「バランスを崩す」です。', 'tags': '#英検2級 #英単語 #共通テスト', 'items': [(287, 'air pollution', '大気汚染', '大気汚染', 'その都市は大気汚染に苦しんでいる。', 'The city suffers from air pollution.', ['pollution は数えられない', '動詞 pollute は「汚染する」', 'water pollution(水質汚染)・noise pollution(騒音)も']), (288, "lose one's balance", 'バランスを崩す', 'バランスを崩して', '彼女は氷の上でバランスを崩して転んだ。', 'She lost her balance on the ice and fell.', ["反対は keep one's balance", 'balance A with B で「AとBを両立させる」', 'on balance で「全体的に見て」'])]},
]

REELS += [
    {'intro': 'お店と流行の2つ👗\n今日は「勘定を払う」「流行している」です。', 'tags': '#英検2級 #英熟語 #大学受験', 'items': [(289, 'pay the bill', '勘定を払う', '勘定を払って', '彼は勘定を払って店を出た。', 'He paid the bill and left the restaurant.', ['bill は「請求書・勘定」。「紙幣・法案」の意味も', 'an electricity bill で「電気代の請求書」', 'split the bill で「割り勘にする」']), (290, 'be in fashion', '流行している', '流行している', '今年は大きな帽子が流行している。', 'Large hats are in fashion this year.', ['反対は be out of fashion', 'come into fashion で「流行し始める」', 'fashionable は「流行の・おしゃれな」'])]},
    {'intro': '毎日と目標の2つ🎯\n今日は「毎日(のように)」「〜することを目指す」です。', 'tags': '#大学受験 #英熟語 #共通テスト', 'items': [(291, 'on a daily basis', '毎日、日常的に', '毎日', '彼女は毎日、祖母に電話する。', 'She calls her grandmother on a daily basis.', ['on a 〜 basis で「〜を単位に」(weekly / regular)', 'every day よりかたい言い方', 'basis の複数形は bases']), (292, 'aim to do', '〜することを目指す', '目指している', '私たちはゴミを半分に減らすことを目指している。', 'We aim to cut our garbage in half.', ['aim at A で「Aをねらう」', '名詞 aim は「目的・ねらい」', 'be aimed at A で「Aに向けられている」'])]},
    {'intro': '計画を動かす2つ🗺️\n今日は「Aを実行に移す」「戦略を立てる」です。', 'tags': '#英検2級 #英熟語 #高校英語', 'items': [(293, 'put A into practice', 'Aを実行に移す', '実行に移そう', 'その考えを実行に移そう。', "Let's put the idea into practice.", ['practice はここでは「実行」', 'in practice で「実際には」', '反対は in theory(理論上は)']), (294, 'develop a strategy', '戦略を立てる', '戦略を立てた', 'チームは決勝に向けて戦略を立てた。', 'The team developed a strategy for the final.', ['develop はここでは「練り上げる」', 'a marketing strategy で「販売戦略」', 'tactics は「(細かい)戦術」'])]},
    {'intro': '明らかと結果の2つ🔎\n今日は「〜は明らかだ」「その結果」です。', 'tags': '#共通テスト #英語長文 #大学受験', 'items': [(295, 'It is obvious that SV', '〜は明らかだ', '明らかだ', '彼が真実を知っているのは、明らかだ。', 'It is obvious that he knows the truth.', ['clear・evident とほぼ同じ', '副詞 obviously は「明らかに」', '自由英作文で使うと説得力が出る']), (296, 'as a consequence', 'その結果', 'その結果', '彼は寝すごし、その結果テストを受けられなかった。', 'He overslept and, as a consequence, missed the test.', ['as a result とほぼ同じで、かたい言い方', 'as a consequence of A で「Aの結果として」', 'consequence は悪い結果に使うことが多い'])]},
    {'intro': 'ぶつかり合いの2つ⚖️\n今日は「白熱した議論」「法的手段を取る」です。', 'tags': '#英検2級 #英単語 #英作文', 'items': [(297, 'a heated debate', '白熱した議論', '白熱した議論', '制服について、白熱した議論があった。', 'There was a heated debate about school uniforms.', ['heated は「熱くなった」→「白熱した」', '動詞 debate は「討論する」', 'a hot topic は「注目の話題」']), (298, 'take legal action', '法的手段を取る', '法的手段を取る', 'その歌手は法的手段を取ると言った。', 'The singer said she would take legal action.', ['take action で「行動を起こす」', '反対は illegal(違法の)', 'sue A は「Aを訴える」'])]},
    {'intro': '自然と農業の2つ🌾\n今日は「作物を育てる」「天然資源」です。', 'tags': '#大学受験 #英語長文 #英検2級', 'items': [(299, 'raise crops', '作物を育てる', '作物を育てる', 'この土地で作物を育てるのは難しい。', 'It is hard to raise crops on this land.', ['grow crops とも言う', 'raise は「育てる・上げる・集める」', 'rise(上がる)は目的語を取らない']), (300, 'natural resources', '天然資源', '天然資源', 'その島は天然資源が豊かだ。', 'The island is rich in natural resources.', ['ふつう複数形で使う', 'human resources は「人材・人事部」', 'be rich in A で「Aが豊富だ」'])]},
    {'intro': '負担が増える2つ😮\u200d💨\n今日は「ストレスを感じて」「追加料金で」です。', 'tags': '#英検2級 #英熟語 #共通テスト', 'items': [(301, 'under stress', 'ストレスを感じて', 'ストレスを感じている', '多くの学生が試験前にストレスを感じている。', 'Many students are under stress before exams.', ['under pressure は「プレッシャーを受けて」', 'relieve stress で「ストレスを解消する」', '形容詞 stressful は「ストレスの多い」']), (302, 'at an extra cost', '追加料金で', '追加料金で', '追加料金で、朝食をつけられます。', 'You can add breakfast at an extra cost.', ['反対は at no extra cost(追加料金なしで)', 'extra は「追加の・余分の」', 'at any cost は「どんな犠牲を払っても」'])]},
]

REELS += [
    dict(intro='急ぐときの2つ⏰\n今日は「できるだけ早く」「制限時間」です。', tags='#英検3級 #英熟語 #英会話',
         items=[
             (317, 'as soon as possible', 'できるだけ早く', 'できるだけ早く', 'できるだけ早く、返事をください。', 'Please reply as soon as possible.',
              ['メールでは ASAP と略すことも', 'as soon as SV は「〜するとすぐに」', 'as ~ as possible で「できるだけ〜」(as fast as possible など)']),
             (318, 'a time limit', '制限時間', '制限時間', 'このテストには、30分の制限時間がある。', 'This test has a time limit of thirty minutes.',
              ['limit は「限度、制限」', 'a speed limit で「制限速度」', 'within the time limit で「制限時間内に」']),
         ]),
    dict(intro='心と人づきあいの2つ🫶\n今日は「心の健康」「コミュニケーション能力」です。', tags='#英検2級 #英単語 #英作文',
         items=[
             (319, 'mental health', '心の健康', '心の健康', 'よく眠ることは、心の健康に大切だ。', 'Good sleep is important for mental health.',
              ['mental は「心の、精神の」', '反対は physical health(体の健康)', '自由英作文のテーマでよく出る']),
             (320, 'communication skills', 'コミュニケーション能力', 'コミュニケーション能力', 'その仕事には、コミュニケーション能力が必要だ。', 'The job requires good communication skills.',
              ['skills と複数形で使うことが多い', '動詞 communicate は「伝え合う」', 'improve one\'s skills で「能力を高める」']),
         ]),
    dict(intro='学校と仕事の2つ🏫\n今日は「学業成績」「会社を設立する」です。', tags='#大学受験 #英単語 #共通テスト',
         items=[
             (321, 'academic performance', '学業成績', '学業成績', '朝ごはんは、学業成績に影響する。', 'Breakfast affects academic performance.',
              ['academic は「学問の、学業の」', 'performance は「出来ばえ、成績」', '長文の調査・研究の話でよく出る']),
             (322, 'establish a company', '会社を設立する', '会社を設立した', '彼女は25歳で会社を設立した。', 'She established a company at the age of 25.',
              ['establish は「設立する、確立する」', 'set up a company と言いかえられる', 'be established in 1990 で「1990年に設立された」']),
         ]),
    dict(intro='歴史の長文の2つ🏭\n今日は「産業革命」「何十年も」です。', tags='#大学受験 #英語長文 #世界史',
         items=[
             (323, 'the Industrial Revolution', '産業革命', '産業革命', '産業革命は、イギリスで始まった。', 'The Industrial Revolution began in Britain.',
              ['大文字で始めて the をつける', 'revolution は「革命、大変革」', 'industrial は「産業の」、industrious は「勤勉な」']),
             (324, 'for decades', '何十年も', '何十年も', 'その店は、何十年もこの通りにある。', 'The shop has been on this street for decades.',
              ['decade は「10年間」', 'for years は「何年も」', 'in the last decade で「この10年で」']),
         ]),
    dict(intro='かぜをひいた日の2つ🤧\n今日は「薬を飲む」「〜せざるを得ない」です。', tags='#英検3級 #英熟語 #英会話',
         items=[
             (325, 'take medicine', '薬を飲む', '薬を飲んだ', '寝る前に、かぜ薬を飲んだ。', 'I took cold medicine before bed.',
              ['薬は drink ではなく take', 'medicine は数えられない名詞', '錠剤なら take a pill']),
             (326, 'be forced to do', '〜せざるを得ない', '休まざるを得なかった', '熱が出て、学校を休まざるを得なかった。', 'I had a fever and was forced to stay home from school.',
              ['force A to do で「Aに無理やり〜させる」', '受け身で「〜せざるを得ない」', 'have no choice but to do とほぼ同じ']),
         ]),
    dict(intro='伝え方の2つ📰\n今日は「誤った情報」「具体例」です。', tags='#英検2級 #英作文 #大学受験',
         items=[
             (327, 'false information', '誤った情報', '誤った情報', 'ネットには、誤った情報も多い。', 'There is a lot of false information online.',
              ['false は「誤った、うその」', 'information は数えられない(an information は×)', 'true or false で「正しいか、誤りか」']),
             (328, 'a specific example', '具体例', '具体例', '意見には、具体例をつけよう。', 'Give a specific example to support your opinion.',
              ['specific は「具体的な、特定の」', 'for example のあとに具体例を書く', '自由英作文で説得力が出る']),
         ]),
    dict(intro='前向きになれる2つ🎵\n今日は「世界共通の言語」「前向きな態度」です。', tags='#英検2級 #英単語 #英語学習',
         items=[
             (329, 'a universal language', '世界共通の言語', '世界共通の言語', '音楽は、世界共通の言語だ。', 'Music is a universal language.',
              ['universal は「全世界の、だれにでも当てはまる」', 'universe は「宇宙」', 'university(大学)と同じ仲間の語']),
             (330, 'a positive attitude', '前向きな態度', '前向きな態度', '彼はいつも前向きな態度で仕事をする。', 'He always works with a positive attitude.',
              ['positive は「前向きな、肯定的な」', '反対は negative', 'attitude toward A で「Aに対する態度」']),
         ]),
]


REELS += [
    dict(intro='スマホ時代の2つ📱\n今日は「携帯電話」「デジタル時代」です。', tags='#英検3級 #英単語 #英会話',
         items=[
             (331, 'a mobile phone', '携帯電話', '携帯電話', '映画館では、携帯電話の電源を切ってください。', 'Please turn off your mobile phone in the theater.',
              ['イギリス英語では mobile、アメリカ英語では cell phone', 'mobile は「動かせる、移動できる」', '名詞 mobility は「移動のしやすさ」']),
             (332, 'the digital age', 'デジタル時代', 'デジタル時代', 'デジタル時代には、スマホで本が読める。', 'In the digital age, we can read books on our phones.',
              ['age は「年齢」のほかに「時代」', 'the Stone Age で「石器時代」', '長文のテーマでよく出る']),
         ]),
    dict(intro='自然の力の2つ🌋\n今日は「異常気象」「活火山」です。', tags='#英検2級 #英単語 #大学受験',
         items=[
             (333, 'extreme weather', '異常気象', '異常気象', '異常気象が、だんだん増えている。', 'Extreme weather is becoming more common.',
              ['extreme は「極端な」', '副詞 extremely は「とても、極端に」', '環境問題の長文で頻出']),
             (334, 'an active volcano', '活火山', '活火山', '日本には、たくさんの活火山がある。', 'Japan has many active volcanoes.',
              ['active は「活動中の、活発な」', '複数形は volcanoes', 'take an active part in A で「Aに積極的に参加する」']),
         ]),
    dict(intro='ニュースを読む2つ📰\n今日は「政党」「現状」です。', tags='#英検2級 #英単語 #時事英語',
         items=[
             (335, 'a political party', '政党', '政党', '彼女は、ある政党に入った。', 'She joined a political party.',
              ['political は「政治の」', 'politics は「政治」、politician は「政治家」', 'party は「パーティー」のほかに「政党」']),
             (336, 'the current situation', '現状', '現状', 'まずは、現状を知る必要がある。', 'First, we need to understand the current situation.',
              ['current は「今の、現在の」', 'current events で「時事問題」', '名詞 current は「流れ、海流」']),
         ]),
    dict(intro='脳と体の2つ🧠\n今日は「脳細胞」「認知能力」です。', tags='#大学受験 #英語長文 #英単語',
         items=[
             (337, 'brain cells', '脳細胞', '脳細胞', '睡眠は、脳細胞を守るのに役立つ。', 'Sleep helps protect brain cells.',
              ['cell は「細胞」', 'cell は「独房、小部屋」の意味もある', '形容詞 cellular は「細胞の」']),
             (338, 'cognitive ability', '認知能力', '認知能力', '読書は、認知能力を高めることがある。', 'Reading can improve cognitive ability.',
              ['cognitive は「認知の、物事を理解する」', 'ability は「能力」(the ability to do)', '心理学・脳の長文で頻出']),
         ]),
    dict(intro='見方を変える2つ👀\n今日は「悪いイメージをもつ」「ふつうの人」です。', tags='#英検準2級 #英熟語 #英作文',
         items=[
             (339, 'have a negative image of A', 'Aに悪いイメージをもつ', '悪いイメージをもっている', '多くの人は、クモに悪いイメージをもっている。', 'Many people have a negative image of spiders.',
              ['negative は「否定的な」、反対は positive', 'image の発音は「イミッジ」', 'image of A の of を落とさない']),
             (340, 'an ordinary person', 'ふつうの人', 'ふつうの人', '有名になる前、彼はただのふつうの人だった。', 'He was just an ordinary person before he became famous.',
              ['ordinary は「ふつうの、平凡な」', '反対は extraordinary(並外れた)', 'ordinary people で「一般の人々」']),
         ]),
    dict(intro='仕事と経済の2つ💼\n今日は「観光業」「国際貿易」です。', tags='#英検2級 #英単語 #共通テスト',
         items=[
             (341, 'the tourism industry', '観光業', '観光業', '沖縄では、観光業がのびている。', 'The tourism industry is growing in Okinawa.',
              ['industry は「産業、業界」', 'the car industry で「自動車産業」', 'tourism は「観光(業)」、tourist は「観光客」']),
             (342, 'international trade', '国際貿易', '国際貿易', '国際貿易は、多くの国をつなぐ。', 'International trade connects many countries.',
              ['trade は「貿易、取引」', '動詞で trade A for B「AをBと交換する」', 'trade-off で「あちらを立てればこちらが立たず」']),
         ]),
    dict(intro='本と教室の2つ📖\n今日は「小説を出版する」「クラス全員」です。', tags='#英検準2級 #英単語 #英語学習',
         items=[
             (343, 'publish a novel', '小説を出版する', '小説を出版した', '彼女は20歳で、初めての小説を出版した。', 'She published her first novel at twenty.',
              ['publish は「出版する、発表する」', 'novel は名詞「小説」、形容詞で「斬新な」', 'publisher は「出版社」']),
             (344, 'the entire class', 'クラス全員', 'クラス全員', '彼の冗談に、クラス全員が笑った。', 'The entire class laughed at his joke.',
              ['entire は「全体の、全部の」', 'the whole class とほぼ同じ', '副詞 entirely は「完全に」']),
         ]),
]



REELS += [
    dict(intro='地球と技術の2つ🌏\n今日は「地球環境」「現代の科学技術」です。', tags='#英検準2級 #英単語 #英作文',
         items=[
             (345, 'the global environment', '地球環境', '地球環境', '私たちは、地球環境を守るべきだ。', 'We should protect the global environment.',
              ['environment は「環境」、形容詞は environmental', 'global は「地球全体の、世界的な」', '英作文のテーマで頻出']),
             (346, 'modern technology', '現代の科学技術', '科学技術', '現代の科学技術のおかげで、遠くの人とも話せる。', 'Thanks to modern technology, we can talk with people far away.',
              ['technology は数えない使い方が多い', '形容詞 technological は「技術の」', 'modern は「現代の」']),
         ]),
    dict(intro='お金の2つ💰\n今日は「高い収入」「経済的な支援」です。', tags='#英検2級 #英単語 #大学受験',
         items=[
             (347, 'a high income', '高い収入', '高い収入', '彼は、高い収入を得ている。', 'He earns a high income.',
              ['income は high / low で表す(many / much は使わない)', 'income tax で「所得税」', 'earn an income で「収入を得る」']),
             (348, 'financial support', '経済的な支援', '経済的な支援', '彼女は、両親から経済的な支援を受けた。', 'She received financial support from her parents.',
              ['financial は「お金の、財政の」', '名詞 finance は「財政」', 'financial aid で「(学費などの)援助」']),
         ]),
    dict(intro='文化と礼儀の2つ🎎\n今日は「伝統文化」「敬意を示す」です。', tags='#英検3級 #英熟語 #英会話',
         items=[
             (349, 'traditional culture', '伝統文化', '伝統文化', '京都では、伝統文化にふれられる。', 'You can experience traditional culture in Kyoto.',
              ['culture は「文化」、形容詞は cultural', 'traditional は「伝統的な」', '英検の英作文でよく使う']),
             (350, 'show respect for A', 'Aに敬意を示す', '敬意を示す', 'お年寄りに、敬意を示すことは大切だ。', 'It is important to show respect for older people.',
              ['respect は動詞でも名詞でも使う', '名詞のときは for A を落とさない', 'in this respect で「この点で」']),
         ]),
    dict(intro='頭を使う2つ🧩\n今日は「複雑なしくみ」「教え方」です。', tags='#英検準2級 #英単語 #英語学習',
         items=[
             (351, 'a complex system', '複雑なしくみ', '複雑なしくみ', '人の脳は、とても複雑なしくみだ。', 'The human brain is a very complex system.',
              ['complex は「複雑な」(complicated とほぼ同じ)', '名詞で「複合施設」(a sports complex)', '名詞 complexity は「複雑さ」']),
             (352, 'a teaching method', '教え方', '教え方', 'その先生の教え方は、とてもわかりやすい。', "That teacher's teaching method is very easy to understand.",
              ['method は「方法」(way より硬い)', 'a scientific method で「科学的な方法」', '長文で「手段・方法」の言いかえに出る']),
         ]),
    dict(intro='理科の2つ🧪\n今日は「化学反応」「遺伝子」です。', tags='#大学受験 #英語長文 #英単語',
         items=[
             (353, 'a chemical reaction', '化学反応', '化学反応', '酢と重曹をまぜると、化学反応が起きる。', 'Mixing vinegar and baking soda causes a chemical reaction.',
              ['chemical は形容詞「化学の」、名詞で「化学物質」', 'chemistry は「化学」', 'reaction は react(反応する)の名詞']),
             (354, 'genes', '遺伝子', '遺伝子', '目の色は、遺伝子で決まる。', 'Eye color is determined by genes.',
              ['gene は「遺伝子」、形容詞は genetic', 'genetic engineering で「遺伝子工学」', 'jeans(ジーンズ)と発音が同じ']),
         ]),
    dict(intro='ニュースで聞く2つ🏛️\n今日は「公式発表」「政府の政策」です。', tags='#英検2級 #英単語 #共通テスト',
         items=[
             (355, 'an official announcement', '公式発表', '公式発表', 'その会社は、来週公式発表をする。', 'The company will make an official announcement next week.',
              ['official は「公式の」、名詞で「役人」', 'make an announcement で「発表する」', 'office(役所)と同じ仲間']),
             (356, 'government policy', '政府の政策', '政府の政策', '政府の政策が、物価に影響した。', 'Government policy affected prices.',
              ['policy は「政策、方針」', 'company policy で「会社の方針」', 'politics(政治)とは別の語']),
         ]),
    dict(intro='時代の変化の2つ📉\n今日は「10年前」「人口の減少」です。', tags='#英検準2級 #英単語 #時事英語',
         items=[
             (357, 'a decade ago', '10年前', '10年前', '10年前、この辺りは畑だった。', 'A decade ago, this area was farmland.',
              ['decade は「10年間」', 'for decades で「何十年も」', 'century(100年)とセットで覚える']),
             (358, 'a decline in population', '人口の減少', '人口の減少', '多くの町で、人口の減少が進んでいる。', 'Many towns are seeing a decline in population.',
              ['decline は名詞「減少」、動詞「減る、断る」', 'decline an offer で「申し出を断る」', 'a decline in A の in を落とさない']),
         ]),
]


if __name__ == "__main__":
    import sys
    import quizify_words as qw
    want = {int(x) for x in sys.argv[1:]}
    reels = [r for r in REELS if not want or r["items"][0][0] in want]
    qw.guard("white", [(it[0], it[1]) for r in reels for it in r["items"]])  # 白で使った表現とかぶっていたら止める
    mr.load_env()
    for r in reels:
        out = OUT / f"white_{r['items'][0][0]}.mp4"
        build(r["items"], out)
        out.with_suffix(".txt").write_text(caption_text(r["items"], r["intro"], r["tags"]) + "\n")
        for it in r["items"]:
            qw.add("white", it[1], no=it[0])
