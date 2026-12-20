# eng_navi 紹介の回 No.902(2026-12-20 QQ English)。英文はオリジナル。TTS_DRAFT=1 .venv-tts/bin/python promo_reel.py eng_navi 902
# 前半=mind + 動名詞(Would you mind 〜ing?)→ つなぎ「問題なら選べても、聞かれてすぐ口から出る?」→ 後半は共通(promo_qq.py)
import promo_qq

LESSONS = [dict(
    no=902, theme="mind + 動名詞+QQ English の紹介",
    hook=("mind のあと、", "speak? speaking?"),
    en="Would you mind speaking a little more slowly?",
    lines=[[("Would", "M"), (" you", "S"), (" mind", "V")], [("speaking a little more slowly?", "G")]],
    labels={"V": "V(気にする)", "G": "〜すること(動名詞)"},
    steps=[
        ("01", "mind", "mind のあとは", "*動名詞*", {"S", "V"},
         "マインドのあとは、不定詞ではなく、*動名詞*。スピーキングの形です。"),
        ("02", "お願い", "直訳ではなく", "*ていねいなお願い*", {"S", "V", "G", "M"},
         "直訳は、ゆっくり話すのは、いやですか。つまり、*もう少しゆっくり話していただけますか*、というお願いです。"),
    ],
    ja=["*もう少しゆっくり*", "*話していただけますか?*"],
    ja_say="もう少し、ゆっくり話していただけますか。",
    q=dict(en=["He doesn't mind working", "on weekends."],
           chs=[["彼は、週末に働くことを", "気にしない"], ["彼は、週末に働いたことを", "覚えていない"]],
           answer=1),
    promo=promo_qq.qq(("問題なら選べても、", "*口からすぐ出る?*"),
                      "問題なら、選べても、英語で聞かれて、すぐに、口から出ますか?それは、知識ではなく、*反射*の問題です。",
                      "eng_navi"),
)]

DISP = {**promo_qq.DISP, "マインド": "mind", "スピーキング": "speaking"}

TEXTS = {902: {
    'caption': "mind のあと、speak か speaking か?🤔 英検・TOEIC の定番\n"
               "問題なら選べても、英語で聞かれてすぐ口から出る?後半は、私が TOEIC 850 を超えるまでにやった「英語の100本ノック」の話です。\n"
               "正しい訳は 1 か 2 か、コメントで👇\n\n"
               "#PR #英文法 #動名詞 #オンライン英会話 #カランメソッド",
    'comment': "✅ 正解は 1\n"
               "He doesn't mind working on weekends.\n彼は、週末に働くことを気にしない。\n\n"
               "━━ 解説 ━━\n"
               "mind の後ろは動名詞(-ing)。不定詞(to do)は来ない。\n"
               "Would you mind -ing? は「〜していただけますか?」というていねいなお願い。\n\n"
               "📝 動画の英文\nWould you mind speaking a little more slowly?\nもう少しゆっくり話していただけますか?\n\n"
               "🏃 私がやったこと\nQQ English のカランメソッドを、1日4コマ×約半年(653レッスン)。TOEIC 850超え、とくにリスニングが伸びました。\n"
               "答えが決まったハードな練習なので、自由な会話を楽しみたい人には合わないかも。基礎はある社会人の学び直しに向いています。\n\n"
               "🎁 今だけ 全プランの初月999円+無料体験つき(新規入会・条件あり。12/20時点)\n"
               "リンクは、プロフィールのハイライト「やってよかった」に #PR"}}
