// The Tolkāppiyam, as the grammar the poem pages cite: /grammar (the books and chapters) and
// /grammar?i=19#s5 (a chapter's sūtras, each with an anchor the citation chips link to).
(function () {
  const esc = (s) => Th.esc(s == null ? '' : String(s));
  const el = document.getElementById('gram');
  const CREDIT = 'Tamil text: Project Madurai etext of the Tolkāppiyam (pmuni0100). Etext preparation: Dr. K. Kalyanasundaram, Lausanne. Proofreading: Mr. N. D. Logasundaram, Chennai. Sūtras are numbered within each chapter as the etext numbers them. © Project Madurai.';
  const credit = '<p class="pm-credit">' + CREDIT + ' <a href="/sources#tolkappiyam">Full credits</a></p>';

  async function index() {
    const idx = await Th.json('/data/tolkappiyam/index.json');
    const books = [];
    idx.iyals.forEach((x) => { if (!books.length || books[books.length - 1].book !== x.book) books.push({ book: x.book, ta: x.book_ta, tr: x.book_tr, en: x.book_en, iyals: [] }); books[books.length - 1].iyals.push(x); });
    el.innerHTML =
      '<p class="eyebrow">Grammar · <span lang="ta">இலக்கணம்</span></p>' +
      '<h1 lang="ta" style="font-size:clamp(34px,5vw,48px)">தொல்காப்பியம்</h1>' +
      '<p style="font-size:20px;font-weight:600;margin-top:4px">Tolkāppiyam</p>' +
      '<p class="lead" style="margin-top:10px">The oldest Tamil grammar we have, in ' + idx.count.toLocaleString('en') + ' short rules (sūtras) in three books: letters and how they join, words and their forms, and the subject matter and verse of poetry, where it sets out the tiṇais and the meters the Caṅkam poems use. The poem pages cite it where it names what the poem is doing.</p>' +
      credit +
      books.map((b) => '<section style="margin-top:34px"><h2><span lang="ta">' + esc(b.ta) + '</span> · ' + esc(b.tr) + '</h2><p class="muted">' + esc(b.en) + '</p>' +
        '<div class="cards three" style="margin-top:14px">' + b.iyals.map((x) =>
          '<a class="card" href="/grammar?i=' + x.iyal + '"><span class="muted small">' + x.n + ' · ' + x.count + ' sūtras</span><span lang="ta" style="font-size:22px;font-weight:700">' + esc(x.ta) + '</span><h3>' + esc(x.tr) + '</h3><span class="muted">' + esc(x.en) + '</span></a>').join('') +
        '</div></section>').join('');
  }

  async function chapter(i) {
    const x = await Th.json('/data/tolkappiyam/' + i + '.json');
    const idx = await Th.json('/data/tolkappiyam/index.json');
    document.title = 'Tolkāppiyam, ' + x.tr + ' · Thamizh.ai';
    Th.meta('Tolkāppiyam, ' + x.book_tr + ', ' + x.tr + ' (' + x.en + '): its ' + x.sutras.length + ' sūtras in Tamil with transliteration.');
    Th.crumbs('<a href="/library">Library</a> › <a href="/grammar">Grammar</a> › <strong>' + esc(x.tr) + '</strong>');
    const a = idx.iyals[i - 2], b = idx.iyals[i];
    el.innerHTML =
      '<p class="eyebrow">Tolkāppiyam · <span lang="ta">' + esc(x.book_ta) + '</span> · ' + esc(x.book_tr) + ' ' + x.n + '</p>' +
      '<h1 lang="ta" style="font-size:clamp(30px,4.5vw,42px)">' + esc(x.ta) + '</h1>' +
      '<p style="font-size:20px;font-weight:600;margin-top:4px">' + esc(x.tr) + ' · <span class="muted" style="font-weight:500">' + esc(x.en) + '</span></p>' +
      '<p class="muted" style="margin-top:6px">' + x.sutras.length + ' sūtras' + '</p>' +
      '<div class="sutras">' + x.sutras.map((s) =>
        '<section class="sutra" id="s' + s.n + '"><a class="snum" href="#s' + s.n + '" aria-label="Sūtra ' + s.n + '">' + s.n + '</a><div>' +
        s.lines.map((l, k) => '<p lang="ta" class="sl">' + esc(l) + '</p><p class="small muted str">' + esc(s.tr[k]) + '</p>').join('') +
        (s.note ? '<p class="small" style="margin-top:6px">Note: ' + esc(s.note) + '</p>' : '') +
        (s.ai ? '<div class="sai">' +
          '<p class="lbl">Translation</p><p>' + esc(s.ai.translation) + '</p>' +
          (s.ai.explanation ? '<p class="lbl">What it says</p><p class="muted">' + esc(s.ai.explanation) + '</p>' : '') +
          (s.ai.example ? '<div class="sex"><p class="lbl">Example <span class="tag">illustration</span></p><p lang="ta" class="ta">' + esc(s.ai.example.tamil) + '</p><p>' + esc(s.ai.example.note) + '</p></div>' : '') +
          '<p class="small muted">AI translation, explanation and example (' + esc(s.ai.model || 'Gemini') + ') · <a href="mailto:' + ['sriram', 'sriramhere.com'].join('@') + '?subject=' + encodeURIComponent('Tolkāppiyam ' + x.tr + ' ' + s.n) + '">Suggest a correction</a></p></div>' : '') +
        '</div></section>').join('') + '</div>' +
      '<div style="display:flex;justify-content:space-between;gap:12px;margin-top:28px;flex-wrap:wrap">' +
      (a ? '<a href="/grammar?i=' + a.iyal + '">‹ ' + esc(a.tr) + '</a>' : '<span></span>') +
      (b ? '<a href="/grammar?i=' + b.iyal + '">' + esc(b.tr) + ' ›</a>' : '') + '</div>' + credit;
    if (location.hash) { const t = document.querySelector(location.hash); if (t) { t.classList.add('cited'); t.scrollIntoView(); } }
  }

  const i = parseInt(new URLSearchParams(location.search).get('i') || '0', 10);
  (i >= 1 && i <= 27 ? chapter(i) : index()).catch(() => { el.innerHTML = '<p class="pending">This chapter could not be loaded.</p>'; });
})();
