"""差がつく英文読解の「英文解釈 総まとめ 第2弾」(横長・30〜40分・30問)。作りは seidoku_total.py と同じ(第1弾で使っていない回)。

    python3 seidoku_total2.py test --draft   # 1問(独立分詞構文)+途中の案内2つ+まとめ・次の一歩(Kokoro)→ out/yt_explain/seidoku_total2_test_draft.mp4
    python3 seidoku_total2.py build          # 本番 → out/yt_explain/seidoku_total2.mp4 と .txt・サムネ

聞き流し(ACCOUNTS.md の A):タイトルの後ろ・説明欄の1行目・タグに「聞き流しでも復習」。新しく書く声は画面に頼らない言い方。
"""
import subprocess
import sys
from pathlib import Path

import grammar_reel as gr
import seidoku_long as sl
import seidoku_long_themes as th
import yt_explain as ye
from seidoku_total import stamp, score_card

ROOT = Path(__file__).parent
KEY = "seidoku_total2"

# 問題の順番=チャプターの並び(IG に出た 5〜60 のうち、第1弾で使っていない30問)
CHAP = {
    # 長い主語
    8: "Which で始まる主語と matter(重要だ)", 15: "What で始まる主語と how+形容詞", 34: "What 節が2つある文の訳し方",
    54: "What matters to A の訳し方", 5: "名詞+to 不定詞の長い主語",
    # 名詞のうしろの説明
    19: "名詞のうしろの過去分詞の訳し方", 20: "The fact that(同格の that)", 57: "keep in mind the fact that の語順",
    58: "the capacity of A to do の訳し方", 59: "no 名詞 known to us の訳し方",
    # 語順の入れかえ
    46: "regard as C O(長い目的語がうしろ)", 60: "bring within reach の語順", 47: "To B is added A の倒置",
    45: "Of+抽象名詞 is の倒置",
    # 強調・so 〜 that
    55: "It was only after 〜 that(強調構文)", 53: "why it is that の訳し方", 50: "so 形容詞 a 名詞 that の語順",
    # 分詞構文
    40: "分詞構文が2つある文の訳し方", 52: "A being what they are の訳し方", 42: "Compared with と the latter(後者)",
    # つなぎの言葉
    31: "Even when の訳し方", 49: "in the sense that の意味", 38: "in so far as の意味",
    56: "Still は「まだ」ではない(譲歩)", 48: "as they are(ありのままの)",
    # 比較・表現
    51: "all the 比較級 for の訳し方", 41: "way too と those who", 37: "next to nothing の意味",
    33: "contain the seeds of の意味", 35: "for lack of a better word の意味",
}
NOS = list(CHAP)

# 応用問題の解説(既存の回はキャッシュ済みの声。新しい16問は耳だけでも分かる言い方で)
APP = dict(sl.APP_SAY)
for T in th.THEMES.values(): APP.update(T["app"])
APP.update({
    31: "イーブン・ウェンは、*ときでさえ*。答えがわかりきっているように見えるときでも、*もう一度確かめる価値がある*、です。",
    33: "キャリー・ザ・シーズ・オブは、*のきっかけを持っている*。小さな成功のひとつひとつに、*次の挑戦のきっかけがある*、です。",
    34: "主語は、ワット・ユー・セイ・ファースト。*最初に言うこと*。動詞のシェイプスのうしろも名詞のカタマリで、*人がどう思うか*、です。",
    35: "クッド・ベスト・ビー・ディスクライブド・アズは、*と言うのがいちばん近い*。彼のやり方は、*静かな自信*と言うのがいちばん近い、です。",
    37: "ワンは、前に出たマップのくりかえし。*もっと新しい地図*、です。人ではありません。",
    48: "文の最後のアズ・イット・イズは、*実際には*。もっと広い部屋がほしかったが、*実際には、ここで満足している*、です。",
    49: "イン・ザ・センス・ザットは、*という意味で*。仕事が大好きだという意味で、彼は幸運だ。センスを、才能とやくさないのがポイントです。",
    52: "ティーンエイジャーズ・ビーイング・ワット・ゼイ・アーは、独立分詞構文で、*十代の子とはそういうもので*、です。",
    53: "イフ・ザット・イズ・ザ・ケースは、*もしそれが事実なら*。ケースを、はことやくさないのがポイントです。",
    54: "ワット・マターズ・トゥー・ミーが主語で、*わたしにとって大事なこと*。うしろの補語は、*あなたがどう感じるか*、です。",
    55: "イット・ワズ・ノット・アンティルと、ザットの組み合わせで、*して初めて*。海外に引っ越して初めて、*母の料理が恋しくなった*、です。",
    56: "アイ・アドミットで、*たしかに*と一度みとめて、スティルで、*それでも*と主張にもどります。スティルは、*まだ*ではありません。",
    57: "キープ・イン・マインドのうしろに、長いザットのカタマリ。*店は6時に閉まるということを、覚えておいてください*、です。",
    58: "イズ・イン・マークト・コントラスト・ウィズは、*とまったく対照的だ*。たいして変わらない、は逆の意味です。",
    59: "ノウン・トゥー・ミーは、*わたしの知るかぎり*。ゼア・イズ・ノー・シティなので、*駐車が楽な都市はない*、です。",
    60: "ブリングスのすぐうしろに、ウィズイン・リーチが前に出て、目的語の、ア・ウィークエンド・バイ・ザ・シーがうしろへ。*海辺の週末が、手の届くものになる*、です。",
})
DISP = {"イーブン・ウェン": "Even when", "キャリー・ザ・シーズ・オブ": "carry the seeds of", "ワット・ユー・セイ・ファースト": "What you say first",
        "シェイプス": "shapes", "クッド・ベスト・ビー・ディスクライブド・アズ": "could best be described as", "ワンは、前に出たマップ": "one は、前に出た map",
        "アズ・イット・イズ": "as it is", "イン・ザ・センス・ザット": "in the sense that", "センスを、": "sense を、",
        "ティーンエイジャーズ・ビーイング・ワット・ゼイ・アー": "Teenagers being what they are", "イフ・ザット・イズ・ザ・ケース": "If that is the case",
        "ケースを、はこと": "case を、箱と", "ワット・マターズ・トゥー・ミー": "What matters to me", "イット・ワズ・ノット・アンティル": "It was not until",
        "ザットの組み合わせ": "that の組み合わせ", "アイ・アドミット": "I admit", "スティル": "Still", "キープ・イン・マインド": "keep in mind",
        "長いザット": "長い that", "イズ・イン・マークト・コントラスト・ウィズ": "is in marked contrast with", "ノウン・トゥー・ミー": "known to me",
        "ゼア・イズ・ノー・シティ": "There is no city", "ブリングス": "brings", "ウィズイン・リーチ": "within reach",
        "ア・ウィークエンド・バイ・ザ・シー": "a weekend by the sea"}
gr.YOMI.update({"30問": "さんじゅうもん", "20問": "にじゅうもん", "15問": "じゅうごもん", "10問": "じゅうもん", "何問": "なんもん", "第2弾": "だいにだん",
                "6時": "ろくじ"})

# 案内(声)。①処方箋=独立分詞構文(52)のあと ②自己採点=20問目のあと
RX_AFTER, SCORE_AFTER = NOS.index(52) + 1, 20
RX = ("分詞構文や、独立分詞構文で止まった人。それは、センスではなく、*同じ型を見た回数*が、少ないだけです。"
      "説明欄の一冊は、こういう構文を、*型ごとにまとめて*練習できます。")
SCORE = ("ここで、自己採点です。ここまでの20問、和訳まで言えたのは、何問でしたか?"
         "15問以上の人は、もう読む力はあります。次は、*英文を声に出して使う練習*へ。"
         "10問より少なかった人は、あせらず、*まず一冊で型をそろえる*のが近道です。どちらも、説明欄にまとめています。")

INTRO = ("英文解釈の総まとめ 第2弾", "*30の構文* を図解で",
         "英文解釈の総まとめ、第2弾です。同格のザット、倒置、強調構文、分詞構文など、大学受験や英検準1級で差がつく構文を、30問、ひとつずつ図解で解説します。"
         "英文と和訳は声でも読むので、耳だけでも復習できます。チャプターから、気になる構文だけ見ることもできます。")
SUMMARY = [("What 〜 / Which 〜 / 名詞+to do", "長い主語 → 動詞はどこ?", "What you say first often shapes …"),
           ("過去分詞 / 同格 that / known to us", "名詞のうしろの説明はどこまで?", "the fact that he never asked …"),
           ("regard as C O / To B is added A", "語順の入れかえ → 本当の O・S をさがす", "brings within reach a weekend …"),
           ("It is 〜 that / so 形 a 名 that / 分詞構文", "強調と分詞構文", "It was only after … that …"),
           ("Even when / in the sense that / Still", "つなぎの言葉で文の流れを読む", "I admit … . Still, …")]
SUMMARY_SAY = ("まとめです。長い英文は、まず、*主語と動詞*をさがす。名詞のうしろの説明は、どこまでか。"
               "語順が入れかわっていたら、本当の目的語や主語は、うしろ。そして、つなぎの言葉で、文の流れを読む。"
               "この見分けができれば、初めて見る英文も、*型で読めます*。")

META = dict(
    title="英文解釈の総まとめ 第2弾30問|同格のthat・倒置・強調構文・分詞構文を図解で【大学受験・英検準1級・聞き流しでも復習】",
    title_b="長い英文の語順が読める英文解釈30問|倒置・目的語がうしろに回る文を総復習【英語の学び直し・聞き流しでも】",
    book="reading", topic="英文解釈の構文(総まとめ 第2弾)",
    thumb=("英文解釈", "総まとめ 第2弾", "30", "の構文を攻略"),
    overview="英文解釈の総まとめ 第2弾。同格の that・倒置・強調構文・分詞構文など、大学受験・英検準1級で差がつく30の構文を図解で解説します📖 英文と和訳は声でも読むので、聞き流しでも復習できます。\n"
             "長い主語 → 名詞のうしろの説明 → 語順の入れかえ(倒置・O がうしろ)→ 強調構文 → 分詞構文 → つなぎの言葉 → 比較・表現 の順に進みます。\n\n"
             "1問ずつ「英文 → 考える時間 → 3ステップの解説 → 和訳 → 応用問題と答え」。チャプターから気になる構文だけ見ることもできます。\n"
             "第1弾(長い主語・関係詞・It was not until など)とあわせてどうぞ。",
    moment="regard as C O や To A is added B のように語順が入れかわる文は、解説を聞けば分かっても、初めて見る長文の中だと止まりがちです。\n"
           "型を見た回数が増えるほど、止まらずに読めるようになります💡",
    hashtags="#英文解釈 #倒置 #大学受験英語",
    tags="英文解釈,英文読解,構文,総まとめ,第2弾,聞き流し,長文読解,大学受験,英検準1級,共通テスト,和訳,同格のthat,倒置,強調構文,分詞構文,独立分詞構文,in the sense that,英語の学び直し",
)


def setup():
    ye.DISP.update(th.DISP); ye.DISP.update(sl.DISP); ye.DISP.update(DISP)
    sl.APP_SAY = APP
    sl.INTRO, sl.SUMMARY, sl.SUMMARY_SAY = INTRO, SUMMARY, SUMMARY_SAY
    sl.LABEL, sl.HINT, sl.SUM_TITLE = th.LABEL, "*主語* と *動詞* はどこ?", "まとめ|英文解釈の見分け方"
    sl.META, sl.PERSON, sl.SEED = META, 1, KEY + "_"
    sl.ANS_LINES = True


def write_txt(chapters, total):
    import yt_cta, yt_thumb
    V = META
    chap = "\n".join(f"{stamp(t)} {c}" for t, c in chapters)
    desc = (f"📚 英文読解の復習・音声つきのページ(無料)はこちら👇\nhttps://eng-navi.github.io/?utm_source=youtube\n\n"
            f"{V['overview'].strip()}\n\n"
            f"{yt_cta.flow(V['book'], V['topic'], seed='yt_long_' + KEY, moment=V['moment'])}\n\n▼ チャプター\n{chap}\n\n"
            f"{gr.TRACKS[0]['credit']}\n\n{V['hashtags']}")
    txt = ye.OUT / f"{KEY}.txt"
    txt.write_text(f"タイトル:\n{V['title']}\n\nタイトル案B(ずらし):\n{V['title_b']}\n\n説明欄:\n{desc}\n\n"
                   f"タグ(任意。パソコンの YouTube Studio →「すべて表示」→「タグ」欄に。説明欄には貼らない=キーワードの詰め込みになる):\n{V['tags']}\n\n固定コメント(投稿後にコメントして「固定」):\n{yt_cta.pinned(V['topic'])}\n")
    yt_thumb.make(*V["thumb"], yt_thumb.pick(KEY), ye.OUT / f"{KEY}_thumb.jpg")
    print(txt, stamp(total))


def main(cmd):
    setup()
    chap_fn = lambda i, L: f"問題{i} {CHAP[int(L['no'])]}"
    if cmd == "test":  # 1問(独立分詞構文)+案内2つをまとめて確認
        S, chapters = sl.build([52], chap_fn=chap_fn, ctas={1: [RX, (SCORE, score_card)]})
        out = ye.render(S, ye.OUT / f"{KEY}_test.mp4")
    else:
        S, chapters = sl.build(NOS, chap_fn=chap_fn, ctas={RX_AFTER: [RX], SCORE_AFTER: [(SCORE, score_card)]})
        out = ye.render(S, ye.OUT / f"{KEY}.mp4")
        if not gr.DRAFT: write_txt(chapters, sum(x[0] for x in S))
    print("chapters:", *[f"{stamp(t)} {c}" for t, c in chapters], sep="\n  ")
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
