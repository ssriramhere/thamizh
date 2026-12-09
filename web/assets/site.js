// Shared header and footer, and small helpers.
(function () {
  const here = location.pathname.replace(/\/index(\.html)?$/, '/').replace(/\.html$/, '');

  function header() {
    const el = document.querySelector('[data-site-header]');
    if (!el) return;
    const crumbs = el.getAttribute('data-crumbs') || '';
    const links = [
      ['/learn', 'Learn'],
      ['/library', 'Library'],
      ['/grammar', 'Grammar'],
      ['/explore', 'Explore'],
      ['/today', 'Today\'s verses'],
    ];
    el.innerHTML =
      '<div class="band" aria-hidden="true"><span class="k"></span><span class="m"></span><span class="r"></span><span class="n"></span><span class="p"></span></div>' +
      '<header class="site-header"><nav aria-label="Main" class="wrap">' +
      '<a class="brand" href="/"><span class="mark" aria-hidden="true">ழ</span><span class="name">Thamizh.ai</span></a>' +
      '<p class="crumbs">' + crumbs + '</p>' +
      '<div class="navlinks">' +
      links.map(([href, label]) => {
        const cur = href.split('?')[0] === here ? ' aria-current="page"' : '';
        return '<a href="' + href + '"' + cur + '>' + label + '</a>';
      }).join('') +
      '</div></nav></header>';
  }

  function footer() {
    const el = document.querySelector('[data-site-footer]');
    if (!el) return;
    el.innerHTML =
      '<footer class="site-footer"><div class="wrap">' +
      '<span>Built by Sriram Subramanian using AI · <a class="contact" href="#">Contact</a> · <a href="/sources">Sources and credits</a> · <a href="https://github.com/ssriramhere/thamizh">Source on GitHub</a></span>' +
      '<span>Translations and explanations are AI-generated.</span>' +
      '</div></footer>';
    // assembled here so the address isn't in the page for scrapers
    el.querySelector('.contact').href = 'mailto:' + ['sriram', 'sriramhere.com'].join('@') +
      '?subject=' + encodeURIComponent('Thamizh.ai');
  }

  header();
  footer();


  // "Looks right" on an AI translation; once anyone approves it, a green "Human-approved".
  // The browser that approved can take it back by pressing again (see api/approve.js).
  const THUMB = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path fill="currentColor" d="M2 21h3V9H2v12zm20-11a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 8 6 8.5 6 9v10a2 2 0 0 0 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"/></svg>';
  const THUMB_O = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M7 10v11H3V10h4zm0 0 4.5-7.5c1.2 0 2 1 1.8 2.2L12.6 9H19a2 2 0 0 1 2 2.3l-1.3 7.6A2.5 2.5 0 0 1 17.2 21H7"/></svg>';
  function approve(el, key) {
    const mine = () => (Th.store.get('th-approved', []) || []).includes(key);
    const remember = (on) => { let a = Th.store.get('th-approved', []) || []; a = a.filter((k) => k !== key); if (on) a.push(key); Th.store.set('th-approved', a); };
    let state = false, busy = false;
    const draw = () => {
      el.innerHTML = '<span class="small" style="color:var(--gold)">AI translation</span>' +
        (state
          ? '<button type="button" class="approve on"' + (mine() ? ' title="You approved this. Press to take it back."' : ' disabled') + ' aria-pressed="true">' + THUMB + ' Human-approved</button>'
          : '<button type="button" class="approve" aria-pressed="false" title="Approve this translation">' + THUMB_O + ' Looks right</button>');
    };
    draw();
    fetch('/api/approve?key=' + encodeURIComponent(key)).then((r) => r.ok ? r.json() : null).then((j) => { if (j) { state = !!j.approved; draw(); } }).catch(() => {});
    el.addEventListener('click', async (e) => {
      if (!e.target.closest('.approve') || busy) return;
      const undo = state;
      if (undo && !mine()) return;
      busy = true;
      try {
        const r = await fetch('/api/approve', { method: undo ? 'DELETE' : 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ key }) });
        if (r.ok) { state = !undo; remember(state); draw(); }
      } catch (err) { /* leave as is */ }
      busy = false;
    });
  }

  window.Th = {
    approve,
    // Recitation audio is kept in a public Google Cloud Storage bucket; the site serves only pages and reels.
    AUDIO: 'https://storage.googleapis.com/thamizh-ai-audio/audio/',
    esc(s) {
      return String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    },
    async json(url) {
      const r = await fetch(url);
      if (!r.ok) throw new Error(url + ' ' + r.status);
      return r.json();
    },
    meta(desc) {
      const set = (sel, v) => { const m = document.querySelector(sel); if (m) m.setAttribute('content', v); };
      set('meta[name="description"]', desc); set('meta[property="og:description"]', desc);
      set('meta[property="og:title"]', document.title); set('meta[property="og:url"]', location.href);
    },
    crumbs(html) { const c = document.querySelector('.site-header .crumbs'); if (c) c.innerHTML = html; },
    store: {
      get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
      set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* ignore */ } },
    },
  };
})();
