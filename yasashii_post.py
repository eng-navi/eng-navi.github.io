"""@yasashii.dokkai「やさしい英文読解」にリールを投稿する。トークンは EASY_IG_*(やさしい英文読解)。

    python3 listening_post.py add 1 "2026-11-29 07:30"   # 動画を docs/listening に公開して予約表へ(push は別)
    python3 listening_post.py now 1                      # すぐ投稿(動画は先に push して公開済みのこと)
    python3 listening_post.py run                        # 時間になった予約を投稿(GitHub Actions 用)
キャプション・コメントは TEXTS に毎回書き下ろす(使い回し禁止)。正解と詳しい解説はコメント欄。
"""
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import manga_post as mp
import post

ROOT = Path(__file__).parent
SITE = os.environ.get("SITE_URL", "https://eng-navi.github.io")
SCHEDULE, LOG = ROOT / "yasashii_schedule.json", ROOT / "yasashii_posted.json"  # listening_* はクイズファイ側と紛らわしいので使わない

TEXTS = {  # 回ごとにキャプションとコメント(正解・和訳・解説)を書き下ろす
    1: dict(
        caption="""この文の主語、どこまでかわかる?🔍
What は「〜こと」、that は「〜ということ」。文全体の S・V・C と、カタマリの中の S′・V′・O′ を2段で見れば、英文はやさしく読める。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #英文法 #中学英語 #英語やり直し #大人の英語学習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
What she told me was that the train was late.
彼女が私に言ったのは、電車が遅れているということだった。

━━ 解説 ━━
① 動詞は told と was の2つ。文の動詞は2つ目の was。その手前までが S(What she told me)。
② S のカタマリの中:What が O′、she が S′、told が V′。What は「〜こと」。
③ was のあとの that は「〜ということ」。中は the train(S′)was(V′)late(C′)の完全な文。

✗ 2 は What を「何?」と疑問文のように読んだワナ。2つ目の動詞の前で切れていたら、What は「〜こと」。

📝 動画の英文
What surprised me was that the shop was closed.
私を驚かせたことは、その店が閉まっていたということだった。"""),
}

TEXTS.update({
    2: dict(
        caption="""文頭の Reading、「読んでいる」と訳してない?📖
文の頭の -ing は「〜すること」。主語のカタマリの中の V′・O′・M′ まで、2段の札でやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #動名詞 #中学英語 #英語やり直し #英文法

Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Writing a short diary in English is good practice.
英語で短い日記を書くことは、よい練習だ。

━━ 解説 ━━
① 文頭の Writing は動名詞「〜すること」。文の動詞は is なので、その手前までが S(Writing a short diary in English)。
② カタマリの中:Writing が V′、a short diary が O′、in English が M′(英語で)。
③ is good practice =「よい練習だ」(S = C の文)。

✗ 2 は Writing を「書いている人」と読んだワナ。文頭の -ing のあとに動詞(is)が来たら、-ing のカタマリが主語。

📝 動画の英文
Reading short stories in English is a good way to start.
英語で短い物語を読むことは、始めるのによい方法だ。"""),
    3: dict(
        caption="""この standing、文の動詞?🔍
名詞のうしろの -ing は「〜している」と前の名詞を説明する M。文の動詞は is。主語がどこまでかを、やさしく見分けよう。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #分詞 #中学英語 #英文法 #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
The woman sitting next to Ken is his sister.
ケンの隣に座っている女性は、彼の姉だ。

━━ 解説 ━━
① 動詞に見えるのは sitting と is。-ing の形だけでは文の動詞になれないので、文の V は is。
② The woman のうしろの sitting next to Ken は「ケンの隣に座っている」と The woman を説明する M。主語は The woman。
③ カタマリの中:sitting が V′、next to Ken が M′(場所)。

✗ 2 は sitting を文の動詞(座った)と読んだワナ。名詞のうしろの -ing は「〜している+名詞」。

📝 動画の英文
The man standing by the door is my teacher.
ドアのそばに立っている男の人は、私の先生です。"""),
})

TEXTS.update({
    4: dict(
        caption="""文頭の To、「〜へ」と訳してない?📖
文の頭の To + 動詞は「〜すること」で、主語のカタマリに。中の V′・O′・M′ まで、2段の札でやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #中学英語 #英語やり直し #英文法

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
To learn a new language takes time.
新しい言語を学ぶことは、時間がかかる。

━━ 解説 ━━
① 文頭の To learn は「学ぶこと」(不定詞の名詞的用法)。文の動詞は takes なので、その手前までが S。
② カタマリの中:to learn が V′、a new language が O′。
③ takes time =「時間がかかる」。

✗ 2 は To を「〜するために」と読んだワナ。To 〜 のあとに文の動詞(takes)が来たら、To のカタマリが主語。

📝 動画の英文
To keep a diary every day is not easy.
毎日日記をつけることは、簡単ではない。"""),
    5: dict(
        caption="""what to say、訳せる?🗣
疑問詞 + to + 動詞は「何を〜すべきか」。I don't know のうしろのカタマリ(O)と、中の O′・V′・M′ をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #英語やり直し #中学英語 #英会話

Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Please tell me where to put this box.
この箱を、どこに置けばいいか教えてください。

━━ 解説 ━━
① tell me のあとの where to put this box が O(何を教えてほしいか)。
② 疑問詞 + to 不定詞は「〜すべきか」:where to put =「どこに置くべきか」。
③ 中:to put が V′、this box が O′。

✗ 2 は where を「〜した場所」と読んだワナ。where のあとが to + 動詞なら「どこに〜すべきか」。

📝 動画の英文
I don't know what to say to her.
彼女に何を言うべきか、わからない。"""),
    6: dict(
        caption="""この to、何を説明してる?🔍
名詞のうしろの to + 動詞は「〜するべき+名詞」。文はいったん She has a lot of work で完成。うしろの M のカタマリをやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #中学英語 #英文法 #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
I have no time to watch TV this week.
今週は、テレビを見る時間がない。

━━ 解説 ━━
① I have no time で文はいったん完成(S・V・O)。
② time のうしろの to watch TV this week は「テレビを見る(ための)」と time を説明する M(形容詞的用法)。
③ 中:to watch が V′、TV が O′、this week が M′。

✗ 2 は to を「〜するために」(目的)と読んだワナ。名詞のすぐうしろの to は、まずその名詞を説明していないか考える。

📝 動画の英文
She has a lot of work to finish today.
彼女には、今日終わらせるべき仕事がたくさんある。"""),
})

TEXTS.update({
    7: dict(caption="""この how、「どうやって」で止まってない?📖
how のカタマリは「どのように〜か」で、文の目的語に。中の S′・V′・O′ まで、2段の札でやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #名詞節 #中学英語 #英語やり直し #英文法

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Do you know why the store is closed?
その店がなぜ閉まっているか、知っていますか。

━━ 解説 ━━
① Do you know(知っていますか)のあとの why the store is closed が O。
② 疑問詞のカタマリは「なぜ〜か」。中は the store が S′、is が V′、closed が C′。
③ 語順が「疑問詞+S+V」になっているのがサイン(疑問文の語順ではない)。

✗ 2 は文を2つに切ったワナ。疑問詞のあとが S+V の順なら、名詞のカタマリ。

📝 動画の英文
I don't know how she solved the problem.
彼女がどのようにその問題を解いたのか、わからない。"""),
    8: dict(caption="""文頭の Whether、「天気」じゃないよ☁️
主語の Whether のカタマリは「〜かどうか」。文の動詞 is を見つければ、主語の終わりがわかる。やさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #名詞節 #英文法 #英語やり直し #中学英語

Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Whether he comes or not doesn't matter.
彼が来るかどうかは、問題ではない。

━━ 解説 ━━
① 文の動詞は doesn't matter(問題ではない)。その手前までが S。
② S の Whether 〜 or not は「〜かどうか」。中は he が S′、comes が V′。
③ matter は動詞で「重要である」。

✗ 2 は Whether を「〜でも〜でなくても」と読んだワナ。Whether のカタマリが主語なら「〜かどうか」。

📝 動画の英文
Whether we win or lose is not important.
勝つか負けるかは、大切ではない。"""),
    9: dict(caption="""この if、「もし」と訳してない?🔍
asked や wonder のうしろの if は「〜かどうか」。ask 人 if 〜 の形と、カタマリの中の S′・V′・O′ をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #英文法 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
I wonder if it will rain tomorrow.
明日、雨が降るかどうか気になる。

━━ 解説 ━━
① wonder(〜かなと思う)のうしろの if 〜 が O。
② 動詞のうしろ(O の位置)の if は「〜かどうか」。中は it が S′、will rain が V′。
③ 「もし〜なら」の if は、文の飾り(M)のとき。

✗ 2 は if を「もし」と読んだワナ。動詞のすぐあとの if は「〜かどうか」。

📝 動画の英文
My sister asked me if I could help her.
姉は私に、手伝ってくれるかどうかたずねた。"""),
    10: dict(caption="""この who、「だれ?」と訳してない?🔍
名詞のすぐあとの who は「どんな人か」の説明。長い主語の中の S′・V′ と、文の動詞 is の見つけ方をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #関係代名詞 #中学英語 #英語やり直し #大人の英語学習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 2
The girl who is singing is my cousin.
歌っている女の子は、わたしのいとこだ。

━━ 解説 ━━
① The girl のすぐあとの who is singing は「どんな女の子か」の説明。
② 文の動詞は2つ目の is。The girl から singing までが S。

✗ 1 は who is singing を文の動詞とつなげたワナ。名詞のあとの who は、その名詞の説明。

📝 動画の英文
The man who lives next door is a doctor.
となりに住んでいる男性は、お医者さんだ。"""),
    11: dict(caption="""この that、「あれ」と訳してない?🔍
think や say のうしろの that は「〜ということ」。思った内容のカタマリ(O)と、中の S′・V′・C′ をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #英文法 #中学英語 #英語やり直し #英語学習

Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
She said that the meeting was canceled.
彼女は、会議が中止になったと言った。

━━ 解説 ━━
① said(言った)のうしろの that 〜 が O「〜ということ」。
② カタマリの中は the meeting が S′、was canceled が V′(中止された)。

✗ 2 は that を「あの」と読んだワナ。動詞のすぐあとの that のうしろに SV が来たら「〜ということ」。

📝 動画の英文
I think that this book is too difficult for beginners.
この本は、初心者にはむずかしすぎると思う。"""),
    12: dict(caption="""この when、「いつ?」と訳してない?🔍
文頭の When 〜, は「〜したとき」という文の飾り(M)。カンマのあとの本当の主語と動詞を見つけるコツをやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #接続詞 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 2
Call me when you arrive at the station.
駅に着いたら、わたしに電話して。

━━ 解説 ━━
① Call me(電話して)のあとの when 〜 は「〜したとき」という飾り(M)。
② 「いつ着くか」と訳すのは、know や tell の目的語になっているとき。

✗ 1 は when を「いつ〜か」と読んだワナ。

📝 動画の英文
When I got home, my dog was sleeping on the sofa.
家に帰ったとき、うちの犬はソファで眠っていた。"""),
    13: dict(caption="""is のあとの to、「〜へ」と訳してない?🔍
is のうしろの to 〜 は「〜すること」。夢や計画の中身を言う形と、カタマリの中の V′・O′ をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #中学英語 #英語やり直し #大人の英語学習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
His plan is to study abroad next year.
彼の計画は、来年留学することだ。

━━ 解説 ━━
① His plan is のうしろの to study 〜 が C「〜すること」。
② 計画の中身=来年留学すること。

✗ 2 は to を「〜するために」と読んだワナ。is のすぐあとの to は「〜すること」。

📝 動画の英文
My dream is to open a small café.
わたしの夢は、小さなカフェを開くことだ。"""),
    14: dict(caption="""文のうしろの to、なんのため?🔍
文ができあがったあとの to 〜 は「〜するために」。目的を説明する形と、中の V′・O′ をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #中学英語 #英語やり直し #英語学習

Music: Jasmine / 92elm — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 2
She went to the library to return a book.
彼女は、本を返すために図書館へ行った。

━━ 解説 ━━
① She went to the library で文はできあがっている。
② そのあとの to return a book は「本を返すために」(目的の M)。

✗ 1 は to return を図書館の説明とつなげたワナ。

📝 動画の英文
I got up early to catch the first train.
始発電車に乗るために、早く起きた。"""),
    15: dict(caption="""at のうしろの -ing、「〜している」と訳してない?🔍
前置詞のうしろの -ing は「〜すること」。good at 〜ing / interested in 〜ing の形をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #動名詞 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
He is interested in learning Korean.
彼は、韓国語を学ぶことに興味がある。

━━ 解説 ━━
① be interested in 〜 =「〜に興味がある」。
② 前置詞 in のうしろの learning は「学ぶこと」(動名詞)。

✗ 2 は learning を「学んでいる」、interested を「おもしろい」と読んだワナ。

📝 動画の英文
She is good at drawing animals.
彼女は、動物を描くことがじょうずだ。"""),
    16: dict(caption="""homework to do、「宿題をするために」と訳してない?🔍
名詞のすぐうしろの to は「〜するべき」「〜するための」。前の名詞を説明する to をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #不定詞 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
She needs something to drink.
彼女は、なにか飲むものが必要だ。

━━ 解説 ━━
① something to drink =「飲むための何か」→「飲みもの」。to drink が something を説明。
② 動詞は needs(現在形)。

✗ 2 は to を「〜するために」と読み、時制も過去にしたワナ。

📝 動画の英文
I have a lot of homework to do.
わたしには、やるべき宿題がたくさんある。"""),
    17: dict(caption="""文の頭の Walking、「歩いている」と訳してない?🔍
文の頭の -ing は「〜すること」で主語になる。動詞の is を見つけて、やさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #動名詞 #英文法 #英語やり直し #社会人の英語

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Cooking for friends makes me happy.
友だちのために料理することは、わたしを幸せにする。

━━ 解説 ━━
① 文の頭の Cooking は「料理すること」(動名詞)で主語。
② 動詞は makes。make 人 happy =「人を幸せにする」。

✗ 2 は Cooking を「料理人」と読んだワナ。

📝 動画の英文
Walking every day is good for your health.
毎日歩くことは、健康によい。"""),
    18: dict(caption="""tomorrow なのに will rain じゃないの?🔍
「もし〜なら」の if の中は、未来のことでも現在形。中学英語でつまずきやすい1文をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文法 #if #中学英語 #英語やり直し #英検3級

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
If you finish early, please call me.
もし早く終わったら、電話してね。

━━ 解説 ━━
① If you finish early =「もし早く終わったら」。これからのことでも現在形 finish。
② please call me =「電話してね」(お願い)。

✗ 2 は過去の話・過去の行動として読んだワナ。

📝 動画の英文
If it rains tomorrow, we will stay home.
もし明日雨が降ったら、わたしたちは家にいる。"""),
    19: dict(caption="""as tall as、「〜より背が高い」と訳してない?🔍
as 〜 as は「同じくらい〜」。うしろの as は比べる相手を表す。中学英語の比較をやさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #比較 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
This box is as heavy as that one.
この箱は、あの箱と同じくらい重い。

━━ 解説 ━━
① as heavy as 〜 =「〜と同じくらい重い」。
② that one = that box(同じ名詞のくり返しを one で)。

✗ 2 は比較級(heavier than)と取り違えたワナ。

📝 動画の英文
My brother is as tall as my father.
兄は、父と同じくらい背が高い。"""),
    20: dict(caption="""have been to Kyoto、「京都にいた」と訳してない?🔍
have been to は「行ったことがある」(経験)。three times の回数とあわせて、やさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文法 #現在完了 #中学英語 #英語やり直し #英検3級

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Have you ever been to Hokkaido?
北海道に、行ったことはある?

━━ 解説 ━━
① Have you ever been to 〜? =「〜に行ったことはある?」(経験)。
② ever は「今までに」。

✗ 2 は been を「いる」と読んだワナ。

📝 動画の英文
I have been to Kyoto three times.
わたしは、京都に3回行ったことがある。"""),
    21: dict(caption="""was written by、「書いた」?「書かれた」?🔍
受け身は「〜された」。でも by があるときは「〜が書いた」と訳すと自然。和訳で差がつくコツをやさしく解説。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #受け身 #中学英語 #英語やり直し #社会人の英語

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
This bridge was built 100 years ago.
この橋は、100年前に建てられた。

━━ 解説 ━━
① was built =「建てられた」(受け身)。
② 100 years ago =「100年前に」。

✗ 2 は「建て始めた」と、受け身でない形で読んだワナ。

📝 動画の英文
This song was written by a high school student.
この歌は、高校生が書いた。"""),
    22: dict(caption="""more interesting than、どこと比べてる?🔍
長い形容詞は more 〜、比べる相手は than のあと。中学英語の比較級をやさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #比較級 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
This question is more difficult than the last one.
この問題は、前の問題よりむずかしい。

━━ 解説 ━━
① more difficult than 〜 =「〜よりむずかしい」。
② the last one = the last question(前の問題)。

✗ 2 は as 〜 as(同じくらい)と取り違えたワナ。

📝 動画の英文
This book is more interesting than the movie.
この本は、映画よりおもしろい。"""),
    23: dict(caption="""There are、「そこに」と訳してない?🔍
There is / There are は「〜がある・いる」の合図。主語は are のうしろ。やさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文法 #ThereIs #中学英語 #英語やり直し #英検4級

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
There is a cat under the table.
テーブルの下に、ねこがいる。

━━ 解説 ━━
① There is 〜 =「〜がいる・ある」。There を「そこに」とは訳さない。
② under the table =「テーブルの下に」。

✗ 2 は There を「そこの」と読み、「寝ている」を足したワナ。

📝 動画の英文
There are three parks near my house.
家の近くに、公園が3つある。"""),
    24: dict(caption="""let me use、「わたしを使う」?🔍
let 人 + 動詞の原形 は「人に〜させてくれる」。to がつかない形をやさしく解説します。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #使役動詞 #英文法 #英語やり直し #社会人の英語

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
Please let me know your answer.
あなたの答えを、わたしに教えてください。

━━ 解説 ━━
① let me know =「わたしに知らせて」→「教えてください」。
② let 人 + 動詞の原形 =「人に〜させる(させてくれる)」。

✗ 2 は let を読み落として「知っている」と訳したワナ。

📝 動画の英文
My mother let me use her car.
母は、わたしに車を使わせてくれた。"""),
    25: dict(caption="""am going to visit、「行っている」と訳してない?🔍
be going to + 動詞は「〜するつもり」「〜しそう」。これからの予定を表す形をやさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文法 #begoingto #中学英語 #英語やり直し #英検4級

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
It is going to rain this afternoon.
今日の午後は、雨が降りそうだ。

━━ 解説 ━━
① be going to + 動詞 =「〜しそうだ/〜するつもり」。
② ここは天気なので「降りそうだ」。

✗ 2 は going を「行く」と読んだワナ。

📝 動画の英文
I am going to visit my aunt this weekend.
今週末、おばをたずねるつもりだ。"""),
    26: dict(caption="""because のカタマリ、どこまでか分かる?🔍
because 〜 は「〜なので」という理由の飾り。文の中心(SV)と分けて読むと、英文がすっきり。
正しい訳は 1 か 2 か、コメントで👇

#英文読解 #接続詞 #中学英語 #英語やり直し #大人の英語学習

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
She was happy because she passed the test.
テストに受かったので、彼女はうれしかった。

━━ 解説 ━━
① because 以下が理由 =「テストに受かったので」。
② 文の中心は She was happy。

✗ 2 は理由と結果を逆にしたワナ。

📝 動画の英文
I stayed home because it was raining.
雨が降っていたので、家にいた。"""),
    27: dict(caption="""the tallest building in the city、すぐ訳せる?🔍
-est は「いちばん」。in / of のあとは「どの中で」。中学英語の最上級をやさしく1文で。
正しい訳は 1 か 2 か、コメントで👇

#英文法 #最上級 #中学英語 #英語やり直し #社会人の英語

Music: Golden Age / Walz — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 正解は 1
She is the fastest runner in our class.
彼女は、わたしたちのクラスでいちばん足が速い。

━━ 解説 ━━
① the fastest runner =「いちばん速いランナー」→「いちばん足が速い」。
② in our class =「クラスの中で」。

✗ 2 は比較級(faster than)と取り違えたワナ。

📝 動画の英文
This is the tallest building in the city.
これは、町でいちばん高いビルだ。"""),
})


def use():
    post.load_env()
    os.environ["IG_USER_ID"] = os.environ["EASY_IG_USER_ID"]
    os.environ["IG_ACCESS_TOKEN"] = os.environ["EASY_IG_ACCESS_TOKEN"]


def add(no, at):
    no = int(no)
    src = ROOT / "out" / "yasashii" / f"yasashii_{no:03d}.mp4"
    starts = json.loads(src.with_suffix(".starts.json").read_text())  # カバー=音声の画面(問題)
    dst = ROOT / "docs" / "yasashii" / src.name  # docs/listening はクイズファイの復習ページ
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    key = f"yasashii_{no:03d}"
    items = [s for s in mp.load(SCHEDULE, []) if s["key"] != key]
    items.append({"key": key, "at": at, "video": f"{SITE}/yasashii/{dst.name}", "caption": TEXTS[no]["caption"],
                  "comment": TEXTS[no]["comment"], "thumb_ms": int((starts[1] + 1.2) * 1000), **({"promo": True} if no >= 900 else {})})  # カバー=「聞き取れる?」の画面  # カバー=問題の画面(「この英文、訳せる?」)
    items.sort(key=lambda s: s["at"])
    SCHEDULE.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n")
    print("追加:", key, at, "→ docs/yasashii と yasashii_schedule.json を push してから投稿")


def publish(s):
    use()
    user = os.environ["IG_USER_ID"]
    c = post.api("POST", f"{user}/media", media_type="REELS", video_url=s["video"], caption=post.keep_blank_lines(s["caption"]),
                 share_to_feed="false" if s.get("promo") else "true", thumb_offset=str(s.get("thumb_ms", 12000)))["id"]  # 紹介の回(901〜)はリールのタブだけ(グリッドの並びを守る)
    post.wait_until_ready(c)
    mid = post.api("POST", f"{user}/media_publish", creation_id=c)["id"]
    post.api("POST", f"{mid}/comments", message=post.keep_blank_lines(s["comment"]))
    if not s.get("promo"):  # 紹介の回は YouTube に送らない(ハイライトへの案内が YouTube では通じないため)
        import youtube_buffer  # 同じ動画を YouTube ショートにも(答えは説明欄に。失敗してもインスタは止めない)
        youtube_buffer.send(s["video"], s["caption"] + "\n\n" + s["comment"], topic="yasashii", n=sum(map(ord, s["key"])))
    link = post.api("GET", mid, fields="permalink").get("permalink", "")
    log = mp.load(LOG, {})
    log[s["key"]] = {"media_id": mid, "permalink": link, "posted_at": datetime.now(post.JST).isoformat(timespec="seconds")}
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n")
    print(f"✓ {s['key']} {link}")


def run():
    if os.environ.get("CI"):
        post.git("config", "user.name", "github-actions[bot]")
        post.git("config", "user.email", "41898299+github-actions[bot]@users.noreply.github.com")
    done = mp.load(LOG, {})
    now = datetime.now(post.JST)
    due = [s for s in mp.load(SCHEDULE, []) if s["key"] not in done
           and datetime.strptime(s["at"], "%Y-%m-%d %H:%M").replace(tzinfo=post.JST) <= now]
    if not due:
        print("時間になったやさしい英文読解のリールはありません"); return
    publish(min(due, key=lambda s: s["at"]))
    mp.push([str(LOG)], "やさしい英文読解のリールを投稿")


import daily as _dy  # scripts_daily/yasashii_*.py のキャプション・コメント
TEXTS.update(_dy.load("yasashii")["TEXTS"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add":
        add(sys.argv[2], sys.argv[3])
    elif cmd == "now":
        publish(next(x for x in mp.load(SCHEDULE, []) if x["key"] == f"yasashii_{int(sys.argv[2]):03d}"))
    elif cmd == "run":
        run()
    else:
        done = mp.load(LOG, {})
        for s in mp.load(SCHEDULE, []):
            print(f"{s['at']}  {s['key']}  {'投稿済み' if s['key'] in done else '予約中'}")
