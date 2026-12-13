"""@mimitore.english「聞き取れる英語耳トレ」にリールを投稿する。トークンは EAR_IG_*(リスニング専門)。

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
SCHEDULE, LOG = ROOT / "mimitore_schedule.json", ROOT / "mimitore_posted.json"  # listening_* はクイズファイ側と紛らわしいので使わない

TEXTS = {  # 回ごとにキャプションとコメント(スクリプト・和訳・解説)を書き下ろす
    1: dict(
        caption="""1回で聞き取れる?🎧 TOEIC Part 2
Why で聞かれて Because で答えない?応答問題でよく出る「事情だけ伝える答え方」と、似た音のワナを解説。最後に応用問題もあります。
答えはコメントで(A)(B)(C)👇

#TOEICリスニング #英語耳 #リスニング練習 #TOEIC #英会話

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 Why hasn't the new printer been installed yet?
新しいプリンターは、なぜまだ設置されていないのですか。
(A) It prints in color. カラーで印刷できます。
(B) The technician is coming this afternoon. 技術者が今日の午後に来ます。
(C) Yes, I installed the app. はい、アプリを入れました。

━━ 解説 ━━
Why の質問に、Because を使わず「事情」だけ伝える応答が正解になりやすい。
(A) printer → prints の似た音のワナ。
(C) Why の質問に Yes / No では答えられない。

━━ 応用問題の答え ━━
✅ (B)
🇦🇺 When will the shipment from Osaka arrive?
大阪からの荷物はいつ届きますか。
(A) It was shipped by air. 航空便で送られました。
(B) The supplier hasn't confirmed yet. 仕入れ先がまだ確認していません。
(C) Yes, it arrived safely. はい、無事に届きました。

When に「いつ」で答えず「まだ分からない」と返す形。(A) は shipment → shipped の似た音、(C) は When に Yes で×。

📝 語句
install 設置する / technician 技術者 / shipment 荷物、発送品 / supplier 仕入れ先 / confirm 確認する"""),
}

TEXTS.update({
    2: dict(
        caption="""男性が「言いたいこと」、聞き取れる?🎧 英検リスニング
はっきり言わない会話の「行間」を読む問題。会話に出てきた単語をそのまま使った選択肢がワナになる理由も解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検リスニング #英検準1級 #英語耳 #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (C)

🇬🇧 W: I was planning to go hiking this weekend, but look at this forecast.
今週末はハイキングに行くつもりだったけど、この天気予報を見てよ。
🇺🇸 M: Well, the new art museum downtown just opened.
そうだね、街の新しい美術館がちょうど開いたよ。
Q: What does the man imply?(男性は何をほのめかしていますか)
(A) They should go hiking anyway. とにかくハイキングに行くべきだ。
(B) The forecast is often wrong. 天気予報はよく外れる。
(C) They could visit the museum instead. 代わりに美術館に行けばいい。
(D) The museum is closed this weekend. 美術館は今週末は閉まっている。

━━ 解説 ━━
男性は「やめよう」とは言わず、代わりの行き先を出している → (C)。imply(ほのめかす)の問題は、言葉の裏の「つまり?」を読む。
(D) は会話の museum をそのまま使ったワナ。聞こえた単語が入っている選択肢ほど疑う。

━━ 応用問題の答え ━━
✅ (A)
🇺🇸 M: Do you want to try the new sushi place tonight?
🇬🇧 W: I had sushi for lunch.
Q: What does the woman imply?
(A) She wants to eat something else. 別のものが食べたい。
(B) She loves sushi. お寿司が大好きだ。
(C) She already ate dinner. もう夕食を食べた。
(D) The restaurant is new. その店は新しい。
「お昼にお寿司を食べた」=今夜は別のものがいい、という行間。(D) は会話の new を使ったワナ。

📝 語句
forecast 天気予報 / downtown 街の中心部 / imply ほのめかす / instead 代わりに"""),
    3: dict(
        caption="""3人の会話、誰が何を言った?🎧 TOEIC Part 3
設問に名前があったら「3人目」に集中。申し出の合図 I can 〜 と、聞こえた単語のワナを解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part3 #英語耳 #ビジネス英語

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 W: Ken, Tom, the client now wants the brochure by Thursday instead of Friday.
ケン、トム、クライアントがパンフレットを金曜ではなく木曜までにほしいって。
🇺🇸 Ken: That's a day earlier. The photos haven't been edited yet.
1日早いね。写真がまだ編集できていないよ。
🇬🇧 Tom: I can edit them this afternoon if someone covers my phone calls.
誰かが電話対応を代わってくれるなら、今日の午後に編集できるよ。
Q: What does Tom offer to do?(トムは何をすると申し出ていますか)
(A) Call the client クライアントに電話する
(B) Edit some photos 写真を編集する
(C) Print the brochure パンフレットを印刷する
(D) Change the deadline 締め切りを変える

━━ 解説 ━━
設問に名前(Tom)があるときは3人の会話。Tom の I can edit them 〜 が申し出 → (B)。
(A) は phone calls につられたワナ。(D) 締め切りを変えたのはクライアント。

━━ 応用問題の答え ━━
✅ (A)
🇦🇺 M: The printer on the third floor is jammed again.
🇺🇸 W: I'll call the repair company right away.
Q: What will the woman most likely do next?
(A) Contact a repair service 修理業者に連絡する
(B) Go to the third floor 3階に行く
(C) Buy a new printer 新しいプリンターを買う
(D) Print a report 報告書を印刷する
「次に何をする?」は I'll 〜 を聞く。call the repair company → contact a repair service と言いかえ。

📝 語句
brochure パンフレット / instead of 〜の代わりに / edit 編集する / cover 代わりを務める / jammed (紙が)詰まった"""),
    4: dict(
        caption="""「送りましょうか?」に何て返す?🎧 TOEIC Part 2
Would you like me to 〜? は申し出。同じ単語・似た音のワナを避けて、自然な応答を選ぶコツを解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #TOEICリスニング #Part2 #リスニング練習 #英会話

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 Would you like me to send you the meeting notes?
会議のメモをお送りしましょうか。
(A) The meeting room is on the second floor. 会議室は2階です。
(B) Yes, that would be helpful. はい、助かります。
(C) I sent it yesterday. 昨日送りました。

━━ 解説 ━━
Would you like me to 〜? は「〜しましょうか」という申し出。Yes, that would be helpful. と受け入れる (B) が自然。
(A) は meeting の同じ単語のワナ、(C) は send → sent の似た音のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 Should we take a taxi or the train to the airport?
空港までタクシーと電車、どっちにする?
(A) The flight leaves at noon. 飛行機は正午に出ます。
(B) The train is faster at this hour. この時間なら電車のほうが速いよ。
(C) Yes, I'll take it. はい、それにします。
A or B? の選択疑問文には Yes / No で答えない。(C) は×。

📝 語句
would you like me to 〜 〜しましょうか / meeting notes 会議のメモ / helpful 助かる / at this hour この時間に"""),
})

TEXTS.update({
    5: dict(
        caption="""店員の「2択」、男性はどっちを選んだ?🎧 英検リスニング
「待つか、返金か」を出されたら、相手の答えに集中。refund → money back の言いかえと、出てきた予定のワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検リスニング #英検2級 #英語耳 #英会話

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇦🇺 M: Hi, I bought this jacket last week, but the zipper is already broken.
先週このジャケットを買ったんですが、もうファスナーが壊れてしまって。
🇬🇧 W: I'm sorry. We can repair it by Friday, or give you a full refund.
申し訳ありません。金曜までに修理するか、全額返金できます。
🇦🇺 M: I'm leaving for Canada on Wednesday, so I can't wait that long.
水曜にカナダへ出発するので、そんなに待てません。
🇬🇧 W: I understand. Then I'll process the refund now.
承知しました。では、今すぐ返金の手続きをします。
Q: What will the man most likely get?(男性はおそらく何を受け取りますか)
(A) A repaired jacket on Friday 金曜に修理されたジャケット
(B) His money back 返金
(C) A new jacket in a different color 別の色の新しいジャケット
(D) A discount on his next purchase 次回の買い物の割引

━━ 解説 ━━
店員が「修理か返金か」の2択を出し、男性は「待てない」→ 返金 (B)。refund を money back と言いかえ。
(A) は会話の Friday を使ったワナ。

━━ 応用問題の答え ━━
✅ (A)
🇺🇸 W: Do you want to see the movie tonight or tomorrow?
🇬🇧 M: I have an early meeting tomorrow, so tonight works better.
Q: What does the man suggest?
(A) Watching the movie tonight 今夜映画を見る
(B) Skipping the meeting 会議を休む
(C) Going to the movie tomorrow 明日映画に行く
(D) Meeting early in the morning 朝早く会う
「明日は朝早く会議」→ tonight works better(今夜のほうがいい)。(D) は early / meeting を使ったワナ。

📝 語句
zipper ファスナー / repair 修理する / refund 返金 / process 手続きする / work better(都合が)いい"""),
    6: dict(
        caption="""アナウンスの「目的」はどこで言ってる?🎧 TOEIC Part 4
目的はだいたい最初の1文。however のあとは「例外」。お店の閉店アナウンスで、Part 4 の聞き方を解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part4 #英語耳 #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 Attention, shoppers. Our store will close one hour early today because of the holiday. The pharmacy counter, however, will stay open until nine p.m. as usual.
お客様にお知らせします。本日は祝日のため、当店は1時間早く閉店いたします。ただし、薬局のカウンターは通常どおり午後9時まで営業します。
Q: What is the purpose of the announcement?(このアナウンスの目的は何ですか)
(A) To introduce a new pharmacy 新しい薬局を紹介すること
(B) To announce a change in closing time 閉店時間の変更を知らせること
(C) To advertise a holiday sale 祝日のセールを宣伝すること
(D) To ask shoppers to leave now 客に今すぐ出るよう頼むこと

━━ 解説 ━━
目的は最初の1文 Our store will close one hour early today → 閉店時間の変更 (B)。
(A) 薬局は however のあとの例外の話。(C) は holiday につられたワナ。

━━ 応用問題の答え ━━
✅ (A)
🇺🇸 Good morning, everyone. Before we start today's tour, please turn off your phones. Photos are not allowed inside the gallery.
Q: Who most likely is the speaker?
(A) A tour guide ツアーガイド
(B) A photographer 写真家
(C) A phone salesperson 携帯電話の販売員
(D) A museum visitor 美術館の来館者
start today's tour → ツアーの案内役 (A)。(B)(C) は photos / phones につられたワナ。

📝 語句
attention, shoppers お客様にお知らせします / pharmacy 薬局 / however ただし / as usual いつもどおり / allowed 許可されている"""),
    7: dict(
        caption="""Who で聞かれたら、何で答える?🎧 TOEIC Part 2
Who には「人」で答えるのが基本。場所の答え・Yes で答えるワナを解説します。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 Who's in charge of ordering office supplies?
事務用品の注文は、だれの担当ですか。
(A) On the second shelf. 2番目の棚です。
(B) Maria handles that now. 今はマリアが担当しています。
(C) Yes, I ordered them. はい、私が注文しました。

━━ 解説 ━━
Who には人で答える → 名前で答えた (B)。
(A) は場所の答え(Where 向け)。(C) Who の質問に Yes / No では答えない。

━━ 応用問題の答え ━━
✅ (A)
🇺🇸 Where should I put these boxes?
この箱、どこに置けばいいですか。
(A) Just leave them by the door. ドアのそばに置いておいてください。
(B) About ten boxes. 10箱くらいです。
(C) Tomorrow morning. 明日の朝です。
Where には場所で答える → (A)。(B) は数、(C) は時間の答え。

📝 語句
in charge of 〜の担当で / office supplies 事務用品 / handle 担当する、扱う / shelf 棚"""),
})

TEXTS.update({
    8: dict(caption="""「仕事は私がやる」の本当の意味、わかる?🎧 英検リスニング
依頼は Please がなくても、話し手の気持ちで読む。英検の会話でよく出る「依頼の気持ち」の問題を解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検リスニング #英検2級 #英語耳 #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 W: Are you still working, Tom? I thought you had a doctor's appointment.
まだ働いてるの、トム?病院の予約があると思ってた。
🇬🇧 M: I do, at four. But I haven't finished this report yet.
あるよ、4時に。でもこの報告書がまだ終わってなくて。
🇺🇸 W: I can finish it for you. Your health comes first.
私が仕上げておくよ。体が一番だから。
Q: What does the woman want the man to do?
(A) Finish the report quickly 報告書を早く仕上げる
(B) Go to his appointment 予約(病院)に行く
(C) Call the doctor 医者に電話する
(D) Work until four 4時まで働く

━━ 解説 ━━
「行って」とは言わないが、「仕事は私がやる」=予約に行ってほしい、という気持ち → (B)。
(A) は report、(D) は four を使ったワナ。

━━ 応用問題の答え ━━
✅ (B)
🇦🇺 M: You look tired. Did you sleep last night?
🇬🇧 W: Not really. But I have a test this afternoon.
🇦🇺 M: There's still an hour. The sofa in the break room is free.
Q: What does the man suggest the woman do?
(A) Study for the test (B) Take a short rest (C) Buy a new sofa (D) Leave work early
「まだ1時間ある。休憩室のソファが空いてる」=少し休んだら、という提案 → (B)。

📝 語句
appointment 予約 / come first 一番大事 / break room 休憩室 / suggest 提案する"""),
    9: dict(caption="""質問の形なのに「提案」?🎧 TOEIC Part 3
「Did you try 〜?」は、試してみたら?の意味になることも。発言の意図を問う問題は、前後の発言がカギ。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part3 #英語耳 #ビジネス英語

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 M: The new copier on the second floor keeps jamming.
2階の新しいコピー機、紙づまりばかりするんだ。
🇬🇧 W: Did you try the one in the lobby?
ロビーのは試した?
🇺🇸 M: Good idea. I'll print the handouts there.
いい考えだね。配布資料はそこで印刷するよ。
Q: Why does the woman say, "Did you try the one in the lobby?"
(A) To ask for a repair 修理を頼むため
(B) To suggest another machine 別の機械をすすめるため
(C) To report a delay 遅れを報告するため
(D) To invite him to lunch 昼食に誘うため

━━ 解説 ━━
直前は「紙づまり」、直後は「いい考え。そこで印刷する」。質問の形だが、別の機械をすすめる提案 → (B)。
(A) は紙づまりから想像したワナ。

━━ 応用問題の答え ━━
✅ (A)
🇬🇧 M: The client meeting is at three, and I still need the price list.
🇺🇸 W: Isn't it on the shared drive?
Q: What does the woman imply?
(A) The list may already be available. (B) The meeting has been canceled. (C) The drive is broken. (D) She will call the client.
「共有ドライブにない?」=もうあるかもよ、という意味 → (A)。

📝 語句
copier コピー機 / jam 紙がつまる / handout 配布資料 / shared drive 共有ドライブ / imply ほのめかす"""),
    10: dict(caption="""When で聞かれて、時計の時刻がない答えは?🎧 TOEIC Part 2
When には「時」で答える。Right after lunch のような答え方と、場所・Yes のワナを解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇦🇺 When does the training session start?
研修はいつ始まりますか。
(A) In the main conference room. 大会議室です。
(B) Right after lunch. 昼食のすぐあとです。
(C) Yes, it was very useful. はい、とても役に立ちました。

━━ 解説 ━━
When には時で答える。Right after lunch は時刻ではないが「いつか」を表す → (B)。
(A) は場所(Where 向け)。(C) は Yes で答えて、しかも過去の話なので×。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 Who will lead the workshop tomorrow?
明日のワークショップは、だれが担当しますか。
(A) At nine o'clock. 9時です。
(B) Someone from the sales team. 営業チームのだれかです。
(C) It was canceled last week. 先週中止になりました。
Who には人で答える。名前でなく「営業チームのだれか」でもOK → (B)。

📝 語句
training session 研修 / right after 〜のすぐあと / lead 担当する、率いる / sales team 営業チーム"""),
    11: dict(caption="""パパにバスをすすめられた女性、このあとどうする?🎧 英検リスニング
「次の行動」は最後の発言に出てくる。すすめられたけど断った選択肢のワナを解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検リスニング #英検2級 #英語耳 #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (C)

🇬🇧 W: Dad, can you drive me to the station? My bike has a flat tire.
パパ、駅まで車で送ってくれない?自転車がパンクしちゃって。
🇦🇺 M: Sorry, I'm waiting for a delivery until noon. How about taking the bus?
ごめん、昼まで荷物を待ってるんだ。バスで行ったら?
🇬🇧 W: The bus is too slow. I'll ask Mom when she gets back from the store.
バスは遅すぎる。ママが買い物から帰ってきたら頼んでみる。
Q: What will the woman probably do?
(A) Fix her bike 自転車を直す
(B) Take the bus バスに乗る
(C) Ask her mother for a ride 母親に送ってもらうよう頼む
(D) Wait for a delivery 荷物を待つ

━━ 解説 ━━
次の行動は最後の発言に出てくる。「ママが帰ったら頼んでみる」→ (C)。
(B) はすすめられたが断っている。(D) は父親の予定。

━━ 応用問題の答え ━━
✅ (C)
🇺🇸 M: I left my umbrella at the office, and it's going to rain this evening.
🇺🇸 W: You can borrow mine. I'm staying home tonight anyway.
Q: What will the man probably do?
(A) Go back to the office (B) Buy a new umbrella (C) Use the woman's umbrella (D) Stay home tonight
「私のを借りていいよ」→ 女性の傘を使う (C)。(D) は女性の予定。

📝 語句
flat tire パンク / delivery 配達、荷物 / give 人 a ride 人を車で送る / borrow 借りる"""),
    12: dict(caption="""くつを返しに来た2人、どこにいる?🎧 TOEIC Part 3
場所の問題は、キーワードを集めて決める。「返品=郵便局?」という連想のワナを解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #Part3 #TOEICリスニング #英語耳 #英語学習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (A)

🇺🇸 M: Hi, I'd like to return these shoes. They're a size too small.
すみません、このくつを返品したいんです。ワンサイズ小さくて。
🇺🇸 W: I'm sorry about that. Would you like to exchange them for a larger pair?
申し訳ありません。大きいサイズと交換なさいますか。
🇺🇸 M: Yes, please. And could you check if you have them in black?
はい、お願いします。それと、黒があるか見てもらえますか。
Q: Where most likely are the speakers?
(A) At a shoe store くつ屋
(B) At a post office 郵便局
(C) At a sports stadium 競技場
(D) At a hotel front desk ホテルのフロント

━━ 解説 ━━
return these shoes・サイズ・交換・黒の在庫 → くつ屋 (A)。
(B) は「返す」からの連想のワナ。何かを送る話は出てこない。

━━ 応用問題の答え ━━
✅ (B)
🇬🇧 M: Your room is on the fifth floor, and breakfast is served from seven.
🇺🇸 W: Thank you. Could I also get a late checkout tomorrow?
Q: Where most likely is the conversation taking place?
(A) At a restaurant (B) At a hotel (C) At an airport (D) At a bank
room・breakfast・late checkout → ホテル (B)。(A) は breakfast だけからのワナ。

📝 語句
return 返品する / exchange 交換する / a size too small ワンサイズ小さい / late checkout チェックアウトの延長"""),
    13: dict(caption="""Why で聞かれたのに Because がない答え、選べる?🎧 TOEIC Part 2
理由は Because で始まるとは限らない。meeting と meet の似た音のワナもあわせて解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (A)

🇬🇧 Why is the meeting room locked?
会議室は、なぜかぎがかかっているのですか。
(A) The cleaning staff is inside. 清掃スタッフが中にいます。
(B) At two thirty. 2時半です。
(C) Yes, I'll meet them there. はい、そこで彼らに会います。

━━ 解説 ━━
Why には理由で答える。Because がなくても「清掃中」は理由そのもの → (A)。
(B) は時の答え。(C) は meeting に似た meet を使った似た音のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 Why don't we take a taxi to the airport?
空港までタクシーで行きませんか。
(A) It leaves at six. 6時に出ます。
(B) Good idea, it's raining. いいですね、雨ですし。
(C) I flew there last year. 去年そこへ飛行機で行きました。
Why don't we 〜? は「〜しませんか」という提案。賛成して理由を足す (B)。

📝 語句
locked かぎがかかった / cleaning staff 清掃スタッフ / Why don't we 〜? 〜しませんか"""),
    14: dict(caption="""練習より早く来た男性、その理由は?🎧 英検リスニング
理由は「頼まれたこと」を聞き取る。相手の予定を答えにしてしまうワナも解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検リスニング #英検2級 #英語耳 #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (D)

🇺🇸 W: Kenji, you're early today. Practice doesn't start until four.
ケンジ、今日は早いね。練習は4時からだよ。
🇺🇸 M: I know. Coach asked me to help set up the new nets.
わかってる。コーチに新しいネットの準備を手伝ってって頼まれたんだ。
🇺🇸 W: That's nice of you. I'll bring some drinks later.
えらいね。あとで飲み物を持ってくるね。
Q: Why did the man come early?
(A) To buy some drinks 飲み物を買うため
(B) To practice alone ひとりで練習するため
(C) To meet the woman 女性に会うため
(D) To help prepare the nets ネットの準備を手伝うため

━━ 解説 ━━
「コーチにネットの準備を手伝ってと頼まれた」→ (D)。set up が prepare に言いかえられている。
(A) は女性の予定(あとで飲み物を持ってくる)を使ったワナ。

━━ 応用問題の答え ━━
✅ (B)
🇬🇧 W: Why are you taking the stairs? The elevator is right there.
🇦🇺 M: My doctor told me to walk more every day.
Q: Why is the man using the stairs?
(A) The elevator is broken (B) He wants more exercise (C) He is in a hurry (D) He works on the first floor
「医者に、毎日もっと歩くように言われた」→ 運動のため (B)。

📝 語句
set up 準備する / prepare 準備する / take the stairs 階段を使う / exercise 運動"""),
    15: dict(caption="""カフェが休みの日、何がもらえる?🎧 TOEIC Part 4
お知らせは However のあとに大事な情報が来る。「カフェ=割引」という連想のワナを解説します。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #Part4 #TOEICリスニング #英語耳 #英語学習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 Good morning, shoppers. Our café on the third floor is closed today for repairs.
お客様、おはようございます。3階のカフェは、本日修理のため休業しております。
However, free coffee is available at the information desk on the first floor.
ただ、1階の案内所で無料のコーヒーをお配りしています。
We apologize for any inconvenience.
ご迷惑をおかけして申し訳ありません。
Q: What are listeners offered?
(A) A discount at the café カフェの割引
(B) Free coffee 無料のコーヒー
(C) A map of the store 店内の地図
(D) Free parking 無料の駐車場

━━ 解説 ━━
However のあとの free coffee is available → (B)。
(A) は café からの連想のワナ。カフェは今日は休み。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 Attention, passengers. The ten fifteen train to Hilltown will leave from platform four instead of platform two. Please check the signs before boarding.
Q: What has changed?
(A) The departure time (B) The platform (C) The destination (D) The ticket price
instead of platform two =「2番線ではなく4番線から」→ ホームが変わった (B)。時刻(10:15)は変わっていない。

📝 語句
repairs 修理 / available 利用できる / inconvenience 不便 / instead of 〜の代わりに / boarding 乗車"""),
    16: dict(caption="""Where で聞かれて、Yes で答えていい?🎧 TOEIC Part 2
Where には場所で答える。printer と printed の似た音のワナもあわせて解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (C)

🇦🇺 Where can I find extra paper for the printer?
プリンター用の予備の紙は、どこにありますか。
(A) It's very expensive. とても高いです。
(B) Yes, I printed it this morning. はい、今朝印刷しました。
(C) In the cabinet next to the door. ドアの横の棚の中です。

━━ 解説 ━━
Where には場所で答える → (C)。
(A) は値段の答え。(B) は Yes で答えていて、printed は printer に似た音のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 Where is the nearest bus stop?
いちばん近いバス停はどこですか。
(A) Every ten minutes. 10分おきです。
(B) Just around the corner. 角を曲がってすぐです。
(C) I'll take a taxi, thanks. タクシーに乗ります、ありがとう。
around the corner =「角を曲がったところ」という場所 → (B)。(A) は頻度の答え。

📝 語句
extra 予備の / cabinet 棚、戸棚 / around the corner 角を曲がってすぐ"""),
    17: dict(caption="""歩く?自転車?女性がこれからすることは?🎧 英検リスニング
次の行動は「最後のひとこと」に出る。instead of の聞き落としが命取りになるワナも解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検2級 #英検リスニング #リスニング練習 #英語耳

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 W: Dad, the library closes at six, right? I need to return these books today.
お父さん、図書館って6時に閉まるよね?今日この本を返さなきゃ。
🇦🇺 M: Actually, it closes early on Sundays. You only have twenty minutes.
実は日曜は早く閉まるんだ。あと20分しかないよ。
🇬🇧 W: Then I'd better take my bike instead of walking.
じゃあ、歩かずに自転車で行った方がいいね。
Q: What will the woman probably do next?
(A) Walk to the library 図書館まで歩く
(B) Ride her bike to the library 自転車で図書館に行く
(C) Ask her father to drive 父親に車を頼む
(D) Borrow some new books 新しい本を借りる

━━ 解説 ━━
最後の「歩かずに自転車で」→ (B)。take my bike が ride her bike に言いかえ。
(A) は walking が聞こえたからえらぶワナ。instead of は「〜ではなく」。

━━ 応用問題の答え ━━
✅ (C)
🇺🇸 W: The printer on this floor is broken again.
🇬🇧 M: Use the one upstairs. I'll call someone to fix this one.
Q: What will the man do?
(A) Go upstairs (B) Buy a new printer (C) Call for repairs (D) Print the documents
「修理の人を呼ぶ」→ (C)。上の階へ行くのは女性(A はワナ)。

📝 語句
I'd better 〜した方がいい / instead of 〜ではなく / fix 修理する"""),
    18: dict(caption="""「まだ届かない」を英語で聞き取れる?🎧 TOEIC Part 3
問題点は最初の発言に出る。hasn't arrived → has not been delivered の言いかえと、連想のワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part3 #TOEIC勉強 #英語耳

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 M: Hi, I ordered a desk lamp from your store last week, but it hasn't arrived yet.
先週そちらでデスクライトを注文したのですが、まだ届いていません。
🇺🇸 W: I'm sorry about that. Could you tell me your order number?
申し訳ありません。注文番号を教えていただけますか。
🇺🇸 M: Sure. It's four five two eight.
はい。4528です。
Q: What is the man's problem?
(A) He received the wrong item ちがう品が届いた
(B) His order has not been delivered 注文品が届いていない
(C) The lamp is broken ライトがこわれている
(D) He lost his receipt レシートをなくした

━━ 解説 ━━
問題点は最初の発言に出る。hasn't arrived yet → has not been delivered の言いかえで (B)。
(C) は lamp からの連想のワナ。こわれたとは言っていない。

━━ 応用問題の答え ━━
✅ (B)
🇬🇧 M: Excuse me, I booked a room for two nights, but this receipt shows three.
🇺🇸 W: Oh, let me check that for you right away.
Q: What is the man's problem?
(A) His room is too small (B) He was charged for an extra night (C) He lost his key (D) He wants to stay longer
2泊の予約なのにレシートは3泊 → 1泊分多く請求された (B)。

📝 語句
order 注文(する) / deliver 配達する / book 予約する / charge 請求する"""),
    19: dict(caption="""Why で聞かれたら Because…じゃない!?🎧 TOEIC Part 2
Why don't we は理由ではなく「〜しませんか」の提案。Because で答えるワナと、同じ音のワナを解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 Why don't we take a short break?
少し休憩しませんか。
(A) Because it was broken. こわれていたからです。
(B) Good idea. I'm a little tired. いいですね。少しつかれました。
(C) It's a short story. それは短い話です。

━━ 解説 ━━
Why don't we 〜? は「〜しませんか」という提案 → 賛成で返す (B)。
(A) は Why を理由と思わせて Because で答えるワナ。(C) は short の同じ音のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇦🇺 Why don't you join us for lunch?
一緒にお昼を食べませんか。
(A) Because I was hungry. おなかがすいていたからです。
(B) Thanks, I'd love to. ありがとう、ぜひ。
(C) At the new restaurant. 新しいレストランで。
誘いには「ぜひ」で応じる → (B)。(A) は Because のワナ、(C) は場所の答え。

📝 語句
Why don't we 〜? 〜しませんか / take a break 休憩する / I'd love to ぜひ"""),
    20: dict(caption="""Why don't you…、聞き取れたら一発で解ける🎧 英検リスニング
提案は「Why don't you」のあとにある。数字の two に引っぱられるワナも解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検2級 #英検準2級 #英検リスニング #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇺🇸 W: You look tired, Tom. Did you stay up late again?
トム、つかれてるね。また夜ふかししたの?
🇬🇧 M: Yeah, I was working on my report until two.
うん、2時までレポートをやってたんだ。
🇺🇸 W: Why don't you take a short nap during lunch?
お昼休みに少し仮眠したら?
Q: What does the woman suggest the man do?
(A) Finish his report レポートを終える
(B) Sleep during his lunch break 昼休みに寝る
(C) Go to bed at two 2時に寝る
(D) Eat a bigger lunch 昼食を多めに食べる

━━ 解説 ━━
提案は Why don't you 〜? のあと → 昼に仮眠 (B)。take a nap が sleep に言いかえ。
(C) は two が聞こえたからえらぶワナ。2時は起きていた時間。

━━ 応用問題の答え ━━
✅ (A)
🇬🇧 W: I can't decide what to get Mom for her birthday.
🇦🇺 M: How about some flowers? She loves her garden.
Q: What does the man suggest?
(A) Buying flowers (B) Working in the garden (C) Asking Mom (D) Baking a cake
How about 〜? も提案 → 花を買う (A)。(B) は garden からの連想のワナ。

📝 語句
stay up late 夜ふかしする / take a nap 仮眠する / How about 〜? 〜はどう?"""),
    21: dict(caption="""「次に何をする?」は I'll のあとを聞く🎧 TOEIC Part 3
tell → inform の言いかえと、projector に引っぱられるワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part3 #TOEIC600 #英語耳

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 W: The projector in meeting room B isn't working, and our presentation starts in ten minutes.
会議室Bのプロジェクターが動かなくて、発表まであと10分なの。
🇺🇸 M: Let's move to room C. I'll go tell the clients right now.
C室に移ろう。今すぐお客さんに伝えてくるよ。
Q: What will the man do next?
(A) Fix the projector プロジェクターを直す
(B) Inform the clients 顧客に知らせる
(C) Start the presentation 発表を始める
(D) Book room B B室を予約する

━━ 解説 ━━
次の行動は I'll のあと → 顧客に伝える (B)。tell が inform に言いかえ。
(A) は projector からのワナ。直すとは言っていない。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 W: The chairs we ordered arrived, but two of them are damaged.
🇬🇧 M: I'll call the supplier and ask for replacements.
Q: What will the man do?
(A) Repair the chairs (B) Contact the supplier (C) Return all the chairs (D) Order new tables
call → contact の言いかえ (B)。

📝 語句
inform 知らせる / supplier 仕入れ先 / replacement 代わりの品"""),
    22: dict(caption="""「窓側と通路側どっち?」に Yes はおかしい🎧 TOEIC Part 2
A or B の質問には、どちらかを選んで答える。Yes で答えるワナと連想のワナを解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇦🇺 Would you prefer a window seat or an aisle seat?
窓側と通路側、どちらの席がいいですか。
(A) Yes, I would. はい、そうです。
(B) The window, please. 窓側でお願いします。
(C) It's a nice view. いい景色ですね。

━━ 解説 ━━
A or B の質問には、どちらかを選ぶ → (B)。
(A) は Yes で答えるワナ。(C) は window からの連想のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 Should we meet on Monday or Tuesday?
月曜と火曜、どちらに会いましょうか。
(A) Yes, let's meet. はい、会いましょう。
(B) Tuesday works better for me. 火曜の方が都合がいいです。
(C) At the station. 駅で。
どちらかを選ぶ (B)。(A) は Yes のワナ、(C) は場所の答え。

📝 語句
prefer 〜の方を好む / aisle 通路 / work (予定が)都合がいい"""),
    23: dict(caption="""「かさを置いてきた」、英語で聞き取れる?🎧 英検リスニング
問題点は最初のひとことに出る。left → lost の言いかえと、bus に引っぱられるワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検準2級 #英検2級 #英検リスニング #英語耳

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇬🇧 M: Excuse me, I think I left my umbrella on the bus this morning.
すみません、今朝バスにかさを置いてきてしまったようで。
🇺🇸 W: Which bus were you on?
どのバスに乗っていましたか。
🇬🇧 M: The eight thirty one to the city hall. It's a black one.
市役所行きの8時30分のバスです。黒いかさです。
Q: What is the man's problem?
(A) He missed the bus バスに乗りおくれた
(B) He lost his umbrella かさをなくした
(C) He is late for work 仕事に遅れている
(D) He bought the wrong ticket ちがう切符を買った

━━ 解説 ━━
問題点は最初のひとこと → かさを置いてきた (B)。left が lost に言いかえ。
(A) は bus からのワナ。乗りおくれたとは言っていない。

━━ 応用問題の答え ━━
✅ (A)
🇺🇸 W: Oh no, my phone won't turn on.
🇦🇺 M: Maybe the battery is dead. Here, use my charger.
Q: What is the woman's problem?
(A) Her phone is not working (B) She lost her charger (C) She forgot her password (D) Her phone is too old
won't turn on =「電源が入らない」→ (A)。charger は男性のもの。

📝 語句
leave 置き忘れる / turn on 電源が入る / dead (電池が)切れた"""),
    24: dict(caption="""留守電の「目的」は、どこで言ってる?🎧 TOEIC Part 4
予約の話のあとの move it to Friday がカギ。move → change の言いかえと、doctor のワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part4 #TOEIC勉強 #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (A)

🇺🇸 Hi, this is Laura from Green Dental Clinic. I'm calling about your appointment tomorrow at three.
グリーン歯科のローラです。明日3時のご予約の件でお電話しました。
🇺🇸 Unfortunately, the doctor is sick, so we need to move it to Friday.
あいにく医師が体調をくずしたため、金曜日に変更させてください。
🇺🇸 Please call us back to confirm.
確認のため、折り返しお電話ください。
Q: Why is the speaker calling?
(A) To change an appointment 予約を変更するため
(B) To ask for a payment 支払いを求めるため
(C) To introduce a new doctor 新しい医師を紹介するため
(D) To order supplies 備品を注文するため

━━ 解説 ━━
move it to Friday → change an appointment (A)。
(C) は doctor からの連想のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇬🇧 Hello, this is Mark from the city library. The book you reserved has arrived.
🇬🇧 You can pick it up at the front desk until Sunday.
Q: What is the purpose of the message?
(A) To report a late book (B) To say a book is ready (C) To announce new hours (D) To ask for a donation
予約した本が届いた → 受け取れる (B)。

📝 語句
appointment 予約 / confirm 確認する / reserve 予約する / pick up 受け取る"""),
    25: dict(caption="""Didn't you go…? に「はい」で答えていい?🎧 TOEIC Part 2
否定の質問も、行ったなら Yes。同じ語のワナと、時をずらすワナを解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #TOEIC600

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (A)

🇺🇸 Didn't you go to the conference last week?
先週の会議に行かなかったんですか。
(A) Yes, it was very useful. はい(行きました)、とても役に立ちました。
(B) It's in the conference room. 会議室にあります。
(C) Next week is fine. 来週で大丈夫です。

━━ 解説 ━━
否定の質問でも、行ったなら Yes → (A)。感想まで言えている。
(B) は conference の同じ語のワナ、(C) は時をずらしたワナ。

━━ 応用問題の答え ━━
✅ (A)
🇦🇺 Isn't this your jacket?
これ、あなたの上着じゃないですか。
(A) Yes, thanks for finding it. はい、見つけてくれてありがとう。
(B) It's very cold today. 今日はとても寒いです。
(C) I'll take a size medium. Mサイズにします。
自分のものなら Yes → (A)。(B)(C) は jacket からの連想。

📝 語句
conference 会議 / useful 役に立つ"""),
    26: dict(caption="""I'd love to, but… の「but のあと」が聞けてる?🎧 英検リスニング
ことわるときは but のあとに本当の予定がくる。I'd love to だけで選ぶワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#英検 #英検2級 #英検準2級 #英検リスニング #リスニング練習

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (B)

🇦🇺 M: Are you coming to the barbecue on Saturday, Emma?
エマ、土曜のバーベキューに来る?
🇬🇧 W: I'd love to, but I promised to help my sister move that day.
行きたいけど、その日は妹の引っ越しを手伝う約束をしてるの。
🇦🇺 M: That's too bad. Maybe next time.
残念。また今度ね。
Q: What will the woman do on Saturday?
(A) Go to a barbecue バーベキューに行く
(B) Help her sister move 妹の引っ越しを手伝う
(C) Visit a new house 新しい家をたずねる
(D) Cook for her family 家族に料理する

━━ 解説 ━━
I'd love to, but のあと → 妹の引っ越しの手伝い (B)。
(A) は I'd love to だけを聞いたワナ。

━━ 応用問題の答え ━━
✅ (B)
🇺🇸 W: Can you join the meeting at four?
🇬🇧 M: I wish I could, but I have to pick up my son from school.
Q: What will the man do at four?
(A) Join the meeting (B) Pick up his son (C) Teach a class (D) Call the school
I wish I could, but のあと → 息子のむかえ (B)。

📝 語句
promise 約束する / move 引っ越す / pick up むかえに行く"""),
    27: dict(caption="""「library card を見せて」と言うのはだれ?🎧 TOEIC Part 3
職業はキーワード1つで決まる。books から本屋を選ぶ連想のワナを解説。最後に応用問題も。
答えはコメントで(A)〜(D)👇

#TOEIC #TOEICリスニング #Part3 #TOEIC勉強 #英語耳

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (A)

🇺🇸 M: Good afternoon. I'd like to check out these three books, please.
こんにちは。この3冊を借りたいのですが。
🇺🇸 W: Sure. Can I see your library card?
はい。図書館カードを見せていただけますか。
🇺🇸 M: Here it is. When are they due?
どうぞ。返却日はいつですか。
Q: Who most likely is the woman?
(A) A librarian 図書館員
(B) A bookstore clerk 書店員
(C) A teacher 教師
(D) A bank teller 銀行の窓口係

━━ 解説 ━━
library card / check out(借りる)/ due(返却期限)→ 図書館員 (A)。
(B) は books からの連想のワナ。

━━ 応用問題の答え ━━
✅ (B)
🇬🇧 M: I'd like to send this package to Canada by airmail.
🇺🇸 W: Certainly. Please put it on the scale.
Q: Who most likely is the woman?
(A) A pilot (B) A post office clerk (C) A travel agent (D) A store manager
package / airmail / scale(はかり)→ 郵便局員 (B)。

📝 語句
check out (本を)借りる / due 期限の / scale はかり"""),
    28: dict(caption="""How long の質問に long で答えるのはワナ🎧 TOEIC Part 2
How long には「かかる時間」で答える。同じ音のワナと連想のワナを解説。最後に応用問題も。
答えはコメントで(A)(B)(C)👇

#TOEIC #Part2 #TOEICリスニング #英語学習 #リスニング

Music: Days Off / Matrika — Music from #Uppbeat (free for Creators!)""",
        comment="""✅ 本編の正解は (A)

🇬🇧 How long does it take to get to the airport?
空港まで、どのくらいかかりますか。
(A) About forty minutes by bus. バスで40分ほどです。
(B) It's a long flight. 長いフライトです。
(C) At gate twelve. 12番ゲートです。

━━ 解説 ━━
How long =「どのくらいの時間」→ かかる時間で答える (A)。
(B) は long の同じ音のワナ、(C) は airport からの連想で場所を答えたワナ。

━━ 応用問題の答え ━━
✅ (A)
🇺🇸 How often do you go to the gym?
ジムにはどのくらいの頻度で行きますか。
(A) Twice a week. 週に2回です。
(B) It's near the station. 駅の近くです。
(C) For two hours. 2時間です。
How often は回数・頻度 → (A)。(C) は How long の答え。

📝 語句
take (時間が)かかる / How often どのくらいの頻度で / twice 2回"""),
})


def use():
    post.load_env()
    os.environ["IG_USER_ID"] = os.environ["EAR_IG_USER_ID"]
    os.environ["IG_ACCESS_TOKEN"] = os.environ["EAR_IG_ACCESS_TOKEN"]


def add(no, at):
    no = int(no)
    src = ROOT / "out" / "listening" / f"listening_{no:03d}.mp4"
    starts = json.loads(src.with_suffix(".starts.json").read_text())  # カバー=音声の画面(問題)
    dst = ROOT / "docs" / "mimitore" / src.name  # docs/listening はクイズファイの復習ページ
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    key = f"mimitore_{no:03d}"
    items = [s for s in mp.load(SCHEDULE, []) if s["key"] != key]
    items.append({"key": key, "at": at, "video": f"{SITE}/mimitore/{dst.name}", "caption": TEXTS[no]["caption"],
                  "comment": TEXTS[no]["comment"], "thumb_ms": int((starts[1] + 1.2) * 1000), **({"promo": True} if no >= 900 else {})})  # カバー=「聞き取れる?」の画面  # カバー=問題の画面(「この英文、訳せる?」)
    items.sort(key=lambda s: s["at"])
    SCHEDULE.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n")
    print("追加:", key, at, "→ docs/mimitore と mimitore_schedule.json を push してから投稿")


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
        youtube_buffer.send(s["video"], s["caption"] + "\n\n" + s["comment"], topic="mimitore", n=sum(map(ord, s["key"])))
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
        print("時間になったリスニングリールはありません"); return
    publish(min(due, key=lambda s: s["at"]))
    mp.push([str(LOG)], "リスニングリールを投稿")


import daily as _dy  # scripts_daily/mimitore_*.py のキャプション・コメント
TEXTS.update(_dy.load("mimitore")["TEXTS"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add":
        add(sys.argv[2], sys.argv[3])
    elif cmd == "now":
        publish(next(x for x in mp.load(SCHEDULE, []) if x["key"] == f"mimitore_{int(sys.argv[2]):03d}"))
    elif cmd == "run":
        run()
    else:
        done = mp.load(LOG, {})
        for s in mp.load(SCHEDULE, []):
            print(f"{s['at']}  {s['key']}  {'投稿済み' if s['key'] in done else '予約中'}")
