/* Living sky Home (v7, 27 Nov 2026).
   Renders the time/weather sky, the template summary, the "Your day" line,
   the bento tile faces and their detail sheets from the same profile JSON.
   Existing renderers keep ownership of their containers (forecast, extremes,
   calendar filters, reminders, scenery, TV Picks); this file only places and
   summarises them. No data is invented: missing inputs leave a part out. */
(() => {
  const HOME = { lat: 51.401, lon: -0.364 }; // KT8 2LE
  const DAY_START = 6, DAY_END = 24;
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const strip = v => (typeof window.stripEmojis === 'function' ? window.stripEmojis(v) : String(v || ''));
  // app.js declares `state` with const, so it is a global binding but not window.state.
  const appState = () => (typeof state !== 'undefined' ? state : null);
  const isPete = () => (appState()?.profile || 'pete') === 'pete';
  const withinWeek = items => (typeof window.briefWithinWeek === 'function' ? window.briefWithinWeek(items) : (items || []));
  const newest = items => [...(items || [])].sort((a, b) => (Date.parse(b.publishedAt || '') || 0) - (Date.parse(a.publishedAt || '') || 0));
  const fmtTime = d => d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  const startOfDay = (d = new Date()) => { const x = new Date(d); x.setHours(0, 0, 0, 0); return x; };
  const sameDay = (a, b) => a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
  const ordinal = n => n + (['th', 'st', 'nd', 'rd'][(n % 100 - 20) % 10] || ['th', 'st', 'nd', 'rd'][n % 100] || 'th');
  const relTime = iso => {
    const t = Date.parse(iso || '');
    if (!Number.isFinite(t)) return '';
    const h = Math.round((Date.now() - t) / 3600000);
    if (h < 1) return 'just now';
    if (h < 24) return `${h}h ago`;
    const d = Math.round(h / 24);
    return d === 1 ? 'yesterday' : `${d} days ago`;
  };

  /* ---------- Sun times (NOAA approximation) ---------- */
  function sunTimes(date = new Date(), { lat, lon } = HOME) {
    const rad = Math.PI / 180;
    const start = new Date(date.getFullYear(), 0, 0);
    const doy = Math.floor((startOfDay(date) - start) / 86400000);
    const g = 2 * Math.PI / 365 * (doy - 1);
    const eqt = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
    const decl = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
    const ha = Math.acos(Math.cos(90.833 * rad) / (Math.cos(lat * rad) * Math.cos(decl)) - Math.tan(lat * rad) * Math.tan(decl)) / rad;
    const utcMin = mins => { const d = startOfDay(date); return new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) + mins * 60000); };
    return { sunrise: utcMin(720 - 4 * (lon + ha) - eqt), sunset: utcMin(720 - 4 * (lon - ha) - eqt) };
  }

  /* ---------- Weather helpers ---------- */
  function todayForecast(wx = {}) {
    const key = new Date().toLocaleDateString('en-CA');
    return (wx.daily || []).find(d => d.date === key) || null;
  }
  function writtenCondition(wx = {}) {
    const day = todayForecast(wx);
    const c = day && day.condition && day.condition !== 'Forecast' ? day.condition : '';
    return c || (wx.condition && !/unavailable|forecast/i.test(wx.condition) ? wx.condition : '');
  }
  function skyKind(condition = '') {
    const t = condition.toLowerCase();
    if (/thunder|rain|shower|drizzle/.test(t)) return 'rain';
    if (/snow|sleet/.test(t)) return 'snow';
    if (/fog|mist/.test(t)) return 'fog';
    if (/sunny interval|partly|light cloud/.test(t)) return 'partly';
    if (/sunny|clear/.test(t)) return 'sun';
    if (/cloud|overcast/.test(t)) return 'cloud';
    return 'cloud';
  }

  /* ---------- Sky gradient ---------- */
  const PALETTES = {
    night:   ['#04050a', '#0a0f1f', '#151b30', 'rgba(120,140,210,.10)'],
    predawn: ['#0b0d2e', '#231e5a', '#4a3b7c', 'rgba(140,120,230,.12)'],
    sunrise: ['#26285c', '#9a5a63', '#f0a25a', 'rgba(255,170,100,.12)'],
    dayGrey: ['#3c4b5f', '#62748a', '#8d9db0', 'rgba(170,195,220,.12)'],
    dayClear:['#1f5596', '#3f7fc0', '#86b5e0', 'rgba(150,200,255,.12)'],
    dusk:    ['#1b1636', '#5e3557', '#d77b55', 'rgba(255,150,110,.12)']
  };
  function skyPhase(now = new Date(), kind = 'cloud') {
    const { sunrise, sunset } = sunTimes(now);
    const m = 60000;
    if (now < sunrise - 90 * m || now > sunset.getTime() + 75 * m) return 'night';
    if (now < sunrise - 15 * m) return 'predawn';
    if (now < sunrise.getTime() + 60 * m) return 'sunrise';
    if (now < sunset - 60 * m) return ['sun', 'partly'].includes(kind) ? 'dayClear' : 'dayGrey';
    return 'dusk';
  }
  function applySky(wx) {
    const kind = skyKind(writtenCondition(wx));
    const phase = skyPhase(new Date(), kind);
    const [top, mid, bottom, tint] = PALETTES[phase];
    const root = document.documentElement.style;
    root.setProperty('--sky-top', top);
    root.setProperty('--sky-mid', mid);
    root.setProperty('--sky-bottom', bottom);
    root.setProperty('--tile-tint', tint);
    document.documentElement.dataset.sky = phase;
    document.documentElement.dataset.weather = kind;
  }

  /* ---------- Calendar helpers ---------- */
  const evStart = e => new Date(e.start || e.date);
  const evEnd = e => new Date(e.end || e.start || e.date);
  function eventsOn(calendar, day) {
    const s = startOfDay(day), e = new Date(s); e.setDate(s.getDate() + 1);
    const seen = new Set();
    return (calendar || [])
      .filter(ev => { const a = evStart(ev), b = evEnd(ev); return !isNaN(a) && a < e && (b > s || (+a === +b && a >= s)); })
      .filter(ev => { const k = `${(ev.title || '').toLowerCase()}|${ev.start}`; if (seen.has(k)) return false; seen.add(k); return true; })
      .sort((a, b) => (a.allDay === b.allDay ? evStart(a) - evStart(b) : a.allDay ? -1 : 1));
  }
  function evLabel(ev) {
    if (ev.allDay) return 'All day';
    return ev.time && ev.time !== 'All day' ? ev.time : fmtTime(evStart(ev));
  }

  /* ---------- Arsenal helpers ---------- */
  function upcomingFixture(a) {
    const next = a?.nextFixture;
    if (!next) return null;
    const t = Date.parse(next.date || '');
    return Number.isFinite(t) && t > Date.now() - 3 * 3600000 ? next : null;
  }
  function recentResult(a) {
    const last = a?.lastResult;
    if (!last?.result) return null;
    const t = Date.parse(last.date || '');
    return Number.isFinite(t) && Date.now() - t < 2 * 86400000 ? last : null;
  }

  /* ---------- Summary (template, no AI) ---------- */
  function summaryLine(data) {
    const parts = [];
    const wx = data.weather || {}, day = todayForecast(wx), cond = writtenCondition(wx);
    if (cond && day?.high != null) parts.push(`${cond}, up to ${day.high}°.`);
    else if (cond) parts.push(`${cond}.`);
    const now = new Date();
    const today = eventsOn(data.calendar, now);
    const first = today.find(e => !e.allDay && evEnd(e) > now) || today.find(e => !e.allDay) || today[0];
    if (first) parts.push(first.allDay ? `Today: ${strip(first.title)}.` : `First up: ${strip(first.title)} at ${evLabel(first)}.`);
    else parts.push('Nothing in the calendar today.');
    if (isPete()) {
      const next = upcomingFixture(data.arsenal);
      if (next) parts.push(`Arsenal ${next.homeAway === 'home' ? 'host' : 'visit'} ${next.opponent}, ${[next.dateLabel, next.kickoff].filter(Boolean).join(' ')}.`);
    }
    return parts.join(' ');
  }

  /* ---------- Your day line ---------- */
  function hourValue(time) { const m = /^(\d{1,2}):(\d{2})$/.exec(time || ''); return m ? +m[1] + +m[2] / 60 : null; }
  function dateHour(d) { return d.getHours() + d.getMinutes() / 60 + (sameDay(d, new Date()) ? 0 : 24); }
  function smoothPath(pts) {
    if (pts.length < 2) return '';
    let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
      const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
      const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
      d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
    }
    return d;
  }
  function wettestWindow(hours) {
    const wet = h => /rain|shower|drizzle|thunder/i.test(h.condition || '');
    const hasConditions = hours.some(h => h.condition);
    const qualifies = h => (hasConditions ? wet(h) : (h.rainChance ?? 0) >= 60);
    let best = null, run = null;
    hours.forEach((h, i) => {
      if (qualifies(h)) {
        run = run || { from: i, to: i, score: 0 };
        run.to = i; run.score += (h.rainChance ?? 50);
        if (!best || run.score > best.score) best = { ...run };
      } else run = null;
    });
    return best;
  }
  function renderDay(data) {
    const host = $('#skyDayChart');
    if (!host) return;
    const W = 1000, H = 190, top = 34, bottom = 128, bandY = 146;
    const x = h => ((Math.min(Math.max(h, DAY_START), DAY_END) - DAY_START) / (DAY_END - DAY_START)) * W;
    const now = new Date();
    const { sunrise, sunset } = sunTimes(now);
    const hours = (data.weather?.hourly || [])
      .map(h => ({ ...h, h: hourValue(h.time) }))
      .filter(h => h.h != null && h.h >= DAY_START - 1 && typeof h.temp === 'number');
    const inDay = hours.filter(h => h.h >= DAY_START);
    const temps = hours.map(h => h.temp);
    const lo = Math.min(...temps) - 1, hi = Math.max(...temps) + 1;
    const y = t => bottom - ((t - lo) / Math.max(hi - lo, 1)) * (bottom - top);
    const pts = hours.map(h => [x(h.h), y(h.temp)]);
    const svg = [];
    svg.push(`<defs><linearGradient id="dayFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><pattern id="rainHatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#9fd3ff" stroke-width="2.2" stroke-opacity=".55"/></pattern></defs>`);
    // night shading
    const sr = dateHour(sunrise), ss = dateHour(sunset);
    if (sr > DAY_START) svg.push(`<rect class="day-night" x="0" y="0" width="${x(sr).toFixed(1)}" height="${bandY - 8}"/>`);
    if (ss < DAY_END) svg.push(`<rect class="day-night" x="${x(ss).toFixed(1)}" y="0" width="${(W - x(ss)).toFixed(1)}" height="${bandY - 8}"/>`);
    // hour grid
    for (let h = DAY_START; h <= DAY_END; h += 3) {
      svg.push(`<line class="day-grid" x1="${x(h)}" x2="${x(h)}" y1="${top - 14}" y2="${bandY - 8}"/>`);
      svg.push(`<text class="day-hour" x="${x(h)}" y="${H - 2}" text-anchor="${h === DAY_START ? 'start' : h === DAY_END ? 'end' : 'middle'}">${String(h % 24).padStart(2, '0')}:00</text>`);
    }
    // wettest window
    const wet = wettestWindow(inDay);
    if (wet) {
      const a = x(inDay[wet.from].h - 0.5), b = x(inDay[wet.to].h + 0.5);
      svg.push(`<rect class="day-rain" x="${a.toFixed(1)}" y="${top - 14}" width="${(b - a).toFixed(1)}" height="${bandY - 8 - top + 14}" fill="url(#rainHatch)"><title>Wettest spell ${inDay[wet.from].time}–${String(Math.floor(inDay[wet.to].h + 1) % 24).padStart(2, '0')}:00</title></rect>`);
      svg.push(`<text class="day-tag" x="${((a + b) / 2).toFixed(1)}" y="${top - 18}" text-anchor="middle">Wettest</text>`);
    }
    // calendar bands
    eventsOn(data.calendar, now).filter(e => !e.allDay).forEach((e, i) => {
      const a = x(dateHour(evStart(e))), b = Math.max(x(dateHour(evEnd(e))), a + 6);
      if (b <= 0 || a >= W) return;
      const colour = e.color || '#ffffff';
      svg.push(`<g class="day-event"><rect x="${a.toFixed(1)}" y="${bandY + (i % 2) * 0}" width="${(b - a).toFixed(1)}" height="16" rx="8" fill="${esc(colour)}"/>${b - a > 70 ? `<text x="${(a + 8).toFixed(1)}" y="${bandY + 12}">${esc(strip(e.title).slice(0, Math.floor((b - a) / 7)))}</text>` : ''}<title>${esc(evLabel(e))} · ${esc(strip(e.title))}</title></g>`);
    });
    // temperature line
    if (pts.length >= 2) {
      const path = smoothPath(pts);
      svg.push(`<path class="day-area" d="${path} L${pts[pts.length - 1][0].toFixed(1)},${bandY - 8} L${pts[0][0].toFixed(1)},${bandY - 8} Z" fill="url(#dayFill)"/>`);
      svg.push(`<path class="day-line" pathLength="1" d="${path}"/>`);
      const max = inDay.reduce((m, h) => (h.temp > m.temp ? h : m), inDay[0] || hours[0]);
      const min = inDay.reduce((m, h) => (h.temp < m.temp ? h : m), inDay[0] || hours[0]);
      [[max, -10], [min, 20]].forEach(([h, dy]) => { if (h) svg.push(`<text class="day-temp" x="${x(h.h).toFixed(1)}" y="${(y(h.temp) + dy).toFixed(1)}" text-anchor="middle">${h.temp}°</text>`); });
    }
    // sun labels
    [['Sunrise', sunrise, sr], ['Sunset', sunset, ss]].forEach(([label, d, h]) => {
      if (h < DAY_START || h > DAY_END) return;
      svg.push(`<g class="day-sun"><circle cx="${x(h).toFixed(1)}" cy="${top - 14}" r="4"/><text x="${x(h).toFixed(1)}" y="${top - 22}" text-anchor="middle">${label} ${fmtTime(d)}</text></g>`);
    });
    // markers: bin day and birthdays today
    const markers = [];
    const rem = window.briefReminders;
    if (rem) {
      const bin = rem.nextBinCollection(now);
      if (sameDay(bin.date, now)) markers.push(bin.recycling ? 'Recycling day' : 'Bins day');
      (rem.sortedOccasions(now) || []).filter(o => sameDay(o.nextDate, now)).forEach(o => markers.push(`${o.name}’s ${rem.typeLabel(o).toLowerCase()}`));
    }
    markers.forEach((m, i) => {
      const mx = x(DAY_START + 0.35 + i * 2.6);
      svg.push(`<g class="day-marker"><path d="M${mx} ${bandY - 10} l-5 -9 h10 z"/><text x="${mx + 9}" y="${bandY - 12}">${esc(m)}</text></g>`);
    });
    // now dot
    const nh = dateHour(now);
    if (nh >= DAY_START && nh <= DAY_END) {
      let ny = bandY - 8;
      if (pts.length >= 2) {
        const after = hours.findIndex(h => h.h >= nh);
        if (after > 0) { const a = hours[after - 1], b = hours[after]; ny = y(a.temp + (b.temp - a.temp) * ((nh - a.h) / (b.h - a.h))); }
        else if (after === 0) ny = y(hours[0].temp); else ny = y(hours[hours.length - 1].temp);
      }
      svg.push(`<g class="day-now"><line x1="${x(nh).toFixed(1)}" x2="${x(nh).toFixed(1)}" y1="${top - 14}" y2="${bandY - 8}"/><circle class="day-now-pulse" cx="${x(nh).toFixed(1)}" cy="${ny.toFixed(1)}" r="7"/><circle class="day-now-dot" cx="${x(nh).toFixed(1)}" cy="${ny.toFixed(1)}" r="5"/></g>`);
    }
    const note = pts.length >= 2 ? '' : '<p class="sky-day-note">Hourly Met Office temperatures are not in this edition.</p>';
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Your day from 06:00 to midnight"><title>Your day from 06:00 to midnight</title>${svg.join('')}</svg>${note}`;
  }

  /* ---------- Tile faces ---------- */
  function rollAttr(n) { return Number.isFinite(+n) ? ` data-roll="${+n}"` : ''; }
  function newsRows(items, n) {
    return items.slice(0, n).map(item => `<a class="sky-story" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer"><span class="sky-story-title">${esc(strip(item.title))}</span><span class="sky-story-meta">${esc([item.source, relTime(item.publishedAt)].filter(Boolean).join(' · '))}</span></a>`).join('');
  }
  function newsTile(id, items, faceCount, empty, view, label) {
    const face = $(`#${id}Face`), detail = $(`#${id}Detail`);
    if (!face) return;
    face.innerHTML = items.length ? `<div class="sky-story-list">${newsRows(items, faceCount)}</div>` : `<p class="sky-empty">${empty}</p>`;
    const action = view ? `<div class="sheet-actions"><button type="button" data-goto-view="${view}">${label}</button></div>` : '';
    if (detail) detail.innerHTML = (items.length ? `<div class="sky-story-list sheet-list">${newsRows(items, items.length)}</div>` : `<p class="sky-empty">${empty}</p>`) + action;
  }
  function weatherFace(wx = {}) {
    const face = $('#weatherFace');
    if (!face) return;
    const day = todayForecast(wx), cond = writtenCondition(wx);
    const temp = parseInt(wx.temp, 10);
    const icon = typeof window.weatherIcon === 'function' ? window.weatherIcon(cond, 'large') : '';
    const next = (wx.daily || []).filter(d => d.date > new Date().toLocaleDateString('en-CA')).slice(0, 3);
    face.innerHTML = `<div class="wx-now"><div class="wx-temp"><b${rollAttr(temp)}>${Number.isFinite(temp) ? temp : '—'}</b><span>°</span></div><div class="wx-icon">${icon}</div></div>
      <p class="wx-cond">${esc(cond || wx.summary || 'Forecast unavailable')}</p>
      <p class="wx-range">${day ? `High <b${rollAttr(day.high)}>${day.high}</b>° · Low <b${rollAttr(day.low)}>${day.low ?? '—'}</b>°` : ''}${day?.rainChance != null ? ` · Rain chance ${day.rainChance}%` : ''}</p>
      <div class="wx-next">${next.map(d => `<div><span>${new Date(`${d.date}T12:00:00`).toLocaleDateString('en-GB', { weekday: 'short' })}</span>${typeof window.weatherIcon === 'function' ? window.weatherIcon(d.condition || d.summary, 'small') : ''}<b>${d.high}°</b><small>${esc(d.condition || '')}</small></div>`).join('')}</div>`;
    const motion = $('#weatherPanel .wx-motion');
    if (motion) motion.className = `wx-motion wx-${skyKind(cond)}`;
    const link = $('#weatherSourceLink');
    if (link && /^https:\/\/weather\.metoffice\.gov\.uk\//.test(wx.sourceUrl || '')) link.href = wx.sourceUrl;
  }
  function todayFace(calendar) {
    const face = $('#todayFace');
    if (!face) return;
    const now = new Date(), tomorrow = new Date(now); tomorrow.setDate(now.getDate() + 1);
    const today = eventsOn(calendar, now), tmw = eventsOn(calendar, tomorrow);
    const todayKeys = new Set(today.map(e => `${e.title}|${e.start}`));
    const tmwOnly = tmw.filter(e => !todayKeys.has(`${e.title}|${e.start}`));
    const row = e => `<li class="${!e.allDay && evEnd(e) < now ? 'past' : ''}"><i style="--event-color:${esc(e.color || 'rgba(255,255,255,.6)')}"></i><span class="ev-time">${esc(evLabel(e))}</span><span class="ev-title">${esc(strip(e.title))}</span></li>`;
    const list = (items, n) => (items.length ? `<ul class="sky-events">${items.slice(0, n).map(row).join('')}</ul>${items.length > n ? `<p class="sky-more">+${items.length - n} more</p>` : ''}` : '<p class="sky-empty">Nothing scheduled.</p>');
    face.innerHTML = `<div class="today-cols"><div><h3>Today</h3>${list(today, 4)}</div><div><h3>Tomorrow</h3>${list(tmwOnly, 3)}</div></div>`;
  }
  function arsenalTile(a) {
    const tile = $('#arsenalTile');
    if (!tile) return;
    tile.hidden = !isPete() || !a;
    if (tile.hidden) return;
    const next = upcomingFixture(a), last = a.lastResult;
    const showResult = recentResult(a) || (!next && last?.result ? last : null);
    const pos = Number.isInteger(a.leaguePosition) ? a.leaguePosition : null;
    const posHtml = pos ? `<p class="ars-pos"><b${rollAttr(pos)}>${pos}</b><span>${ordinal(pos).replace(/^\d+/, '')} in the Premier League</span></p>` : '';
    let main = '<p class="sky-empty">No fixture available.</p>';
    if (showResult) main = `<p class="ars-kicker">Last result · ${esc(showResult.competition)}</p><p class="ars-line">Arsenal ${esc(showResult.result)} ${esc(showResult.opponent)}</p><p class="ars-meta">${esc([showResult.dateLabel, showResult.homeAway === 'home' ? 'Home' : 'Away'].filter(Boolean).join(' · '))}</p>`;
    else if (next) main = `<p class="ars-kicker">Next · ${esc(next.competition)}</p><p class="ars-line">${esc(next.opponent)} <span>(${next.homeAway === 'home' ? 'H' : 'A'})</span></p><p class="ars-meta">${esc([next.dateLabel, next.kickoff].filter(Boolean).join(' · '))}</p>`;
    $('#arsenalFace').innerHTML = main + posHtml;
    const detail = $('#arsenalDetail');
    const lastHtml = last?.result ? `<section class="sheet-block"><h3>Last result · ${esc(last.competition)}</h3><p class="sheet-big">Arsenal ${esc(last.result)} ${esc(last.opponent)}</p><p>${esc([last.dateLabel, last.kickoff, last.stadium].filter(Boolean).join(' · '))}</p>${last.scorersLabel ? `<p><b>Scorers</b> ${esc(last.scorersLabel)}</p>` : ''}${last.summary ? `<p>${esc(last.summary)}</p>` : ''}${last.url ? `<p class="sheet-source"><a href="${esc(last.url)}" target="_blank" rel="noopener noreferrer">${esc(last.source || 'Match report')} ↗</a></p>` : ''}</section>` : '';
    const nextHtml = next ? `<section class="sheet-block"><h3>Next fixture · ${esc(next.competition)}</h3><p class="sheet-big">${esc(next.opponent)} (${next.homeAway === 'home' ? 'Home' : 'Away'})</p><p>${esc([next.dateLabel, next.kickoff, next.stadium].filter(Boolean).join(' · '))}</p>${next.tvChannel ? `<p><b>TV</b> ${esc(next.tvChannel)}</p>` : ''}${next.previousMeeting?.score ? `<p><b>Last meeting</b> ${esc([next.previousMeeting.score, next.previousMeeting.date].filter(Boolean).join(' · '))}</p>` : ''}${next.url ? `<p class="sheet-source"><a href="${esc(next.url)}" target="_blank" rel="noopener noreferrer">${esc(next.source || 'Fixture')} ↗</a></p>` : ''}</section>` : '';
    detail.innerHTML = `${lastHtml}${nextHtml}${pos ? `<section class="sheet-block"><h3>League position</h3><p class="sheet-big">${ordinal(pos)}</p></section>` : ''}<div class="sheet-actions"><button type="button" data-goto-view="arsenal">Open match centre</button></div>`;
  }
  function comingFace() {
    const face = $('#comingFace'), rem = window.briefReminders;
    if (!face || !rem) return;
    const today = startOfDay();
    const days = d => Math.round((startOfDay(d) - today) / 86400000);
    const when = n => (n === 0 ? 'Today' : n === 1 ? 'Tomorrow' : `In ${n} days`);
    const bin = rem.nextBinCollection(today), clocks = rem.nextClockChange(today), fest = rem.nextFestiveDate(today);
    const rows = [
      { d: bin.date, t: bin.type, k: 'bin' },
      { d: clocks, t: 'Clocks go back', k: 'clocks' },
      { d: fest.date, t: fest.name, k: 'festive' }
    ].sort((a, b) => a.d - b.d);
    const comingDetail = $('#homeRemindersSection .tile-detail');
    if (comingDetail && !comingDetail.querySelector('.sheet-actions') && !openTile) {
      comingDetail.insertAdjacentHTML('beforeend', '<div class="sheet-actions"><button type="button" data-goto-view="fun">Days out nearby</button><button type="button" data-goto-view="birthdays">All birthdays</button></div>');
    }
    face.innerHTML = `<ul class="sky-coming">${rows.map(r => `<li class="coming-${r.k}"><b>${esc(r.t)}</b><span>${when(days(r.d))} · ${r.d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' })}</span></li>`).join('')}</ul>`;
  }
  function birthdayTile() {
    const tile = $('#birthdayTile'), rem = window.briefReminders;
    if (!tile || !rem) return;
    const now = new Date();
    const list = (rem.sortedOccasions(startOfDay(now)) || []).filter(o => o.nextDate.getMonth() === now.getMonth() && o.nextDate.getFullYear() === now.getFullYear());
    tile.hidden = !list.length;
    if (!list.length) return;
    const row = o => { const n = Math.round((o.nextDate - startOfDay(now)) / 86400000); const m = rem.milestoneText(o); return `<li><b>${esc(o.name)}</b><span>${o.nextDate.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' })}${m ? ` · ${esc(m)}` : ''}</span><em>${n === 0 ? 'Today' : n === 1 ? 'Tomorrow' : `${n} days`}</em></li>`; };
    $('#birthdayFace').innerHTML = `<ul class="sky-birthdays">${list.map(row).join('')}</ul>`;
    $('#birthdayDetail').innerHTML = `<ul class="sky-birthdays">${list.map(row).join('')}</ul><div class="sheet-actions"><button type="button" data-goto-view="birthdays">All birthdays</button></div>`;
  }
  function didaTile() {
    const card = $('#didaContent .dida-card');
    const face = $('#didaFace'), detail = $('#didaDetail');
    if (!face) return;
    if (!card) { face.innerHTML = '<p class="sky-empty">Today’s activity is loading.</p>'; return; }
    const img = card.querySelector('img'), title = card.querySelector('.dida-card-title')?.textContent || '';
    face.innerHTML = `<div class="dida-face">${img ? `<img src="${esc(img.getAttribute('src'))}" alt="${esc(img.alt)}" loading="lazy">` : ''}<div><p class="dida-face-kicker">Today’s idea</p><p class="dida-face-title">${esc(title)}</p></div></div>`;
    const cards = [...document.querySelectorAll('#didaContent .dida-card')].slice(0, 2).map(c => c.outerHTML).join('');
    detail.innerHTML = `<div class="dida-grid sheet-dida">${cards}</div><div class="sheet-actions"><button type="button" data-goto-view="dida">Open Dida</button></div>`;
  }
  function worldDetail(fact = {}) {
    const detail = $('#worldDetail');
    if (!detail) return;
    if (!fact.id) { detail.innerHTML = '<p class="sky-empty">Today’s verified fact is unavailable.</p>'; return; }
    const src = fact.localImage || fact.image;
    detail.innerHTML = `<p class="sheet-big">${esc(fact.fact)}</p><p>${esc([fact.place, fact.locationContext || fact.country].filter(Boolean).join(' · '))}</p>${src ? `<img class="sheet-image" src="${esc(src)}" alt="${esc(`${fact.place}, ${fact.locationContext || fact.country}`)}" loading="lazy">` : ''}<p class="sheet-source"><a href="${esc(fact.sourceUrl)}" target="_blank" rel="noopener noreferrer">Fact source · ${esc(fact.source)} ↗</a>${fact.photoCredit ? ` · Photo · ${esc(fact.photoCredit)}` : ''}</p>`;
  }
  function tvDetail() {
    const detail = $('#tvDetail');
    if (!detail) return;
    const picks = [...document.querySelectorAll('#watchStrip .watch-card')].map(card => {
      const link = card.querySelector('a.watch-destination') || (card.tagName === 'A' ? card : null);
      return `<li><b>${esc(card.querySelector('b')?.textContent || '')}</b><p>${esc(card.querySelector('.watch-blurb')?.textContent || '')}</p><small>${esc(card.querySelector('.watch-meta')?.textContent || '')}</small>${link?.href ? ` <a href="${esc(link.href)}" target="_blank" rel="noopener noreferrer">Where to watch ↗</a>` : ''}</li>`;
    }).join('');
    detail.innerHTML = `<ul class="sky-tv-list">${picks}</ul>`;
    const prefs = $('#tvPreferences');
    if (prefs) detail.append(prefs);
  }
  function footer(data) {
    const el = $('#skyFooter');
    if (!el) return;
    const refreshed = /refreshed\s+(.+)$/i.exec(data.updatedLabel || '');
    const date = String(data.updatedLabel || '').replace(/\s*·\s*refreshed\b.*$/i, '');
    el.innerHTML = `<p class="sky-refresh">${refreshed ? `Refreshed ${esc(refreshed[1])} · ${esc(date)}` : esc(date)}</p>`;
  }

  /* ---------- Layout per profile ---------- */
  function layout() {
    const pete = isPete();
    const sweden = $('#swedenTile');
    const hasSweden = !pete;
    if (sweden) sweden.hidden = !hasSweden;
    $('#aiTile')?.classList.toggle('tile-wide', !hasSweden);
    $('#homeRemindersSection')?.classList.toggle('tile-pair', $('#arsenalTile')?.hidden !== false);
  }

  /* ---------- Motion ---------- */
  function rollNumbers(root = document) {
    root.querySelectorAll('[data-roll]').forEach(el => {
      const target = +el.dataset.roll;
      el.removeAttribute('data-roll');
      if (reduced() || !Number.isFinite(target)) { el.textContent = target; return; }
      const t0 = performance.now(), dur = 900, from = 0;
      const step = t => { const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3); el.textContent = Math.round(from + (target - from) * e); if (p < 1) requestAnimationFrame(step); };
      el.textContent = from;
      requestAnimationFrame(step);
    });
  }
  function riseTiles() {
    const tiles = [...document.querySelectorAll('#skyBento .tile:not([hidden])')];
    tiles.forEach((t, i) => t.style.setProperty('--i', i));
    document.documentElement.classList.add('sky-ready');
  }

  /* ---------- Detail sheet ---------- */
  const sheet = $('#skySheet'), sheetBody = $('#skySheetBody'), sheetTitle = $('#skySheetTitle');
  let openTile = null, lastFocus = null;
  function openSheet(tile) {
    if (!sheet || !tile) return;
    const detail = tile.querySelector('.tile-detail');
    if (!detail) return;
    if (tile.id === 'tvTile') tvDetail();
    lastFocus = document.activeElement;
    openTile = tile;
    sheetTitle.textContent = tile.querySelector('.tile-open')?.textContent || '';
    sheet.dataset.tile = tile.dataset.tile;
    while (detail.firstChild) sheetBody.append(detail.firstChild);
    if (typeof sheet.showModal === 'function') sheet.showModal(); else sheet.setAttribute('open', '');
    tile.classList.add('is-open');
    sheetBody.scrollTop = 0;
  }
  function restoreSheet() {
    if (sheet?.classList.contains('is-fact')) { sheet.classList.remove('is-fact'); sheetBody.innerHTML = ''; lastFocus?.focus?.({ preventScroll: true }); return; }
    if (!openTile) return;
    const detail = openTile.querySelector('.tile-detail');
    while (sheetBody.firstChild) detail.append(sheetBody.firstChild);
    openTile.classList.remove('is-open');
    openTile = null;
    lastFocus?.focus?.({ preventScroll: true });
  }
  if (sheet) {
    sheet.addEventListener('close', restoreSheet);
    sheet.addEventListener('click', e => {
      if (e.target === sheet || e.target.closest('[data-sheet-close]')) sheet.close();
      const go = e.target.closest('[data-goto-view]');
      if (go) { sheet.close(); window.showBriefView?.(go.dataset.gotoView); }
      if (e.target.closest('[data-open-calendar]')) sheet.close();
    });
  }
  document.addEventListener('click', e => {
    const tile = e.target.closest('#skyBento .tile');
    if (!tile) return;
    if (e.target.closest('.tile-open')) { openSheet(tile); return; }
    if (e.target.closest('a,button,input,select,summary,details,dialog,[tabindex]')) return;
    openSheet(tile);
  });

  /* ---------- Did you know? ----------
     Simple facts drawn only from the verified Around the world catalogue entries
     that have already been published (fact-history.json), never today's or the
     last 30 days', so the no-repeat queue for Around the world is untouched. */
  let factPool = null;
  async function loadFacts() {
    if (factPool) return factPool;
    try {
      const [cat, hist] = await Promise.all([
        fetch('data/fact-catalog.json', { cache: 'no-store' }).then(r => r.json()),
        fetch('data/fact-history.json', { cache: 'no-store' }).then(r => r.json())
      ]);
      const byId = new Map((cat || []).map(f => [f.id, f]));
      const cutoff = new Date(); cutoff.setDate(cutoff.getDate() - 30);
      const cutKey = cutoff.toLocaleDateString('en-CA');
      factPool = (hist.used || [])
        .filter(h => h.date < cutKey)
        .map(h => byId.get(h.id))
        .filter(f => f && f.editorialStatus !== 'retired' && /^https:\/\//.test(f.sourceUrl || '') && /^https:\/\/commons\.wikimedia\.org\//.test(f.image || ''));
    } catch (_) { factPool = []; }
    return factPool;
  }
  function firstSentence(text = '') {
    const m = String(text).match(/^.+?[.!?](?=\s|$)/);
    return (m ? m[0] : String(text)).trim();
  }
  function smallImage(url) { return String(url).replace(/([?&])width=\d+/, '$1width=480'); }
  function todaysFacts(pool, n = 3) {
    if (!pool.length) return [];
    const day = Math.floor(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate()) / 86400000);
    const step = pool.length > 7 ? 7 : 1;
    const out = [];
    for (let i = 0; out.length < Math.min(n, pool.length); i++) {
      const f = pool[(day * n + i * step) % pool.length];
      if (!out.includes(f)) out.push(f);
      if (i > pool.length * 2) break;
    }
    return out;
  }
  async function renderFacts() {
    const host = $('#skyFacts');
    if (!host) return;
    const facts = todaysFacts(await loadFacts());
    const tile = $('#factsTile');
    if (tile) tile.hidden = !facts.length;
    host.innerHTML = facts.map((f, i) => `<button type="button" class="sky-fact-card" data-fact="${esc(f.id)}" style="--i:${i}"><span class="sky-fact-thumb"><img src="${esc(smallImage(f.image))}" alt="" loading="lazy" decoding="async" onerror="this.parentNode.classList.add('no-img');this.remove()"></span><span class="sky-fact-copy"><b>${esc(firstSentence(f.fact))}</b><small>${esc(String(f.place || '').split('·')[0].trim())} · Find out more</small></span></button>`).join('');
    host.onclick = e => {
      const card = e.target.closest('[data-fact]');
      if (!card) return;
      const f = facts.find(x => x.id === card.dataset.fact);
      if (f) openFactSheet(f, card);
    };
  }
  function openFactSheet(f, origin) {
    if (!sheet) return;
    if (openTile) sheet.close();
    lastFocus = origin;
    openTile = null;
    sheetTitle.textContent = 'Did you know?';
    sheet.dataset.tile = 'fact';
    sheetBody.innerHTML = `<figure class="fact-figure"><img src="${esc(smallImage(f.image))}" alt="${esc(`${f.place}, ${f.locationContext || f.country || ''}`)}" onerror="this.parentNode.classList.add('no-img');this.remove()"></figure><p class="sheet-big">${esc(f.fact)}</p><p>${esc([f.place, f.locationContext || f.country].filter(Boolean).join(' · '))}</p><p class="sheet-source"><a href="${esc(f.sourceUrl)}" target="_blank" rel="noopener noreferrer">Find out more · ${esc(f.source)} ↗</a>${f.photoCredit ? ` · Photo · ${esc(f.photoCredit)}` : ''}</p>`;
    sheet.classList.add('is-fact');
    if (typeof sheet.showModal === 'function') sheet.showModal(); else sheet.setAttribute('open', '');
  }

  /* ---------- Hidden white menu ---------- */
  const menuButton = $('#skyMenuButton'), nav = $('#primaryNav');
  function setMenu(open) {
    if (!menuButton || !nav) return;
    document.documentElement.classList.toggle('menu-open', open);
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    const shell = $('.app-shell');
    if (shell) shell.inert = open;
    [...nav.querySelectorAll('button')].forEach((b, i) => b.style.setProperty('--n', i));
    if (open) setTimeout(() => nav.querySelector('button:not([hidden]).active, button:not([hidden])')?.focus({ preventScroll: true }), 30);
    else if (nav.contains(document.activeElement)) menuButton.focus({ preventScroll: true });
  }
  if (menuButton && nav) {
    menuButton.addEventListener('click', () => setMenu(!document.documentElement.classList.contains('menu-open')));
    nav.addEventListener('click', e => { if (e.target.closest('[data-view-target]')) setTimeout(() => setMenu(false), 0); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && document.documentElement.classList.contains('menu-open')) setMenu(false); });
    let lastY = scrollY;
    addEventListener('scroll', () => {
      const y = scrollY;
      document.documentElement.classList.toggle('menu-tucked', y > 140 && y > lastY);
      lastY = y;
    }, { passive: true });
  }

  /* ---------- Page navigation: history + back links ---------- */
  const activeView = () => document.querySelector('.brief-view.active')?.dataset.view || 'home';
  function recordView() {
    const v = activeView();
    if ((history.state?.view || 'home') === v) return;
    const url = location.pathname + location.search + (v === 'home' ? '' : `#${v}`);
    history.pushState({ view: v }, '', url);
  }
  history.replaceState({ view: activeView() }, '', location.href);
  document.addEventListener('click', e => {
    if (e.target.closest('[data-view-target],[data-goto-view],[data-open-calendar],[data-sky-home]')) setTimeout(recordView, 0);
  });
  addEventListener('popstate', e => {
    if (sheet?.open) sheet.close();
    setMenu(false);
    window.showBriefView?.(e.state?.view || 'home');
  });
  document.querySelectorAll('.brief-view:not(#view-home)').forEach(view => {
    if (view.querySelector('.sky-back') || view.id === 'view-inbox') return;
    view.insertAdjacentHTML('afterbegin', '<button type="button" class="sky-back" data-sky-home>← Today’s brief</button>');
  });
  document.addEventListener('click', e => { if (e.target.closest('[data-sky-home]')) window.showBriefView?.('home'); });
  window.livingSkyMenu = setMenu;

  /* ---------- Render ---------- */
  function render(data = appState()?.data) {
    if (!data) return;
    applySky(data.weather);
    const summary = $('#skySummary');
    if (summary) summary.textContent = summaryLine(data);
    weatherFace(data.weather);
    todayFace(data.calendar);
    arsenalTile(data.arsenal);
    comingFace();
    newsTile('local', newest(withinWeek(data.sections?.['Local news'])).slice(0, 12), 6, 'No local stories from the last seven days.', 'news', 'Open News');
    newsTile('ai', withinWeek(data.sections?.AI).slice(0, 10), 4, 'No AI stories from the last seven days.', 'ai', 'Open AI');
    newsTile('sweden', newest(withinWeek(data.sections?.Sweden)).slice(0, 10), 4, 'No Sweden stories from the last seven days.', 'news', 'Open News');
    renderFacts();
    didaTile();
    worldDetail(data.worldFact);
    birthdayTile();
    footer(data);
    layout();
    renderDay(data);
    riseTiles();
    rollNumbers();
  }
  window.renderLivingSky = render;
  window.livingSky = { sunTimes, skyPhase, skyKind, summaryLine, wettestWindow, eventsOn };

  const base = window.renderProfileViews;
  window.renderProfileViews = function (data, profile) {
    if (typeof base === 'function') base(data, profile);
    render(data);
  };
  document.addEventListener('brief-reminders-updated', () => { if (appState()?.data) { comingFace(); birthdayTile(); layout(); renderDay(appState().data); } });
  if (appState()?.data) render(appState().data);
  setInterval(() => { if (appState()?.data && !document.hidden) { applySky(appState().data.weather); renderDay(appState().data); } }, 5 * 60000);
})();
