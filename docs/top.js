/* トップの上半分(2026-11-29 案A:白い方眼 × カード)。index.html のホームの先頭に差しこむ。
   - 今日の1問(その場で答えられる)
   - 入口のカード(アイコンつき。英文法・リスニング・英文読解・TOEIC・英検・単語・フレーズ)
   - 今月のおすすめ(PR):FEATURED からランダムに1つ。セール中のものを優先。名前は青い文字のリンク、
     タップで「よいところ・気になるところ・こんな人に」を開き、最後にボタン。
   文言は PROMO.md の「橋渡し」の型(学んだこと → 次の段階 → 教材 → お得情報)で、押し売りしない。 */
(function () {
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const ICON = {
    grammar: '<path d="M4 19V5a2 2 0 0 1 2-2h9l5 5v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><path d="M14 3v5h5"/><path d="M8 13h8M8 17h5"/>',
    listen: '<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3" y="14" width="4" height="7" rx="1.5"/><rect x="17" y="14" width="4" height="7" rx="1.5"/>',
    read: '<path d="M2 5h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H2z"/><path d="M22 5h-7a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h8z"/>',
    toeic: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><path d="M3 13h18"/>',
    eiken: '<circle cx="12" cy="9" r="6"/><path d="M8.5 14 7 22l5-3 5 3-1.5-8"/>',
    tango: '<rect x="3" y="6" width="14" height="14" rx="2"/><path d="M7 2h12a2 2 0 0 1 2 2v12"/><path d="M7 13h6"/>',
    phrase: '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
  };
  const svg = (k) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICON[k]}</svg>`;
  const TILES = [
    { k: "grammar", t: "英文法", s: "2択クイズ・音声つき", href: "#goals", c: "#2e62e8", big: true },
    { k: "listen", t: "リスニング", s: "1回で聞き取る耳トレ", href: "listening/", c: "#1e965a" },
    { k: "read", t: "英文読解", s: "S と V が見える", href: "reading/", c: "#2e62e8" },
    { k: "toeic", t: "TOEIC", s: "Part 7 を30秒で", href: "reading/", c: "#e2741c" },
    { k: "eiken", t: "英検", s: "2級〜準1級の英作文", href: "tango-advanced/", c: "#1e965a" },
    { k: "tango", t: "単語", s: "例文と音声で覚える", href: "tango/", c: "#2e62e8" },
    { k: "phrase", t: "フレーズ", s: "日常会話の5選・10選", href: "list/", c: "#e2741c" },
  ];

  // 今月のおすすめ(正直レビュー)。key は recommend.js の ITEMS。sale は SALES / PERKS から自動で
  const FEATURED = [
    { key: "speak", lead: "問題は解けるのに、話すと出てこない人へ",
      good: ["AI相手なので、間違えても恥ずかしくない", "目を閉じて耳と声だけでも進められる(昼休み・散歩中に)", "間違えた表現を、あとで自動で復習できる"],
      bad: ["文法を理屈から学ぶ教材ではない(文法書と一緒に)", "慣れると緊張感が減るので、人と話す練習も足したい"],
      who: "勉強はしてきたけど、話す量が足りない人" },
    { key: "progrit", lead: "何をどれだけやればいいか、迷っている人へ",
      good: ["学習の中身と量を、一緒に決めてくれる", "毎日の進み具合を見てもらえるので、続けやすい"],
      bad: ["料金は高め。まずは無料カウンセリングで合うかを確かめたい"],
      who: "期限までに、最短で結果を出したい人" },
    { key: "nativecamp", lead: "AI相手に慣れたら、人と話してみたい人へ",
      good: ["予約なしで、話したいときにすぐ始められる", "レッスン回数に上限がない"],
      bad: ["講師によって教え方に差がある。お気に入りを見つけるまで少し試したい"],
      who: "スキマ時間に、人と話す練習をしたい人" },
    { key: "studysapuri", lead: "TOEIC の勉強を、スマホで続けたい人へ",
      good: ["文法の学び直しから、パート別の対策まで1つで", "動画の講義がわかりやすい"],
      bad: ["自分で進めるタイプなので、毎日の習慣づくりは自分しだい"],
      who: "通勤中などのスキマ時間で、TOEIC を伸ばしたい人" },
    { key: "hanon", lead: "わかる文法を、口から出る英語にしたい人へ",
      good: ["中学レベルの文法を、音声のリピートで体にしみこませる", "1回が短く、毎日続けやすい"],
      bad: ["単調なくり返しが苦手な人には、少しつらい"],
      who: "最初の1冊に迷っている、英会話の入門の人" },
    { key: "reading", lead: "英文を「なんとなく」でなく、正確に読みたい人へ",
      good: ["品詞と文の形を、言葉で一つずつ説明してくれる", "わかったつもりを壊してくれる"],
      bad: ["分厚くて文章量が多い。最初から順番に読むのが前提"],
      who: "受験・英検準1級で、読解の土台を作りたい人" },
  ];

  const css = `
  .lnd{position:relative;box-sizing:border-box;width:100%;max-width:100%;overflow:hidden;margin:0 0 8px;padding:18px 12px 6px;border-radius:20px;background-color:#f7f7f5;
    background-image:linear-gradient(#e8e8e6 1.5px,transparent 1.5px),linear-gradient(90deg,#e8e8e6 1.5px,transparent 1.5px);background-size:32px 32px}
  .lnd h1{margin:6px 0 2px;text-align:center;font-size:17px;font-weight:500;color:#777}
  .lnd .sel{display:block;width:fit-content;max-width:100%;margin:0 auto 16px;padding:4px 12px;border:2px solid #2e62e8;background:#e8efff;font-size:22px;font-weight:800;color:#181818;position:relative}
  .lnd .sel:before,.lnd .sel:after{content:"";position:absolute;width:8px;height:8px;background:#fff;border:2px solid #2e62e8;top:-6px;left:-6px}
  .lnd .sel:after{left:auto;right:-6px;top:auto;bottom:-6px}
  .lnd .card{background:#fff;border-radius:18px;box-shadow:0 6px 18px rgba(0,0,0,.07);border:1px solid #ececec}
  .lnd .today{padding:16px}
  .lnd .tag{display:inline-block;padding:3px 12px;border-radius:99px;background:#2e62e8;color:#fff;font-size:12px;font-weight:700}
  .lnd .tq{margin:12px 0 4px;font-family:"Source Serif 4",Georgia,serif;font-size:21px;font-weight:700;line-height:1.4}
  .lnd .tj{font-size:13px;color:#777;margin:0 0 12px}
  .lnd .ops{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}
  .lnd .ops button{padding:12px 8px;border-radius:12px;border:2px solid #dfe3ec;background:#f6f7fb;font-size:17px;font-weight:700;font-family:Georgia,serif;cursor:pointer}
  .lnd .ops button.ok{border-color:#2e62e8;background:#e8efff;color:#2e62e8}
  .lnd .ops button.ng{opacity:.45}
  .lnd .res{margin-top:10px;font-size:14px;line-height:1.6}
  .lnd .res a,.lnd .res button{color:#2e62e8;font-weight:700;background:none;border:0;padding:0;cursor:pointer;font-size:14px}
  .lnd .tiles{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px;margin:16px 0}
  .lnd *{box-sizing:border-box}
  .lnd .tile{min-width:0;display:flex;gap:10px;padding-right:30px !important;align-items:flex-start;padding:14px;text-decoration:none;color:#181818;position:relative}
  .lnd .tile.big{grid-row:span 2;flex-direction:column}
  .lnd .tile .ic{flex:none;width:38px;height:38px;border-radius:11px;display:grid;place-items:center;color:#fff}
  .lnd .tile .ic svg{width:22px;height:22px}
  .lnd .tile b{display:block;font-size:16px;color:#181818}
  .lnd .tile span{display:block;font-size:12px;color:#888;margin-top:2px;overflow-wrap:anywhere}
  .lnd .tile>span:last-of-type{min-width:0}
  .lnd .tile i{position:absolute;right:12px;bottom:10px;font-style:normal;font-weight:700}
  .lnd .feat{padding:14px 16px;margin-bottom:12px}
  .lnd .feat .row{display:flex;align-items:center;justify-content:space-between;gap:8px}
  .lnd .feat small.pr{font-size:11px;color:#999;border:1px solid #ccc;border-radius:4px;padding:0 5px}
  .lnd .feat .ttl{font-size:12px;color:#888;font-weight:700}
  .lnd .feat .lead{margin:6px 0 4px;font-size:15px;font-weight:700;line-height:1.5}
  .lnd .feat a.nm{overflow-wrap:anywhere;color:#2e62e8;font-weight:800;font-size:17px;text-decoration:underline;text-underline-offset:3px}
  .lnd .feat .sale{display:inline-block;margin:6px 0 0;padding:3px 10px;border-radius:99px;background:#fff1ec;color:#d84a2b;font-size:12px;font-weight:700}
  .lnd .feat details{margin-top:8px}
  .lnd .feat summary{cursor:pointer;color:#2e62e8;font-size:13px;font-weight:700;list-style:none}
  .lnd .feat summary::-webkit-details-marker{display:none}
  .lnd .feat ul{margin:6px 0;padding-left:1.1em;font-size:13px;line-height:1.7}
  .lnd .feat h4{margin:10px 0 2px;font-size:12px;color:#888}
  .lnd .feat .go{display:block;margin-top:10px;padding:12px;border-radius:12px;background:#2e62e8;color:#fff;text-align:center;text-decoration:none;font-weight:700}
  .lnd .feat .fine{font-size:11px;color:#999;margin-top:6px}
  `;

  function pickFeatured() {
    const items = window.ITEMS || {};
    const sales = window.SALES || {};
    const today = new Date().toISOString().slice(0, 10);
    const ok = FEATURED.filter((f) => items[f.key] && (items[f.key].url));
    const onSale = ok.filter((f) => sales[f.key] && (!sales[f.key].until || sales[f.key].until >= today));
    const pool = onSale.length && Math.random() < 0.6 ? onSale : ok;  // セール中を少し優先
    return pool[Math.floor(Math.random() * pool.length)];
  }

  function featHTML(f) {
    const it = window.ITEMS[f.key];
    const R = (window.REVIEWS || {})[f.key];
    if (R) f = Object.assign({}, f, { good: R.good, bad: R.bad, who: R.who, fix: R.fix });
    const sale = (window.SALES || {})[f.key];
    const perk = ((window.PERKS || {})[f.key] || [])[0];
    let badge = "";
    if (sale) { const [, m, d] = sale.checked.split("-"); badge = `${esc(sale.text)}(${+m}/${+d}時点)`; }
    else if (perk) badge = esc(perk);
    const li = (a) => a.map((x) => `<li>${esc(x)}</li>`).join("");
    return `<div class="card feat">
      <div class="row"><span class="ttl">今月のおすすめ</span><small class="pr">PR</small></div>
      <p class="lead">${esc(f.lead)}</p>
      <a class="nm" href="${esc(it.url)}" target="_blank" rel="noopener sponsored" data-feat="${esc(f.key)}">${esc(it.name)}</a>
      ${badge ? `<div><span class="sale">${badge}</span></div>` : ""}
      <details><summary>正直レビューを読む ▾</summary>
        <h4>よいところ</h4><ul>${li(f.good)}</ul>
        <h4>気になるところ</h4><ul>${li(f.bad)}</ul>
        ${f.fix && window.ABFIX === "B" ? `<p style="margin:4px 0 0;padding:6px 10px;border-left:3px solid #16a394;background:#f2faf8;font-size:12px;line-height:1.6">補うなら:${esc(f.fix)}</p>` : ""}
        <h4>こんな人に</h4><ul><li>${esc(f.who)}</li></ul>
        <a class="go" href="${esc(it.url)}" target="_blank" rel="noopener sponsored" data-feat="${esc(f.key)}">くわしく見る →</a>
        ${sale && sale.fine ? `<p class="fine">${esc(sale.fine)}</p>` : ""}
      </details>
    </div>`;
  }

  window.renderLanding = function (el, opt) {
    if (!el) return;
    if (!document.getElementById("lnd-css")) { const st = document.createElement("style"); st.id = "lnd-css"; st.textContent = css; document.head.appendChild(st); }
    const q = opt.quiz;
    const ans = q ? q.options[q.answer - 1] : "";
    const f = pickFeatured();
    el.innerHTML = `<section class="lnd">
      <h1>1日1問で、</h1><span class="sel">英語が読める・聞ける</span>
      ${q ? `<div class="card today">
        <span class="tag">今日の1問</span>
        <p class="tq">${esc(q.question)}</p>
        <p class="tj">${esc(q.category || "")}${q.category ? "|" : ""}かっこに入るのはどっち?</p>
        <div class="ops">${q.options.map((o, i) => `<button data-i="${i + 1}">${"①②"[i]} ${esc(o)}</button>`).join("")}</div>
        <div class="res" id="lnd-res"></div>
      </div>` : ""}
      <div class="tiles">${TILES.map((t) => `<a class="card tile${t.big ? " big" : ""}" href="${t.href}">
        <span class="ic" style="background:${t.c}">${svg(t.k)}</span><span><b>${t.t}</b><span>${t.s}</span></span><i style="color:${t.c}">→</i></a>`).join("")}</div>
      ${f ? featHTML(f) : ""}
    </section>`;
    el.querySelectorAll(".ops button").forEach((b) => (b.onclick = () => {
      const right = +b.dataset.i === q.answer;
      el.querySelectorAll(".ops button").forEach((x) => { x.disabled = true; x.classList.add(+x.dataset.i === q.answer ? "ok" : "ng"); });
      const r = el.querySelector("#lnd-res");
      r.innerHTML = `${right ? "⭕ 正解!" : "❌ 正解は " + "①②"[q.answer - 1] + " " + esc(ans)}<br>${esc((q.translation || ""))}<br><button id="lnd-more">解説と、続きの問題へ →</button>`;
      r.querySelector("#lnd-more").onclick = opt.start;
      try { window.gtag && gtag("event", "today_quiz", { correct: right }); } catch (e) {}
    }));
    el.querySelectorAll("[data-feat]").forEach((a) => a.addEventListener("click", () => {
      try { window.gtag && gtag("event", "link_click", { label: "top_featured_" + a.dataset.feat, ab: "fix" + (window.ABFIX || "A") }); } catch (e) {}
    }));
    const g = el.querySelector('a[href="#goals"]');
    if (g) g.onclick = (e) => { e.preventDefault(); const t = document.getElementById("goals"); if (t) t.scrollIntoView({ behavior: "smooth" }); };
  };
})();
