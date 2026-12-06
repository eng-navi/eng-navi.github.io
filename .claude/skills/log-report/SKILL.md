---
name: log-report
description: 本人の「英語の勉強ログ」の毎日の報告。「ログ報告」「今日のログ」「〜やった」などの細切れの報告をその日のメモにため、「プレビュー」「仮の投稿内容」と言われたら Threads(eng_navi・quizify)とストーリー画像の案を見せる。トークンは最小限で。
---

# 英語の勉強ログ(毎日の報告)

トークン節約が最優先。ほかのファイル(ACCOUNTS.md の該当部分以外・スクリプト本体)は読まない。返事は1〜2行。

## 報告が来たとき(「ログ報告です」「単語 Unit1〜3 やった」など)
- `out/log_drafts/<今日の日付 YYYY-MM-DD>.md` に1行ずつ追記する(本人の言葉をなるべくそのまま。時刻を頭に付ける)。
  例:`- 21:05 単語帳 Unit1〜3`
- 返事は「メモしました(今日◯件)」だけ。まとめ・感想・アドバイスは言わない。

## 「プレビュー」「仮の投稿内容」と言われたとき
1. 今日のメモを読み、次の型にまとめる(全角140字以内。X にも使うため):
   ```
   DayN
   ✅ 項目:教材名 範囲 点数
   ✅ …
   💭 ひとこと(気づき・できなかったこと。本人の言葉を生かす)
   ```
   - N は `log_threads.START`(2026-12-06)からの日数+1(log_posts.json は読まない)。
   - 本人が言っていないことは足さない。英検を受けることは、本人が言うまで書かない。
2. quizify の Threads 用に、同じ中身で言い回しを少し変えた版を作る(順番・ひとことの言い方を変える。事実は変えない)。
3. 画像:`python3 -c "import story_log as s; print(s.render({'time':'YYYY-MM-DD HH:MM','text':'''<eng_navi の文>'''}))"` で方眼の画像を作り、パスを伝える(画像を読んで見るのは、はみ出しが心配な長い日だけ)。
3.5 DayN が3の倍数の日は、Threads のツリー返信(リンク1つ・体験の一言・#PR)も作る。順番と方針は ACCOUNTS.md「毎日の型」の行。X はリンクなし。
4. 見せるのは「eng_navi の文/quizify の文/画像のパス」の3つだけ。

## 「OK」「投稿して」「発信して」と言われたとき
**`log_post.py` があれば:** `python3 log_post.py out/log_drafts/<日付>.post.json` を実行し、結果を1〜2行で伝える。
(プレビューのときに、eng_navi の文・quizify の文・画像のパスを `<日付>.post.json` に保存しておく)

**まだなければ、先に1回だけ作る(本人に「最初の1回だけ作ります」と伝えてから)。仕様:**
- 入力:`{"date","eng":eng_navi の文,"quizify":言いかえ文,"image":画像のパス}`
- Threads:
  - eng_navi:threads.py の `load_env()` と `publish(text, topic_tag=...)`(threads.py:108 に使い方の例がある)で、topic_tag="英語の勉強ログ"
  - quizify:鍵は QUIZIFY_THREADS_USER_ID / QUIZIFY_THREADS_ACCESS_TOKEN(quizify_threads.py の `use_account()` を参考に)。トピックは付けなくてよい
- ストーリー(画像):インスタの API は公開 URL の画像しか受け付けない → 画像を `docs/stories/log/<日付>.png` にコピー → commit/push → URL(https://eng-navi.github.io/stories/log/<日付>.png)が開けるまで待つ → 各アカウントで `media_type=STORIES, image_url=…` を作成して公開。post.py の `api()`・`wait_until_ready()`・`post_story()`(動画用、post.py:196)の書き方をまねる。
- 対象アカウント(.env の鍵の頭):IG_(eng_navi)・QUIZIFY_IG_・EAR_IG_(耳トレ)・EASY_IG_(やさしい英文読解)・GEO_IG_(差がつく英文読解)。VOX_/IVY_/MANGA_/SCI_/SEA_ は止めたアカウントなので入れない(入れるか迷ったら本人に聞く)。
- 1つ失敗してもほかは続け、最後に「成功/失敗」を一覧で出す。同じ日を2回出さないよう、出したものは log_post_done.json に記録する。
- 最初はストーリー1アカウント(eng_navi)だけで試し、本人の OK のあと全部に。
- 作ったら、この節を「log_post.py を実行」だけに短くし、commit/push。X(Buffer)はつないでから足す。
