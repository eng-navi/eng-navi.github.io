"""差がつく英文読解の「英文解釈 総まとめ」(横長・30〜40分・30問)。リールの声を組み直すので、クレジットは新しい言葉の分だけ。

    python3 seidoku_total.py test --draft   # 1問+途中の案内2つ+まとめ・次の一歩だけ(Kokoro)→ out/yt_explain/seidoku_total_test_draft.mp4
    python3 seidoku_total.py build          # 本番 → out/yt_explain/seidoku_total.mp4 と .txt・サムネ

作りは seidoku_long.build。違うところ:
- チャプター名は「問題3 It was not until の訳し方」のような小さい検索ワード(CHAP)
- 案内は声で3回:①つまずきやすい問題の直後に「処方箋」(本)②2/3 あたりで自己採点 → 行き先を分ける ③最後の END_FLOW
"""
import subprocess
import sys
from pathlib import Path

import grammar_reel as gr
import seidoku_long as sl
import seidoku_long_themes as th
import yt_explain as ye

ROOT = Path(__file__).parent
KEY = "seidoku_total"

# 問題の順番=チャプターの並び(IG に出た 1〜48 から。グループごとに近い構文を並べる)
CHAP = {
    1: "That 節が主語の文の訳し方", 2: "What で始まる主語の訳し方", 3: "Whether 節が主語(〜かどうか)", 4: "How で始まる主語と remain C",
    6: "That 節の主語と whose", 7: "動名詞が主語の長い文", 9: "形式主語 It 〜 to の訳し方",
    10: "文頭の Thanks to 〜(群前置詞)", 11: "主語と動詞のあいだの修飾", 12: "動詞と目的語のあいだの修飾",
    14: "文頭の過去分詞(分詞構文)", 24: "分詞構文の訳し方(理由)", 21: "付帯状況の with の訳し方",
    13: "同格の that の見分け方", 16: "強調構文 It was 〜 that", 18: "so 〜 that 構文の訳し方", 29: "It was not until の訳し方",
    17: "関係副詞 where の訳し方", 25: "カンマ which(前の内容全体)", 28: "関係代名詞 whose の訳し方",
    23: "the 比較級, the 比較級 の訳し方", 32: "not quite as 〜 as(部分否定)",
    22: "Not only の倒置", 43: "CVS の倒置の見抜き方", 44: "by no means の意味",
    26: "No matter what の訳し方", 27: "Without 〜 の仮定法過去完了",
    30: "無生物主語 remind の訳し方", 36: "接続詞 once の訳し方", 39: "前置詞の as(〜として)",
}
NOS = list(CHAP)

# 応用問題の解説(既存の回はキャッシュ済みの声をそのまま使う)
APP = dict(sl.APP_SAY)
for T in th.THEMES.values(): APP.update(T["app"])
APP.update({
    44: "バイ・ノー・ミーンズは、*けっしてない*、という強い否定。この結果で、研究が*終わるわけではない*、です。",
    26: "ノー・マター・ワット・ハプンズで、*なにが起きても*。ウィル・ビー・オン・ユア・サイドは、*あなたの味方だ*、です。",
    27: "ウィザウトは、*がなかったら*。うしろのウッド・ハブ・ゴットン・ロストが仮定法過去完了で、*道に迷っていただろう*、です。",
    30: "主語は、ディス・フォト。無生物主語なので、*この写真を見ると*、とやくします。リマインド・オー・オブは、*思い出させる*、です。",
    36: "ワンスは接続詞で、*いったん、したら*。雨がやんだら、試合を始められる、です。",
    39: "アズ・ア・ビギナーのアズは前置詞で、*として*。初心者として、たくさん質問した、です。",
})
DISP = {"バイ・ノー・ミーンズ": "by no means", "ノー・マター・ワット・ハプンズ": "No matter what happens", "ウィル・ビー・オン・ユア・サイド": "will be on your side",
        "ウィザウト": "Without", "ウッド・ハブ・ゴットン・ロスト": "would have gotten lost", "ディス・フォト": "This photo", "リマインド・オー・オブ": "remind O of",
        "ワンス": "Once", "アズ・ア・ビギナーのアズ": "As a beginner の As", "付帯状況のウィズ": "付帯状況の with"}
gr.YOMI.update({"30問": "さんじゅうもん", "20問": "にじゅうもん", "15問": "じゅうごもん", "10問": "じゅうもん", "何問": "なんもん"})

# 案内(声)。①処方箋=付帯状況の with(21)のあと ②自己採点=20問目のあと
RX_AFTER, SCORE_AFTER = NOS.index(21) + 1, 20
RX = ("分詞構文や、付帯状況のウィズで止まった人。それは、センスではなく、*同じ型を見た回数*が、少ないだけです。"
      "説明欄の一冊は、こういう構文を、*型ごとにまとめて*練習できます。")
SCORE = ("ここで、自己採点です。ここまでの20問、和訳まで言えたのは、何問でしたか?"
         "15問以上の人は、もう読む力はあります。次は、*英文を声に出して使う練習*へ。"
         "10問より少なかった人は、あせらず、*まず一冊で型をそろえる*のが近道です。どちらも、説明欄にまとめています。")

def score_card(b, t, D):
    ye.right_card(b, t, "自己採点|ここまでの20問", [("*15問以上* → 声に出して使う練習へ", 34, False), ("*10問未満* → まず一冊で型をそろえる", 34, False)],
                  x=1060, y=600, w=780, d=0.6)


INTRO = ("英文解釈の総まとめ", "*30の構文* を図解で",
         "英文解釈の総まとめです。大学受験や英検準1級で差がつく構文を、30問、ひとつずつ図解で解説します。チャプターから、気になる構文だけ見ることもできます。")
SUMMARY = [("What / Whether / It 〜 to", "長い主語・形式主語", "What worried the coach was …"),
           ("Thanks to 〜, / 分詞構文 / with O C", "文の頭の飾り → カンマのあとが主語", "Hidden behind …, a key …"),
           ("同格 / 強調 / so 〜 that", "that は前の語で見分ける", "It was not until … that …"),
           ("where / , which / whose", "名詞の説明はどこまで?", "the town where I grew up"),
           ("the 比較級 / Not only / CVS", "比較と倒置 → 本当の主語をさがす", "Not only is the app …")]
SUMMARY_SAY = ("まとめです。長い英文は、まず、*主語と動詞*をさがす。主語が長いのか、文の頭に飾りがあるのか、ザットはどの種類か、"
               "名詞の説明はどこまでか。そして、倒置なら、本当の主語はうしろ。この見分けができれば、初めて見る英文も、*型で読めます*。")
DISP.update({"ザット": "that"})

META = dict(
    title="英文解釈の総まとめ30問|長い主語・分詞構文・that・関係詞・倒置を図解で【大学受験・英検準1級】",
    title_b="長い英文が読めるようになる英文解釈30問|主語と動詞の見つけ方を総復習【英語の学び直し・TOEIC長文にも】",
    book="reading", topic="英文解釈の構文(総まとめ)",
    thumb=("英文解釈", "総まとめ 図解で解説", "30", "の構文を攻略"),
    overview="大学受験・英検準1級で差がつく英文解釈の構文を、30問の図解でまとめて解説します📖\n"
             "長い主語・形式主語 → 文頭の飾り・分詞構文 → that の見分け方 → 関係詞 → 比較・倒置 の順に進みます。\n\n"
             "1問ずつ「英文 → 考える時間 → 3ステップの解説 → 和訳 → 応用問題と答え」。チャプターから気になる構文だけ見ることもできます。\n"
             "共通テスト・TOEIC の長文や、大人の英語の学び直しにも。",
    moment="付帯状況の with や分詞構文は、解説を聞けば分かっても、初めて見る長文の中だと止まりがちです。\n"
           "型を見た回数が増えるほど、止まらずに読めるようになります💡",
    hashtags="#英文解釈 #英文読解 #大学受験英語",
    tags="英文解釈,英文読解,構文,総まとめ,長文読解,大学受験,英検準1級,英検2級,共通テスト,TOEIC長文,和訳,分詞構文,同格のthat,強調構文,関係詞,倒置,形式主語,英語の学び直し",
)


def stamp(x):
    h, m, s = int(x // 3600), int(x % 3600 // 60), int(x % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def setup():
    ye.DISP.update(th.DISP); ye.DISP.update(sl.DISP); ye.DISP.update(DISP)
    sl.APP_SAY = APP
    sl.INTRO, sl.SUMMARY, sl.SUMMARY_SAY, sl.END_HOOK = INTRO, SUMMARY, SUMMARY_SAY, sl.END_HOOK
    sl.LABEL, sl.HINT, sl.SUM_TITLE = th.LABEL, "*主語* と *動詞* はどこ?", "まとめ|英文解釈の見分け方"
    sl.META, sl.PERSON, sl.SEED = META, 1, "seidoku_total_"
    sl.ANS_LINES = True  # 応用の正解の訳を選択肢の行ごとに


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
    yt_thumb.make(*V["thumb"], yt_thumb.PEOPLE[sl.PERSON], ye.OUT / f"{KEY}_thumb.jpg")
    print(txt, stamp(total))


def main(cmd):
    setup()
    chap_fn = lambda i, L: f"問題{i} {CHAP[L['no']]}"
    if cmd == "test":  # 1問(付帯状況の with)+案内2つをまとめて確認
        S, chapters = sl.build([21], chap_fn=chap_fn, ctas={1: [RX, (SCORE, score_card)]})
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
