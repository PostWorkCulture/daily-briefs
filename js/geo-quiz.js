/* Geography quiz (v7.10): three multiple-choice questions a day on Home, the
   same for Pete and Sofia, drawn in order from data/geo-quiz.json (each with
   a short explanation and a Wikipedia source). Answers and the streak are a
   per-device convenience in localStorage; the page works without it. */
(function () {
  'use strict';
  const $ = s => document.querySelector(s);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  let bank = null;

  const londonKey = (d = new Date()) => d.toLocaleDateString('en-CA', { timeZone: 'Europe/London' });
  const dayNumber = key => Math.round(Date.parse(`${key}T00:00:00Z`) / 86400000);
  const shiftKey = (key, n) => new Date((dayNumber(key) + n) * 86400000).toISOString().slice(0, 10);
  const profile = () => (typeof state !== 'undefined' && state?.profile) || new URLSearchParams(location.search).get('profile') || 'pete';
  const storeKey = () => `geoQuiz:${profile()}`;
  function read() { try { return JSON.parse(localStorage.getItem(storeKey()) || '{}') || {}; } catch (_) { return {}; } }
  function save(v) { try { localStorage.setItem(storeKey(), JSON.stringify(v)); } catch (_) { /* per-device only */ } }

  // Deterministic, so every reload and both profiles see the same order.
  function seeded(text) {
    let h = 2166136261;
    for (const c of text) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); }
    return () => { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 1e6) / 1e6; };
  }
  function questionsFor(key) {
    const list = bank?.questions || [];
    if (!list.length) return [];
    const per = bank.perDay || 3;
    const start = ((dayNumber(key) - dayNumber(bank.startDate)) * per % list.length + list.length) % list.length;
    return Array.from({ length: Math.min(per, list.length) }, (_, i) => {
      const q = list[(start + i) % list.length];
      const rnd = seeded(`${q.id}|${key}`);
      const options = [q.answer, ...q.wrong].map(o => [rnd(), o]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
      return { ...q, options };
    });
  }

  function streak(store, today) {
    const done = k => { const a = store[k] || {}; return questionsFor(k).every(q => a[q.id]); };
    let k = done(today) ? today : shiftKey(today, -1), n = 0;
    while (done(k)) { n++; k = shiftKey(k, -1); }
    return n;
  }

  const sourceLink = q => `<a href="${esc(q.sourceUrl)}" target="_blank" rel="noopener noreferrer">${esc(q.source)} ↗</a>`;
  function resultHtml(q, picked) {
    const ok = picked === q.answer;
    return `<p class="geo-result ${ok ? 'is-right' : 'is-wrong'}"><b>${ok ? 'Correct.' : `It's ${esc(q.answer)}.`}</b> ${esc(q.explanation)} ${sourceLink(q)}</p>`;
  }

  // Extra rounds (v7.16): round k (2, 3, ...) replays the day 43 + k days ahead, so
  // the next six weeks of daily questions are never spoiled and a replayed set
  // comes back about six weeks later (spaced repetition). Up to 40 extra rounds.
  const MAX_EXTRA = 40;
  const uiKey = () => `${storeKey()}:ui`;
  function readUi(today) {
    try { const u = JSON.parse(localStorage.getItem(uiKey()) || 'null'); if (u && u.date === today) return u; } catch (_) { /* fresh */ }
    return { date: today, extra: 0, min: false };
  }
  function saveUi(u) { try { localStorage.setItem(uiKey(), JSON.stringify(u)); } catch (_) { /* per-device only */ } }
  const roundSet = (today, k) => (k === 0 ? questionsFor(today) : questionsFor(shiftKey(today, 43 + k)));
  const score = (qs, mine) => qs.filter(q => mine[q.id] === q.answer).length;

  function questionList(qs, mine) {
    return `<ol class="geo-qs">${qs.map((q, i) => {
      const picked = mine[q.id];
      const opts = q.options.map(o => {
        const cls = picked ? (o === q.answer ? ' is-answer' : o === picked ? ' is-picked' : '') : '';
        return `<button type="button" class="geo-opt${cls}" data-geo-q="${esc(q.id)}" data-geo-opt="${esc(o)}"${picked ? ' disabled' : ''}>${esc(o)}</button>`;
      }).join('');
      return `<li class="geo-q${picked ? ' is-done' : ''}" style="--q:${i};--p:${(((i + 1) / qs.length) * 100).toFixed(1)}%"><p class="geo-text"><span class="geo-n">${i + 1}</span>${esc(q.question)}</p><div class="geo-opts" role="group" aria-label="Answers">${opts}</div><div aria-live="polite">${picked ? resultHtml(q, picked) : ''}</div></li>`;
    }).join('')}</ol>`;
  }

  function render() {
    const face = $('#geoFace'), detail = $('#geoDetail'), kicker = $('#geoKicker'), tile = $('#geoTile');
    if (!face || !bank) return;
    const today = londonKey(), daily = questionsFor(today), store = read(), mine = store[today] || {}, ui = readUi(today);
    if (!daily.length) { face.innerHTML = '<p class="sky-empty">Today’s questions are unavailable.</p>'; return; }
    const current = roundSet(today, ui.extra);
    const roundDone = current.every(q => mine[q.id]);
    const dailyDone = daily.every(q => mine[q.id]);
    const run = streak(store, today);
    const dailyScore = `${score(daily, mine)}/${daily.length} today${run > 1 ? ` · ${run}-day streak` : ''}`;
    const rounds = ui.extra + 1;
    const total = Array.from({ length: rounds }, (_, k) => roundSet(today, k)).reduce((t, qs) => [t[0] + score(qs, mine), t[1] + qs.length], [0, 0]);
    const totalText = rounds > 1 ? `${total[0]}/${total[1]} across ${rounds} rounds` : dailyScore;
    tile?.classList.toggle('geo-min', ui.min && roundDone);
    // v7.22 (4 Dec 2026): Spotlight mini-quiz chip with today's progress.
    if (kicker) kicker.innerHTML = `<span class="qz-chip">Mini quiz · ${esc(dailyDone ? dailyScore : `${daily.filter(q => mine[q.id]).length} / ${daily.length}`)}</span>`;
    if (ui.min && roundDone) {
      face.innerHTML = `<div class="geo-mini"><p>Done for today · ${esc(totalText)}</p>${ui.extra < MAX_EXTRA ? '<button type="button" class="geo-pill" data-geo-round="yes">Play another round</button>' : ''}</div>`;
    } else {
      const label = ui.extra ? `<p class="geo-round">Round ${rounds}</p>` : '';
      const ask = roundDone ? `<div class="geo-ask" role="group" aria-label="Another round?"><p><b>${score(current, mine)}/${current.length}</b>${ui.extra ? ` this round · ${esc(totalText)}` : ' today'} · Another round?</p>${ui.extra < MAX_EXTRA ? '<button type="button" class="geo-pill is-yes" data-geo-round="yes">Yes</button>' : ''}<button type="button" class="geo-pill" data-geo-round="no">No</button></div>` : '';
      face.innerHTML = label + questionList(current, mine) + ask;
    }
    const yesterday = questionsFor(shiftKey(today, -1)), ymine = store[shiftKey(today, -1)] || {};
    detail.innerHTML = `<section class="sheet-block"><h3>Yesterday’s answers</h3><ol class="geo-review">${yesterday.map(q => `<li><p class="geo-text">${esc(q.question)}</p><p><b>${esc(q.answer)}</b>${ymine[q.id] ? (ymine[q.id] === q.answer ? ' · you got it' : ` · you said ${esc(ymine[q.id])}`) : ''}</p><p>${esc(q.explanation)} ${sourceLink(q)}</p></li>`).join('')}</ol></section>`;
  }

  document.addEventListener('click', e => {
    const round = e.target.closest('#geoFace [data-geo-round]');
    if (round) {
      const today = londonKey(), ui = readUi(today);
      if (round.dataset.geoRound === 'yes') { if (ui.min) ui.min = false; else if (ui.extra < MAX_EXTRA) ui.extra += 1; }
      else ui.min = true;
      // From the minimised bar, "Play another round" starts the next round straight away.
      if (round.closest('.geo-mini') && ui.extra < MAX_EXTRA) ui.extra += 1;
      saveUi(ui);
      render();
      const tile = $('#geoTile');
      if (ui.min) tile?.querySelector('.tile-open')?.focus({ preventScroll: true });
      else $('#geoFace .geo-opt:not(:disabled)')?.focus({ preventScroll: true });
      return;
    }
    const btn = e.target.closest('#geoFace [data-geo-opt]');
    if (!btn || btn.disabled) return;
    const store = read(), today = londonKey();
    store[today] = { ...(store[today] || {}), [btn.dataset.geoQ]: btn.dataset.geoOpt };
    // Keep about two months of answers.
    Object.keys(store).filter(k => k < shiftKey(today, -60)).forEach(k => delete store[k]);
    save(store);
    render();
    const q = document.querySelector(`#geoFace [data-geo-q="${CSS.escape(btn.dataset.geoQ)}"]`);
    q?.closest('.geo-q')?.querySelector('.geo-result a')?.focus({ preventScroll: true });
  });

  let shownDay = null;
  function refresh() { if (bank) { shownDay = londonKey(); render(); } }
  fetch('data/geo-quiz.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).then(d => { bank = d; refresh(); }).catch(() => {
    const face = $('#geoFace'); if (face) face.innerHTML = '<p class="sky-empty">Today’s questions are unavailable.</p>';
  });
  const base = window.renderProfileViews;
  window.renderProfileViews = function (...args) { if (typeof base === 'function') base.apply(this, args); refresh(); };
  document.addEventListener('visibilitychange', () => { if (!document.hidden && shownDay && shownDay !== londonKey()) refresh(); });
  window.briefGeoQuiz = { questionsFor, londonKey };
})();
