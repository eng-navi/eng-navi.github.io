"""やさしい英文読解(@yasashii.dokkai)のリールを、YouTube の横長の解説動画(1テーマ1本)にまとめる。
作りは seidoku_long.py と同じ(リールの声を使い回す)。テーマごとの台本は THEMES に書く。

    python3 yasashii_long.py test svoc --draft    # 1問だけの試し版(Kokoro)→ out/yt_explain/yasashii_svoc_test_draft.mp4
    python3 yasashii_long.py build svoc           # 本番 → out/yt_explain/yasashii_svoc.mp4 と .txt・サムネ
"""
import subprocess
import sys
from pathlib import Path

import grammar_reel as gr
import yasashii_reel as yr  # sr.sentence_card を二重の札の版にする
import seidoku_long as sl
import yt_explain as ye

ROOT = Path(__file__).parent
DISP = {"エスブイシー": "SVC", "エスブイオーオー": "SVOO", "エスブイオーシー": "SVOC", "オー": "O", "シー": "C",
        "ジス・オールド・ボックス": "This old box", "ア・ナイス・テーブル": "a nice table", "メイク": "make",
        "ショウ・ミー・ザ・ウェイ": "show me the way", "ショウ": "show", "キープ・ザ・ドア・クローズド": "keep the door closed",
        "ザ・ドア": "the door", "クローズド": "closed", "キープ・オー・シー": "keep O C", "コール・ミー・ケイ": "call me Kei",
        "ミー": "me", "ケイ": "Kei", "コール・オー・シー": "call O C", "キープ・ユア・アンサーズ・ショート": "keep your answers short",
        "ショート": "short", "トライ・トゥー": "try to", "レット・ミー・ノウ": "let me know", "レット": "let",
        "ザ・ムービー": "the movie", "ボーリング": "boring", "ファインド・オー・シー": "find O C", "キープ": "keep", "ファインド": "find",
        "ライティング": "Writing", "イズ": "is", "トゥー・ラーン": "To learn", "トゥー": "To", "テイクス・タイム": "takes time", "テイクス": "takes",
        "トールド": "told", "ワズ": "was", "ワット": "What", "ザット": "that", "ダズント・マター": "doesn't matter", "ウェザー": "Whether",
        "マター": "matter", "シッティング・ネクスト・トゥー・ケン": "sitting next to Ken", "シッティング": "sitting", "ザ・ウーマン": "the woman",
        "フー・イズ・シンギング": "who is singing", "ザ・ガール": "the girl", "イン・ザ・ブルー・ジャケット": "in the blue jacket",
        "ザ・マン": "the man", "イーチ": "Each", "ハズ": "has", "ニア・ザ・ステーション": "Near the station", "ア・ニュー・ベーカリー": "a new bakery",
        "トゥー・ミー": "to me", "ラスト": "last", "ウィル・ラスト・アンティル": "will last until", "ザ・ショップ": "the shop", "オープン": "open",
        "ステイ": "stay", "ゴー": "go", "レッド": "red", "レフト": "left", "ジ・オフィス": "the office", "リーブ・フォー": "leave for", "リーブ": "leave",
        "ビー・ゴーイング・トゥー": "be going to", "ハブ・ユー・エバー・ビーン・トゥー": "Have you ever been to", "ビーン": "been"}

MID = "ここまでで、{x}は、つかめてきましたか?問題で読めても、*長い英文の中*だと、まだ迷う。そこは、*一冊を通して型を体に入れる*と、ぐっと楽になります。"

THEMES = {
    "svoc": dict(
        nos=[37, 39, 40, 43, 46, 24, 44], person=3,
        label="英文読解・5文型・英語のやり直し", hint="*動詞のうしろ* はどんな形?", sum_title="まとめ|SVOC の見分け方",
        mid=MID.format(x="イコールの見方"),
        intro=("SVOC の見分け方、", "*イコール* で見抜く",
               "エスブイオーシーの文は、オーとシーが、*イコール*になるのが目じるし。この動画では、エスブイシーや、エスブイオーオーとの見分けかたを、図解で解説します。"),
        app={37: "ジス・オールド・ボックスと、ア・ナイス・テーブルは、*イコール*。だから、エスブイシー。メイクは、つくるではなく、*になる*。古い箱が、すてきなテーブルになる、です。",
             39: "ショウ・ミー・ザ・ウェイは、*わたしに、道を*。エスブイオーオーです。ショウは、見せるより、*おしえる*とやくすと自然です。",
             40: "キープ・ザ・ドア・クローズド。ザ・ドアと、クローズドが、*イコール*。キープ・オー・シーで、*オーをシーのままにしておく*。ドアは、閉めたままにしてください、です。",
             43: "コール・ミー・ケイ。ミーと、ケイが、*イコール*。コール・オー・シーで、*オーをシーと呼ぶ*。友だちは、わたしを、ケイと呼ぶ、です。",
             46: "キープ・ユア・アンサーズ・ショート。こたえと、ショートが、*イコール*。トライ・トゥーは、*するようにする*。こたえは、短くするようにしてください、です。",
             24: "レット・ミー・ノウは、*わたしに知らせて*。つまり、*おしえてください*。レットのうしろは、人と、*動詞の原形*です。",
             44: "ザ・ムービーと、ボーリングが、*イコール*。だから、エスブイオーシー。ファインド・オー・シーは、*オーがシーだと思う*。その映画が、たいくつだと思った、です。"},
        summary=[("S V C", "S = C(〜になる・〜のまま)", "She will make a great teacher."),
                 ("S V O O", "人に もの を(O ≠ O)", "Could you show me the way?"),
                 ("S V O C", "O = C(O を C にする・と呼ぶ)", "We named our cat Mochi."),
                 ("let 人 + 原形", "人に〜させてくれる", "Please let me know."),
                 ("find O C", "O が C だと思う", "I found the movie boring.")],
        summary_say="まとめです。動詞のうしろに名詞がふたつきたら、*イコールかどうか*を見る。イコールなら、エスブイオーシー。イコールでなければ、エスブイオーオー。メイクや、キープ、ファインドは、*形で意味が変わります*。",
        end_hook="イコールが見えると、動詞の意味も、自然にわかります。",
        meta=dict(
            title="SVOCの見分け方|SVOOとの違い・find O C の訳し方【英文法 5文型】",
            title_b="make・keep・find の訳し方|5文型で見るSVOCとSVOOの違い【英語のやり直し】",
            book="reading", topic="SVOC の見分け方(5文型)",
            thumb=("SVOC", "の見分け方|SVOOとの違い", "7", "問で図解"),
            overview="SVOCの見分け方を、7問の図解で解説します📖\n"
                     "動詞のうしろに名詞が2つ並んだとき、O と C が「イコール」ならSVOC、ちがえばSVOO。make・keep・call・find のように、形で意味が変わる動詞も一緒に整理します。\n\n"
                     "1問ずつ「英文 → 考える時間 → 3ステップの解説 → 和訳 → 応用問題と答え」の順に進みます。\n"
                     "英語のやり直し・英検3級〜2級・高校英語の5文型の復習に。",
            moment="最後の問題の I found the movie boring のように、O と C のイコールが見えれば、問題では訳せます。\n"
                   "でも、初めて読む長い英文で、とっさに型を見抜くのは、また別の力です💡",
            hashtags="#SVOC #5文型 #英文読解",
            tags="SVOC,SVOC 見分け方,SVOO 違い,5文型,第5文型,第4文型,find O C,keep O C,make 意味,英文読解,英文法,英語のやり直し,英検3級,英検2級,高校英語"),
    ),
    "subject": dict(
        nos=[2, 4, 1, 8, 3, 10, 32, 33, 31], person=4,
        label="英文読解・主語と動詞・英語のやり直し", hint="*文の動詞* はどれ?", sum_title="まとめ|英文の主語の見つけ方",
        mid=MID.format(x="主語の見つけ方"),
        intro=("英文の主語、", "*どこまで* か見つける",
               "英文の主語は、*文の動詞*を先に見つけると、どこまでかがわかります。この動画では、長い主語の見つけかたを、図解で解説します。"),
        app={2: "ライティングのイングは、*すること*。文の動詞はイズなので、その手前までが主語。英語で短い日記を書くことは、よい練習だ、です。",
             4: "トゥー・ラーンは、*学ぶこと*。文の動詞はテイクスなので、トゥーのカタマリが主語です。テイクス・タイムで、*時間がかかる*。",
             1: "動詞は、トールドと、ワズのふたつ。文の動詞は、ふたつめのワズ。ワットのカタマリが主語で、*彼女がわたしに言ったこと*。ザット以下は、*ということ*、です。",
             8: "文の動詞は、ダズント・マター。その手前の、ウェザーのカタマリが主語で、*来るかどうか*。マターは動詞で、*重要である*。彼が来るかどうかは、問題ではない、です。",
             3: "シッティングは、イングの形なので、文の動詞にはなれません。文の動詞はイズ。シッティング・ネクスト・トゥー・ケンが、*ザ・ウーマンを説明*しています。",
             10: "フー・イズ・シンギングは、*ザ・ガールの説明*。文の動詞は、ふたつめのイズ。歌っている女の子は、わたしのいとこだ、です。",
             32: "イン・ザ・ブルー・ジャケットは、*ザ・マンの説明*。青い上着の男性が、主語です。わたしたちの、新しいコーチだ、です。",
             33: "主語の中心は、*イーチ*。だから、動詞はハズ。どの部屋にも、*それぞれ浴室がある*、です。",
             31: "ニア・ザ・ステーションは、前置詞つきなので、*飾り*。主語は、ア・ニュー・ベーカリー。先週、駅の近くに、*新しいパン屋ができた*、です。"},
        summary=[("-ing / To 〜 + V", "文頭の -ing・To は「〜すること」", "Writing a diary is …"),
                 ("What / Whether 〜 + V", "「〜こと」「〜かどうか」が主語", "What she told me was …"),
                 ("名詞 + -ing / who / 前置詞", "うしろから名詞を説明", "The man in the blue jacket is …"),
                 ("One of / Each of 〜", "主語の中心は One・Each", "Each of the rooms has …"),
                 ("前置詞 + 名詞  S V", "文頭の飾りは主語にならない", "Near the station a new bakery …")],
        summary_say="まとめです。主語をさがすときは、まず*文の動詞*を見つける。その手前までが主語。名詞のうしろの説明や、文頭の飾りは、*主語の中心ではありません*。",
        end_hook="主語が見つかると、長い英文も、前から読めるようになります。",
        meta=dict(
            title="英文の主語の見つけ方|長い主語の訳し方・動名詞が主語の文【英文読解】",
            title_b="主語はどこまで?|What・Whether・-ing で始まる英文の読み方【英語のやり直し】",
            book="reading", topic="英文の主語の見つけ方",
            thumb=("主語", "の見つけ方|どこまでが主語?", "9", "問で図解"),
            overview="英文の主語の見つけ方を、9問の図解で解説します📖\n"
                     "コツは、主語より先に「文の動詞」を見つけること。-ing・To・What・Whether で始まる長い主語や、名詞をうしろから説明する形、文頭の飾りとの見分け方を整理します。\n\n"
                     "1問ずつ「英文 → 考える時間 → 3ステップの解説 → 和訳 → 応用問題と答え」の順に進みます。\n"
                     "英語のやり直し・英検3級〜2級・高校英語の英文読解の基礎に。",
            moment="第1問の Writing a short diary in English のように、動詞が見つかれば、主語がどこまでかは問題で分かります。\n"
                   "でも、初めて読む長い英文で、止まらずに主語を見つけるのは、また別の力です💡",
            hashtags="#英文読解 #主語 #英語やり直し",
            tags="主語の見つけ方,英文 主語,長い主語,動名詞 主語,不定詞 主語,what 名詞節,whether 名詞節,関係代名詞 who,英文読解,英文法,英語のやり直し,英検3級,英検2級,高校英語"),
    ),
    "verbs": dict(
        nos=[28, 29, 41, 45, 38, 25, 20], person=6,
        label="英文読解・動詞の意味・英語のやり直し", hint="*動詞* の意味は?", sum_title="まとめ|動詞の意外な意味",
        mid=MID.format(x="動詞の意味の見方"),
        intro=("動詞の意外な意味、", "*知ってる単語* ほどワナ",
               "マターや、ラスト、ゴーのように、よく知っている単語ほど、*動詞の意味*でつまずきます。この動画では、意外な意味を持つ動詞を、図解で解説します。"),
        app={28: "マターは動詞で、*重要である*。ダズント・マターで、重要ではない。トゥー・ミーは、*わたしにとって*。わたしには、どうでもいい、です。",
             29: "ラストは、最後ではなく、動詞で*続く*。ウィル・ラスト・アンティルで、*まで続くだろう*。この雨は、金曜日まで続くだろう、です。",
             41: "ザ・ショップと、オープンが、*イコール*。ステイは、*のままでいる*。お店は、夜中まで、開いたままだった、です。",
             45: "ゴーのうしろに、レッドという形容詞。ゴー・プラス・形容詞で、*になる*。名前を聞いて、顔が赤くなった、です。",
             38: "レフトのすぐあとに、ジ・オフィス。リーブのうしろに場所がくると、*そこを出る*。しちじに、会社を出た、です。リーブ・フォーなら、*へ向かう*。",
             25: "ビー・ゴーイング・トゥーは、*しそうだ*、や、*するつもり*。ここは天気なので、*雨が降りそうだ*、です。",
             20: "ハブ・ユー・エバー・ビーン・トゥーは、*行ったことはある?*。ビーンは、いるではなく、*経験*をあらわします。"},
        summary=[("matter", "重要である(動詞)", "It doesn't matter to me."),
                 ("last", "続く", "This rain will last until Friday."),
                 ("stay / go + 形容詞", "〜のまま / 〜になる", "Her face went red."),
                 ("leave 場所 / leave for", "〜を出る / 〜へ向かう", "She left the office at seven."),
                 ("have been to", "〜に行ったことがある", "Have you ever been to Hokkaido?")],
        summary_say="まとめです。知っている単語でも、やくがおかしいと思ったら、*動詞の意味*をうたがう。マターは重要である、ラストは続く。ステイや、ゴーのうしろに形容詞がきたら、*のまま*、*になる*、です。",
        end_hook="動詞の意味が見えると、知っている単語だけで、読める英文がぐっと増えます。",
        meta=dict(
            title="動詞の意外な意味|matter・last の意味と go bad の訳し方【英文読解】",
            title_b="知ってる単語なのに訳せない英文|matter・last・leave for の意味【英語のやり直し】",
            book="reading", topic="動詞の意外な意味",
            thumb=("動詞", "の意外な意味|matter・last", "7", "問で図解"),
            overview="知っている単語なのに訳せない…その原因は「動詞の意外な意味」かもしれません📖\n"
                     "matter(重要である)、last(続く)、go bad(悪くなる)、stay open(開いたまま)、leave と leave for のちがいなど、7問の図解で解説します。\n\n"
                     "1問ずつ「英文 → 考える時間 → 3ステップの解説 → 和訳 → 応用問題と答え」の順に進みます。\n"
                     "英語のやり直し・英検3級〜2級・高校英語の英文読解に。",
            moment="第1問の Small habits matter a lot のように、動詞の意味を知っていれば、問題では訳せます。\n"
                   "でも、初めて読む英文で、知っている単語の別の意味に気づくのは、また別の力です💡",
            hashtags="#英文読解 #英単語 #英語やり直し",
            tags="matter 意味,last 意味,go bad 意味,動詞 意外な意味,leave for 違い,stay 形容詞,have been to,be going to,英文読解,英単語,英語のやり直し,英検3級,英検2級,高校英語"),
    ),
}


def setup(key):
    T = THEMES[key]
    ye.DISP.update(DISP)
    sl.lesson = lambda no: next(x for x in yr.LESSONS if x["no"] == no)
    sl.APP_SAY = T["app"]
    sl.INTRO, sl.SUMMARY, sl.SUMMARY_SAY, sl.END_HOOK = T["intro"], T["summary"], T["summary_say"], T["end_hook"]
    sl.LABEL, sl.HINT, sl.SUM_TITLE, sl.MID_SAY = T["label"], T["hint"], T["sum_title"], T["mid"]
    sl.META, sl.PERSON, sl.SEED, sl.ANS_LINES = T["meta"], T["person"], "yasashii_long_", True
    return T


if __name__ == "__main__":
    cmd, key = sys.argv[1], sys.argv[2]
    T = setup(key)
    if cmd == "test":
        S, _ = sl.build(T["nos"][-1:])
        out = ye.render(S, ye.OUT / f"yasashii_{key}_test.mp4")
    else:
        nos = T["nos"]
        S, chapters = sl.build(nos, mid_after=round(len(nos) * 0.6))
        out = ye.render(S, ye.OUT / f"yasashii_{key}.mp4")
        if not gr.DRAFT: sl.write_txt(f"yasashii_{key}", chapters, sum(x[0] for x in S))
    print(subprocess.run([str(ROOT / ".venv-tts/bin/python"), str(ROOT / "yomi_check.py"), str(out.with_suffix(".voice.json")), "--quiet"],
                         capture_output=True, text=True).stdout.strip())
