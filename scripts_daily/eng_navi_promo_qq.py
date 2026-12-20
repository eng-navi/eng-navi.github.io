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

DISP = {"マインド": "mind", "スピーキング": "speaking", "キューキューイングリッシュ": "QQ English", "エルとアール": "L と R", "ティーエイチ": "TH"}
