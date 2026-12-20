// 長い商品名・説明は、言葉の切れ目(空白・読点・句点・中黒・かっこの前)でだけ改行する。スマホで「フレー/ズ」のように切れないように
window.nb = (s) => String(s || "")
  .replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]))
  .replace(/[(（]?[^ 、。・(（]+[、。・]*|[(（]/g, (w) => `<span class="nb">${w}</span>`);
document.head.insertAdjacentHTML("beforeend", "<style>.nb{display:inline-block!important;margin:0!important;padding:0!important;font-size:inherit!important;font-weight:inherit!important;color:inherit!important;background:none!important;line-height:inherit!important}</style>");

// サイトに出すおすすめ(元データと選定理由は affiliates.md)。
// キーはシリーズ名(TOEIC / 英検2級 / 読解・イディオム)。文法の項目名(時制など)をキーにすると、その項目だけ出し分けられる。
//   title / items … 間違えた・読めなかった人向け(items[0] は解説の下にも1行で出る)
//   up            … 全問正解した人向けの「次の一歩」
// A8 のリンクは計測用画像(pixel)とセットで置く。
const A8 = (id, host) => ({
  url: `https://px.a8.net/svt/ejp?a8mat=${id}`,
  pixel: `https://${host}.a8.net/0.gif?a8mat=${id}`,
});
const AMAZON = (asin, linkId) => `https://www.amazon.co.jp/dp/${asin}?tag=mokumoku70e-22&linkCode=ll2&linkId=${linkId}&language=ja_JP&ref_=as_li_ss_tl`;

const ITEMS = {
  speak141: { name: "改訂版 英語で話す力。141のサンプル・スピーチで鍛える!", note: "賛成・反対・中立の3つの立場で、意見を英語で言う練習。スピーキング試験対策にも", url: "https://link.amazon/B0f7iQMGg" },
  chiteki: { name: "知的な英語ネイティブが日常会話で使う表現", note: "堅苦しくない、でも幼稚でない大人の言い回し。音声つき", url: "https://link.amazon/B0aEJLNfS" },
  crack10: { name: "難関大に合格する 英語長文 Crack10", note: "長文を「文と文の流れ」で読む10のルール。難関大の設問の解き方まで", url: "https://link.amazon/B0imP6GsX" },
  shortcuts: { name: "大学受験 英文法・語法SHORTCUTS", note: "よく出る良問だけの254問。全問に正解率つきで、苦手の見極めがしやすい", url: "https://link.amazon/B0bwqM40M" },
  takeoka_drill: { name: "読むため書くための英文法ドリル Advanced", note: "約1200問の短い記述で、文法の抜けを1つずつ確認できる", url: "https://link.amazon/B05lGU2Kg" },
  classic_basic: { name: "基礎からの英文解釈クラシック", note: "品詞・文型・句と節を固めて、英文を「自動で」正しく読めるように", url: "https://link.amazon/B0iALvSYs" },
  basic_lecture: { name: "Basic Lecture 動画でわかる英文法[読解入門編]", note: "いちばん最初の英文解釈に。短期間で読み切れて、動画つき", url: "https://link.amazon/B0ba1uAVC" },
  takeoka_handbook: { name: "読むため書くための英文法ハンドブック", note: "1ポイント1ページ。竹岡先生の音声講義つきで、辞書のように引ける", url: "https://link.amazon/B00KjCWDz" },
  jokyu: { name: "読解のための上級英文法", note: "ふつうの参考書では見落としがちな文法・語法168項目を入試の実例で", url: "https://link.amazon/B01CRYH2s" },
  oni100: { name: "英語リーディングの鬼100則", note: "構造を論理的に読み解く100のルール。最難関・原書レベルを目指す人に", url: "https://link.amazon/B0cLN35ZV" },
  hanon_phrase: { name: "英語のハノン フレーズ編", note: "会話劇の中のフレーズを、くり返しの口頭練習で身につける", url: "https://link.amazon/B02PMFSik" },
  setphrase: { name: "英語の壁を乗り越えるセットフレーズ1000", note: "知ってる単語なのに意味が変わるフレーズを、穴埋めクイズで", url: "https://link.amazon/B0159dCGh" },
  kikufure: { name: "TOEIC L&Rテスト 聞いて覚える頻出英語フレーズ キクフレ", note: "TOEICによく出るフレーズを、音声つきで", url: "https://link.amazon/B09qOB6Ou" },
  horikoshi: { name: "堀越先生の 英文読解ガチ講義", note: "英文を「カタマリ」で読む。授業動画つき", url: "https://link.amazon/B01zLDQpI" },
  brushup: { name: "英語リーディング・ブラッシュアップ(登木健司)", note: "読解のつまずきポイントを見開きでサクッと", url: "https://link.amazon/B0jeP08qp" },
  studysapuri: { name: "スタディサプリENGLISH TOEIC対策コース", note: "文法の学び直しからパート別の対策まで、スマホで。7日間無料で試せます", ...A8("3BDQJ0+CTF05E+3AQG+C6QR6", "www19") },
  hanon: { review: "https://note.com/english__nonono/n/n8b3b665fef6a", reviewText: "実際に使った感想(note)", name: "英語のハノン 初級", note: "わかる文法を「口から出る」ところまで落とし込むドリル", url: AMAZON("B09NY53725", "aaa9fc05b00ffc5bcfd72de9d08bdca0") },
  progrit: { name: "PROGRIT(プログリット)", note: "何をどれだけやるかを一緒に決めてくれる英語コーチング", ...A8("3H5XC5+AUKF5U+3NP4+60OXE", "www19") },
  liberty: { name: "LIBERTY ENGLISH", note: "TOEIC・TOEFL・大学受験のハイスコアを目指す人向けの英語スクール", ...A8("3Z6RWJ+CTF05E+4MWC+5YRHE", "www11") },
  scramble: { name: "スクランブル英文法・語法 5th Edition", note: "入試頻出の文法・語法を1冊で。解説が簡潔で、音声つき", url: AMAZON("B0G47KNCKX", "0ce4d1d04fdd489440ff1dce4f987caf") },
  eureka: { name: "大学入試 英文法 Eureka!", note: "暗記だけでは解けない「差がつく」文法問題を約250問", url: AMAZON("B09MTFCF6W", "ba588e8cadb139770f883ff2963f9530") },
  idiomatic: { name: "飛躍のフレーズ IDIOMATIC 300", note: "よくある言い回しを、英文ごと覚えられる。問題300問つき", url: "https://link.amazon/B0eHBRPkB" },
  reading: { review: "https://note.com/english__nonono/n/nbd74a444ec7c", reviewText: "4周した感想(note)", name: "基本文法から学ぶ 英語リーディング教本", note: "文法を土台に、英文を正確に読めるようになる定番の1冊", url: AMAZON("B0B2VJ8BL5", "d769300620a82fda9aee29d46db9f42e") },
  realize: { name: "Realize 英文「解釈」演習99 発展レベル", note: "難関大の和訳問題で、意味を正確につかむ練習", url: AMAZON("B0FYMTW7XT", "0962d322f17bca5063631e367e0dd55a") },
  pinnacle: { name: "大学入試 無敵の難単語 PINNACLE 420", note: "難しい単語で読む手が止まる人に", url: AMAZON("B0CK4HSRZN", "8ecd3ddef08dd6642b8ef647882ce7d7") },
  speak: { review: "https://note.com/english__nonono/n/n99960bcd7af3", reviewText: "600分使ってみた体験記(note)", name: "スピーク(AI英会話アプリ)", note: "AIを相手に、声に出して英会話の練習。24時間・予約なしで、1日5分から", ...A8("45KI4S+B1PKVM+5PZU+5YRHE", "www10") },
  torabit: { name: "TORAbit(トラビット)", note: "シャドーイングと瞬間英作文を、AIの採点つきで1日5分から", ...A8("3ZI1Y9+3LSK76+3N0O+TS3OI", "www11") },
  yumekana: { name: "夢カナ留学", note: "ワーホリ・留学の無料カウンセリング(18〜30歳が対象)", ...A8("3Z2Q3B+AL1HHE+4Q46+5YJRM", "www19") },
  qqenglish: { name: "QQ English(カランメソッド)", note: "カランメソッドの正式認定校。質問にすぐ英語で答えるくり返しで、話す・聞く力を一気に伸ばす", ...A8("3BDOYJ+662QYQ+4HHM+614CY", "www12") },
  nativecamp: { name: "ネイティブキャンプ(オンライン英会話)", note: "予約なしで、話したいときにすぐレッスン。7日間無料で試せます", ...A8("3BDOYJ+6NCBIA+35VG+64JTE", "www13") },
  sankei: { name: "産経オンライン英会話Plus", note: "日本人講師も選べる。無料体験レッスン4回つき", ...A8("3H3U53+6W9TKY+2TV8+HWXLE", "www15") },
  audible: { name: "Audible(オーディオブック)", note: "洋書の朗読を聞き流して、英語の耳をつくる。30日間無料体験", url: "https://link.amazon/B0ijzurA9" },
  dive: { name: "リゾートバイト ダイブ", note: "住み込みで働きながら、英語を使う職場もさがせる", ...A8("4BEOXU+8C4SI+4Z92+626XU", "www15") },
  oversight: { name: "大学入試英単語 OVERSIGHT", note: "「見たことはあるのに訳せない」300語をクイズ形式で", url: AMAZON("B0H2BMN624", "c9b5d7da796b8d08904c91469500b648") },
};

window.RECOMMEND = {
  TOEIC: {
    title: "TOEICの文法を、スキマ時間で固めるなら",
    items: [ITEMS.studysapuri, ITEMS.hanon],
    up: { title: "スコアをもう一段上げたい人へ", items: [ITEMS.progrit, ITEMS.liberty] },
  },
  英検2級: {
    title: "この文法を1冊で体系的に固めるなら",
    items: [ITEMS.scramble, ITEMS.shortcuts],
    up: { title: "標準レベルから一歩抜け出したい人へ", items: [ITEMS.eureka, ITEMS.takeoka_drill] },
  },
  "読解・イディオム": {
    title: "こういう表現を、もっと読めるようになるなら",
    items: [ITEMS.idiomatic, ITEMS.basic_lecture, ITEMS.classic_basic],
    up: { title: "難しい英文も読み切りたい人へ", items: [ITEMS.crack10, ITEMS.oni100] },
  },
  default: {
    title: "英文法をまとめて固めるなら",
    items: [ITEMS.scramble, ITEMS.shortcuts],
  },
};

// 解説の下に出す1件を、問題ごとに選ぶためのルール。
//   hook   … 商品ごとの誘い文句
//   SERIES … シリーズごとの候補。問題番号で順番に出し分ける(同じリンクばかり続かないように)
//   CATEGORY … 文法の項目に合う商品があれば、そちらを優先
window.HOOKS = {
  studysapuri: "TOEICの文法を、スキマ時間で固めるなら",
  hanon: "わかる文法を、話せる英語に変えるなら",
  scramble: "この文法を1冊で体系的に固めるなら",
  eureka: "もう一段むずかしい文法問題に挑むなら",
  idiomatic: "こういう言い回しを、もっと読めるようになるなら",
  reading: "英文を正確に読む力をつけるなら",
  pinnacle: "難しい単語で読む手が止まらないように",
  oversight: "知っている単語の「意外な訳」を押さえるなら",
  realize: "難しい英文の意味を、正確につかむなら",
};
window.PICKS = {
  SERIES: {
    TOEIC: ["studysapuri", "shortcuts", "scramble", "hanon", "takeoka_handbook"],
    英検2級: ["scramble", "hanon", "shortcuts", "takeoka_drill", "eureka", "takeoka_handbook"],
    "読解・イディオム": ["idiomatic", "basic_lecture", "classic_basic", "reading", "crack10", "realize", "oni100", "jokyu", "pinnacle", "oversight"],
  },
  CATEGORY: {
    イディオム: ["idiomatic", "chiteki", "hanon_phrase"],
    名詞: ["oversight", "takeoka_handbook"],
    品詞: ["classic_basic", "scramble"],
    倒置: ["eureka", "jokyu"],
    関係詞: ["shortcuts", "takeoka_handbook"],
    仮定法: ["takeoka_handbook", "shortcuts"],
    時制: ["shortcuts", "takeoka_drill"],
    比較: ["takeoka_drill", "eureka"],
  },
};
window.ITEMS = ITEMS;
// 正直レビュー(よいところ・気になるところ・こんな人に)。問題ページのおすすめ欄とトップの「今月のおすすめ」で共通に使う。
// 押し売りしない:気になるところも必ず書く。商品の説明(note)から書けることだけ。新しい商材はここに足す(PROMO.md)
// 「補うなら」の一行は A/B(見る人ごとに固定)で出す/出さないを比べる。GA4 の link_click の ab=fixA/fixB
window.ABFIX = (() => { try { let v = localStorage.getItem("abfix"); if (v !== "A" && v !== "B") localStorage.setItem("abfix", (v = Math.random() < 0.5 ? "A" : "B")); return v; } catch (e) { return "A"; } })();
window.REVIEWS = {
  speak: { good: ["AI相手なので、間違えても恥ずかしくない", "目を閉じて、耳と声だけでも進められる", "間違えた表現を、あとで自動で復習できる"],
           bad: ["文法を理屈から学ぶ教材ではない(文法書と一緒に)", "慣れると緊張感が減るので、人と話す練習も足したい"], who: "勉強はしてきたけど、話す量が足りない人", fix: "文法は、このサイトの英文法クイズで苦手を確かめてから、文法書を1冊そばに。口に出す練習と相性がいいのは「英語のハノン」。" },
  progrit: { good: ["学習の中身と量を、一緒に決めてくれる", "毎日の進み具合を見てもらえるので、続けやすい"],
             bad: ["料金は高め。まずは無料カウンセリングで合うかを確かめたい"], who: "期限までに、最短で結果を出したい人", fix: "まずは無料カウンセリングで、計画だけ聞いてみるのも手。自分で進めるなら、このサイトの毎日の1問で習慣づくりから。" },
  nativecamp: { good: ["予約なしで、話したいときにすぐ始められる", "レッスン回数に上限がない"],
                bad: ["講師によって教え方に差がある。合う先生を見つけるまで少し試したい"], who: "スキマ時間に、人と話す練習をしたい人", fix: "最初は AI 相手(スピーク)で言いたいことを準備してから、人と話すと緊張が減ります。" },
  studysapuri: { good: ["文法の学び直しから、TOEIC のパート別対策まで1つで", "スマホで動画の講義を見られる"],
                 bad: ["自分で進めるタイプなので、毎日の習慣づくりは自分しだい"], who: "通勤中などのスキマ時間で、TOEIC を伸ばしたい人", fix: "毎日の習慣は、このサイトの「今日の1問」とセットにすると続けやすいです。" },
  hanon: { good: ["中学レベルの文法を、音声のくり返しで口から出るようにする", "1回が短く、毎日続けやすい"],
           bad: ["単調なくり返しが苦手な人には、少しつらい"], who: "わかる文法を、話せる英語にしたい人", fix: "くり返しが単調に感じたら、1日1ユニットだけ、スピークで声に出す練習と交互に。" },
  shortcuts: { good: ["よく出る良問だけの254問で、量がちょうどいい", "全問に正解率つきで、苦手が見つけやすい"],
               bad: ["問題集なので、文法をゼロから説明する本ではない"], who: "文法問題で、取りこぼしをなくしたい受験生", fix: "説明から学び直すなら、辞書のように引ける「読むため書くための英文法ハンドブック」をそばに。" },
  scramble: { good: ["入試に出る文法・語法を1冊で網羅", "解説が簡潔で、音声つき"],
              bad: ["量が多いので、1冊やり切るには計画が必要"], who: "文法を1冊で体系的に固めたい人", fix: "全部やろうとせず、このサイトの英文法クイズで間違えた単元から開くと、計画が立てやすいです。" },
  eureka: { good: ["暗記だけでは解けない「差がつく」問題が中心", "考え方まで説明してくれる"],
            bad: ["基礎が固まっていないと難しく感じる"], who: "基本は終わって、もう一段上を目指す人", fix: "基礎があやしい単元は、先に「SHORTCUTS」の問題で確かめてから戻ると、ぐっと解きやすくなります。" },
  takeoka_drill: { good: ["約1200問の短い記述で、抜けを1つずつ確認できる", "書くので、あいまいな知識があぶり出される"],
                   bad: ["記述なので、選択式よりも時間がかかる"], who: "文法を「使える」レベルまで固めたい人", fix: "時間がない日は、このサイトの2択クイズで確認だけでもOK。書く練習は週末にまとめて。" },
  takeoka_handbook: { good: ["1ポイント1ページで、辞書のように引ける", "音声の講義つき"],
                      bad: ["最初から通して読むより、調べる使い方向き"], who: "わからない文法を、その場で調べたい人", fix: "通して読む代わりに、このサイトの英文法クイズで間違えた項目だけ引く使い方がおすすめです。" },
  idiomatic: { good: ["よく出る言い回しを、英文ごと覚えられる", "300問の問題つきで確認できる"],
               bad: ["単語帳よりも1つ1つの分量が多い"], who: "熟語を、読める・使える形で覚えたい人", fix: "分量が多いと感じたら、このサイトのフレーズ集(音声つき)で、まず耳から慣れるのも手。" },
  reading: { good: ["品詞と文の形を、言葉で一つずつ説明してくれる", "わかったつもりを壊してくれる"],
             bad: ["分厚くて文章量が多い。最初から順番に読むのが前提"], who: "英文を「なんとなく」でなく、正確に読みたい人", fix: "いきなり分厚い本がつらければ、このサイトの「差がつく英文読解」のリールで、短い1文から慣れるのも手。" },
  classic_basic: { good: ["品詞・文型・句と節を固めて、英文を正しく読む土台を作る"],
                   bad: ["例文がやや硬め。受験向けの1冊"], who: "英文解釈を基礎からやり直したい受験生", fix: "例文が硬いと感じたら、身近な英文で練習できる「やさしい英文読解」のリールと並行して。" },
};


// ---- セール・キャンペーンの一言(吹き出しでボタンの上に出す) ----
// until を過ぎると自動で出なくなる。checked は最後に Amazon・A8 で確認した日(値段は日付つきで表示する)。
// 確認したら checked を更新する。Claude は作業のたびに、確認から3日以上たったものをリマインドする
window.SALES = {
  // 終了日の発表がないキャンペーンは until: null(日付は出さない)。fine は吹き出しの下に小さく出す注意書き
  speak: { text: "今なら1ヶ月180円で使い放題", until: null, checked: "2026-12-16", fine: "お試し後は年額プランに自動更新(終了24時間前まで解約OK)" },
  audible: { text: "プレミアムプラン最初の3か月が月額99円", until: "2026-12-23", checked: "2026-12-16", fine: "500円分のAmazonギフトカード特典つき・適用条件あり" },
  progrit: { text: "給付制度+割引で最大12.2万円おトク", until: null, checked: "2026-12-16", fine: "ビジネス英会話3か月・給付は修了条件あり" },
  qqenglish: { text: "全プランの初月999円(新規入会)", until: "2026-12-27", checked: "2026-12-20", fine: "月30・16・8・4回の全プランが対象・2か月目からは通常の会費で自動更新(プラン変更可)・無料体験レッスン2回あり" },
};
// いつも使えるキャンペーン(無料体験など)。セールがない日はこちらを出す
// [A, B] の2案を、見る人ごとにランダムで出し分ける(端末ごとに固定)。GA4 の link_click の copy(A/B)で、押されやすい言い方を比べる
window.PERKS = {
  studysapuri: ["7日間無料で試せる", "7日間無料。スマホですぐ始められる"],
  speak: ["24時間・予約なしで話せる", "AI相手だから、はずかしくない"],
  nativecamp: ["7日間無料・予約なしですぐ話せる", "7日間無料。今日このあと、すぐ話せる"],
  sankei: ["無料体験レッスン4回つき", "日本人講師も選べる。無料体験4回"],
  audible: ["30日間無料で聞き放題", "30日間無料。通勤時間が英語の時間に"],
  torabit: ["まずは無料で試せる", "1日5分から。まずは無料で"],
  yumekana: ["カウンセリングは無料。話を聞くだけでもOK", "費用はかからない。オンラインで相談できる"],
  _amazon: ["Kindleなら、すぐ試し読みできる", "無料サンプルで、中身を見てから決められる"],
};
window.AB = (() => {
  try {
    let v = localStorage.getItem("ab");
    if (v !== "A" && v !== "B") localStorage.setItem("ab", (v = Math.random() < 0.5 ? "A" : "B"));
    return v;
  } catch (e) { return "A"; }
})();
// ボタンの上の一言を決める。セール中(until まで)> 無料体験などの A/B > なし
window.promo = (it) => {
  const k = it && Object.keys(ITEMS).find((x) => ITEMS[x] === it);
  const sale = k && window.SALES[k];
  const today = new Date().toISOString().slice(0, 10);
  if (sale && (!sale.until || today <= sale.until)) {
    const [, cm, cd] = sale.checked.split("-");
    const end = sale.until ? `・${+sale.until.split("-")[1]}/${+sale.until.split("-")[2]}まで` : "";
    return { hot: true, copy: "sale", text: sale.text + end, note: `${+cm}/${+cd}時点`, fine: sale.fine };
  }
  const perk = (k && window.PERKS[k]) || (it && /amazon|amzn/.test(it.url) ? window.PERKS._amazon : null);
  if (!perk) return null;
  const pair = Array.isArray(perk) ? perk : [perk, perk];
  return { hot: false, copy: window.AB, text: pair[window.AB === "B" ? 1 : 0] };
};
// 吹き出しの HTML(クリック計測用に data-copy をつける)
window.promoTip = (it) => {
  const p = window.promo(it);
  if (!p) return "";
  return `<span class="tip ${p.hot ? "hot" : ""}" data-copy="${p.copy}">${p.hot ? "＼ " : ""}${window.nb(p.text)}${p.hot ? " ／" : ""}${p.note ? `<small>${window.nb(p.note)}</small>` : ""}${p.fine ? `<small class="fine">${window.nb(p.fine)}</small>` : ""}</span>`;
};

// 結果画面で、どのシリーズでも出す「次は話せる英語へ」
// 候補(pool)から毎回2つを選んで出す。GA4 の link_click(label)で、どれが押されているかを比べる
window.SPEAK = {
  title: "「わかるのに、話せない」を卒業するなら",
  pool: [ITEMS.speak, ITEMS.nativecamp, ITEMS.sankei, ITEMS.torabit, ITEMS.speak141],
};
// スピークは成約しやすいので、いつも1つ目に出す。2つ目は残りからランダム
window.SPEAK.items = [ITEMS.speak, ...window.SPEAK.pool.filter((it) => it !== ITEMS.speak).map((it) => [Math.random(), it]).sort((a, b) => a[0] - b[0]).slice(0, 1).map((x) => x[1])];
// フレーズ集のページの下に出す「聞き流し」の一言
window.LISTEN = { lead: "移動中に英語を聞き流すなら", item: ITEMS.audible };
// 結果画面のいちばん下に、さりげなく1行
window.ABROAD = {
  lead: "ワーホリや留学にちょっとでも興味があるなら、話を聞いてみるだけでも。どんな選択肢があるかがわかります。",
  item: ITEMS.yumekana,
};

// Google アナリティクス(GA4)の測定ID。空なら計測しない。例: "G-XXXXXXXXXX"
window.ANALYTICS_ID = "G-3FH38ZQJDF";

// 結果画面の下に出すリンク
window.LINKS = {
  instagram: "https://www.instagram.com/eng_navi/",
};
