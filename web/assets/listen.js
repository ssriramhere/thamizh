// Recitation: a listen bar for one couplet, and "Play all" for a chapter.
(function () {
  const VOICES = [['male', '♂ Male'], ['female', '♀ Female']];
  const SPEEDS = [0.5, 1, 1.5, 2];
  const speed = () => { const v = parseFloat(Th.store.get('th.speed', '1')); return SPEEDS.includes(v) ? v : 1; };
  // The chosen speed, kept across new sources (setting src resets playbackRate to defaultPlaybackRate).
  // The word highlighting reads audio.currentTime, which is time in the recording, so it keeps pace at any speed.
  const rate = (audio) => { audio.defaultPlaybackRate = speed(); audio.playbackRate = speed(); audio.preservesPitch = true; };
  const voice = () => (Th.store.get('th.voice', 'male') === 'female' ? 'female' : 'male');
  const url = (n, v, base) => (base || Th.AUDIO + 'kural/') + (v || voice()) + '/' + n + '.mp3';
  const PLAY = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M7 5l12 7-12 7z"/></svg>';
  const PAUSE = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg>';
  const mmss = (s) => (isFinite(s) ? Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0') : '0:00');

  function voiceSwitch(onChange) {
    const box = document.createElement('div');
    box.className = 'voice';
    box.innerHTML = '<span id="voice-l">Voice</span><div role="radiogroup" aria-labelledby="voice-l">' +
      VOICES.map(([k, label]) => '<button type="button" role="radio" data-v="' + k + '" aria-checked="' + (k === voice()) + '">' + label + '</button>').join('') + '</div>';
    box.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-v]');
      if (!b) return;
      Th.store.set('th.voice', b.dataset.v);
      box.querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x === b)));
      onChange(b.dataset.v);
    });
    return box;
  }

  function speedSwitch(onChange) {
    const box = document.createElement('div');
    box.className = 'voice speed';
    box.innerHTML = '<span id="speed-l">Speed</span><div role="radiogroup" aria-labelledby="speed-l">' +
      SPEEDS.map((k) => '<button type="button" role="radio" data-s="' + k + '" aria-checked="' + (k === speed()) + '">' + k + '×</button>').join('') + '</div>';
    box.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-s]');
      if (!b) return;
      Th.store.set('th.speed', b.dataset.s);
      document.querySelectorAll('.voice.speed button').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.s === b.dataset.s)));
      onChange();
    });
    return box;
  }

  // Printed words wrapped for highlighting while the recitation plays.
  function wrap(lines) {
    let i = 0;
    return lines.map((l) => l.split(' ').map((w) => (w === '…' ? w : '<span class="rw" data-wi="' + (i++) + '">' + Th.esc(w) + '</span>')).join(' ')).join('<br>');
  }
  function paint(box, timing, t, v) {
    const tm = timing && timing[v || voice()];
    const spans = box ? box.querySelectorAll('.rw') : [];
    if (!tm || t == null) { spans.forEach((s) => s.classList.remove('on', 'done')); return -1; }
    let cur = -1;
    tm.forEach((x, i) => { if (t >= x[0]) cur = i; });
    if (cur >= 0 && t > tm[cur][1] + 0.4) cur = -1;
    spans.forEach((s, i) => { s.classList.toggle('on', i === cur); s.classList.toggle('done', i < cur || (cur < 0 && t > tm[i][1])); });
    return cur;
  }
  function ticker(audio, fn) {
    const loop = () => { fn(audio.currentTime); if (!audio.paused) requestAnimationFrame(loop); };
    audio.addEventListener('play', loop);
    audio.addEventListener('seeked', () => fn(audio.currentTime));
    audio.addEventListener('ended', () => fn(null));
  }

  // The listen bar under a couplet. onTime(t) is called while it plays (null when it ends).
  function bar(el, n, onTime, base) {
    const audio = new Audio();
    audio.preload = 'none';
    audio.src = url(n, null, base);
    rate(audio);
    el.innerHTML = '<div class="listen"><button type="button" class="play" aria-label="Play recitation">' + PLAY + '</button>' +
      '<div class="bar" aria-hidden="true"><i></i></div><span class="time">0:00</span></div>' +
      '<p class="small" style="color:#BDBDB8;margin-top:8px">AI recitation (Google Chirp 3 HD). Your choice of voice and speed is remembered.</p>';
    const row = el.querySelector('.listen'), btn = el.querySelector('.play'), fill = el.querySelector('.bar i'), time = el.querySelector('.time');
    row.appendChild(voiceSwitch(() => { const was = !audio.paused; audio.src = url(n, null, base); rate(audio); if (was) audio.play(); }));
    row.appendChild(speedSwitch(() => rate(audio)));
    audio.addEventListener('play', () => rate(audio));
    btn.addEventListener('click', () => (audio.paused ? audio.play() : audio.pause()));
    audio.addEventListener('play', () => { btn.innerHTML = PAUSE; btn.setAttribute('aria-label', 'Pause recitation'); });
    audio.addEventListener('pause', () => { btn.innerHTML = PLAY; btn.setAttribute('aria-label', 'Play recitation'); });
    audio.addEventListener('timeupdate', () => {
      fill.style.width = (audio.duration ? (100 * audio.currentTime) / audio.duration : 0) + '%';
      time.textContent = mmss(audio.currentTime) + ' / ' + mmss(audio.duration);
    });
    audio.addEventListener('ended', () => { fill.style.width = '100%'; });
    if (onTime) ticker(audio, onTime);
  }

  // "Play all" for a list of couplets; mark(n) highlights the one playing.
  function playAll(el, ns, mark, onTime) {
    const audio = new Audio();
    let i = -1;
    el.classList.add('light');
    el.style.cssText = 'display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center';
    el.innerHTML = '<button type="button" class="btn" data-playall>' + PLAY + ' <span>Play all ' + ns.length + '</span></button>';
    const btn = el.querySelector('[data-playall]');
    el.appendChild(voiceSwitch(() => { if (i >= 0 && !audio.paused) { audio.src = url(ns[i]); rate(audio); audio.play(); } }));
    el.appendChild(speedSwitch(() => rate(audio)));
    const go = (k) => {
      i = k;
      if (i >= ns.length) { i = -1; mark(null); btn.lastChild.textContent = 'Play all ' + ns.length; btn.firstChild.outerHTML = PLAY; return; }
      audio.src = url(ns[i]);
      rate(audio);
      audio.play();
      mark(ns[i]);
    };
    btn.addEventListener('click', () => {
      if (i < 0) go(0);
      else if (audio.paused) audio.play();
      else audio.pause();
    });
    audio.addEventListener('play', () => { btn.querySelector('svg').outerHTML = PAUSE; btn.lastChild.textContent = 'Pause'; });
    audio.addEventListener('pause', () => { if (i >= 0) { btn.querySelector('svg').outerHTML = PLAY; btn.lastChild.textContent = 'Resume'; } });
    audio.addEventListener('ended', () => setTimeout(() => go(i + 1), 700 / speed()));
    if (onTime) ticker(audio, (t) => onTime(i >= 0 ? ns[i] : null, t));
  }

  // ---- short sounds: one letter, one word, or the words one by one
  // Letters come from the Letters page's recordings: v<i> vowels (12 is ஃ), c<k>-m consonants alone,
  // g<k>_<i> consonant + vowel. Grantha letters have no recording yet and stay silent.
  const LV = ['அ', 'ஆ', 'இ', 'ஈ', 'உ', 'ஊ', 'எ', 'ஏ', 'ஐ', 'ஒ', 'ஓ', 'ஔ'];
  const LC = ['க', 'ங', 'ச', 'ஞ', 'ட', 'ண', 'த', 'ந', 'ப', 'ம', 'ய', 'ர', 'ல', 'வ', 'ழ', 'ள', 'ற', 'ன'];
  function letterFile(L) {
    if (L.g === 'ஃ' || L.kind === 'a') return 'v12';
    const ci = LC.indexOf(L.c), vi = LV.indexOf(L.v);
    if (!L.c) return vi >= 0 ? 'v' + vi : null;
    if (ci < 0) return null;
    return L.v ? (vi >= 0 ? 'g' + ci + '_' + vi : null) : 'c' + ci + '-m';
  }
  const short = new Audio();
  let stopAt = null, seq = null, lit = null;
  const light = (el) => { if (lit) lit.classList.remove('sounding'); lit = el || null; if (lit) lit.classList.add('sounding'); };
  short.addEventListener('ended', () => { if (!seq) light(null); });
  const watch = () => {
    if (short.paused) return;
    if (stopAt != null && short.currentTime >= stopAt) { short.pause(); stopAt = null; if (seq) seq(); else light(null); return; }
    requestAnimationFrame(watch);
  };
  short.addEventListener('play', watch);
  let run = 0;
  function stopShort() { run += 1; seq = null; stopAt = null; short.pause(); light(null); }
  function letter(L, el) {
    const f = letterFile(L);
    if (!f) return false;
    stopShort();
    short.src = Th.AUDIO + 'letters/' + f + '-' + voice() + '.mp3';
    rate(short);
    light(el);
    short.play().catch(() => light(null));
    return true;
  }
  // One stretch of a recording: [s, e] in seconds, padded a little so the word isn't clipped.
  function clip(src, s, e, el, then) {
    const go = () => {
      short.currentTime = Math.max(0, s - 0.06);
      stopAt = e + 0.08;
      rate(short);
      light(el);
      short.play().catch(() => light(null));
    };
    stopAt = null; short.pause();
    seq = then || null;
    if (short.src !== src) { short.src = src; short.addEventListener('loadedmetadata', go, { once: true }); short.load(); } else go();
  }
  function word(src, span, el) { stopShort(); if (span) clip(src, span[0], span[1], el); }
  // Every word in turn, with a pause between that shortens as the speed goes up. onWord(i) marks the one playing.
  function words(src, spans, els, done) {
    stopShort();
    const me = run;
    let i = -1;
    const next = () => {
      if (me !== run) return;
      i += 1;
      if (i >= spans.length) { seq = null; light(null); if (done) done(); return; }
      if (i === 0) { clip(src, spans[0][0], spans[0][1], els[0], next); return; }
      light(null);
      setTimeout(() => { if (me === run) clip(src, spans[i][0], spans[i][1], els[i], next); }, 450 / speed());
    };
    next();
    return () => { if (me === run) { stopShort(); if (done) done(); } };
  }
  const src = (n, base, v) => url(n, v, base);

  window.ThListen = { letter, letterFile, word, words, stopShort, src,  bar, playAll, wrap, paint, voice, voiceSwitch, speed, speedSwitch };
})();
