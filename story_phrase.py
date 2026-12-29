"""フレーズのストーリー(eng_navi):1枚目「この英語、わかる?」(画像)→ 2枚目 答え+例文の動画(🇬🇧女性・男性の音声)。

    .venv-tts/bin/python story_phrase.py build [key ...]  # STORIES の分(キー指定ならその分だけ)を docs/stories/ に書き出す
    python3 story_phrase.py run                     # 予約(story_queue.json)の時間になった分を投稿(GitHub Actions)
    python3 story_phrase.py list

スタンプは使わないので、API で自動投稿できる。
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs" / "stories"
QUEUE = ROOT / "story_queue.json"
LOG = ROOT / "story_posted.json"
W, H, FPS, SR = 1080, 1920, 30, 24000

# (key, 表現, 意味, 例文, 和訳, ひとこと)
STORIES = [
    ("hang_in_there", "Hang in there.", "もう少しの辛抱だよ", "Exams end next week. Hang in there!", "試験は来週で終わり。もう少しだよ!", "がんばってる人への応援のひとこと"),
    ("tell_me_about_it", "Tell me about it.", "ほんとそれ", "This heat is crazy. — Tell me about it.", "この暑さやばいね。— ほんとそれ", "「話して」じゃなく、強い同意"),
    ("just_in_case", "just in case", "念のため", "Take a jacket, just in case.", "念のため上着持っていきな", "出かける前のひとことに"),
    ("drive_me_crazy", "drive me crazy", "イライラさせる", "This slow Wi-Fi is driving me crazy.", "この遅いWi-Fi、ほんとイライラする", "crazy でも「頭がおかしい」じゃないよ"),
    ("couldnt_be_better", "couldn't be better", "最高だよ", "How's your new job? Couldn't be better!", "新しい仕事どう?— 最高!", "これ以上よくなれない=最高"),
    ("what_a_shame", "What a shame!", "それは残念!", "The festival was canceled? What a shame!", "お祭り中止?残念!", "shame=恥 ではなく「残念」"),
    ("stuck_in_traffic", "get stuck in traffic", "渋滞につかまる", "Sorry I'm late. I got stuck in traffic.", "遅れてごめん、渋滞にはまってた", "遅刻の言い訳の定番"),
    ("keep_me_awake", "keep me awake", "目がさえる", "Coffee at night keeps me awake.", "夜にコーヒー飲むと眠れなくなる", "keep+人+状態=〜のままにする"),
    ("free_of_charge", "free of charge", "無料で", "Parking is free of charge after 6 p.m.", "18時以降は駐車無料", "TOEICの定番。free だけでもOK"),
    ("might_as_well", "might as well", "(どうせなら)〜しようか", "The bus is late. We might as well walk.", "バス来ないね。歩いちゃおうか", "「どっちでもいいけど」くらいの軽い提案"),
    ("bring_myself", "can't bring myself to", "〜する気になれない", "I can't bring myself to clean my room.", "部屋を片づける気になれない", "bring myself=自分を連れていく"),
    ("hit_it_off", "hit it off", "すぐ意気投合する", "We hit it off at the party.", "パーティーですぐ意気投合した", "初対面で気が合ったときに"),
    ("on_my_way", "I'm on my way.", "今向かってる", "I'm on my way! Be there in five.", "今向かってる!5分で着く", "待ち合わせの神フレーズ"),
    ("go_viral", "go viral", "バズる", "Her cat video went viral overnight.", "彼女の猫動画、一晩でバズった", "viral=ウイルスのように広がる"),
    ("call_it_a_day", "call it a day", "今日はここまでにする", "It's late. Let's call it a day.", "遅いし、今日はここまでにしよう", "仕事の終わりにひとこと"),
    ("rain_check", "take a rain check", "また今度にする", "Can I take a rain check on dinner?", "夕食、また今度にしてもいい?", "雨で中止の試合の振替券が由来"),
    ("piece_of_cake", "a piece of cake", "楽勝", "The test was a piece of cake.", "テストは楽勝だった", "ケーキ1切れくらい簡単"),
    ("hold_your_horses", "Hold your horses!", "ちょっと落ち着いて", "Hold your horses! We haven't decided yet.", "落ち着いて!まだ決めてないよ", "馬をおさえて=はやる気持ちを抑えて"),
    ("nailed_it", "You nailed it!", "完ぺき!", "Your speech was great. You nailed it!", "スピーチ最高。完ぺき!", "nail=くぎを一発で打ち込む"),
    ("from_what_i_hear", "from what I hear", "聞いたところでは", "From what I hear, the new cafe is great.", "聞いた話だと、新しいカフェすごくいいらしい", "うわさ話の前置きに"),
    ("stay_fit", "stay fit", "健康を保つ", "I walk to work to stay fit.", "健康のために歩いて通勤してる", "fit=体の調子がいい"),
    # ---- 11/16〜25 ----
    ("sleep_on_it", "sleep on it", "一晩考える", "Don't decide now. Sleep on it.", "今決めないで、一晩考えて", "大事な決断の前に"),
    ("my_treat", "It's my treat.", "おごるよ", "Put your wallet away. It's my treat.", "財布しまって、おごるよ", "treat は「ごちそう」"),
    ("no_wonder", "No wonder.", "どうりで", "He didn't sleep? No wonder he's tired.", "寝てないの?どうりで疲れてるわけだ", "納得したときのひとこと"),
    ("up_to_you", "It's up to you.", "君しだいだよ", "Pizza or sushi? It's up to you.", "ピザか寿司?君しだいだよ", "決めてもらうときに"),
    ("cut_corners", "cut corners", "手を抜く", "Don't cut corners on safety.", "安全には手を抜かないで", "角を曲がらず近道する、から"),
    ("on_the_same_page", "on the same page", "考えが一致して", "Let's make sure we're on the same page.", "認識を合わせておこう", "会議でよく使う"),
    ("all_ears", "I'm all ears.", "ちゃんと聞いてるよ", "Tell me what happened. I'm all ears.", "何があったか話して。ちゃんと聞くよ", "全身が耳になるイメージ"),
    ("break_the_ice", "break the ice", "場をなごませる", "A joke can help break the ice.", "冗談は場をなごませるのに役立つ", "初対面の空気をほぐす"),
    ("get_the_hang_of_it", "get the hang of it", "コツをつかむ", "Driving is hard at first, but you'll get the hang of it.", "運転は最初は難しいけど、コツをつかめるよ", "慣れてきたときに"),
    ("better_late", "Better late than never.", "遅くてもやらないよりまし", "I started English at 40. Better late than never!", "40歳で英語を始めた。遅くてもやらないよりまし!", "始めるのに遅すぎることはない"),
    # ---- 11/26〜12/5 ----
    ("on_the_fence", "on the fence", "迷っている", "I'm still on the fence about the trip.", "旅行に行くか、まだ迷っている", "どっちつかずの気持ち"),
    ("my_bad", "My bad.", "ごめん、私のせい", "Oops, I took your seat. My bad.", "あっ、席取っちゃった。ごめん", "軽いミスを認めるとき"),
    ("pull_an_all_nighter", "pull an all-nighter", "徹夜する", "I pulled an all-nighter before the test.", "テストの前に徹夜した", "テスト前によく聞く"),
    ("under_the_weather", "under the weather", "体調がいまいち", "I'm a bit under the weather today.", "今日はちょっと体調がいまいち", "sick よりやわらかい"),
    ("ring_a_bell", "ring a bell", "聞き覚えがある", "His name rings a bell.", "彼の名前、聞き覚えがある", "思い出せそうなとき"),
    ("no_hard_feelings", "No hard feelings.", "恨みっこなしね", "You won fair and square. No hard feelings.", "正々堂々勝ったね。恨みっこなし", "勝負や言い合いのあとに"),
    ("in_a_nutshell", "in a nutshell", "要するに", "In a nutshell, we need more time.", "要するに、もっと時間が必要だ", "話をまとめるとき"),
    ("treat_yourself", "Treat yourself.", "自分にごほうびを", "You worked hard this year. Treat yourself.", "今年がんばったね。自分にごほうびを", "年末にぴったり"),
    ("keep_in_touch", "Let's keep in touch.", "連絡とり合おうね", "I'm moving, but let's keep in touch.", "引っ越すけど、連絡とり合おうね", "別れぎわのひとこと"),
    ("the_more_the_merrier", "The more, the merrier.", "多いほど楽しい", "Can my friend come? — Sure, the more, the merrier!", "友だちも行っていい?— もちろん、多いほど楽しい!", "誘いを歓迎するとき"),
    ("fingers_crossed", "Fingers crossed.", "うまくいきますように", "My test results come out tomorrow. Fingers crossed!", "明日テストの結果が出る。うまくいきますように!", "指を交差させて、幸運を祈るしぐさから"),
    ("slipped_my_mind", "It slipped my mind.", "うっかり忘れてた", "Sorry, your birthday slipped my mind.", "ごめん、誕生日うっかり忘れてた", "forgot よりやわらかい言い方"),
    ("count_me_in", "Count me in.", "わたしも入れて", "A ski trip in January? Count me in!", "1月にスキー旅行?わたしも行く!", "誘いに乗るときのひとこと"),
    ("take_your_time", "Take your time.", "ゆっくりでいいよ", "No rush. Take your time.", "急がなくていいよ。ゆっくりで", "相手をせかさないやさしい一言"),
    ("speak_of_the_devil", "Speak of the devil.", "うわさをすれば", "Speak of the devil, here comes Ken!", "うわさをすれば、ケンが来た!", "悪口じゃなくても使えるよ"),
    ("not_my_cup_of_tea", "It's not my cup of tea.", "わたしの好みじゃない", "Horror movies aren't my cup of tea.", "ホラー映画は好みじゃないんだ", "「紅茶」じゃなく、好みの話"),
    ("running_late", "I'm running late.", "ちょっと遅れそう", "I'm running late. I'll be there in ten minutes.", "ちょっと遅れそう。10分で着くよ", "走ってなくても使えるよ"),
    ("long_time_no_see", "Long time no see.", "久しぶり!", "Long time no see! You look great.", "久しぶり!元気そうだね", "友だち同士のくだけたあいさつ"),
    ("all_set", "I'm all set.", "準備できたよ", "Tickets, passport, charger... I'm all set!", "チケット、パスポート、充電器…準備できた!", "お店で「もう大丈夫です」の意味にも"),
    ("play_it_by_ear", "Let's play it by ear.", "その場で決めよう", "Not sure about the weather. Let's play it by ear.", "天気がわからないし、その場で決めよう", "楽譜なしで弾く=ぶっつけ本番から"),
    ("its_a_deal", "It's a deal.", "それで決まり!", "You cook, and I'll wash the dishes. — It's a deal.", "きみが作って、ぼくが洗う。— それで決まり!", "取り引きじゃなくても使えるよ"),
    ("better_safe_than_sorry", "Better safe than sorry.", "念のため、ね", "Take an umbrella. Better safe than sorry.", "かさ持って行きなよ。念のためね", "後悔するより用心しておこう、の意味"),
    ("easy_does_it", "Easy does it.", "ゆっくり、慎重にね", "Easy does it. That box is full of glasses.", "ゆっくりね。その箱、グラスがいっぱいだから", "あわてる人にかけるひとこと"),
    ("count_on_me", "You can count on me.", "まかせて", "Need help with the party? You can count on me.", "パーティーの手伝い?まかせて", "count on =「たよりにする」"),
    ("you_made_my_day", "You made my day.", "おかげで最高の一日になったよ", "Thanks for the flowers. You made my day.", "お花ありがとう。おかげで最高の一日になったよ", "うれしいことをしてもらったときのひとこと"),
    ("im_beat", "I'm beat.", "もうくたくた", "Eight hours of shopping? I'm beat.", "8時間も買い物?もうくたくた", "beat =「打つ」じゃなく、ヘトヘトのこと"),
    ("im_swamped", "I'm swamped.", "忙しくて手がいっぱい", "Can we talk tomorrow? I'm swamped today.", "明日話せる?今日は手がいっぱいで", "仕事がどっと押し寄せたイメージ"),
    ("bundle_up", "Bundle up.", "あったかくしてね", "It's snowing outside. Bundle up before you go.", "外は雪だよ。出る前にあったかくしてね", "寒い日に家族や友だちにかけるひとこと"),
    ("make_yourself_at_home", "Make yourself at home.", "くつろいでね", "Come on in! Make yourself at home.", "どうぞ入って!くつろいでね", "家に人を招いたときの定番"),
    ("the_thought_that_counts", "It's the thought that counts.", "その気持ちがうれしいよ", "You made this card yourself? It's the thought that counts.", "手作りのカード?気持ちがうれしい", "プレゼントをもらったときのひとこと"),
    ("im_stuffed", "I'm stuffed.", "おなかいっぱい", "No more cake for me, thanks. I'm stuffed.", "ケーキはもう大丈夫、ありがとう。おなかいっぱい", "stuff =「ぎゅうぎゅうに詰める」"),
    ("i_cant_wait", "I can't wait.", "楽しみすぎる!", "We're going skiing next week? I can't wait!", "来週スキーに行くの?楽しみすぎる!", "「待てない」=待ちきれないほど楽しみ"),
    ("get_it_over_with", "Let's get it over with.", "さっさと終わらせよう", "Cleaning day again. Let's get it over with.", "また掃除か。さっさと終わらせよう", "気が重いことの前に言うひとこと"),
    ("lost_track_of_time", "I lost track of time.", "時間を忘れてた", "Sorry! I was gaming and lost track of time.", "ごめん!ゲームしてて時間を忘れてた", "track =「あと」。時間のあとを見失う感じ"),
    ("tip_of_my_tongue", "It's on the tip of my tongue.", "のどまで出かかってる", "What's his name? It's on the tip of my tongue.", "名前は?のどまで出かかってる", "英語では「のど」ではなく「舌の先」"),
    ("time_flies", "Time flies.", "時間がたつのは早いね", "It's December 31 already. Time flies!", "もう12月31日。時間がたつのは早いね!", "fly =「飛ぶ」。時間が飛ぶように過ぎる"),
    ("heres_to_a_great_year", "Here's to a great year!", "いい一年に乾杯!", "Cheers, everyone! Here's to a great year!", "みんな、乾杯!いい一年にしよう!", "Here's to 〜 は乾杯のときの決まり文句"),
    ("i_overdid_it", "I overdid it.", "やりすぎちゃった", "My legs hurt. I overdid it at the gym.", "足が痛い。ジムでやりすぎちゃった", "食べすぎ・運動しすぎ、どちらにも使える"),
    ("back_to_the_grind", "Back to the grind.", "また仕事の日々だ", "The holidays are over. Back to the grind.", "休みは終わり。また仕事の日々だ", "grind =「こつこつ続く大変な仕事」"),
    ("rise_and_shine", "Rise and shine!", "朝だよ、起きて!", "Rise and shine! Breakfast is ready.", "朝だよ!朝ごはんできてるよ", "明るく起こすときの決まり文句"),
    ("running_on_empty", "I'm running on empty.", "もう気力ゼロ", "Two exams today. I'm running on empty.", "今日は試験が2つ。もう気力ゼロ", "ガソリンが空のまま走るイメージ"),
    ("touch_base", "touch base", "連絡を取り合う", "Let's touch base next week.", "来週また連絡を取り合おう", "仕事でもよく使う軽い言い方"),
    ("beat_around_the_bush", "beat around the bush", "遠回しに言う", "Don't beat around the bush. What happened?", "遠回しにしないで。何があったの?", "やぶのまわりをたたくだけで本題に入らない"),
    ("hits_the_spot", "That hits the spot.", "これこれ、最高", "Hot soup on a cold day really hits the spot.", "寒い日の熱いスープ、最高", "ちょうど欲しかったものに「命中」"),
    ("go_the_extra_mile", "go the extra mile", "ひと手間かける", "She always goes the extra mile for her customers.", "彼女はいつもお客さんのためにひと手間かける", "必要な道のりより1マイル多く進むイメージ"),
    ("get_cold_feet", "get cold feet", "怖じ気づく", "I got cold feet before the interview.", "面接の前に怖じ気づいた", "直前で足がすくむ感じ"),
    ("blessing_in_disguise", "a blessing in disguise", "不幸中の幸い", "Missing the bus was a blessing in disguise.", "バスに乗り遅れたのは、かえってよかった", "変装(disguise)した幸運"),
    ("once_in_a_blue_moon", "once in a blue moon", "ごくまれに", "I eat fast food once in a blue moon.", "ファストフードはごくまれに食べる", "「青い月」はめったに見られない"),
    ("cut_to_the_chase", "cut to the chase", "本題に入る", "Let's cut to the chase. What do you need?", "本題に入ろう。何が必要?", "映画で、退屈な場面を飛ばして追いかけっこへ"),
    ("on_thin_ice", "on thin ice", "危ない立場に", "You've been late three times. You're on thin ice.", "もう3回遅刻だよ。あぶないよ", "うすい氷の上=いつ割れるかわからない"),
    ("in_hot_water", "in hot water", "まずい立場に", "He's in hot water with his boss.", "彼は上司とまずいことになってる", "熱いお湯につかって出られない"),
    ("ball_in_your_court", "The ball is in your court.", "次はあなたの番", "I sent my offer. The ball is in your court.", "条件は送ったよ。次はそっちの番", "テニスで、ボールが相手のコートにある"),
    ("call_the_shots", "call the shots", "仕切る・決める", "In this house, my mom calls the shots.", "この家では、母がすべて仕切っている", "ビリヤードで、どの球をねらうか宣言する人"),
    ("hit_the_road", "hit the road", "そろそろ出発", "It's getting late. Let's hit the road.", "遅くなってきた。そろそろ出よう", "道をたたく=歩き出すイメージ"),
    ("keep_an_eye_on", "keep an eye on", "〜を見ておく", "Can you keep an eye on my bag?", "バッグ見ててくれる?", "目をひとつ置いておくイメージ"),
    ("bite_the_bullet", "bite the bullet", "腹をくくる", "I bit the bullet and called the dentist.", "腹をくくって歯医者に電話した", "弾をかんで痛みにたえる"),
    ("hit_the_sack", "hit the sack", "寝る", "I'm exhausted. Time to hit the sack.", "くたくた。もう寝よう", "sack=わらを詰めた昔の布団"),
    ("go_with_the_flow", "go with the flow", "流れに任せる", "No plans. I'll go with the flow.", "予定なし。流れに任せる", "川の流れに乗るように"),
    ("out_of_the_blue", "out of the blue", "突然", "My old friend called me out of the blue.", "昔の友だちから突然電話がきた", "青空から急に雷が落ちるイメージ"),
    ("no_brainer", "a no-brainer", "考えるまでもない", "Free coffee? That's a no-brainer.", "無料のコーヒー?考えるまでもない", "脳(brain)を使わなくていい"),
    ("hit_the_nail", "hit the nail on the head", "まさにその通り", "You hit the nail on the head.", "まさにそれ。言う通りだよ", "くぎの頭をぴたりと打つ"),
    ("on_cloud_nine", "on cloud nine", "最高に幸せ", "She's been on cloud nine since she passed.", "合格してから、彼女はずっと幸せいっぱい", "空のいちばん高い雲の上"),
    ("last_straw", "the last straw", "我慢の限界", "Another late train? That's the last straw.", "また電車が遅れた?もう我慢の限界", "最後のわら1本でラクダが倒れる"),
    ("sit_tight", "sit tight", "じっと待つ", "Sit tight. I'll be right back.", "そのまま待ってて。すぐ戻る", "席にしっかり座って動かない"),
    ("pull_my_leg", "pull my leg", "からかう", "You won a car? Are you pulling my leg?", "車が当たった?からかってるでしょ", "足を引っぱって転ばせるいたずら"),
    ("square_one", "back to square one", "振り出しに戻る", "The file was deleted. Back to square one.", "ファイルが消えた。振り出しに戻った", "すごろくの最初のマスに戻る"),
    ("same_boat", "in the same boat", "同じ立場", "Don't worry. We're all in the same boat.", "大丈夫。みんな同じ立場だよ", "同じボートに乗っている仲間"),
]


def card(phrase, top, mid, bottom, accent=False):
    import story_book as sb
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), sb.PAPER)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 54):
        d.line([(x, 0), (x, H)], fill=sb.GRID, width=2)
    for y in range(0, H, 54):
        d.line([(0, y), (W, y)], fill=sb.GRID, width=2)
    d.text((W // 2, 360), top, font=sb.JP(64), fill=sb.RED, anchor="ms")
    size = 150
    while sb.EN(size).getlength(phrase) > W - 2 * 120:
        size -= 6
    d.text((W // 2, 760), phrase, font=sb.EN(size), fill=sb.INK, anchor="ms")
    lw = sb.EN(size).getlength(phrase) / 2
    sb.underline(d, W // 2 - lw, W // 2 + lw, 800, w=8)
    import manga as m
    y = 1000
    for i, line in enumerate(mid):
        f = sb.JP(70) if i == 0 and accent else sb.JP(48)
        jp = any(ord(c) > 0x3000 for c in line)
        h = m.draw_fit(d, (W // 2, y), line, f, sb.RED if i == 0 and accent else sb.INK, width=W - 240, jp=jp) if line else 60
        y += h + 20
    d.text((W // 2, 1620), bottom, font=sb.JP(40), fill=(120, 120, 120), anchor="ms")
    d.text((W // 2, 1780), "@eng_navi", font=sb.EN(46), fill=(150, 150, 150), anchor="ms")
    sb.star(d, 150, 260, 26)
    sb.star(d, 930, 230, 20)
    return img


def build(keys=None):
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="b", repo_id="hexgrad/Kokoro-82M")
    say = lambda t, v: np.concatenate([a for _, _, a in pipe(t, voice=v, speed=0.9)])
    gap = lambda s: np.zeros(int(SR * s), dtype=np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    for key, phrase, ja, en, eja, tip in STORIES:
        if keys and key not in keys:
            continue
        card(phrase, "この英語、わかる?", ["", "答えは次のストーリーで👉".replace("👉", "→")], "保存して、あとで見返してね").save(OUT / f"{key}_q.png")
        ans = card(phrase, "答え", [f"= {ja}", "", en, f"({eja})"], tip, accent=True)
        audio = np.concatenate([gap(0.5), say(phrase, "bf_emma"), gap(0.6), say(en, "bf_emma"), gap(0.9),
                                say(phrase, "bm_george"), gap(0.6), say(en, "bm_george"), gap(0.8)])
        dur = len(audio) / SR
        with tempfile.TemporaryDirectory() as tmp:
            png, wav = Path(tmp) / "a.png", Path(tmp) / "a.wav"
            ans.save(png)
            sf.write(wav, audio, SR)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(png), "-i", str(wav), "-t", f"{dur:.2f}",
                            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-af", "volume=1.6",
                            "-movflags", "+faststart", str(OUT / f"{key}_a.mp4")], check=True)
        print(f"✓ {key}({dur:.1f}秒)")


def run():
    import post
    post.load_env()
    if os.environ.get("CI"):
        post.git("config", "user.name", "github-actions[bot]")
        post.git("config", "user.email", "41898299+github-actions[bot]@users.noreply.github.com")
    done = json.loads(LOG.read_text()) if LOG.exists() else {}
    now = datetime.now(post.JST)
    user = os.environ["IG_USER_ID"]
    base = os.environ.get("SITE_URL", "https://eng-navi.github.io").rstrip("/")
    for item in json.loads(QUEUE.read_text()):
        if item["key"] in done or datetime.strptime(item["at"], "%Y-%m-%d %H:%M").replace(tzinfo=post.JST) > now:
            continue
        ids = []
        c = post.api("POST", f"{user}/media", media_type="STORIES", image_url=f"{base}/stories/{item['key']}_q.png")["id"]
        post.wait_until_ready(c)
        ids.append(post.api("POST", f"{user}/media_publish", creation_id=c)["id"])
        time.sleep(20)  # 1枚目を見てもらう間をあける
        c = post.api("POST", f"{user}/media", media_type="STORIES", video_url=f"{base}/stories/{item['key']}_a.mp4")["id"]
        post.wait_until_ready(c)
        ids.append(post.api("POST", f"{user}/media_publish", creation_id=c)["id"])
        done[item["key"]] = {"ids": ids, "posted_at": datetime.now(post.JST).isoformat(timespec="seconds")}
        LOG.write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n")
        print(f"✓ ストーリー {item['key']}")
        post.git("add", str(LOG))
        post.git("commit", "-q", "-m", f"ストーリー {item['key']} を投稿")
        post.git("pull", "-q", "--rebase", "--autostash")
        post.git("push", "-q")
        break  # 1回に1組


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "build":
        build(sys.argv[2:] or None)  # キーを並べるとその分だけ作る
    elif cmd == "run":
        run()
    else:
        done = json.loads(LOG.read_text()) if LOG.exists() else {}
        for i in json.loads(QUEUE.read_text()):
            print(f"{i['at']}  {i['key']:<20} {'投稿済み' if i['key'] in done else '予約中'}")


if __name__ == "__main__":
    main()
