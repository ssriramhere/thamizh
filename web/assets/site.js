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

  window.Th = {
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
