"""@quizify_english の黒い「瞬間英作文クイズ」リール(準1級の単語)を作る。

1語ごとに 英単語 → 日本語の意味 → 日本語の例文 → (考える間) → 英語の例文 の順。
間は 2024年の元動画(274〜276)を 0.01 秒単位で測った値。声は前後の無音を切ってから、この間で並べる。

  .venv-tts/bin/python quizify_black.py [番号...]   → out/quizify/black_<最初の番号>.mp4 と .txt(説明欄の全文)

作る前に quizify_words.json(黒で使った単語)と照らし合わせ、かぶっていたら止まる。作った単語は「予定」として記録する。
"""
import hashlib
import re
import json
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

import manga_reel as mr

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "quizify"
CACHE = ROOT / "out" / "voice_cache"
FONTS = ROOT / "assets" / "fonts"
SR = 44100
W, H, FPS = 720, 1280, 30

# 声(ElevenLabs)。元動画にいちばん近かったもの。速さは元の読む長さに合わせた
EN_VOICE, EN_SPEED = "pFZP5JQG7iQjIQuC4Bku", 1.07  # Lily(イギリス英語・女性)
# 日本語は音読さんの「ななみ(案内)」= Microsoft の Nanami。元は速度 ×1.3 だが、長さを測ると 1.22 倍が同じになる
JA_VOICE, JA_SPEED = "ja-JP-NanamiNeural", 1.22

# 間(秒)。声が聞こえ始める・聞こえなくなる瞬間どうしの間隔
LEAD = 0.63        # 動画の頭 → 英単語
WORD_MEAN = 0.95   # 英単語 → 意味
MEAN_JA = 0.86     # 意味 → 日本語の例文
JA_EN = 1.67       # 日本語の例文 → 英語の例文(考える間)
EN_NEXT = 0.95     # 英語の例文 → 次の英単語
TAIL = 0.65        # 最後の英語の例文 → 動画の終わり
# 画面は声より少し先に切り替わる
SHOW_EARLY = 0.12  # 意味・日本語の例文
EN_EARLY = 0.18    # 英語の例文
NEXT_AFTER = 0.40  # 英語の例文が終わってから次の単語の画面へ

BG = (29, 29, 29)
MINT = (160, 228, 195)
WHITE = (251, 251, 251)

# 1本ずつ:紹介文とハッシュタグ(毎回書き下ろし)、3語。英検準1級 単熟語EX の見出し語(例文はオリジナル)
# 単語:番号, 英単語, 画面の意味, 読む意味, 日本語の例文, 英語の例文, 豆知識(説明欄に載せる)
REELS = [
    dict(intro="準1級の単語を、瞬間英作文で覚えよう✍️\n今日は「弱い」「気をつける」「傍観者」の3語です。", tags="#英検準1級 #瞬間英作文 #英単語",
         items=[
             (277, "vulnerable", "傷つきやすい、かかりやすい", "傷つきやすい", "子どもは寒さに弱い。", "Children are vulnerable to the cold.",
              ["be vulnerable to A で「Aに弱い、Aを受けやすい」", "名詞は vulnerability(弱さ、脆弱性)", "ITの記事では「システムの脆弱性」の意味でよく出ます"]),
             (278, "heed", "〜に気をつける、心に留める", "気をつける", "彼は医者の助言に従った。", "He heeded his doctor's advice.",
              ["pay heed to A でも同じ意味", "advice・warning(警告)と一緒によく使います", "形容詞は heedless(不注意な)"]),
             (279, "bystander", "傍観者、見物人", "傍観者", "数人の見物人が事故を目撃した。", "Several bystanders witnessed the accident.",
              ["stand by(そばに立つ、傍観する)から", "似た語は onlooker(見物人)", "innocent bystander で「巻き添えになった人」"]),
         ]),
    dict(intro="長文によく出る準1級単語、瞬間英作文で言えるかな?🗣️\n今日は「混雑」「捨てる」「炎」の3語です。", tags="#英検準1級 #英単語 #英語学習",
         items=[
             (280, "congestion", "(交通・場所などの)混雑", "混雑", "新しい道路で渋滞が減った。", "The new road reduced traffic congestion.",
              ["traffic congestion で「交通渋滞」", "形容詞は congested(混雑した)", "nasal congestion は「鼻づまり」"]),
             (281, "discard", "〜を捨てる、処分する", "捨てる", "私は古い服を捨てた。", "I discarded my old clothes.",
              ["throw away とほぼ同じ意味", "dis(離す)+ card(カード):トランプでカードを捨てるイメージ", "名詞で「捨てられた物」の意味もあります"]),
             (282, "blaze", "(燃え盛る)炎、火炎", "炎", "消防士たちは火をすぐに消した。", "Firefighters quickly put out the blaze.",
              ["fire より「激しく燃え上がる炎」", "動詞で「燃え上がる」", "blazing hot で「焼けつくように暑い」"]),
         ]),
    dict(intro="日常でも使える準1級単語です✨\n今日は「不器用な」「取り除く」「認める」の3語。", tags="#英検準1級 #パス単 #瞬間英作文",
         items=[
             (283, "clumsy", "不器用な、ぎこちない", "不器用な", "彼は箸の使い方が不器用だ。", "He is clumsy with chopsticks.",
              ["be clumsy with A で「Aの扱いが不器用だ」", "名詞は clumsiness(不器用さ)", "反対は skillful(器用な)"]),
             (284, "eliminate", "〜を取り除く、敗退させる", "取り除く", "この薬は痛みを取り除く。", "This medicine eliminates the pain.",
              ["remove / get rid of と近い意味", "受け身 be eliminated で「(試合で)敗退する」", "名詞は elimination(除去、敗退)"]),
             (285, "acknowledge", "〜を認める", "認める", "彼女は自分の間違いを認めた。", "She acknowledged her mistake.",
              ["admit と近い意味。acknowledge that ~ の形も", "名詞は acknowledgment(承認、感謝)", "本のあとがきの Acknowledgments は「謝辞」"]),
         ]),
    dict(intro="1語で意味が広がる単語をセットで✍️\n今日は「養う」「期限切れ」「登録」の3語です。", tags="#英検準1級 #英単語 #大人の勉強",
         items=[
             (286, "cultivate", "〜を耕す、(能力)を養う", "養う", "読書は想像力を養う。", "Reading cultivates the imagination.",
              ["土地を耕す → 能力・関係を育てる、と意味が広がります", "名詞は cultivation(耕作、育成)", "culture(文化)と同じ語源"]),
             (287, "overdue", "(支払い・返却の)期限が過ぎた", "期限が過ぎた", "その本は返却期限が過ぎている。", "The library book is overdue.",
              ["due(期限の)+ over(過ぎて)", "「とっくに〜されるべき」の意味もあります", "an overdue bill で「未払いの請求書」"]),
             (288, "enrollment", "登録、入学", "登録", "今年は入学者数が増えた。", "Enrollment increased this year.",
              ["動詞は enroll(登録する、入学する)", "enroll in A で「Aに入学する、Aに登録する」", "イギリスでは enrolment とつづります"]),
         ]),
    dict(intro="ニュースでよく見る準1級単語です📰\n今日は「入隊する」「無秩序」「気が進まない」の3語。", tags="#英検準1級 #時事英語 #瞬間英作文",
         items=[
             (289, "enlist", "(援助など)を得る、入隊する", "入隊する", "彼女は軍隊に入隊した。", "She enlisted in the army.",
              ["enlist in A で「Aに入隊する」", "enlist the help of A で「Aの協力を得る」", "en(中に)+ list(名簿):名簿に入れる"]),
             (290, "anarchy", "無政府状態、無秩序", "無秩序", "停電で町は大混乱になった。", "The blackout turned the city into anarchy.",
              ["アクセントは最初の a(アナーキー)", "an(ない)+ arch(支配者)", "形容詞は anarchic(無秩序な)"]),
             (291, "reluctant", "気乗りがしない、しぶしぶの", "気乗りがしない", "彼は謝りたがらなかった。", "He was reluctant to apologize.",
              ["be reluctant to do の形でよく出ます", "名詞は reluctance(気が進まないこと)", "副詞 reluctantly は「しぶしぶ」"]),
         ]),
    dict(intro="身の回りの物や人にも使える単語です🧳\n今日は「壊れやすい」「評価する」「疲れきった」の3語。", tags="#英検準1級 #英単語 #英語学習",
         items=[
             (292, "fragile", "壊れやすい、不安定な", "壊れやすい", "このグラスはとても壊れやすい。", "These glasses are very fragile.",
              ["荷物の「取扱注意」シールは FRAGILE", "反対は sturdy / tough(丈夫な)", "「(状態が)不安定な」の意味もあります"]),
             (293, "evaluate", "〜を評価する", "評価する", "先生は生徒の作文を評価した。", "The teacher evaluated the students' essays.",
              ["assess とほぼ同じ意味", "名詞は evaluation(評価)", "中に value(価値)が入っています"]),
             (294, "weary", "ひどく疲れた、飽き飽きして", "ひどく疲れた", "長い会議のあと、私たちは疲れきっていた。", "We were weary after the long meeting.",
              ["tired / exhausted と近い意味", "be weary of A で「Aに飽き飽きしている」", "発音は「ウィアリ」"]),
         ]),
    dict(intro="準1級の社会・政治の長文でよく出ます🏛️\n今日は「拘置」「連合」「穏やかな」の3語です。", tags="#英検準1級 #長文読解 #瞬間英作文",
         items=[
             (295, "custody", "保護、親権、拘置", "拘置", "容疑者は警察に拘束された。", "The suspect was taken into custody.",
              ["take A into custody で「Aを拘束する」", "離婚の話では「親権」の意味", "in custody で「拘留されて」"]),
             (296, "coalition", "(政党などの)連立、連合", "連合", "環境団体は川を守るために連合を作った。", "Environmental groups formed a coalition to protect the river.",
              ["coalition government で「連立政権」", "coali(合体する)+ tion", "政治・社会の長文に出やすい単語です"]),
             (297, "tranquil", "静かな、穏やかな", "穏やかな", "私たちは静かな村で休暇を過ごした。", "We spent our holiday in a tranquil village.",
              ["calm / peaceful / serene と近い意味", "名詞は tranquility(静けさ)", "tranquilizer は「精神安定剤」"]),
         ]),
    dict(intro="社会・政治の長文で差がつく準1級単語です🏛️\n今日は「取り締まる」「変装する」「黒字」の3語。", tags="#英検準1級 #英単語 #瞬間英作文",
         items=[
             (298, "enforce", "(法律などを)施行する、守らせる", "取り締まる", "警察は速度制限を厳しく取り締まっている。", "The police enforce the speed limit strictly.",
              ["名詞は enforcement(施行、取り締まり)", "law enforcement で「警察などの法執行機関」", "in(中に)+ force(力)で「力を持たせる」"]),
             (299, "disguise", "変装させる、隠す", "変装させる", "彼女はウェイターに変装した。", "She disguised herself as a waiter.",
              ["disguise oneself as A で「Aに変装する」", "名詞で「変装」:in disguise(変装して)", "a blessing in disguise は「災い転じて福となる」"]),
             (300, "surplus", "余り、黒字", "黒字", "その会社は今年、予算が黒字だった。", "The company had a budget surplus this year.",
              ["反対は deficit(赤字、不足)", "trade surplus で「貿易黒字」", "sur(上に)+ plus(より多く)"]),
         ]),
    dict(intro="長文で差がつく準1級単語です📖\n今日は「嘆願書」「習慣的な」「大胆な」の3語。", tags="#英検準1級 #英単語 #瞬間英作文",
         items=[
             (301, "petition", "嘆願書、請願", "嘆願書", "1,000人以上が嘆願書に署名した。", "Over 1,000 people signed the petition.",
              ["sign a petition で「嘆願書に署名する」", "動詞で「請願する」", "社会問題の長文によく出ます"]),
             (302, "habitual", "習慣的な、いつもの", "習慣的な", "彼はいつも朝寝坊だ。", "He is a habitual late riser.",
              ["名詞は habit(習慣)", "habitually で「習慣的に」", "a habitual smoker で「常習的な喫煙者」"]),
             (303, "daring", "大胆な、思い切った", "大胆な", "それは大胆な計画だった。", "It was a daring plan.",
              ["動詞の dare(思い切って〜する)から", "bold とほぼ同じ意味", "名詞で「大胆さ」の意味も"]),
         ]),
    dict(intro="ニュースでよく見る準1級単語です📰\n今日は「繁栄する」「収納場所」「加速する」の3語。", tags="#英検準1級 #時事英語 #英単語",
         items=[
             (304, "thrive", "繁栄する、元気に育つ", "繁栄する", "この植物は暖かい気候でよく育つ。", "These plants thrive in warm weather.",
              ["flourish・prosper と近い意味", "thrive on A で「Aを糧にして元気になる」", "ビジネスの記事では「(会社が)成長する」"]),
             (305, "compartment", "区画、仕切り", "区画", "かばんは頭上の収納棚に入れてください。", "Put your bag in the overhead compartment.",
              ["飛行機の overhead compartment(頭上の収納棚)でよく出ます", "電車の「車室」の意味も", "part(部分)が入っています"]),
             (306, "accelerate", "加速する、早める", "加速する", "新しいシステムで作業が速くなる。", "The new system will accelerate the process.",
              ["名詞は acceleration(加速)", "車のアクセルは accelerator", "反対は slow down / decelerate"]),
         ]),
    dict(intro="理系の長文にも出る準1級単語です🔬\n今日は「子孫」「腐る」「洗練する」の3語。", tags="#英検準1級 #長文読解 #瞬間英作文",
         items=[
             (307, "descendant", "子孫", "子孫", "彼はその有名な画家の子孫だ。", "He is a descendant of the famous painter.",
              ["反対は ancestor(祖先)", "動詞の descend(下る)から:代々下っていく人", "a descendant of A で「Aの子孫」"]),
             (308, "decay", "腐る、衰える", "腐る", "砂糖は虫歯の原因になる。", "Sugar can cause your teeth to decay.",
              ["tooth decay で「虫歯」", "rot とほぼ同じ意味", "建物や制度が「衰える」にも使えます"]),
             (309, "refine", "洗練する、改良する", "洗練する", "彼女はイベントの前にスピーチを磨いた。", "She refined her speech before the event.",
              ["形容詞 refined は「洗練された、精製された」", "refined sugar で「精製糖」", "名詞は refinement(改良、洗練)"]),
         ]),
    dict(intro="体や形の変化を表す準1級単語です🩹\n今日は「腫れる」「部分」「賄賂」の3語。", tags="#英検準1級 #英単語 #瞬間英作文",
         items=[
             (310, "swell", "ふくらむ、腫れる", "腫れる", "転んだあと足首が腫れた。", "My ankle swelled after the fall.",
              ["名詞は swelling(腫れ)", "過去分詞は swollen / swelled", "人数などが「増える」にも使えます"]),
             (311, "segment", "部分、区分", "部分", "若者は市場の大きな部分を占めている。", "Young people make up a large segment of the market.",
              ["market segment で「市場区分」", "動詞で「区分する」", "part・section と近い意味"]),
             (312, "bribe", "賄賂(を贈る)", "賄賂", "その役人は賄賂を受け取ったとして告発された。", "The official was accused of taking bribes.",
              ["take a bribe で「賄賂を受け取る」", "名詞は bribery(贈収賄)", "政治・事件の長文に出ます"]),
         ]),
    dict(intro="気持ちや社会を表す準1級単語です🏛️\n今日は「夢中な」「支持する」「打倒する」の3語。", tags="#英検準1級 #時事英語 #英単語",
         items=[
             (313, "obsessed", "取りつかれた、夢中な", "夢中な", "弟はゲームに夢中だ。", "My brother is obsessed with video games.",
              ["be obsessed with A で「Aに夢中だ」", "名詞は obsession(執着)", "良くも悪くも「頭から離れない」イメージ"]),
             (314, "uphold", "支持する、守る", "支持する", "裁判所はその判決を支持した。", "The court upheld the decision.",
              ["過去形は upheld", "uphold the law で「法を守る」", "support より固い言い方"]),
             (315, "overthrow", "打倒する、ひっくり返す", "打倒する", "国民は独裁者を打倒した。", "The people overthrew the dictator.",
              ["過去形は overthrew、過去分詞は overthrown", "over(上から)+ throw(投げる)", "歴史の長文によく出ます"]),
         ]),
    dict(intro="旅行やルールの話でも使える準1級単語です✈️\n今日は「旅程」「かすかな」「明確な」の3語。", tags="#英検準1級 #長文読解 #瞬間英作文",
         items=[
             (316, "itinerary", "旅程(表)", "旅程表", "旅行の旅程表をメールで送ります。", "I'll email you the itinerary for the trip.",
              ["発音は「アイティナラリ」", "TOEIC の出張の場面でもよく出ます", "schedule より「旅の計画」に限った言い方"]),
             (317, "faint", "かすかな、気を失う", "かすかな", "外でかすかな音が聞こえた。", "I heard a faint sound outside.",
              ["動詞で「気を失う」", "a faint hope で「かすかな望み」", "反対は clear・strong"]),
             (318, "explicit", "明確な、はっきりした", "明確な", "スマホの使用についてのルールは明確だ。", "The rules are explicit about phone use.",
              ["反対は implicit(暗黙の)", "副詞は explicitly(はっきりと)", "be explicit about A で「Aについて明確だ」"]),
         ]),
    # ---- 11/16〜(英検準1級 単熟語EX Unit 1〜2 から。例文はオリジナル)----
    dict(intro='ビジネスニュースで出る準1級単語💼\n今日は「倒産した」「評価する」「相殺する」の3語です。', tags='#英検準1級 #瞬間英作文 #英単語',
         items=[
             (319, 'bankrupt', '破産した、倒産した', '倒産した', 'その小さな書店は昨年倒産した。', 'The small bookstore went bankrupt last year.',
              ['go bankrupt で「倒産する」の形でよく出る', '名詞は bankruptcy(倒産)', 'bank(銀行)+ rupt(壊れた)が語源']),
             (320, 'assess', '〜を評価する、査定する', '評価する', '専門家が被害を評価した。', 'Experts assessed the damage.',
              ['名詞は assessment(評価)', 'evaluate とほぼ同じ意味', 'assess the situation で「状況を判断する」']),
             (321, 'offset', '〜を相殺する、埋め合わせる', '相殺する', '値上げで費用の増加を埋め合わせた。', 'The price increase offset the higher costs.',
              ['過去形・過去分詞も offset', '名詞は「埋め合わせ」', 'アクセントは動詞が後ろ、名詞が前']),
         ]),
    dict(intro='長文でよく出る準1級単語、言えるかな?🗣️\n今日は「豊富な」「満場一致で」「名誉ある」の3語。', tags='#英検準1級 #英単語 #英語学習',
         items=[
             (322, 'abundant', '豊富な、たくさんの', '豊富な', 'この地域は雨が豊富だ。', 'This area has abundant rainfall.',
              ['名詞は abundance(豊富さ)', '似た語は plentiful', '反対は scarce(乏しい)']),
             (323, 'unanimously', '満場一致で', '満場一致で', 'その案は満場一致で可決された。', 'The plan was approved unanimously.',
              ['形容詞は unanimous(満場一致の)', 'un(1つ)+ anim(心)が語源', 'a unanimous decision で「全会一致の決定」']),
             (324, 'prestigious', '名誉ある、名高い', '名誉ある', '彼女は名誉ある賞を受賞した。', 'She won a prestigious award.',
              ['名詞は prestige(名声)', 'a prestigious university で「名門大学」', 'famous より「格が高い」感じ']),
         ]),
    dict(intro='会話でも使える準1級単語です😊\n今日は「魅力的な」「回り道」「打ち込んでいる」の3語。', tags='#英検準1級 #瞬間英作文 #英会話',
         items=[
             (325, 'tempting', '魅力的な、心をそそる', '魅力的な', 'その申し出はとても魅力的だった。', 'The offer was very tempting.',
              ['動詞は tempt(誘惑する)', '名詞は temptation(誘惑)', '食べ物にもよく使う(tempting dessert)']),
             (326, 'detour', '回り道、迂回路', '回り道', '工事のため、回り道をしなければならなかった。', 'We had to take a detour because of the construction.',
              ['take a detour で「回り道をする」', 'de(離れて)+ tour(回る)', 'TOEIC の交通情報でも頻出']),
             (327, 'dedicated', '献身的な、打ち込んでいる', '打ち込んでいる', '彼は仕事に打ち込んでいる。', 'He is dedicated to his work.',
              ['be dedicated to A(名詞・動名詞)', '動詞は dedicate(ささげる)', '名詞は dedication(献身)']),
         ]),
    dict(intro='ニュースで出る準1級単語🗞️\n今日は「義務的な」「解放する」「危険な」の3語です。', tags='#英検準1級 #長文読解 #英単語',
         items=[
             (328, 'compulsory', '義務的な、必修の', '義務的な', 'この国では制服が義務になっている。', 'School uniforms are compulsory in this country.',
              ['似た語は mandatory', '反対は optional(任意の)', 'compulsory education で「義務教育」']),
             (329, 'liberate', '〜を解放する、自由にする', '解放する', 'その法律は多くの人々を解放した。', 'The law liberated many people.',
              ['名詞は liberation(解放)', 'liberal(自由な)、liberty(自由)も仲間', 'liberate A from B で「AをBから解放する」']),
             (330, 'perilous', '危険な', '危険な', '山を越える道は危険だった。', 'The road over the mountain was perilous.',
              ['似た語は dangerous', '名詞は peril(危険)', '文語的でかたい言い方']),
         ]),
    dict(intro='準1級の語彙問題で出る単語✍️\n今日は「従う」「あぜんとした」「無効の」の3語。', tags='#英検準1級 #瞬間英作文 #英単語',
         items=[
             (331, 'comply', '(規則などに)従う', '従う', 'すべての客はルールに従わなければならない。', 'All guests must comply with the rules.',
              ['comply with A の形で覚える', '名詞は compliance(順守)', '企業の「コンプライアンス」はこの名詞']),
             (332, 'stunned', 'あぜんとした、ぼうぜんとした', 'あぜんとした', 'その知らせに私たちはあぜんとした。', 'We were stunned by the news.',
              ['stunning は「見事な、驚くほど美しい」', 'be stunned to do でも使う', 'shocked より強い驚き']),
             (333, 'invalid', '無効の', '無効の', 'このクーポンは期限切れで無効だ。', 'This coupon is expired and invalid.',
              ['反対は valid(有効な)', 'in(否定)+ valid', '名詞の invalid(病人)は発音が違う']),
         ]),
    dict(intro='ITやビジネスでも使える準1級単語💡\n今日は「明らかにする」「称賛する」「しおれる」の3語です。', tags='#英検準1級 #英単語 #英語学習',
         items=[
             (334, 'clarify', '〜を明らかにする', '明らかにする', 'その点を明らかにしてもらえますか。', 'Could you clarify that point?',
              ['名詞は clarification(説明)、clarity(明快さ)', 'clear(はっきりした)が語源', '会議で聞き返すときに便利']),
             (335, 'commend', '〜を称賛する、表彰する', '称賛する', '市長はボランティアの努力を称賛した。', 'The mayor commended the volunteers for their efforts.',
              ['commend A for B で「BのことでAをほめる」', '似た語は praise', '形容詞は commendable(称賛に値する)']),
             (336, 'wither', 'しぼむ、枯れる', 'しおれる', '水がなくて花がしおれた。', 'The flowers withered without water.',
              ['似た語は wilt・fade', 'wither away で「衰える」', 'weather(天気)とつづりを区別']),
         ]),
    dict(intro='英作文でも使える準1級単語🗣️\n今日は「不足」「正確さ」「冷静な」の3語。', tags='#英検準1級 #英作文 #瞬間英作文',
         items=[
             (337, 'scarcity', '不足、欠乏', '不足', 'その町は水不足に苦しんでいる。', 'The town is suffering from a scarcity of water.',
              ['形容詞は scarce(乏しい)', '似た語は shortage', '経済の「希少性」もこの単語']),
             (338, 'precision', '正確さ、精度', '正確さ', 'この仕事には正確さが必要だ。', 'This job requires precision.',
              ['形容詞は precise(正確な)', 'with precision で「正確に」', '似た語は accuracy']),
             (339, 'composed', '落ち着いた、冷静な', '冷静な', '彼女は面接中ずっと冷静だった。', 'She stayed composed during the interview.',
              ['似た語は calm', 'remain composed で「冷静さを保つ」', 'compose は「構成する、作曲する」']),
         ]),
    dict(intro='ニュースでよく見る準1級単語📺\n今日は「時代遅れの」「懐疑的な」「有効期限が切れる」の3語です。', tags='#英検準1級 #長文読解 #英単語',
         items=[
             (340, 'obsolete', '時代遅れの、廃れた', '時代遅れの', 'その技術はすっかり時代遅れになった。', 'That technology has become obsolete.',
              ['似た語は outdated', 'become obsolete で「廃れる」', 'IT・製品の話でよく出る']),
             (341, 'skeptical', '懐疑的な', '懐疑的な', '多くの人がその主張に懐疑的だ。', 'Many people are skeptical about the claim.',
              ['be skeptical about / of A', '名詞は skepticism(懐疑)', 'イギリス英語では sceptical']),
             (342, 'expire', '有効期限が切れる', '期限が切れる', '私のパスポートは来月期限が切れる。', 'My passport expires next month.',
              ['名詞は expiration(満了)', 'expiration date で「有効期限」', 'ex(外に)+ pire(息をする)が語源']),
         ]),
    dict(intro='ビジネスで使える準1級単語💼\n今日は「従来の」「通知する」「仮定」の3語。', tags='#英検準1級 #ビジネス英語 #瞬間英作文',
         items=[
             (343, 'conventional', '従来の、型にはまった', '従来の', '従来の方法ではうまくいかなかった。', 'Conventional methods did not work.',
              ['似た語は traditional', '反対は unconventional(型破りな)', '名詞の convention は「慣習、大会」']),
             (344, 'notify', '〜に通知する、知らせる', '通知する', '結果はメールでお知らせします。', 'We will notify you of the results by email.',
              ['notify A of B で「AにBを知らせる」', '名詞は notification(通知)', 'スマホの「通知」もこの名詞']),
             (345, 'assumption', '仮定、思い込み', '仮定', 'それは間違った思い込みだ。', 'That is a wrong assumption.',
              ['動詞は assume(仮定する)', 'on the assumption that ~ で「〜と仮定して」', 'make an assumption で「推測する」']),
         ]),
    dict(intro='長文の頻出単語で締めくくり📚\n今日は「偏見」「つかむ」「衝動」の3語です。', tags='#英検準1級 #英単語 #長文読解',
         items=[
             (346, 'prejudice', '偏見、先入観', '偏見', '私たちは偏見と戦わなければならない。', 'We must fight against prejudice.',
              ['似た語は bias', 'pre(前に)+ judice(判断)', 'prejudice against A で「Aへの偏見」']),
             (347, 'seize', '〜をつかむ、捕らえる', 'つかむ', '彼はチャンスをつかんだ。', 'He seized the chance.',
              ['seize the opportunity でよく使う', '名詞は seizure(つかむこと、押収)', '発音は「シーズ」']),
             (348, 'impulse', '衝動', '衝動', '彼女は衝動的にその靴を買った。', 'She bought the shoes on impulse.',
              ['on impulse で「衝動的に」', '形容詞は impulsive(衝動的な)', 'impulse buying で「衝動買い」']),
         ]),
    {'intro': '住まい・ルールの準1級単語🏢\n今日は「空いている」「認める」「和解させる」の3語です。', 'tags': '#英検準1級 #瞬間英作文 #英単語', 'items': [(349, 'vacant', '空いている', '空いている', 'その部屋は今空いている。', 'The room is vacant now.', ['empty より「使われていない」のニュアンス', '名詞は vacancy(空き、欠員)', 'vacant seat で「空席」']), (350, 'concede', '〜を(しぶしぶ)認める', '認める', '彼は負けを認めた。', 'He conceded defeat.', ['concede that SV の形もよく出る', '名詞は concession(譲歩)', 'admit より「しぶしぶ」の感じ']), (351, 'reconcile', '〜を和解させる、調和させる', '和解させる', '二人はついに和解した。', 'The two were finally reconciled.', ['be reconciled with A で「Aと和解する」', '名詞は reconciliation', 'reconcile A with B で「AとBを両立させる」'])]},
    {'intro': '毎日の様子を表す準1級単語🚶\n今日は「免除された」「散歩する」「とても忙しい」の3語です。', 'tags': '#英検準1級 #英単語 #英会話', 'items': [(352, 'exempt', '免除された', '免除された', '学生は入場料を免除される。', 'Students are exempt from the entrance fee.', ['be exempt from A の形で使う', '名詞は exemption(免除)', 'tax-exempt で「非課税の」']), (353, 'stroll', '散歩する、ぶらつく', '散歩する', '私たちは川沿いを散歩した。', 'We strolled along the river.', ['walk より「のんびり」', '名詞で take a stroll も', 'stroller は「ベビーカー」']), (354, 'hectic', 'とても忙しい、慌ただしい', '慌ただしい', '今週はとても慌ただしかった。', 'This week was really hectic.', ['busy より「バタバタ」の感じ', 'a hectic schedule でよく使う', '人ではなく日・予定などに使う'])]},
    {'intro': '様子をくっきり描く3語🎨\n今日は「鮮やかな」「無傷の」「従う」です。', 'tags': '#英検準1級 #瞬間英作文 #英単語', 'items': [(355, 'vivid', '鮮やかな、生き生きとした', '鮮やかな', 'その夢を鮮明に覚えている。', 'I have a vivid memory of that dream.', ['色・記憶・描写に使う', '副詞は vividly', 'a vivid imagination で「豊かな想像力」']), (356, 'intact', '無傷の、損なわれていない', '無傷の', '箱は無傷で届いた。', 'The box arrived intact.', ['remain intact でよく使う', 'in(否定)+ tact(触れる)が語源', '補語として使うことが多い']), (357, 'conform', '従う、合わせる', '従う', '生徒は校則に従わなければならない。', 'Students must conform to the school rules.', ['conform to A の形', '名詞は conformity(順応)', '周りに合わせる、のニュアンス'])]},
    {'intro': '動き・判断を表す3語🔄\n今日は「揺れる」「性急な」「回転する」です。', 'tags': '#英検準1級 #英単語 #長文読解', 'items': [(358, 'sway', '揺れる、〜を揺さぶる', '揺れる', '木々が風に揺れた。', 'The trees swayed in the wind.', ['人の意見を「動かす」の意味も', 'be swayed by A で「Aに左右される」', 'ゆっくり左右に揺れる感じ']), (359, 'hasty', '性急な、急ぎの', '性急な', '性急な決断をしないで。', "Don't make a hasty decision.", ['haste(急ぎ)の形容詞', '副詞は hastily', '「急ぎすぎて雑」という否定的な意味が多い']), (360, 'rotate', '回転する、交代する', '回転する', '地球は1日に1回自転する。', 'The earth rotates once a day.', ['名詞は rotation(回転、交代)', '仕事を「交代でやる」の意味も', 'revolve は「公転する」'])]},
    {'intro': '大事・ささいの対比で覚える3語⚖️\n今日は「決定的な」「ささいな」「拘束する」です。', 'tags': '#英検準1級 #瞬間英作文 #英単語', 'items': [(361, 'decisive', '決定的な、決断力のある', '決定的な', 'そのゴールが決定的だった。', 'That goal was decisive.', ['decide の形容詞', '人なら「決断力のある」', 'a decisive moment で「決定的瞬間」']), (362, 'trivial', 'ささいな、取るに足らない', 'ささいな', 'ささいなことで怒らないで。', "Don't get angry about trivial things.", ['名詞 trivia は「雑学、ささいなこと」', 'minor よりさらに軽い', '反対は significant']), (363, 'detain', '〜を拘束する、引き止める', '拘束する', '警察はその男を拘束した。', 'The police detained the man.', ['名詞は detention(拘留、居残り)', 'ニュースでよく出る', '「引き止める」の意味も'])]},
    {'intro': 'ニュースで見かける3語🗞️\n今日は「悪意のある」「回転する」「呼び出す」です。', 'tags': '#英検準1級 #英単語 #ニュース英語', 'items': [(364, 'vicious', '悪意のある、凶暴な', '悪意のある', '悪意のあるうわさが広がった。', 'A vicious rumor spread.', ['a vicious circle で「悪循環」', '副詞は viciously', 'virtuous(高潔な)と区別']), (365, 'revolve', '回転する、中心に展開する', '中心に回る', '彼の生活はサッカーを中心に回っている。', 'His life revolves around soccer.', ['revolve around A の形でよく使う', '名詞は revolution(回転、革命)', 'rotate は自転、revolve は公転']), (366, 'summon', '〜を呼び出す、召喚する', '呼び出す', '彼は校長室に呼び出された。', "He was summoned to the principal's office.", ['受け身でよく使う', 'summon up courage で「勇気をふりしぼる」', 'call より改まった語'])]},
    {'intro': '性質を表す準1級の形容詞🍞\n今日は「腐敗した」「古くなった」「宣言する」の3語です。', 'tags': '#英検準1級 #瞬間英作文 #英単語', 'items': [(367, 'corrupt', '腐敗した、不正な', '腐敗した', 'その政治家は腐敗していた。', 'The politician was corrupt.', ['名詞は corruption(汚職)', '動詞で「堕落させる」の意味も', 'データが「壊れた」にも使う']), (368, 'stale', '古くなった、新鮮でない', '古くなった', 'このパンは古くなっている。', 'This bread is stale.', ['パン・空気・考えなどに使う', '反対は fresh', 'stale joke で「陳腐な冗談」']), (369, 'proclaim', '〜を宣言する', '宣言する', 'その国は独立を宣言した。', 'The country proclaimed its independence.', ['declare とほぼ同じ', '名詞は proclamation', 'pro(前に)+ claim(叫ぶ)'])]},
    {'intro': '気持ちと作りものの3語💝\n今日は「大切にする」「架空の」「軽率な」です。', 'tags': '#英検準1級 #英単語 #英語学習', 'items': [(370, 'cherish', '〜を大切にする', '大切にする', '私はその思い出を大切にしている。', 'I cherish that memory.', ['思い出・関係など形のないものに使う', 'value より感情がこもる', 'cherished は「大切な」']), (371, 'fictitious', '架空の、偽りの', '架空の', 'その話の人物は架空だ。', 'The characters in the story are fictitious.', ['fiction(作り話)の形容詞', '偽名なら a fictitious name', 'fictional もほぼ同じ']), (372, 'rash', '軽率な、性急な', '軽率な', 'それは軽率な決断だった。', 'It was a rash decision.', ['hasty より「無謀」の感じ', '名詞で「発疹」の意味も', '副詞は rashly'])]},
    {'intro': '性格を表す準1級単語😌\n今日は「穏やかな」「身代金」「機知に富んだ」の3語です。', 'tags': '#英検準1級 #瞬間英作文 #英単語', 'items': [(373, 'serene', '穏やかな、静かな', '穏やかな', '湖はとても穏やかだった。', 'The lake was very serene.', ['calm より落ち着いた上品な語', '名詞は serenity', '表情にも使う']), (374, 'ransom', '身代金', '身代金', '犯人は身代金を要求した。', 'The kidnappers demanded a ransom.', ['ニュースで出る語', 'ransomware は身代金要求型ウイルス', 'pay a ransom で「身代金を払う」']), (375, 'witty', '機知に富んだ', '機知に富んだ', '彼女は機知に富んだ話し手だ。', 'She is a witty speaker.', ['名詞 wit(機知)', 'funny より知的なおかしさ', 'a witty remark で「気のきいた一言」'])]},
    {'intro': '季節と壁を表す3語❄️\n今日は「解ける」「障害」「非実用的な」です。', 'tags': '#英検準1級 #英単語 #長文読解', 'items': [(376, 'thaw', '解ける、〜を解凍する', '解ける', '春になると雪が解ける。', 'The snow thaws in spring.', ['反対は freeze', '冷凍食品の「解凍」にも', '関係が「打ち解ける」の意味も']), (377, 'obstacle', '障害、じゃま', '障害', '言葉の壁は大きな障害ではない。', 'The language barrier is not a big obstacle.', ['an obstacle to A で「Aへの障害」', 'obstacle course で「障害物コース」', 'barrier・hurdle も近い']), (378, 'impractical', '非実用的な', '非実用的な', 'その計画は非実用的だ。', 'The plan is impractical.', ['反対は practical(実用的な)', 'im(否定)+ practical', 'unrealistic にも近い'])]},
]

REELS += [
    dict(intro='決まりと手続きの3語📋\n今日は「必須の」「登録する」「指定する」です。', tags='#英検準1級 #瞬間英作文 #英単語',
         items=[
             (487, 'mandatory', '義務の、必須の', '必須の', 'この講習は、全員必須だ。', 'This training is mandatory for everyone.',
              ['compulsory とほぼ同じ意味', '反対は optional(任意の)', 'mandatory retirement age で「定年」']),
             (488, 'enroll', '入学する、登録する', '登録した', '彼女は夜の英語講座に登録した。', 'She enrolled in an evening English course.',
              ['enroll in A で「Aに入学・登録する」', '名詞 enrollment は「入学、登録者数」', 'register より学校・講座によく使う']),
             (489, 'designate', '指定する、任命する', '指定されている', 'ここは喫煙所に指定されている。', 'This area is designated for smoking.',
              ['be designated as A で「Aに指定される」', '名詞 designation は「指定、名称」', 'design(設計)と同じく「しるしをつける」が語源']),
         ]),
    dict(intro='食べものと時間の3語🍽️\n今日は「栄養のある」「無性に欲しがる」「たっぷりの」です。', tags='#英検準1級 #英単語 #英会話',
         items=[
             (490, 'nutritious', '栄養のある', '栄養のある', '母は毎日、栄養のある朝ごはんを作る。', 'My mother makes a nutritious breakfast every day.',
              ['名詞 nutrition は「栄養」', 'nutrient は「栄養素」', 'healthy より「栄養たっぷり」に焦点']),
             (491, 'crave', '切望する、無性に欲しがる', '無性に食べたくなる', '夜になると、甘いものが無性に食べたくなる。', 'At night, I crave something sweet.',
              ['crave for A の形もある', '名詞 craving は「強い欲求」', 'want よりずっと強い気持ち']),
             (492, 'ample', '十分な、たっぷりの', '十分な', '準備する時間は、十分にある。', 'We have ample time to prepare.',
              ['enough より「余るほど十分」', '反対は scarce(乏しい)', 'amplify(増幅する)と仲間の語']),
         ]),
    dict(intro='人の性格を表す3語🧑‍🏫\n今日は「甘い」「雄弁な」「無関心な」です。', tags='#英検準1級 #英単語 #長文読解',
         items=[
             (493, 'lenient', '(規則・罰に)甘い、寛大な', '甘い', 'その先生は、遅刻した生徒に甘い。', 'The teacher is lenient with students who are late.',
              ['be lenient with A で「Aに甘い」', '反対は strict(厳しい)', 'a lenient sentence で「軽い刑」']),
             (494, 'eloquent', '雄弁な', '雄弁な', '彼女の雄弁なスピーチに、みんなが感動した。', 'Everyone was moved by her eloquent speech.',
              ['名詞 eloquence は「雄弁」', '人にも、話・文章にも使う', 'fluent は「なめらか」、eloquent は「人を動かす」']),
             (495, 'indifferent', '無関心な', '無関心な', '彼は政治に無関心だ。', 'He is indifferent to politics.',
              ['be indifferent to A の to に注意', '名詞 indifference は「無関心」', 'different(違う)とは別の意味']),
         ]),
    dict(intro='コツコツ続ける人の3語💪\n今日は「努力する」「堪能な」「連続した」です。', tags='#英検準1級 #瞬間英作文 #英語学習',
         items=[
             (496, 'strive', '努力する、励む', '努力している', '私たちは、よりよいサービスを目指して努力している。', 'We strive for better service.',
              ['strive for A で「Aを目指して努力する」', 'strive to do で「〜しようと努力する」', '活用は strive - strove - striven']),
             (497, 'proficient', '熟達した、堪能な', '堪能な', '彼はスペイン語が堪能だ。', 'He is proficient in Spanish.',
              ['be proficient in A で「Aが堪能だ」', '名詞 proficiency は「熟達」(英検の英語名にも入っている)', 'skilled とほぼ同じ']),
             (498, 'consecutive', '連続した', '連続で', '彼女は3日連続で走った。', 'She ran for three consecutive days.',
              ['three consecutive days = three days in a row', '名詞の前で使う', 'consequence(結果)とまぎらわしいので注意']),
         ]),
    dict(intro='信頼にかかわる3語🔍\n今日は「公表する」「誠実さ」「妥当性」です。', tags='#英検準1級 #英単語 #TOEIC',
         items=[
             (499, 'disclose', '公表する、明かす', '公表した', '会社は新しい計画を公表した。', 'The company disclosed its new plan.',
              ['名詞 disclosure は「公開、開示」', 'dis(反対)+close(閉じる)', 'reveal とほぼ同じ']),
             (500, 'integrity', '誠実さ、高潔さ', '誠実さ', 'リーダーには、誠実さが必要だ。', 'Leaders need integrity.',
              ['a person of integrity で「誠実な人」', 'honesty より「信念を曲げない」強さ', 'integrate(統合する)と同じく「まとまっている」が語源']),
             (501, 'validity', '妥当性、有効性', '妥当性', 'そのデータの妥当性を確かめよう。', "Let's check the validity of the data.",
              ['形容詞 valid は「有効な、正当な」', '反対は invalid(無効な)', 'a valid ticket で「有効な切符」']),
         ]),
    dict(intro='これからの予定を話す3語🗓️\n今日は「今度の」「思い描く」「同時の」です。', tags='#英検準1級 #英単語 #瞬間英作文',
         items=[
             (502, 'forthcoming', '今度の、近く来る', '今度の', '今度の選挙について話そう。', "Let's talk about the forthcoming election.",
              ['upcoming とほぼ同じ', '名詞の前で使う', '人について be forthcoming で「率直な、協力的な」']),
             (503, 'envision', '思い描く', '思い描いている', '彼女は、海の近くでの暮らしを思い描いている。', 'She envisions a life by the sea.',
              ['イギリス英語では envisage', 'vision(展望)から', 'envision doing の形もある']),
             (504, 'simultaneous', '同時の', '同時の', 'その会議には、同時通訳がついている。', 'The conference offers simultaneous interpretation.',
              ['simultaneous interpretation で「同時通訳」', '副詞 simultaneously は「同時に」', 'at the same time の堅い言い方']),
         ]),
    dict(intro='自然と向きあう3語🌿\n今日は「むしばむ」「有害な」「はぐくむ」です。', tags='#英検準1級 #英単語 #環境問題',
         items=[
             (505, 'erode', '浸食する、むしばむ', '削られている', '波で、海岸が少しずつ削られている。', 'The coast is slowly being eroded by the waves.',
              ['名詞 erosion は「浸食」', '信頼・自信が「むしばまれる」にも使う', 'soil erosion で「土壌の浸食」']),
             (506, 'hazardous', '危険な、有害な', '有害な', '有害なごみは、分けて捨ててください。', 'Please throw away hazardous waste separately.',
              ['hazardous waste で「有害廃棄物」', '名詞 hazard は「危険(のもと)」', 'dangerous より堅く、注意書きで使う']),
             (507, 'nurture', '育てる、はぐくむ', '育てている', '祖父は、庭で小さな木を大切に育てている。', 'My grandfather nurtures young trees in his garden.',
              ['子ども・才能を「はぐくむ」にも使う', 'nature vs. nurture で「生まれか育ちか」', 'raise より「大切に世話をする」感じ']),
         ]),
]
REELS += [
    {'intro': '多数派と受け入れの3語🏟️\n今日は「主流」「収容する」「専門知識」です。', 'tags': '#英検準1級 #英単語 #瞬間英作文', 'items': [(379, 'mainstream', '主流、主流の', '主流の', 'そのバンドは主流の音楽とは違う。', 'The band is different from mainstream music.', ['形容詞としてもよく使う', 'go mainstream で「主流になる」', 'stream(流れ)の中心というイメージ']), (380, 'accommodate', '〜を収容する、〜に対応する', '収容する', 'そのホールは500人を収容できる。', 'The hall can accommodate 500 people.', ['名詞 accommodation は「宿泊施設」', '要望に「応じる」の意味も', 'c と m が2つずつ(つづり注意)']), (381, 'expertise', '専門知識、専門技術', '専門知識', '彼女の専門知識がチームを助けた。', 'Her expertise helped the team.', ['expert(専門家)の名詞', '数えられない名詞', 'have expertise in A で「Aに精通している」'])]},
    {'intro': '自然と整理の3語🌋\n今日は「噴火する」「分類する」「根本的な」です。', 'tags': '#英検準1級 #英単語 #長文読解', 'items': [(382, 'erupt', '噴火する、急に起こる', '噴火する', 'その火山は100年ぶりに噴火した。', 'The volcano erupted for the first time in 100 years.', ['名詞は eruption(噴火)', '暴動や怒りが「突然起こる」にも', 'e(外へ)+ rupt(破る)']), (383, 'classify', '〜を分類する', '分類する', '本はテーマごとに分類されている。', 'The books are classified by subject.', ['class(種類)+ ify(〜にする)', '名詞は classification', 'classified は「機密の」の意味も']), (384, 'fundamental', '根本的な、基本的な', '根本的な', 'その計画には根本的な問題がある。', 'The plan has a fundamental problem.', ['basic より重い言い方', 'fundamentals は「基礎」', '副詞 fundamentally は「根本的に」'])]},
    {'intro': 'イベント準備で使う3語🎪\n今日は「会場」「任意の」「漏れる」です。', 'tags': '#英検準1級 #TOEIC #英単語', 'items': [(385, 'venue', '会場、開催地', '会場', '会場は駅のすぐ近くだ。', 'The venue is right next to the station.', ['TOEIC・ニュースで頻出', 'コンサートや試合の「会場」', 'place より具体的']), (386, 'optional', '任意の、選択できる', '任意の', 'このクラスへの参加は任意です。', 'Attending this class is optional.', ['反対は compulsory / required', 'option(選択)の形容詞', '車の「オプション装備」と同じ発想']), (387, 'leak', '漏れる、〜を漏らす', '漏れる', '屋根から雨が漏れている。', 'Rain is leaking through the roof.', ['情報を「漏らす」の意味も', '名詞で「漏れ」', 'a data leak で「情報漏えい」'])]},
    {'intro': '人と判断の3語🤝\n今日は「思いやりのある」「上回る」「引き出す」です。', 'tags': '#英検準1級 #瞬間英作文 #英単語', 'items': [(388, 'considerate', '思いやりのある', '思いやりのある', '彼はいつも周りに思いやりがある。', 'He is always considerate of others.', ['considerable(かなりの)と区別', 'be considerate of A の形', 'consider(よく考える)から']), (389, 'outweigh', '〜より重要である、〜を上回る', '上回る', '利点が欠点を上回る。', 'The benefits outweigh the drawbacks.', ['out(〜より)+ weigh(重さがある)', '比べる文でよく出る', '英作文で使える語']), (390, 'withdraw', '〜を引き出す、撤退する', '引き出す', '彼はATMでお金を引き出した。', 'He withdrew money from the ATM.', ['活用は withdraw-withdrew-withdrawn', '名詞は withdrawal', '軍が「撤退する」にも'])]},
    {'intro': '責任とお金の3語💴\n今日は「補償する」「緊急性」「倫理的な」です。', 'tags': '#英検準1級 #英単語 #ニュース英語', 'items': [(391, 'compensate', '補償する、埋め合わせる', '補償する', '会社は客の損失を補償した。', "The company compensated for the customer's loss.", ['compensate for A の形が多い', '名詞は compensation(補償金)', 'make up for とほぼ同じ']), (392, 'urgency', '緊急性', '緊急性', '彼はその問題の緊急性に気づいた。', 'He realized the urgency of the problem.', ['形容詞は urgent(緊急の)', 'a sense of urgency で「危機感」', 'emergency は「緊急事態」']), (393, 'ethical', '倫理的な、道徳的な', '倫理的な', 'それは倫理的な問題だ。', 'That is an ethical question.', ['名詞は ethics(倫理)', '反対は unethical', 'moral とほぼ同じ'])]},
    {'intro': '気持ちと合意の3語💭\n今日は「合意」「感傷的な」「明らかな」です。', 'tags': '#英検準1級 #英単語 #英語学習', 'items': [(394, 'consensus', '合意、一致した意見', '合意', '私たちはまだ合意に達していない。', "We haven't reached a consensus yet.", ['reach a consensus で「合意に達する」', 'general consensus は重複だがよく使う', 'agreement よりかたい']), (395, 'sentimental', '感傷的な、情にもろい', '感傷的な', 'この写真を見ると感傷的になる。', 'This photo makes me sentimental.', ['sentiment(感情)の形容詞', 'sentimental value で「思い出の価値」', '少し否定的な意味のことも']), (396, 'apparent', '明らかな、見かけの', '明らかな', '彼が疲れているのは明らかだった。', 'It was apparent that he was tired.', ['It is apparent that SV の形', '副詞 apparently は「どうやら」', '「見かけの」の意味もある'])]},
    {'intro': 'ニュースで見る3語📰\n今日は「引き起こす」「赤字」「確かめる」です。', 'tags': '#英検準1級 #瞬間英作文 #長文読解', 'items': [(397, 'trigger', '〜を引き起こす、きっかけ', '引き起こす', 'その一言が口論を引き起こした。', 'That comment triggered an argument.', ['名詞で「引き金、きっかけ」', 'cause より「きっかけ」の感じ', 'アレルギーの「原因」にも']), (398, 'deficit', '赤字、不足', '赤字', 'その国は大きな財政赤字を抱えている。', 'The country has a large budget deficit.', ['反対は surplus(黒字)', 'a trade deficit で「貿易赤字」', 'shortage は「不足」']), (399, 'verify', '〜を確かめる、立証する', '確かめる', '情報を確かめてから投稿しよう。', 'Verify the information before posting it.', ['名詞は verification', 'confirm とほぼ同じ', 'ver(真実)+ ify(〜にする)'])]},
]
REELS += [
    {'intro': '気持ちを表す準1級の3語😤\n今日は「いらいらした」「過小評価する」「合併する」です。', 'tags': '#英検準1級 #英単語 #瞬間英作文', 'items': [(400, 'frustrated', 'いらいらした、不満な', 'いらいらした', '彼は遅い電車にいらいらしていた。', 'He was frustrated with the slow train.', ['be frustrated with A の形', '名詞 frustration は「欲求不満」', 'frustrating は「(物事が)いらいらさせる」']), (401, 'underrate', '〜を過小評価する', '過小評価する', 'その選手は過小評価されている。', 'The player is underrated.', ['反対は overrate', 'under(下に)+ rate(評価する)', 'underestimate とほぼ同じ']), (402, 'merge', '合併する、〜を合併させる', '合併する', '2つの会社が来年合併する。', 'The two companies will merge next year.', ['merge with A で「Aと合併する」', '名詞は merger(合併)', '道路が「合流する」にも'])]},
    {'intro': 'スマホ時代の3語📱\n今日は「気をそらす」「閲覧する」「流通」です。', 'tags': '#英検準1級 #英単語 #長文読解', 'items': [(403, 'distract', '〜の気をそらす', '気をそらす', 'スマホは勉強の気をそらす。', 'Smartphones distract students from studying.', ['distract A from B の形', '名詞 distraction は「気を散らすもの」', '反対の発想は focus / concentrate']), (404, 'browse', '閲覧する、ぶらぶら見る', '閲覧する', '彼女は寝る前にネットを見る。', 'She browses the Internet before bed.', ['browser(ブラウザ)の元の動詞', '店で「商品を見て回る」にも', "I'm just browsing.(見ているだけです)"]), (405, 'circulation', '流通、循環', '流通', 'その硬貨はもう流通していない。', 'The coin is no longer in circulation.', ['in circulation で「流通して」', '血液の「循環」にも', '動詞は circulate'])]},
    {'intro': '体と入場の3語🏥\n今日は「入場料」「消化」「変更」です。', 'tags': '#英検準1級 #TOEIC #英単語', 'items': [(406, 'admission', '入場料、入場、入学', '入場料', '入場料は大人1000円です。', 'Admission is 1,000 yen for adults.', ['admission fee で「入場料」', '動詞は admit(入れる、認める)', '大学の「入学」にも']), (407, 'digestion', '消化', '消化', 'ショウガは消化を助ける。', 'Ginger helps digestion.', ['動詞は digest', '形容詞は digestive', '情報を「理解する」意味も']), (408, 'alteration', '変更、手直し', '変更', '計画に少し変更があった。', 'There was a slight alteration to the plan.', ['動詞は alter(変える)', '服の「お直し」にも', 'change よりかたい語'])]},
    {'intro': 'ルールとお金の3語💳\n今日は「違反」「一時停止する」「取引」です。', 'tags': '#英検準1級 #ニュース英語 #英単語', 'items': [(409, 'violation', '違反', '違反', 'それは交通違反だ。', 'That is a traffic violation.', ['動詞は violate(違反する)', 'a violation of A で「Aの違反」', 'human rights violations で「人権侵害」']), (410, 'suspend', '〜を一時停止する、停学にする', '一時停止する', '大雪で運行が一時停止された。', 'The service was suspended due to heavy snow.', ['名詞は suspension', '学校の「停学」にも', 'sus(下に)+ pend(つるす)']), (411, 'transaction', '取引', '取引', 'すべての取引はオンラインで行われる。', 'All transactions are made online.', ['動詞は transact', '銀行や店での「取引、売買」', 'deal より事務的な語'])]},
    {'intro': 'ビジネスで出る3語📊\n今日は「報道」「動機づけ」「診断する」です。', 'tags': '#英検準1級 #TOEIC #英単語', 'items': [(412, 'coverage', '報道、補償の範囲', '報道', 'その事件は大きく報道された。', 'The incident received wide coverage.', ['media coverage で「メディアの報道」', '保険の「補償範囲」にも', '動詞 cover(報道する)の名詞']), (413, 'incentive', '動機づけ、奨励金', '動機づけ', 'ボーナスはやる気につながる。', 'A bonus is a good incentive to work hard.', ['an incentive to do の形', '「ごほうび、奨励金」の意味も', 'motivation に近い']), (414, 'diagnose', '〜を診断する', '診断する', '彼はインフルエンザと診断された。', 'He was diagnosed with the flu.', ['be diagnosed with A の形', '名詞は diagnosis', '機械の故障の「診断」にも'])]},
    {'intro': 'ためらいと危機の3語🚨\n今日は「ためらって」「景気の悪化」「避難させる」です。', 'tags': '#英検準1級 #英単語 #瞬間英作文', 'items': [(415, 'hesitant', 'ためらって、気が進まない', 'ためらって', '彼女は質問するのをためらった。', 'She was hesitant to ask a question.', ['be hesitant to do の形', '動詞は hesitate', 'reluctant とほぼ同じ']), (416, 'downturn', '景気の悪化、下降', '景気の悪化', '景気の悪化で売上が落ちた。', 'Sales fell because of the economic downturn.', ['an economic downturn の形が多い', '反対は upturn', 'recession(不況)に近い']), (417, 'evacuate', '〜を避難させる、避難する', '避難させる', '住民は全員避難した。', 'All the residents were evacuated.', ['名詞は evacuation(避難)', 'an evacuation drill で「避難訓練」', 'e(外へ)+ vacuate(からにする)'])]},
    {'intro': '主張と大発見の3語💡\n今日は「主張する」「衛生」「大発見」です。', 'tags': '#英検準1級 #長文読解 #英単語', 'items': [(418, 'assert', '〜と主張する、断言する', '主張する', '彼は自分は無実だと主張した。', 'He asserted that he was innocent.', ['assert that SV の形', '名詞 assertion は「主張」', 'claim より自信のある言い方']), (419, 'hygiene', '衛生', '衛生', '手洗いは衛生の基本だ。', 'Washing your hands is basic hygiene.', ['形容詞は hygienic', 'oral hygiene で「口の衛生」', 'つづりと発音(ハイジーン)に注意']), (420, 'breakthrough', '大発見、突破口', '大発見', '研究者たちは大発見をした。', 'The researchers made a breakthrough.', ['make a breakthrough の形', 'break through(突破する)から', '交渉の「打開」にも'])]},
]
ITEMS = [it for r in REELS for it in r["items"]]


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        f.set_variation_by_axes(weight)
    return f


NUM = font("EBGaramond-Italic%5Bwght%5D.ttf", 60, [400])
TITLE = font("MPLUSRounded1c-Light.ttf", 47)
MEAN = font("MPLUSRounded1c-Light.ttf", 37)
JA = font("MPLUSRounded1c-Light.ttf", 31)
WORD = font("OpenSans%5Bwdth,wght%5D.ttf", 40, [700, 100])
EN = font("OpenSans%5Bwdth,wght%5D.ttf", 37, [700, 100])


# 音量(RMS)。元動画は日本語のほうが英語より 5dB ほど大きい
LEVEL = {EN_VOICE: 0.092, JA_VOICE: 0.163}


def tts(vid, text, speed):
    CACHE.mkdir(parents=True, exist_ok=True)
    mp3 = CACHE / f"{vid}_{hashlib.sha1(f'{text}|{speed}'.encode()).hexdigest()[:12]}.mp3"
    if not mp3.exists() and vid.startswith("ja-JP-"):
        subprocess.run([str(ROOT / ".venv-tts" / "bin" / "edge-tts"), "--voice", vid, f"--rate=+{round((speed - 1) * 100)}%",
                        "--text", text, "--write-media", str(mp3)], check=True, capture_output=True)
    if not mp3.exists():
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
            data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                             "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": speed}}).encode(),
            headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
        mp3.write_bytes(urllib.request.urlopen(req).read())
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    a = a * (LEVEL[vid] / (float(np.sqrt(np.mean(a ** 2))) or 1.0))
    # 割れないように山を抑える。前は tanh で全体を丸めていたが、テープのような濁りが出たので、
    # 大きすぎる瞬間だけ音量を下げるリミッター(ffmpeg alimiter)に変えた(11/22)
    a = np.frombuffer(subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
         "-af", "alimiter=limit=0.9:attack=4:release=60:level=disabled", "-f", "f32le", "-"],
        input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
    # 音量をそろえてから、前後の無音を切る(-45dB より小さいところ)
    # 測ったときと同じく 16kHz に直したもので調べる
    a16 = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          "-ar", "16000", "-f", "f32le", "-"], input=a.tobytes(), capture_output=True, check=True).stdout
    a16 = np.frombuffer(a16, np.float32)
    db = 20 * np.log10(np.array([np.sqrt(np.mean(a16[i:i + 160] ** 2)) for i in range(0, len(a16) - 160, 160)]) + 1e-9)
    hop = int(SR * 0.01)
    # 元動画を測ったときと同じ決まりで、声の始まりと終わりを決める
    # (-45dB 以上を声とし、0.15秒未満のすき間はつなげ、0.05秒未満の小さな音は息として数えない)
    segs, start = [], None
    for i, loud in enumerate(db > -45):
        if loud and start is None:
            start = i
        if not loud and start is not None:
            segs.append([start, i])
            start = None
    if start is not None:
        segs.append([start, len(db)])
    merged = [segs[0]]
    for s0, s1 in segs[1:]:
        if s0 - merged[-1][1] < 15:
            merged[-1][1] = s1
        else:
            merged.append([s0, s1])
    merged = [m for m in merged if m[1] - m[0] >= 5]
    return a[merged[0][0] * hop:merged[-1][1] * hop]


def spaced(d, xy, text, f, fill, track):
    """字間をあけて書く(日本語)。"""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill, anchor="ls")
        x += d.textlength(ch, font=f) + track


def spaced_width(d, text, f, track):
    return sum(d.textlength(ch, font=f) + track for ch in text) - track


def ja_chunks(text):
    """日本語を文節のまとまりに分ける。漢字・カタカナのあとの助詞と「、」で区切り、「。」は前にくっつける。"""
    return [c for c in re.split(r"(?<=[一-龯ァ-ヶーA-Za-z0-9][はがをにでとものへな])(?![すしたあ関対つよ])|(?<=、)", text) if c]


def wrap_ja(d, text, f, width, track):
    """日本語は文節のまとまりで、行の長さがなるべくそろうように折り返す。"""
    from itertools import combinations
    chunks = ja_chunks(text)
    size = lambda t: spaced_width(d, t, f, track)
    for n in range(1, len(chunks) + 1):
        best = None
        for cut in combinations(range(1, len(chunks)), n - 1):
            idx = (0, *cut, len(chunks))
            lines = ["".join(chunks[a:b]) for a, b in zip(idx, idx[1:])]
            widest = max(size(l) for l in lines)
            if widest <= width and (best is None or widest < best[0]):
                best = (widest, lines)
        if best:
            return best[1]
    return chunks


def wrap(d, text, f, width, track=0, words=True):
    lines, cur = [], ""
    for tok in (text.split(" ") if words else ja_chunks(text)):
        nxt = (cur + " " + tok).strip() if words else cur + tok
        w = d.textlength(nxt, font=f) if words else spaced_width(d, nxt, f, track)
        if cur and w > width:
            lines.append(cur)
            cur = tok
        else:
            cur = nxt
    return lines + [cur]


def frame(item, stage):
    """stage: word / mean / ja / en"""
    no, word, mean, _, ja, en = item[:6]
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    spaced(d, (104, 451), "瞬間英作文クイズ", TITLE, MINT, 5)
    if stage in ("word", "mean"):
        d.text((101, 176), str(no), font=NUM, fill=MINT, anchor="ls")
        d.text((104, 620), word, font=WORD, fill=WHITE, anchor="ls")
        if stage == "mean":
            spaced(d, (104, 786), mean, MEAN, MINT, 3)
        return im
    for i, line in enumerate(wrap_ja(d, ja, JA, 430, 3)):
        spaced(d, (104, 777 + i * 58), line, JA, MINT, 3)
    if stage == "en":
        lines = wrap(d, en, EN, 440)
        top = 611 - (len(lines) - 1) * 31
        for i, line in enumerate(lines):
            d.text((103, top + i * 62), line, font=EN, fill=WHITE, anchor="ls")
    return im


def build(items, out):
    voice, cuts = [], []  # cuts: (秒, item, stage)
    t = LEAD
    voice.append(np.zeros(int(SR * LEAD), np.float32))
    for k, item in enumerate(items):
        _, word, _, said, ja, en = item[:6]
        parts = [(tts(EN_VOICE, word, EN_SPEED), WORD_MEAN, "word"),
                 (tts(JA_VOICE, said, JA_SPEED), MEAN_JA, "mean"),
                 (tts(JA_VOICE, ja, JA_SPEED), JA_EN, "ja"),
                 (tts(EN_VOICE, en, EN_SPEED), TAIL if k == len(items) - 1 else EN_NEXT, "en")]
        for clip, gap, stage in parts:
            early = {"word": 0, "mean": SHOW_EARLY, "ja": SHOW_EARLY, "en": EN_EARLY}[stage]
            if stage == "word":
                cuts.append((0.0 if k == 0 else cuts[-1][3] + NEXT_AFTER, item, stage, None))
            else:
                cuts.append((t - early, item, stage, None))
            voice += [clip, np.zeros(int(SR * gap), np.float32)]
            t += len(clip) / SR
            if stage == "en":
                cuts[-1] = cuts[-1][:3] + (t,)  # 英語の例文が終わった時刻
            t += gap
    audio = np.concatenate(voice)
    print(f"  peak {float(np.max(np.abs(audio))):.2f}")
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
            now = n / FPS
            cur = max((c for c in cuts if c[0] <= now), key=lambda c: c[0])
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
    """説明欄。最初の1〜2行(intro)で何が分かるかを見せ、単語ごとに 例文・訳・豆知識。空行には全角スペースを入れる。
    intro とハッシュタグは毎回書き下ろす(同じ文の使い回しはしない)。"""
    sp = "\u3000\u3000"
    out = [intro, sp, "--------------------------------------"]
    for no, word, mean, _, ja, en, tips in items:
        out += [f"【{no}】{word}:{mean}", en, ja, sp, "💡 豆知識", *[f"・{t}" for t in tips], "--------------------------------------"]
    return "\n".join(out + [sp, "保存して、あとで復習してね📌", sp, tags])


REELS += [
    {'intro': '問題に立ち向かう3語🧩\n今日は「取り組む」「統合する」「並外れた」です。', 'tags': '#英検準1級 #英単語 #ビジネス英語', 'items': [(421, 'tackle', '(問題に)取り組む', '取り組む', '私たちはごみの問題に取り組んでいる。', 'We are tackling the problem of waste.', ['tackle a problem の形', 'deal with より積極的な響き', 'ラグビーの「タックル」も同じ語']), (422, 'integrate', '統合する、溶けこませる', '統合する', '2つの部署は1つに統合された。', 'The two departments were integrated into one.', ['integrate A into B の形', '名詞 integration は「統合」', '社会に「溶けこむ」の意味にも']), (423, 'exceptional', '並外れた、例外的な', '並外れた', '彼女は並外れた記憶力を持っている。', 'She has an exceptional memory.', ['名詞 exception は「例外」', 'with the exception of A で「Aを除いて」', 'excellent より「めったにない」感じ'])]},
]

REELS += [
    {'intro': '台無しと非難の3語🌧\n今日は「流行」「非難」「台無しにする」です。', 'tags': '#英検準1級 #英単語 #語彙力', 'items': [(424, 'epidemic', '(伝染病の)流行', '流行', 'インフルエンザの流行で学校が休みになった。', 'The schools were closed because of a flu epidemic.', ['an epidemic of A で「Aのまん延」(比喩にも)', 'pandemic は世界規模の流行', '形容詞として epidemic disease とも']), (425, 'accusation', '非難、告発', '非難', '彼はその非難を否定した。', 'He denied the accusation.', ['動詞 accuse A of B は「AをBで責める」', 'make an accusation against A の形', 'false accusation で「ぬれぎぬ」']), (426, 'spoil', '台無しにする、甘やかす', '台無しにした', '雨がピクニックを台無しにした。', 'The rain spoiled our picnic.', ['子どもを「甘やかす」の意味も', '食べ物が「傷む」(自動詞)にも', 'a spoiled child で「甘やかされた子」'])]},
    {'intro': '相談と引っ越しの3語🧳\n今日は「相談」「移住する」「疲れ果てさせる」です。', 'tags': '#英検準1級 #単語帳 #英語学習', 'items': [(427, 'consultation', '相談、診察', '相談', '弁護士との相談の予約をとった。', 'I made an appointment for a consultation with a lawyer.', ['動詞 consult A は「Aに相談する」', 'in consultation with A で「Aと相談して」', '病院の「診察」の意味でも出る']), (428, 'immigrate', '(他国から)移住する', '移住した', '彼の家族は10年前にカナダへ移住した。', 'His family immigrated to Canada ten years ago.', ['immigrate to A(入ってくる側から見る)', 'emigrate from A は「出ていく」側', '名詞 immigration は「移民・入国管理」']), (429, 'exhaust', '疲れ果てさせる、使い果たす', '疲れ果てた', '長い会議で私は疲れ果てた。', 'The long meeting exhausted me.', ['be exhausted で「疲れ果てている」', '資源などを「使い果たす」の意味も', '車の「排気ガス」は exhaust fumes'])]},
    {'intro': '育ちと体の3語🩺\n今日は「育ち」「怠る」「処方する」です。', 'tags': '#英検準1級 #英単語 #大学受験', 'items': [(430, 'upbringing', '育ち、しつけ', '育ち', '彼女の礼儀正しさは育ちのおかげだ。', 'Her good manners come from her upbringing.', ['bring up(育てる)から', 'a strict upbringing で「厳しいしつけ」', 'ふつう数えない名詞として使う']), (431, 'neglect', '怠る、放っておく', 'ほったらかしにした', '彼は庭をほったらかしにした。', 'He neglected his garden.', ['neglect to do で「〜するのを怠る」', '名詞も同じ形 neglect(怠慢)', '形容詞 negligent は「不注意な」']), (432, 'prescribe', '処方する', '処方した', '医者は私に薬を処方した。', 'The doctor prescribed some medicine for me.', ['名詞 prescription は「処方箋」', 'prescribe A for B の形', '「規定する」の意味もある'])]},
    {'intro': '発見と見通しの3語🔦\n今日は「ためになる」「掘り出す」「見込み」です。', 'tags': '#英検準1級 #長文読解 #英単語', 'items': [(433, 'informative', 'ためになる、有益な', 'ためになった', 'その講演はとてもためになった。', 'The lecture was very informative.', ['動詞 inform(知らせる)から', 'useful より「知識が増える」感じ', 'informal(くだけた)と見まちがえない']), (434, 'unearth', '掘り出す、明るみに出す', '掘り出した', '作業員が古いつぼを掘り出した。', 'The workers unearthed an old pot.', ['un + earth(土から出す)', '秘密を「明るみに出す」にも', 'dig up とほぼ同じ']), (435, 'prospect', '見込み、展望', '見込み', '明日は雨の見込みはほとんどない。', 'There is little prospect of rain tomorrow.', ['prospect of A / prospect that SV の形', '複数形 prospects で「将来性」', '形容詞 prospective は「将来の・見込みのある」'])]},
    {'intro': '原因と義務の3語🛣\n今日は「生じる」「義務」「迂回させる」です。', 'tags': '#英検準1級 #英単語 #TOEIC', 'items': [(436, 'stem', '(〜から)生じる', '生じている', 'その問題は誤解から生じている。', 'The problem stems from a misunderstanding.', ['stem from A の形で覚える', '名詞は植物の「茎」', 'result from とほぼ同じ意味']), (437, 'obligation', '義務', '義務', 'あなたには参加する義務はない。', 'You are under no obligation to attend.', ['be under an obligation to do の形', '動詞 oblige は「義務を負わせる」', '形容詞 obligatory は「義務的な」']), (438, 'divert', '迂回させる、(注意を)そらす', '迂回させられた', '事故のため、車の流れは迂回させられた。', 'Traffic was diverted because of the accident.', ['divert A from B で「AをBからそらす」', '注意を「そらす」にも使う', '名詞 diversion は「迂回路・気晴らし」'])]},
    {'intro': '続く・住む・治める3語🏰\n今日は「維持する」「住宅の」「治世」です。', 'tags': '#英検準1級 #語彙力 #大学受験', 'items': [(439, 'sustain', '維持する、支える', '維持する', 'その会社は成長を維持するのに苦労している。', 'The company is having trouble sustaining its growth.', ['形容詞 sustainable は「持続可能な」', 'SDGs の S は sustainable', 'けがを「負う」の意味も(sustain an injury)']), (440, 'residential', '住宅の、居住の', '住宅地', 'このあたりは静かな住宅地だ。', 'This is a quiet residential area.', ['residential area で「住宅地」', '名詞 resident は「住民」', 'residence は「住まい・居住」']), (441, 'reign', '治世、統治する', '治世', 'その王の治世は40年続いた。', "The king's reign lasted forty years.", ['動詞としても使う(reign over A)', 'rain・rein と同じ発音(レイン)', 'g は読まない'])]},
    {'intro': '気持ちがゆれる3語😤\n今日は「板ばさみ」「大げさに言う」「いらいらさせる」です。', 'tags': '#英検準1級 #英単語 #英会話', 'items': [(442, 'dilemma', '板ばさみ、ジレンマ', '板ばさみ', '私は仕事と家族の板ばさみになった。', 'I faced a dilemma between work and family.', ['face a dilemma の形', 'be in a dilemma で「板ばさみの状態」', 'di(2つ)の選択肢のどちらもつらい']), (443, 'overstate', '大げさに言う', '大げさに言う', '彼はいつも自分の手柄を大げさに言う。', 'He always overstates his achievements.', ['反対は understate(控えめに言う)', 'exaggerate とほぼ同じ', 'It is hard to overstate A で「Aはいくら強調してもしきれない」']), (444, 'irritate', 'いらいらさせる', 'いらいらさせる', '彼の大きな声は私をいらいらさせる。', 'His loud voice irritates me.', ['be irritated by A で「Aにいらいらする」', '肌を「ひりひりさせる」の意味も', 'annoy とほぼ同じ'])]},
]

REELS += [
    {'intro': '紙一重の3語🤝\n今日は「提携」「ほめ言葉」「かろうじて」です。', 'tags': '#英検準1級 #英単語 #語彙力', 'items': [(445, 'alliance', '同盟、提携', '提携', 'その2社は提携を結んだ。', 'The two companies formed an alliance.', ['form an alliance で「同盟・提携を結ぶ」', '名詞 ally は「味方・同盟国」', 'in alliance with A で「Aと協力して」']), (446, 'compliment', 'ほめ言葉', 'ほめ言葉', '彼女のほめ言葉で、最高の一日になった。', 'Her compliment made my day.', ['pay A a compliment で「Aをほめる」', 'complement(補うもの)とつづりが1字ちがい', '形容詞 complimentary は「無料の」の意味も(TOEIC 頻出)']), (447, 'narrowly', 'かろうじて、危うく', 'かろうじて', '私はかろうじて事故を避けた。', 'I narrowly avoided an accident.', ['narrowly escape / miss の形が多い', '形容詞 narrow は「せまい・きわどい」', 'a narrow escape で「危機一髪」'])]},
    {'intro': '乱れと栄えの3語🏙\n今日は「混乱させる」「繁栄する」「理不尽な」です。', 'tags': '#英検準1級 #英単語 #ニュース英語', 'items': [(448, 'disrupt', '混乱させる、中断させる', '乱した', '大雪が電車の運行を乱した。', 'Heavy snow disrupted train services.', ['disrupt services / traffic の形でニュースによく出る', '名詞 disruption は「混乱・中断」', '形容詞 disruptive は「破壊的な・迷惑な」']), (449, 'prosper', '繁栄する', '栄えた', 'その町は観光のおかげで栄えた。', 'The town prospered thanks to tourism.', ['名詞 prosperity は「繁栄」', '形容詞 prosperous は「繁栄している」', 'thrive / flourish とほぼ同じ']), (450, 'irrational', '理不尽な、不合理な', '理不尽な', '彼の理不尽な要求に、みんなが困った。', 'Everyone was troubled by his irrational demands.', ['反対は rational(理にかなった)', 'ir- は否定(irregular・irrelevant も)', 'an irrational fear で「根拠のない恐怖」'])]},
    {'intro': '大きな変化の3語🌀\n今日は「壊滅させる」「事実上」「移動のしやすさ」です。', 'tags': '#英検準1級 #単語帳 #大学受験', 'items': [(451, 'devastate', '壊滅させる、打ちのめす', '壊滅させた', '台風がその村を壊滅させた。', 'The typhoon devastated the village.', ['受け身 be devastated で「ひどく落ちこむ」', '形容詞 devastating は「壊滅的な」', 'destroy より被害が大きいイメージ']), (452, 'virtually', '事実上、ほとんど', '事実上', 'その仕事は事実上終わっている。', 'The work is virtually finished.', ['almost とほぼ同じ意味', 'virtual reality の virtual は「仮想の」', 'virtually impossible で「ほとんど不可能」']), (453, 'mobility', '移動のしやすさ、流動性', '移動のしやすさ', 'この車いすは、お年寄りの移動のしやすさを高める。', 'This wheelchair improves mobility for older people.', ['形容詞 mobile は「動きやすい・移動式の」', 'social mobility で「社会的な流動性」', '動詞 mobilize は「動員する」'])]},
    {'intro': '仕事と旅の3語🧳\n今日は「修正する」「ノルマ」「異国風の」です。', 'tags': '#英検準1級 #ビジネス英語 #英単語', 'items': [(454, 'modify', '修正する、変更する', '修正した', '私たちは計画を少し修正した。', 'We modified the plan slightly.', ['change より「部分的に手を加える」', '名詞 modification は「修正」', 'genetically modified で「遺伝子組み換えの」']), (455, 'quota', '割り当て、ノルマ', 'ノルマ', '彼は今月の販売ノルマを達成した。', 'He met his sales quota this month.', ['meet / reach a quota で「ノルマを達成する」', '日本語の「ノルマ」はロシア語から。英語では quota', 'import quota で「輸入割当」']), (456, 'exotic', '異国風の、珍しい', '異国風の', 'その店は異国風の果物を売っている。', 'That shop sells exotic fruits.', ['「外国から来た珍しい」というイメージ', 'exotic animals で「珍しい外国の動物」', 'foreign より「魅力的・珍しい」感じが強い'])]},
    {'intro': '食と仕事場の3語🏭\n今日は「保存料」「監督する」「騒ぎ」です。', 'tags': '#英検準1級 #英単語 #TOEIC', 'items': [(457, 'preservative', '保存料', '保存料', 'このパンには保存料が入っていない。', 'This bread contains no preservatives.', ['動詞 preserve は「保存する・守る」', '名詞 preservation は「保存・保護」', 'additive は「添加物」']), (458, 'oversee', '監督する', '監督している', '彼女は新しい工場の建設を監督している。', 'She is overseeing the construction of the new factory.', ['supervise とほぼ同じ', 'overlook(見落とす)と混同しない', '名詞 overseer は「監督者」']), (459, 'disturbance', '騒ぎ、妨げ', '騒ぎ', '夜中の騒ぎで目が覚めた。', 'A disturbance in the middle of the night woke me up.', ['動詞 disturb は「じゃまする」', 'Do not disturb で「起こさないでください」', 'cause a disturbance で「騒ぎを起こす」'])]},
    {'intro': '見分ける力の3語🔎\n今日は「有能な」「代わりに使う」「区別する」です。', 'tags': '#英検準1級 #語彙力 #英語学習', 'items': [(460, 'competent', '有能な、能力のある', '有能な', '彼は有能な弁護士だ。', 'He is a competent lawyer.', ['competent at / in A で「Aが得意な」', '名詞 competence は「能力」', '反対は incompetent(無能な)']), (461, 'substitute', '代わりに使う、代わりの人・物', '代わりに', '砂糖の代わりに、はちみつを使った。', 'I substituted honey for sugar.', ['substitute A for B で「Bの代わりにAを使う」(順番に注意)', '名詞で「代わりの人・物」(a substitute teacher)', 'replace A with B と語順が逆']), (462, 'distinguish', '区別する', '区別できない', '私はあの双子を区別できない。', "I can't distinguish between the twins.", ['distinguish A from B で「AとBを区別する」', 'tell A from B とほぼ同じ', '形容詞 distinguished は「すぐれた・著名な」'])]},
    {'intro': '運命を決める3語⚡\n今日は「〜のおかげと考える」「情熱的な」「運命づける」です。', 'tags': '#英検準1級 #英単語 #長文読解', 'items': [(463, 'attribute', '(AをBの)おかげ・せいと考える', 'おかげだと考えている', '彼は成功を努力のおかげだと考えている。', 'He attributes his success to hard work.', ['attribute A to B の形で覚える', '名詞では「特性・特質」(アクセントが前)', 'be attributed to A で「Aが原因とされる」']), (464, 'passionate', '情熱的な', '情熱を持っている', '彼女は環境問題に情熱を持っている。', 'She is passionate about environmental issues.', ['be passionate about A の形', '名詞 passion は「情熱」', 'enthusiastic とほぼ同じ']), (465, 'doom', '(悪い結果に)運命づける', '失敗する運命だった', 'その計画は最初から失敗する運命だった。', 'The plan was doomed to fail from the start.', ['be doomed to do で「〜する運命にある」(悪い結果)', '名詞 doom は「破滅・悪い運命」', 'fate より悪い結末のイメージ'])]},
]

REELS += [
    {'intro': '前例とことばの3語📜\n今日は「前例」「誤解を招く」「文字どおり」です。', 'tags': '#英検準1級 #英単語 #語彙力', 'items': [(466, 'precedent', '前例、先例', '前例', 'この決定は、よい前例になるだろう。', 'This decision will set a good precedent.', ['set a precedent で「前例を作る」', 'unprecedented は「前例のない」(ニュースでよく出る)', '動詞 precede は「〜に先立つ」']), (467, 'misleading', '誤解を招く', '誤解を招く', 'その広告は誤解を招くと思う。', 'I think the ad is misleading.', ['動詞 mislead は「誤解させる」', 'mislead - misled - misled と変化する', 'a misleading headline で「誤解を招く見出し」']), (468, 'literally', '文字どおり、本当に', '文字どおり', 'そのことわざを、文字どおりに訳さないで。', "Don't translate the proverb literally.", ['形容詞 literal は「文字どおりの」', '会話では「まじで」と強調にも使う', 'literary(文学の)と混同しない'])]},
    {'intro': '発明・疲れ・気持ちの3語💡\n今日は「特許」「疲労」「伝える」です。', 'tags': '#英検準1級 #英単語 #TOEIC', 'items': [(469, 'patent', '特許', '特許', '彼女は新しいかさの特許を取った。', 'She got a patent for a new type of umbrella.', ['apply for a patent で「特許を申請する」', '動詞で「特許を取る」', 'patient(患者・忍耐強い)と混同しない']), (470, 'fatigue', '疲労', '疲労', '運転手は疲労で目を閉じそうだった。', 'The driver almost closed his eyes from fatigue.', ['tiredness よりかたい語', 'eye fatigue で「目の疲れ」', '発音は「ファティーグ」。アクセントは後ろ']), (471, 'convey', '(考え・気持ちを)伝える', '伝えきれない', '言葉では感謝の気持ちを伝えきれない。', "Words can't convey how grateful I am.", ['convey A to B で「AをBに伝える」', '「運ぶ」の意味もある(conveyor belt)', 'communicate より「気持ち・意味を届ける」感じ'])]},
    {'intro': '目標に向かう3語🚀\n今日は「わざと」「欠かせない」「志す」です。', 'tags': '#英検準1級 #単語帳 #英語学習', 'items': [(472, 'intentionally', 'わざと、意図的に', 'わざと', '彼はわざとゲームに負けた。', 'He lost the game intentionally.', ['on purpose・deliberately とほぼ同じ', '名詞 intention は「意図」', '反対は accidentally(うっかり)']), (473, 'indispensable', '欠かせない', '欠かせない', '辞書は私の勉強に欠かせない。', 'A dictionary is indispensable to my studies.', ['essential・vital の言いかえで出る', 'be indispensable to A で「Aに欠かせない」', 'dispense with A は「Aなしですませる」']), (474, 'aspire', '志す、熱望する', '目指している', '彼女は宇宙飛行士を目指している。', 'She aspires to be an astronaut.', ['aspire to do / aspire to A の形で使う', '名詞 aspiration は「志・熱望」', 'an aspiring writer で「作家の卵」'])]},
    {'intro': 'その後と自慢の3語🏙️\n今日は「その後の」「誇る」「欠陥のある」です。', 'tags': '#英検準1級 #英単語 #大学受験', 'items': [(475, 'subsequent', 'その後の', 'その後の', 'その後の検査で、彼は正しいと分かった。', 'Subsequent tests proved that he was right.', ['副詞 subsequently は「その後」', 'subsequent to A で「Aのあとに」', 'consequent(結果として起こる)と混同しない']), (476, 'boast', '誇る、自慢する', '誇る', 'その町は美しい湖を誇る。', 'The town boasts a beautiful lake.', ['場所・施設が主語だと「〜を誇る」', '人が主語だと boast about A「Aを自慢する」', '形容詞 boastful は「自慢げな」']), (477, 'faulty', '欠陥のある', '不良の', '店は不良のトースターを交換してくれた。', 'The store replaced my faulty toaster.', ['名詞 fault は「欠陥・責任」', 'defective とほぼ同じ', 'faulty wiring で「配線の不良」(火事のニュースで出る)'])]},
    {'intro': '力を合わせる3語🤝\n今日は「円滑にする」「協力する」「たまる」です。', 'tags': '#英検準1級 #語彙力 #ビジネス英語', 'items': [(478, 'facilitate', '円滑にする、促進する', '円滑に進める', '共有カレンダーは計画を円滑に進める。', 'A shared calendar facilitates planning.', ['facil- は「簡単な」→「やりやすくする」', '名詞 facilitator は「進行役」', 'facility(施設)も同じ仲間']), (479, 'collaborate', '協力する、共同で取り組む', '共同で作った', '2人の画家が共同でその壁画を作った。', 'The two artists collaborated on the mural.', ['collaborate with 人 on A の形', '名詞 collaboration は日本語の「コラボ」', 'cooperate より「いっしょに作り上げる」感じ']), (480, 'accumulate', 'たまる、蓄積する', 'たまっていた', '机の上にほこりがたまっていた。', 'Dust had accumulated on the desk.', ['accumulate wealth で「富を蓄える」', '名詞 accumulation は「蓄積」', 'gather・build up の言いかえで出る'])]},
    {'intro': '記念ともてなしの3語🎉\n今日は「記念する」「在庫」「もてなし」です。', 'tags': '#英検準1級 #英単語 #TOEIC', 'items': [(481, 'commemorate', '記念する', '記念している', 'その像は村の誕生を記念している。', 'The statue commemorates the birth of the village.', ['celebrate は「祝う」、commemorate は「記憶にとどめる」', '名詞 commemoration は「記念」', 'memo- は「記憶」(memory と同じ)']), (482, 'inventory', '在庫', '在庫', '新しい注文の前に、在庫を確認しよう。', "Let's check our inventory before the next order.", ['take inventory で「棚卸しをする」', 'stock とほぼ同じ', 'TOEIC の店・倉庫の話でよく出る']), (483, 'hospitality', 'もてなし', 'もてなし', '村の人の温かいもてなしに、感動した。', "I was moved by the villagers' warm hospitality.", ['形容詞 hospitable は「もてなし上手な」', 'the hospitality industry は「接客・ホテル業界」', 'hospital(病院)と語源が同じ'])]},
    {'intro': '思いきって動く3語🛠️\n今日は「補強する」「介入する」「思い切った」です。', 'tags': '#英検準1級 #英単語 #長文読解', 'items': [(484, 'reinforce', '補強する、強める', '補強した', '台風の前に、屋根を補強した。', 'We reinforced the roof before the typhoon.', ['名詞 reinforcement は「補強」', '考え・習慣を「強める」にも使う', 'enforce は「(法律を)施行する」']), (485, 'intervene', '介入する、間に入る', '止めに入った', 'けんかになる前に、先生が止めに入った。', 'The teacher intervened before a fight started.', ['intervene in A で「Aに介入する」', '名詞 intervention は「介入」', 'inter(間に)+vene(来る)']), (486, 'drastic', '思い切った、抜本的な', '思い切った', '会社には思い切った変化が必要だ。', 'The company needs a drastic change.', ['drastic measures で「抜本的な対策」', '副詞 drastically は「大幅に」(グラフの説明で便利)', 'dramatic(劇的な)と近い意味'])]},
]

REELS += [
    dict(intro='空と天気の3語☁️\n今日は「湿気」「くもった」「蒸発する」です。', tags='#英検準1級 #英単語 #瞬間英作文',
         items=[
             (508, 'humidity', '湿気、湿度', '湿気', '夏は湿気で、髪が広がる。', 'In summer, my hair gets frizzy because of the humidity.',
              ['形容詞 humid は「蒸し暑い」', 'high humidity で「高い湿度」', 'moisture は「水分、しめり気」']),
             (509, 'overcast', 'くもった、どんよりした', 'くもっていた', '朝から空はどんよりくもっていた。', 'The sky was overcast all morning.',
              ['cloudy より「空一面くもった」', '天気予報で出る語', 'over(上を)+cast(おおう)']),
             (510, 'evaporate', '蒸発する、消えてなくなる', '蒸発した', '日なたで、水たまりはすぐに蒸発した。', 'The puddle evaporated quickly in the sun.',
              ['名詞 evaporation は「蒸発」', '希望・自信が「消える」にも使う', '反対の流れは condense(凝結する)']),
         ]),
    dict(intro='性格を表す3語🙂\n今日は「臆病な」「社交的な」「うぬぼれた」です。', tags='#英検準1級 #英単語 #英会話',
         items=[
             (511, 'timid', '臆病な、内気な', '内気な', 'その内気な子は、母親のうしろに隠れた。', 'The timid child hid behind his mother.',
              ['shy とほぼ同じで、少し「おどおど」した感じ', '名詞 timidity は「臆病」', 'timid about doing で「〜するのをこわがる」']),
             (512, 'outgoing', '社交的な、外向的な', '社交的な', '姉は社交的で、すぐに友だちができる。', 'My sister is outgoing and makes friends easily.',
              ['反対は shy / reserved', 'sociable とほぼ同じ', 'the outgoing president で「退任する社長」の意味も']),
             (513, 'conceited', 'うぬぼれた', 'うぬぼれている', '彼は一度勝っただけで、うぬぼれている。', 'He is conceited after winning only once.',
              ['名詞 conceit は「うぬぼれ」', 'arrogant(横柄な)と近い', '悪い意味でしか使わない']),
         ]),
    dict(intro='お金を管理する3語💰\n今日は「割り当てる」「請求書」「不足」です。', tags='#英検準1級 #TOEIC #ビジネス英語',
         items=[
             (514, 'allocate', '割り当てる、配分する', '割り当てた', '市は、新しい公園に予算を割り当てた。', 'The city allocated money for a new park.',
              ['allocate A to B で「AをBに割り当てる」', '名詞 allocation は「配分」', 'assign は仕事・人を「割り当てる」']),
             (515, 'invoice', '請求書、送り状', '請求書', '今日中に請求書を送ります。', "I'll send you the invoice by the end of today.",
              ['bill とほぼ同じで、商取引で使う', 'TOEIC の頻出語', 'issue an invoice で「請求書を発行する」']),
             (516, 'shortfall', '不足(額)', '不足', '今年は、予算に大きな不足がある。', 'There is a large shortfall in the budget this year.',
              ['a shortfall in A で「Aの不足」', 'shortage は「物の不足」、shortfall は「目標に届かない額」', 'fall short of A は「Aに届かない」']),
         ]),
    dict(intro='手続きを進める3語📝\n今日は「未決の」「許可する」「修正」です。', tags='#英検準1級 #英単語 #長文読解',
         items=[
             (517, 'pending', '未決の、保留中の', '保留中だ', '私の申しこみは、まだ保留中だ。', 'My application is still pending.',
              ['pending approval で「承認待ちの」', '前置詞で「〜まで」の意味も', 'ネットの支払い画面でもよく見る']),
             (518, 'authorize', '許可する、権限を与える', '許可された', '数人の社員だけが、その部屋に入ることを許可されている。', 'Only a few employees are authorized to enter the room.',
              ['be authorized to do で「〜する権限がある」', '名詞 authorization は「許可」', 'authority(権威、当局)と同じ仲間']),
             (519, 'amendment', '修正、改正', '修正', '契約書に、小さな修正が加えられた。', 'A small amendment was made to the contract.',
              ['動詞 amend は「修正する」', '憲法の「修正条項」にも使う', 'make an amendment to A で「Aを修正する」']),
         ]),
    dict(intro='旅に出る3語🧳\n今日は「乗り出す」「人里離れた」「設備」です。', tags='#英検準1級 #英単語 #瞬間英作文',
         items=[
             (520, 'embark', '乗り出す、乗船する', '乗り出した', '彼らは、世界一周の旅に乗り出した。', 'They embarked on a trip around the world.',
              ['embark on A で「Aに乗り出す、Aを始める」', '反対は disembark(下船する)', '新しい仕事・計画を始めるときにも使う']),
             (521, 'secluded', '人里離れた', '人里離れた', '私たちは、人里離れた浜辺で泳いだ。', 'We swam at a secluded beach.',
              ['静かで人目につかない、よい意味で使うことが多い', '動詞 seclude は「引き離す」', 'remote は「遠く離れた」']),
             (522, 'amenity', '(生活を快適にする)設備', '設備', 'そのホテルには、ジムなどの設備がある。', 'The hotel has amenities such as a gym.',
              ['ふつう複数形 amenities で使う', 'ホテルの「アメニティ」は日本語にも', '施設の広告(TOEIC)でよく出る']),
         ]),
    dict(intro='ルールを破る3語⚠️\n今日は「違反」「逆らう」「悪意のある」です。', tags='#英検準1級 #英単語 #ニュース英語',
         items=[
             (523, 'breach', '違反、破ること', '違反', 'それは、明らかな契約違反だ。', 'That is a clear breach of contract.',
              ['a breach of A で「Aの違反」', 'a data breach で「情報漏えい」', 'break と同じ語源']),
             (524, 'defy', '逆らう、無視する', '逆らった', '彼は、親に逆らって家を出た。', 'He defied his parents and left home.',
              ['形容詞 defiant は「反抗的な」', 'defy description で「言葉で言い表せない」', 'disobey とほぼ同じ']),
             (525, 'malicious', '悪意のある', '悪意のある', '悪意のあるメールは、開かないで。', "Don't open malicious emails.",
              ['名詞 malice は「悪意」', 'mal- は「悪い」(malfunction など)', 'malicious software を略して malware']),
         ]),
    dict(intro='不安と希望の3語🌅\n今日は「ひどく恐れる」「不安」「気分を明るくする」です。', tags='#英検準1級 #英単語 #長文読解',
         items=[
             (526, 'dread', 'ひどく恐れる', 'ひどく嫌だ', '月曜の朝が、ひどく嫌だ。', 'I dread Monday mornings.',
              ['dread doing で「〜するのがこわい」', 'fear より「起こる前からびくびく」', '形容詞 dreadful は「ひどい」']),
             (527, 'apprehension', '不安、懸念', '不安', '彼女は、少し不安を感じながら面接に向かった。', 'She went to the interview with some apprehension.',
              ['形容詞 apprehensive は「不安な」', 'anxiety とほぼ同じ', '「逮捕」「理解」の意味もある']),
             (528, 'uplifting', '気分を明るくする', '気分を明るくする', 'その映画は、気分を明るくしてくれる。', 'The movie is uplifting.',
              ['動詞 uplift は「高揚させる」', 'an uplifting story で「元気が出る話」', 'encouraging(はげみになる)と近い']),
         ]),
]


REELS += [
    dict(intro='病気と闘う3語🏥\n今日は「うつりやすい」「苦しめる」「疫病」です。', tags='#英検準1級 #英単語 #瞬間英作文',
         items=[
             (529, 'contagious', '(病気が)うつりやすい', 'うつりやすい', 'このかぜは、とてもうつりやすい。', 'This cold is very contagious.',
              ['infectious とほぼ同じ', '笑い・あくびが「うつる」にも使う(contagious laughter)', '名詞 contagion は「感染」']),
             (530, 'afflict', '苦しめる、悩ます', '苦しめられた', 'その村は、長い間干ばつに苦しめられた。', 'The village was afflicted by drought for years.',
              ['be afflicted with A で「Aに苦しむ」', '名詞 affliction は「苦痛、悩み」', 'trouble より硬い言い方']),
             (531, 'plague', '疫病、悩ます', '悩まされている', 'その会社は、問題続きに悩まされている。', 'The company has been plagued by problems.',
              ['名詞で「疫病、ペスト」', '動詞で「(次々と)悩ます」', 'be plagued by A の受け身でよく出る']),
         ]),
    dict(intro='働きはじめの3語🏢\n今日は「採用」「事務の」「見習い」です。', tags='#英検準1級 #TOEIC #ビジネス英語',
         items=[
             (532, 'recruitment', '採用、新人募集', '採用', '春は、新しい社員の採用の季節だ。', 'Spring is the season for staff recruitment.',
              ['動詞 recruit は「採用する、募集する」', 'a recruitment fair で「就職説明会」', 'hire も「雇う」']),
             (533, 'clerical', '事務の', '事務の', '彼は、事務の仕事をしている。', 'He does clerical work.',
              ['名詞 clerk は「事務員、店員」', 'a clerical error で「事務上のミス」', 'TOEIC の求人広告でよく出る']),
             (534, 'apprentice', '見習い、弟子', '見習い', '彼女は、パン屋の見習いとして働きはじめた。', 'She started working as an apprentice at a bakery.',
              ['名詞 apprenticeship は「見習い期間」', 'a trainee とほぼ同じ', '職人の世界の話でよく出る']),
         ]),
    dict(intro='町で起きた事件の3語🚨\n今日は「強盗」「こわす」「死傷者」です。', tags='#英検準1級 #英単語 #ニュース英語',
         items=[
             (535, 'burglary', '(家への)強盗、空き巣', '空き巣', '昨夜、近所で空き巣があった。', 'There was a burglary in my neighborhood last night.',
              ['人は burglar(空き巣、強盗)', 'robbery は「人から奪う強盗」', '動詞は burglarize / burgle']),
             (536, 'vandalize', '(わざと)こわす、荒らす', '落書きされた', '駅のベンチが、落書きされた。', 'The benches at the station were vandalized.',
              ['名詞 vandalism は「器物損壊」', '人は vandal', '落書き(graffiti)の話でよく出る']),
             (537, 'casualty', '死傷者、犠牲者', '死傷者', 'さいわい、その事故で死傷者は出なかった。', 'Luckily, there were no casualties in the accident.',
              ['ふつう複数形 casualties で使う', '死者だけでなく、けが人もふくむ', 'casual(気軽な)とは別の意味']),
         ]),
    dict(intro='心がゆれる3語😔\n今日は「落ちこんだ」「当惑させる」「びっくりさせる」です。', tags='#英検準1級 #英単語 #長文読解',
         items=[
             (538, 'dejected', '落ちこんだ、しょげた', '落ちこんでいた', '試合に負けて、彼は落ちこんでいた。', 'He looked dejected after losing the game.',
              ['depressed / discouraged と近い', '見た目に出る落ちこみによく使う', 'de-(下へ)+ject(投げる)']),
             (539, 'bewilder', '当惑させる、まごつかせる', '戸惑った', '地図が複雑で、私は戸惑った。', 'I was bewildered by the complicated map.',
              ['be bewildered by A で「Aに戸惑う」', 'confuse より強い', '形容詞 bewildering は「わけがわからない」']),
             (540, 'startle', 'びっくりさせる', 'びっくりした', '大きな音に、猫はびっくりした。', 'The loud noise startled the cat.',
              ['surprise より「どきっとさせる」', 'be startled by A で「Aにびっくりする」', '形容詞 startling は「驚くべき」']),
         ]),
    dict(intro='昔をたどる3語🏺\n今日は「工芸品」「碑文」「民間伝承」です。', tags='#英検準1級 #英単語 #世界史',
         items=[
             (541, 'artifact', '(古代の)工芸品、遺物', '遺物', 'その博物館には、古代の遺物が並んでいる。', 'The museum displays ancient artifacts.',
              ['イギリス英語では artefact', 'art(技術)+fact(作られた)', '考古学の長文で頻出']),
             (542, 'inscription', '刻まれた文字、碑文', '文字が刻まれている', 'その石には、古い文字が刻まれている。', 'The stone has an old inscription on it.',
              ['動詞 inscribe は「刻む、書きこむ」', '本の献呈の言葉にも使う', 'script(書かれたもの)の仲間']),
             (543, 'folklore', '民間伝承、言い伝え', '言い伝え', 'その湖には、竜の言い伝えがある。', 'There is folklore about a dragon in the lake.',
              ['数えられない名詞', 'folk は「人々、民衆の」', 'a folk tale で「民話」']),
         ]),
    dict(intro='水と食べ物の3語🌾\n今日は「干ばつ」「水を引く」「飢饉」です。', tags='#英検準1級 #英単語 #環境問題',
         items=[
             (544, 'drought', '干ばつ', '干ばつ', '今年の夏は、ひどい干ばつだった。', 'There was a severe drought this summer.',
              ['発音は「ドラウト」', 'a severe drought で「ひどい干ばつ」', 'dry と同じ語源']),
             (545, 'irrigate', '(土地に)水を引く', '水を引いた', '農家は、川から畑に水を引いた。', 'The farmers irrigated their fields with river water.',
              ['名詞 irrigation は「かんがい」', '農業・歴史の長文でよく出る', '医療では「(傷を)洗う」の意味も']),
             (546, 'famine', '飢饉', '飢饉', 'その国は、ひどい飢饉に苦しんだ。', 'The country suffered a terrible famine.',
              ['食べ物が国中で足りない状態', 'hunger は「空腹、飢え」', 'drought が原因になることが多い']),
         ]),
    dict(intro='話し方の3語🗣️\n今日は「言いかえる」「おしゃべりする」「言葉による」です。', tags='#英検準1級 #英単語 #英会話',
         items=[
             (547, 'paraphrase', '言いかえる', '言いかえて', 'むずかしい文を、やさしい言葉で言いかえて。', 'Please paraphrase the difficult sentence in simple words.',
              ['para-(そばに)+phrase(言い方)', '要約(summarize)とはちがう', '英検の要約問題・TOEIC の言いかえで大事']),
             (548, 'chatter', 'ぺちゃくちゃしゃべる', 'しゃべっていた', '子どもたちは、ずっとしゃべっていた。', 'The children were chattering all the time.',
              ['名詞で「おしゃべり」', '鳥の「さえずり」にも使う', 'chat よりにぎやかな感じ']),
             (549, 'verbal', '言葉による、口頭の', '口頭の', '口頭の約束だけでは、不安だ。', 'A verbal promise alone is not enough.',
              ['nonverbal で「言葉を使わない」', 'a verbal agreement で「口約束」', 'verb(動詞)と同じ語源']),
         ]),
]



REELS += [
    dict(intro='裁判の3語⚖️\n今日は「訴える」「被告」「嘆願」です。', tags='#英検準1級 #英単語 #ニュース英語',
         items=[
             (550, 'sue', '訴える', '訴えた', '彼は、その会社を訴えた。', 'He sued the company.',
              ['sue A for B で「BのことでAを訴える」', '名詞 lawsuit は「訴訟」', '発音は「スー」']),
             (551, 'defendant', '被告', '被告', '被告は、何も話さなかった。', 'The defendant said nothing.',
              ['反対は plaintiff(原告)', '動詞 defend は「守る、弁護する」', '裁判のニュースでよく出る']),
             (552, 'plea', '嘆願、訴え', '願い', '住民の願いは、聞き入れられなかった。', "The residents' plea was ignored.",
              ['動詞 plead は「嘆願する」', 'plead guilty で「罪を認める」', 'a plea for help で「助けを求める声」']),
         ]),
    dict(intro='生き物のくらしの3語🐄\n今日は「草を食べる」「生息地」「渡り」です。', tags='#英検準1級 #英単語 #環境問題',
         items=[
             (553, 'graze', '(家畜が)草を食べる', '草を食べている', '牛が、丘で草を食べている。', 'Cows are grazing on the hill.',
              ['grass(草)と同じ語源', '「すりむく」の意味もある(graze my knee)', '農業・自然の長文でよく出る']),
             (554, 'habitat', '生息地、すみか', 'すみか', '森は、多くの鳥のすみかだ。', 'The forest is a habitat for many birds.',
              ['habit(習慣)とつづりが似ている', 'natural habitat で「自然の生息地」', '環境問題の長文で頻出']),
             (555, 'migration', '移住、(鳥などの)渡り', '渡り', '秋になると、鳥の渡りが始まる。', 'Bird migration begins in autumn.',
              ['動詞 migrate は「移住する、渡る」', 'immigration は「(外から入る)移住」', '生物・社会の長文でよく出る']),
         ]),
    dict(intro='心の中の3語😶\n今日は「ひどく嫌う」「深く後悔している」「気を取られて」です。', tags='#英検準1級 #英単語 #瞬間英作文',
         items=[
             (556, 'loathe', 'ひどく嫌う', '大嫌いだ', '私は、満員電車が大嫌いだ。', 'I loathe crowded trains.',
              ['hate より強い', 'loathe doing で「〜するのが大嫌い」', '形容詞 loathsome は「いやでたまらない」']),
             (557, 'remorseful', '深く後悔している', '深く後悔していた', '彼は、うそをついたことを深く後悔していた。', 'He was remorseful about telling a lie.',
              ['名詞 remorse は「後悔、良心の呵責」', 'regretful より「罪の意識」が強い', 'feel remorse for A で「Aを悔やむ」']),
             (558, 'preoccupied', '気を取られて、夢中で', '気を取られていた', '彼女は、試験のことで気を取られていた。', 'She was preoccupied with her exam.',
              ['be preoccupied with A の形でよく出る', '名詞 preoccupation は「心配事、夢中」', 'pre-(先に)+occupy(占める)']),
         ]),
    dict(intro='うそと言い訳の3語🤥\n今日は「でっちあげる」「ごまかし」「口実」です。', tags='#英検準1級 #英単語 #長文読解',
         items=[
             (559, 'fabricate', '(話を)でっちあげる', 'でっちあげた', '彼は、遅刻の言い訳をでっちあげた。', 'He fabricated an excuse for being late.',
              ['名詞 fabrication は「でっちあげ」', '「組み立てる、製造する」の意味もある', 'make up とほぼ同じ']),
             (560, 'deception', 'だますこと、ごまかし', 'ごまかし', 'その広告には、ごまかしがあった。', 'There was deception in the advertisement.',
              ['動詞 deceive は「だます」', '形容詞 deceptive は「見かけによらない」', 'trick より硬い言い方']),
             (561, 'pretext', '口実', '口実', '彼は、頭痛を口実に早く帰った。', 'He left early on the pretext of a headache.',
              ['on the pretext of A で「Aを口実に」', 'excuse とほぼ同じ', 'pre-(前に)+text(織る)']),
         ]),
    dict(intro='家族の3語👨‍👩‍👧\n今日は「きょうだい」「孤児」「親近感」です。', tags='#英検準1級 #英単語 #英会話',
         items=[
             (562, 'sibling', 'きょうだい', 'きょうだい', '私には、きょうだいが3人いる。', 'I have three siblings.',
              ['兄弟・姉妹の両方をふくむ', 'sibling rivalry で「きょうだいの張り合い」', 'brothers and sisters の言いかえに便利']),
             (563, 'orphan', '孤児', '孤児', 'その少年は、幼いころに孤児になった。', 'The boy became an orphan at an early age.',
              ['名詞 orphanage は「児童養護施設」', 'be orphaned で「孤児になる」', '物語・伝記の長文でよく出る']),
             (564, 'kinship', '親族関係、親近感', '親近感', '同じ町の出身で、彼に親近感を覚えた。', 'I felt a kinship with him because we came from the same town.',
              ['kin は「親族」', 'feel a kinship with A で「Aに親しみを感じる」', '血のつながりがなくても使える']),
         ]),
    dict(intro='本と文章の3語📚\n今日は「回顧録」「抜粋」「引用する」です。', tags='#英検準1級 #英単語 #英語長文',
         items=[
             (565, 'memoir', '回顧録', '回顧録', 'その元選手は、回顧録を書いた。', 'The former player wrote a memoir.',
              ['memoirs と複数形でも使う', 'memory(記憶)と同じ語源', 'autobiography(自伝)と近い']),
             (566, 'excerpt', '抜粋', '一部', '先生は、その本の一部を読み上げた。', 'The teacher read an excerpt from the book.',
              ['an excerpt from A で「Aからの抜粋」', '動詞で「抜粋する」', '長文の出典の表示にも出る']),
             (567, 'cite', '引用する、例に挙げる', '引用した', '彼は、スピーチで有名な言葉を引用した。', 'He cited a famous saying in his speech.',
              ['名詞 citation は「引用」', 'quote とほぼ同じ', 'site・sight と発音が同じ']),
         ]),
    dict(intro='こわれる3語💥\n今日は「粉々になる」「くずれる」「へこみ」です。', tags='#英検準1級 #英単語 #TOEIC',
         items=[
             (568, 'shatter', '粉々になる、粉々にする', '粉々になった', 'コップが、床に落ちて粉々になった。', 'The glass shattered on the floor.',
              ['夢・希望が「打ち砕かれる」にも使う', 'break より「粉々に」', 'shattered で「くたくたの」(イギリス英語)']),
             (569, 'crumble', 'ぼろぼろにくずれる', 'くずれかけている', 'その古い壁は、くずれかけている。', 'The old wall is crumbling.',
              ['crumb は「パンくず」', '計画・関係が「崩れる」にも使う', 'collapse(倒壊する)と近い']),
             (570, 'dent', 'へこみ、へこませる', 'へこみ', '車のドアに、小さなへこみがある。', 'There is a small dent in the car door.',
              ['動詞で「へこませる」', 'make a dent in A で「Aを少し減らす」', '保険・修理の会話で出る']),
         ]),
]


if __name__ == "__main__":
    import sys
    import quizify_words as qw
    want = {int(x) for x in sys.argv[1:]}
    reels = [r for r in REELS if not want or r["items"][0][0] in want]
    qw.guard("black", [(it[0], it[1]) for r in reels for it in r["items"]])  # 黒で使った単語とかぶっていたら止める
    mr.load_env()
    for r in reels:
        out = OUT / f"black_{r['items'][0][0]}.mp4"
        build(r["items"], out)
        out.with_suffix(".txt").write_text(caption_text(r["items"], r["intro"], r["tags"]) + "\n")
        for it in r["items"]:
            qw.add("black", it[1], no=it[0])
