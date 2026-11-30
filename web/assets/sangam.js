// Caṅkam anthologies: shared facts about the tiṇais, and the list, poem and tiṇai pages.
(function () {
  const AKAM = [
    { id: 'kuṟiñci', ta: 'குறிஞ்சி', en: 'Kuṟiñci', land: 'Mountains', mood: 'Union', moodTa: 'புணர்தல்', time: 'Midnight',
      season: 'The cool season and early dew', god: 'Cēyōṉ (Murukaṉ)', flower: 'The kuṟiñci flower', color: 'var(--kurinci)', soft: '#E6E3F5' },
    { id: 'mullai', ta: 'முல்லை', en: 'Mullai', land: 'Forest and pasture', mood: 'Patient waiting', moodTa: 'இருத்தல்', time: 'Evening',
      season: 'The rainy season', god: 'Māyōṉ', flower: 'Jasmine (mullai)', color: 'var(--mullai)', soft: '#DDEFE0' },
    { id: 'marutam', ta: 'மருதம்', en: 'Marutam', land: 'Farmland', mood: 'Lovers’ quarrel', moodTa: 'ஊடல்', time: 'Dawn',
      season: 'All seasons', god: 'Vēntaṉ', flower: 'The marutam tree', color: 'var(--marutam)', soft: '#F4E8CF' },
    { id: 'neytal', ta: 'நெய்தல்', en: 'Neytal', land: 'Seashore', mood: 'Pining', moodTa: 'இரங்கல்', time: 'Sunset',
      season: 'All seasons', god: 'Varuṇaṉ', flower: 'The water lily (neytal)', color: 'var(--neytal)', soft: '#DCEAF4' },
    { id: 'pālai', ta: 'பாலை', en: 'Pālai', land: 'Parched land', mood: 'Separation', moodTa: 'பிரிதல்', time: 'Midday',
      season: 'Summer and the late dew', god: 'Koṟṟavai', flower: 'The pālai tree', color: 'var(--palai)', soft: '#F6DAD5' },
  ];
  const TEXTS = {
    kuruntokai: { title: 'Kuṟuntokai', ta: 'குறுந்தொகை', kind: 'akam',
      about: 'Short poems of love, four to eight lines each. Every poem is set in one of five landscapes, its tiṇai, and the colophon says who is speaking.' },
    kalittokai: { title: 'Kalittokai', ta: 'கலித்தொகை', kind: 'akam', meter: 'kalippā',
      about: 'A hundred and fifty love poems in kalippā, the dramatic meter: many are dialogues, with the speakers trading lines. After an invocation, five sections follow, one for each tiṇai; tradition gives each section to one poet. The lines are longer and the poems are built in parts joined by short linking words.' },
    narrinai: { title: 'Naṟṟiṇai', ta: 'நற்றிணை', kind: 'akam',
      about: 'Poems of love, eight to thirteen lines each, between Kuṟuntokai\'s short poems and Akanāṉūṟu\'s long ones. Each has its tiṇai and a note on who is speaking and when. The tiṇai labels were added by the anthology\'s editors.' },
    ainkurunuru: { title: 'Aiṅkuṟunūṟu', ta: 'ஐங்குறுநூறு', kind: 'akam',
      about: 'Five hundred very short love poems, three to six lines each, in five hundreds, one for each tiṇai and each by one poet, and in tens, each ten with its own title. Two poems are lost.' },
    akananuru: { title: 'Akanāṉūṟu', ta: 'அகநானூறு', kind: 'akam',
      about: 'The long love poems, thirteen to thirty-one lines each. The numbering sets the tiṇai: odd numbers are pālai, numbers ending in 2 and 8 kuṟiñci, 4 mullai, 6 marutam and 0 neytal. Each has its speaker and poet.' },
    paripatal: { title: 'Paripāṭal', ta: 'பரிபாடல்', kind: 'puram', meter: 'paripāṭal', col: 'Sung to',
      about: 'Songs to Tirumāl and Cevvēḷ (Murukaṉ) and on the river Vaiyai at Madurai, made to be sung: each names its poet, the musician who set it and its paṇ (melodic mode). Of seventy songs, twenty-two survive.' },
    patirruppattu: { title: 'Patiṟṟuppattu', ta: 'பதிற்றுப்பத்து', kind: 'puram',
      about: 'Ten tens of poems in praise of the Cēra kings, each ten by one poet for one king. The first and last tens are lost, so 80 poems survive, numbered 11 to 90. Each poem\'s colophon gives it a title, taken from a striking phrase in it, with its theme, meter and rhythm.' },
    purananuru: { title: 'Puṟanāṉūṟu', ta: 'புறநானூறு', kind: 'puram',
      about: 'Four hundred poems of the outer world: kings and patrons, war and its cost, giving, grief and conduct. The colophon gives each poem its tiṇai and its theme (tuṟai).' },
  };
  const tinai = (id) => AKAM.find((t) => t.id === id);
  // Credit as Project Madurai asks; the full header pages are on /sources.
  const CREDIT = {
    kuruntokai: 'Tamil text: Project Madurai etext of Kuṟuntokai (pm0110). Etext preparation: Dr. K. Kalyanasundaram, Lausanne, Switzerland. Proofreading: Ms. Sarala Sandirasegarane, Kanpur, India. © Project Madurai.',
    narrinai: 'Tamil text: Project Madurai etext of Naṟṟiṇai (pm0296). Etext, notes and proofreading: N. D. LogaSundaram and Ms. Selvanayagi, Chennai. Bare etext: Dr. K. Kalyanasundaram, Lausanne, Switzerland. © Project Madurai.',
    ainkurunuru: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Aiṅkuṟunūṟu.',
    akananuru: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Akanāṉūṟu.',
    kalittokai: 'Tamil text: Project Madurai etext of Kalittokai (pmuni0221), from the romanized etext of Dr. Thomas Malten and colleagues, Institute of Indology and Tamil Studies, University of Cologne. Proofreading: R. Rajendran, Cincinnati. Web version: Dr. K. Kalyanasundaram, Lausanne. © Project Madurai.',
    paripatal: 'Tamil text: Project Madurai etext of Paripāṭal (pmuni0087). Etext preparation: Ganesh Mohan, Chennai. Proofreading: Ms. Sarala Sandirasegarane, Kanpur. Web version: Dr. K. Kalyanasundaram, Lausanne. © Project Madurai.',
    patirruppattu: 'Tamil text: Project Madurai etext of Patiṟṟuppattu (pmuni0038). Text input: Sivalingam Ramalingam, Helsinki. Proofreading and word separation: Periannan Chandrasekaran, Atlanta. © Project Madurai.',
    purananuru: 'Tamil text: Project Madurai etext of Puṟanāṉūṟu (pm0057). Etext preparation: staff and students of K.A.P. Viswanatham Higher Secondary School, Tiruchirappalli. Web version: Dr. K. Kalyanasundaram. © Project Madurai.',
  };
  const credit = (slug, p) => (p && p.source)
    ? '<p class="pm-credit">' + Th.esc(p.source.note) + ' <a href="/sources#' + p.source.code + '">Full credits</a></p>'
    : '<p class="pm-credit">' + CREDIT[slug] + ' <a href="/sources#' + ({ kuruntokai: 'pm0110', purananuru: 'pm0057', narrinai: 'pm0296', ainkurunuru: 'tvu', akananuru: 'tvu', patirruppattu: 'pmuni0038', kalittokai: 'pmuni0221', paripatal: 'pmuni0087' })[slug] + '">Full credits</a></p>';
  const esc = (s) => Th.esc(s == null ? '' : String(s));

  function chip(id, taName) {
    const t = tinai(id);
    if (t) return '<span class="tchip" style="background:' + t.soft + ';color:' + t.color + '">' + t.en + '</span>';
    return id ? '<span class="tchip">' + esc(id[0].toUpperCase() + id.slice(1)) + '</span>' : '<span class="muted small">not given</span>';
  }

  // ---- list page: /anthology?t=kuruntokai
  async function list() {
    const q = new URLSearchParams(location.search), slug = TEXTS[q.get('t')] ? q.get('t') : 'kuruntokai', T = TEXTS[slug];
    document.title = T.title + ' · Thamizh.ai';
    Th.meta(T.title + ': all its poems with tiṇai, poet and speaker, translations and recitation.');
    Th.crumbs('<a href="/library">Library</a> › <strong>' + T.title + '</strong>');
    const head = document.getElementById('head');
    head.innerHTML = '<div style="flex:1 1 480px"><h1 lang="ta" style="font-size:clamp(34px,5vw,48px)">' + T.ta + '</h1>' +
      '<p style="font-size:20px;font-weight:600;margin-top:4px">' + T.title + '</p><p class="lead" style="margin-top:10px">' + T.about + '</p></div>' +
      (T.kind === 'akam' ? '<a class="btn ghost" href="/tinai">What is a tiṇai?</a>' : '') + '<div style="flex:1 1 100%">' + credit(slug) + '</div>';
    const idx = await Th.json('/data/' + slug + '/index.json');
    let cur = q.get('tinai') || 'all';
    const counts = {};
    idx.poems.forEach((p) => { counts[p.tinai || ''] = (counts[p.tinai || ''] || 0) + 1; });
    const ids = T.kind === 'akam' ? AKAM.map((t) => t.id)
      : Object.keys(counts).filter((k) => k && counts[k] >= 3).sort((a, b) => counts[b] - counts[a]);
    const filters = document.getElementById('filters');
    const label = (id) => (tinai(id) ? '<span lang="ta">' + tinai(id).ta + '</span> ' + tinai(id).en : esc(id[0].toUpperCase() + id.slice(1)));
    const draw = () => {
      filters.innerHTML = ['all'].concat(ids).map((id) => '<button type="button" class="filter" data-id="' + esc(id) + '" aria-pressed="' + (id === cur) + '"' +
        (tinai(id) ? ' style="--c:' + tinai(id).color + '"' : '') + '>' + (id === 'all' ? 'All ' + idx.count : label(id) + ' <span class="muted">' + counts[id] + '</span>') + '</button>').join('');
      const rows = idx.poems.filter((p) => cur === 'all' || p.tinai === cur);
      document.getElementById('rows').innerHTML =
        '<div class="prow hd" aria-hidden="true"><span>Poem</span><span>First line</span><span>Poet</span><span>Tiṇai</span><span>' + (T.kind === 'akam' ? 'Speaker' : T.col || 'Theme (tuṟai)') + '</span></div>' +
        rows.map((p) => '<a class="prow" href="/poem?t=' + slug + '&n=' + p.n + '"><span class="num">' + p.n + '</span><span lang="ta" class="first">' + esc(p.first) + '</span>' +
          '<span class="muted">' + esc(p.poet) + '</span><span>' + chip(p.tinai) + '</span><span class="muted">' + esc(T.kind === 'akam' ? p.speaker : p.turai) + '</span></a>').join('');
    };
    filters.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-id]');
      if (!b) return;
      cur = b.dataset.id;
      const u = new URL(location.href);
      if (cur === 'all') u.searchParams.delete('tinai'); else u.searchParams.set('tinai', cur);
      history.replaceState(null, '', u);
      draw();
    });
    draw();
  }

  // ---- poem page: /poem?t=kuruntokai&n=3
  async function poem() {
    const q = new URLSearchParams(location.search), slug = TEXTS[q.get('t')] ? q.get('t') : 'kuruntokai', T = TEXTS[slug];
    const n = parseInt(q.get('n') || '1', 10);
    Th.crumbs('<a href="/library">Library</a> › <a href="/anthology?t=' + slug + '">' + T.title + '</a> › <strong>' + n + '</strong>');
    document.title = T.title + ' ' + n + ' · Thamizh.ai';
    let p;
    try { p = await Th.json('/data/' + slug + '/' + n + '.json'); } catch (e) {
      document.getElementById('poem').innerHTML = '<p class="pending">There is no poem ' + n + ' in ' + T.title + ' here.</p>'; return;
    }
    const idx = await Th.json('/data/' + slug + '/index.json');
    const pos = idx.poems.findIndex((x) => x.n === n);
    const prev = idx.poems[pos - 1], next = idx.poems[pos + 1];
    const c = p.colophon, ai = p.ai || {};
    Th.meta(T.title + ' ' + n + (c.poet_tr ? ', by ' + c.poet_tr : '') + ': ' + p.lines.slice(0, 2).join(' ') + ' … Word by word, with translation and recitation.');
    document.getElementById('poem').innerHTML =
      '<section class="layer dark"><div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center">' +
      '<p class="eyebrow">' + T.title + ' ' + n + (c.poet_tr ? ' · ' + esc(c.poet_tr) : '') + '</p>' +
      '<div class="pager">' + (prev ? '<a href="/poem?t=' + slug + '&n=' + prev.n + '" aria-label="Previous poem, ' + prev.n + '">‹</a>' : '') +
      (next ? '<a href="/poem?t=' + slug + '&n=' + next.n + '" aria-label="Next poem, ' + next.n + '">›</a>' : '') + '</div></div>' +
      '<div lang="ta" id="recited" style="font-family:var(--ta);font-size:clamp(20px,2.4vw,25px);line-height:1.75;font-weight:600">' + (window.ThListen ? ThListen.wrap(p.lines) : p.lines.map(esc).join('<br>')) + '</div>' +
      (p.timing ? '<div id="listen"></div>' : '') +
      (p.sync ? '<div class="nowword" id="nowword" aria-live="off"><span class="muted">Press play: each word\'s meaning shows here as it is read.</span></div>' : '') +
      '<p style="color:#BDBDB8;font-style:italic;font-size:15px">' + p.tr.map(esc).join('<br>') + '</p>' +
      (ai.translation ? '<p class="meaning" style="font-size:20px;font-weight:500">' + esc(ai.translation) + '</p><div class="approvebar" id="approve"></div>'
        : '<p class="pending">The AI translation is being prepared.</p>') + '</section>' +
      '<div role="tablist" class="tabs" aria-label="More on this poem">' +
      ['Words', 'Meter · ' + (T.meter || 'āciriyappā'), 'In today\'s Tamil', 'Explanation'].map((l, i) => '<button type="button" role="tab" id="tab' + i + '" aria-controls="pane' + i + '" aria-selected="' + (i === 0) + '">' + l + '</button>').join('') + '</div>' +
      '<div class="layer">' + [words(p), meter(p), modern(p), explain(p)].map((h, i) => '<div role="tabpanel" id="pane' + i + '" aria-labelledby="tab' + i + '"' + (i ? ' hidden' : '') + '>' + h + '</div>').join('') + '</div>';
    if (ai.translation) Th.approve(document.getElementById('approve'), slug + '-' + n);
    document.querySelector('.tabs').addEventListener('click', (e) => {
      const b = e.target.closest('[role=tab]');
      if (!b) return;
      document.querySelectorAll('.tabs [role=tab]').forEach((x) => x.setAttribute('aria-selected', String(x === b)));
      document.querySelectorAll('[role=tabpanel]').forEach((x) => { x.hidden = x.id !== b.getAttribute('aria-controls'); });
    });
    document.getElementById('side').innerHTML = side(slug, T, p);
    if (p.timing && window.ThListen) {
      const box = document.getElementById('recited');
      const now = document.getElementById('nowword');
      let last = -2;
      ThListen.bar(document.getElementById('listen'), n, (t) => {
        const cur = ThListen.paint(box, p.timing, t);
        if (!now || cur === last) return;
        last = cur;
        const g = cur >= 0 && p.sync ? p.sync[cur] : null;
        if (g && g.length) now.innerHTML = g.map((x) => '<span class="nw"><b lang="ta">' + esc(x[0]) + '</b> ' + esc(x[1] || '') + '</span>').join('');
      }, Th.AUDIO + slug + '/');
    }
  }

  function words(p) {
    const ai = p.ai;
    if (!ai || !ai.lines) return '<p class="pending">Word splits and glosses are being prepared.</p>';
    return ai.lines.map((ln, i) => '<div style="margin-bottom:14px"><p class="small muted" style="font-weight:600;margin-bottom:6px">Line ' + (i + 1) +
      (ln.as_printed ? ' · kept as printed; the word separation did not check out' : '') + '</p><div class="words">' +
      ln.words.map((w) => '<div class="word"><span class="ta" lang="ta">' + esc(w.surface) + '</span>' +
        (w.parts && w.parts.length > 1 ? '<span class="small muted" lang="ta" style="font-family:var(--ta-ui)">' + w.parts.map((x) => esc(x.text)).join(' + ') + '</span>' : '') +
        '<span>' + (w.gloss ? esc(w.gloss) : '<span class="muted">—</span>') + '</span></div>').join('') + '</div></div>').join('') +
      '<p class="small muted">Words separated and glossed by AI (' + esc(ai.model) + '). A split is shown only where its parts join back to the word by the joining rules.</p>';
  }

  function meter(p) {
    const s = p.scan;
    return '<p style="font-size:18px;font-weight:700">' + esc(s.meter[0].toUpperCase() + s.meter.slice(1)) + '</p>' +
      '<ul class="checks">' + s.checks.map((c) => '<li><span aria-hidden="true">' + (c.ok ? '✓' : '·') + '</span> <b>' + esc(c.name) + ':</b> ' + esc(c.detail) + '</li>').join('') + '</ul>' +
      '<div style="display:flex;flex-direction:column;gap:8px;margin-top:10px">' + s.lines.map((ln, i) => '<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:baseline"><span class="small muted" style="width:52px">Line ' + (i + 1) + '</span>' +
        ln.map((f) => '<span class="foot"><span lang="ta">' + esc(f.text) + '</span><span class="small muted">' + esc(f.foot) + '</span></span>').join('') + '</div>').join('') + '</div>' +
      (p.text !== 'kuruntokai' ? '<p class="small muted" style="margin-top:12px">This text is printed word by word, so the division into feet is the scanner\'s best fit.</p>' : '');
  }

  const modern = (p) => (p.ai && p.ai.modern ? '<p lang="ta" style="font-family:var(--ta-ui);font-size:19px;line-height:1.7">' + esc(p.ai.modern) + '</p><p class="small muted">AI rendering in today\'s Tamil</p>'
    : '<p class="pending">Being prepared.</p>') + (p.ai && p.ai.literal ? '<p class="small muted" style="font-weight:600;margin-top:16px">Word for word</p><p>' + esc(p.ai.literal) + '</p>' : '');
  const explain = (p) => (p.ai && p.ai.explanation ? '<p style="font-size:17px;line-height:1.7">' + esc(p.ai.explanation) + '</p><p class="small muted">AI explanation</p>' : '<p class="pending">Being prepared.</p>');

  function side(slug, T, p) {
    const c = p.colophon, t = tinai(c.tinai);
    const rows = [];
    if (c.speaker_ta) rows.push(['Who speaks', (c.speaker_en ? esc(c.speaker_en[0].toUpperCase() + c.speaker_en.slice(1)) + '<br>' : '') + '<span lang="ta" class="small">' + esc(c.speaker_ta) + '</span>']);
    if (c.section_ta) rows.push(['Section', '<span lang="ta">' + esc(c.section_ta) + '</span>' + (p.text === 'kalittokai' && c.poet_ta ? '<br><span class="small muted">Poet as tradition assigns the section</span>' : '')]);
    if (c.subject_ta) rows.push(['Sung to', '<span lang="ta">' + esc(c.subject_ta) + '</span>']);
    if (c.pan_ta) rows.push(['Paṇ (mode)', '<span lang="ta">' + esc(c.pan_ta) + '</span>']);
    if (c.music_ta) rows.push(['Music by', '<span lang="ta">' + esc(c.music_ta) + '</span>']);
    if (c.title_ta) rows.push(['Title (peyar)', '<span lang="ta">' + esc(c.title_ta) + '</span>']);
    if (c.turai_ta) rows.push(['Theme (tuṟai)', '<span lang="ta">' + esc(c.turai_ta) + '</span>']);
    if (c.tukku_ta) rows.push(['Meter (tūkku)', '<span lang="ta">' + esc(c.tukku_ta) + '</span>']);
    if (c.vannam_ta) rows.push(['Rhythm (vaṇṇam)', '<span lang="ta">' + esc(c.vannam_ta) + '</span>']);
    if (c.addressed_ta) rows.push(['Addressed to', '<span lang="ta">' + esc(c.addressed_ta) + '</span>']);
    if (c.decad) rows.push(typeof c.decad === 'number'
      ? ['Ten (pattu)', ['', '', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth'][c.decad] + ' ten']
      : ['Group of ten', '<span lang="ta">' + esc(c.decad) + '</span>']);
    if (c.poet_ta) rows.push(['Poet', esc(c.poet_tr) + '<br><span lang="ta" class="small">' + esc(c.poet_ta) + '</span>']);
    return '<section class="card tinai-card"' + (t ? ' style="border-top:6px solid ' + t.color + '"' : '') + '>' +
      '<p class="eyebrow">Tiṇai</p><p lang="ta" style="font-size:28px;font-weight:700;' + (t ? 'color:' + t.color : '') + '">' + esc(c.tinai_ta || '—') + '</p>' +
      '<p class="muted">' + (t ? t.en + ' · ' + t.land.toLowerCase() + ' · ' + t.mood.toLowerCase() : esc(c.tinai ? c.tinai[0].toUpperCase() + c.tinai.slice(1) : 'Not given in the colophon')) + '</p>' +
      '<dl class="facts">' + rows.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
      '<p class="small muted">From the anthology\'s colophon.</p>' + credit(slug, p) +
      '<div style="display:flex;flex-direction:column;gap:6px;margin-top:6px">' +
      (t ? '<a href="/tinai?t=' + encodeURIComponent(t.id) + '">About ' + t.en + ' →</a>' : '') +
      (c.tinai ? '<a href="/anthology?t=' + slug + '&tinai=' + encodeURIComponent(c.tinai) + '">More ' + (t ? t.en : esc(c.tinai[0].toUpperCase() + c.tinai.slice(1))) + ' poems in ' + T.title + ' →</a>' : '') +
      '</div></section>';
  }

  // ---- tiṇai explorer: /tinai
  async function explorer() {
    const q = new URLSearchParams(location.search);
    Th.crumbs('<a href="/library">Library</a> › <strong>Tiṇai</strong>');
    let cur = tinai(q.get('t')) ? q.get('t') : 'kuṟiñci';
    const idx = await Th.json('/data/kuruntokai/index.json');
    const pick = document.getElementById('pick'), panel = document.getElementById('panel');
    const draw = () => {
      pick.innerHTML = AKAM.map((t) => '<button type="button" class="land" data-id="' + t.id + '" aria-pressed="' + (t.id === cur) + '" style="--c:' + t.color + '">' +
        '<span lang="ta" style="font-size:22px;font-weight:700">' + t.ta + '</span><span style="font-weight:600">' + t.en + '</span><span class="small">' + t.land + '</span></button>').join('');
      const t = tinai(cur), ps = idx.poems.filter((p) => p.tinai === cur);
      const feat = ps.find((p) => p.ai) || ps[0];
      panel.style.borderTopColor = t.color;
      panel.innerHTML = '<div style="display:flex;gap:12px;align-items:baseline;flex-wrap:wrap"><h2 lang="ta" style="font-size:32px;color:' + t.color + '">' + t.ta + '</h2><span class="muted">' + t.en + ' · ' + t.land + '</span></div>' +
        '<dl class="facts">' + [['Mood (uripporuḷ)', t.mood + ' · <span lang="ta">' + t.moodTa + '</span>'], ['Time of day', t.time], ['Season', t.season], ['Deity', t.god], ['Flower or tree', t.flower],
          ['Poems set here', '<a href="/anthology?t=kuruntokai&tinai=' + encodeURIComponent(t.id) + '">' + ps.length + ' in Kuṟuntokai</a>']].map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
        (feat ? '<div style="border-top:1px solid var(--rule);padding-top:14px"><p class="eyebrow">A poem from here</p><p lang="ta" style="font-size:20px;line-height:1.6;margin-top:6px">' + esc(feat.first) + '…</p>' +
          '<a href="/poem?t=kuruntokai&n=' + feat.n + '">Kuṟuntokai ' + feat.n + ' · ' + esc(feat.poet) + ' →</a></div>' : '');
    };
    pick.addEventListener('click', (e) => { const b = e.target.closest('button[data-id]'); if (b) { cur = b.dataset.id; history.replaceState(null, '', '?t=' + encodeURIComponent(cur)); draw(); } });
    draw();
    quiz(idx);
  }

  // Test yourself: who is speaking? The answer key is the colophon.
  function quiz(idx) {
    const box = document.getElementById('quiz');
    const pool = idx.poems.filter((p) => /heroine|friend|hero \(|foster/.test(p.speaker));
    const opts = ['the heroine (talaivi)', 'her friend (tōḻi)', 'the hero (talaivaṉ)', 'the foster-mother (cevili)'];
    const ask = () => {
      const p = pool[Math.floor(Math.random() * pool.length)];
      box.innerHTML = '<p class="eyebrow">Test yourself</p><h2 style="font-size:22px">Kuṟuntokai ' + p.n + ': who is speaking?</h2>' +
        '<p lang="ta" style="font-size:19px;line-height:1.6">' + esc(p.first) + '…</p><a class="small" href="/poem?t=kuruntokai&n=' + p.n + '">Read the whole poem first</a>' +
        '<div class="opts" role="group" aria-label="Choose the speaker">' + opts.map((o) => '<button type="button" data-o="' + esc(o) + '">' + esc(o[0].toUpperCase() + o.slice(1)) + '</button>').join('') + '</div><p class="verdict" role="status"></p>';
      box.querySelector('.opts').onclick = (e) => {
        const b = e.target.closest('button[data-o]');
        if (!b) return;
        const right = b.dataset.o === p.speaker;
        box.querySelectorAll('.opts button').forEach((x) => { x.disabled = true; if (x.dataset.o === p.speaker) x.classList.add('right'); });
        if (!right) b.classList.add('wrong');
        box.querySelector('.verdict').innerHTML = (right ? '<b>Right.</b> ' : '<b>Not this time.</b> ') + 'The colophon says ' + esc(p.speaker) + ' is speaking. <button type="button" class="linkbtn" id="again">Try another poem</button>';
        box.querySelector('#again').onclick = ask;
      };
    };
    ask();
  }

  window.ThSangam = { list, poem, explorer, AKAM, TEXTS };
})();
