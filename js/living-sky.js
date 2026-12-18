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
  // The brief is a Europe/London edition: match its dated data on the London date,
  // so a phone on another time zone (e.g. Sweden) still picks today's forecast.
  const londonKey = (d = new Date()) => d.toLocaleDateString('en-CA', { timeZone: 'Europe/London' });
  function todayForecast(wx = {}) {
    const key = londonKey();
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
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', top);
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
  function dayRelHour(d, dayStart) { return (d.getTime() - dayStart.getTime()) / 3600000; }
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
  /* The heaviest-rain window: written rain/shower/drizzle/thunder hours whose
     chance is within 10 points of the day's peak (never below 50%), contiguous
     around the peak hour. Without written conditions, chance alone (>= 60%). */
  function wettestWindow(hours) {
    const wetText = h => /rain|shower|drizzle|thunder/i.test(h.condition || '');
    const hasConditions = hours.some(h => h.condition);
    const wet = h => (hasConditions ? wetText(h) : (h.rainChance ?? 0) >= 60);
    const candidates = hours.map((h, i) => [h, i]).filter(([h]) => wet(h));
    if (!candidates.length) return null;
    const chance = h => (h.rainChance ?? 50);
    const [, peakIndex] = candidates.reduce((best, cur) => (chance(cur[0]) > chance(best[0]) ? cur : best));
    const threshold = Math.max(50, chance(hours[peakIndex]) - 10);
    const heavy = i => i >= 0 && i < hours.length && wet(hours[i]) && chance(hours[i]) >= threshold;
    if (!heavy(peakIndex)) return null;
    let from = peakIndex, to = peakIndex;
    while (heavy(from - 1)) from--;
    while (heavy(to + 1)) to++;
    return { from, to };
  }
  let dayData = null, dayWidth = 0, hideDayTip = null, dayTipListener = null;
  function renderDay(data, fromResize = false) {
    const host = $('#skyDayChart');
    if (!host) return;
    dayData = data;
    // Drawn at real pixel size so type and strokes stay constant on every screen.
    const W = Math.max(280, Math.round(host.clientWidth || 0) || 1000);
    dayWidth = W;
    const narrow = W < 560;
    const timed = eventsOn(data.calendar, new Date()).filter(e => !e.allDay);
    const H = (narrow ? 170 : 222) + (timed.length ? 26 : 0);
    const padX = narrow ? 10 : 16;
    const top = 40, bottom = H - (timed.length ? 62 : 36), bandY = bottom + 12, hoursY = H - 6;
    const x = h => padX + ((Math.min(Math.max(h, DAY_START), DAY_END) - DAY_START) / (DAY_END - DAY_START)) * (W - padX * 2);
    const clampX = (v, half) => Math.min(Math.max(v, padX + half), W - padX - half);
    const now = new Date();
    const dayStart = startOfDay(now);
    const { sunrise, sunset } = sunTimes(now);
    // Hourly values belong to one date (weather.hourlyDate). Before the morning
    // edition, or when an edition fails, they are yesterday's: never plot them as today.
    const hourlyDate = data.weather?.hourlyDate;
    const hourlyIsToday = !hourlyDate || hourlyDate === londonKey(now);
    const hours = (hourlyIsToday ? (data.weather?.hourly || []) : [])
      .map(h => ({ ...h, h: hourValue(h.time) }))
      .filter(h => h.h != null && h.h >= DAY_START - 1 && typeof h.temp === 'number');
    const inDay = hours.filter(h => h.h >= DAY_START);
    const temps = hours.map(h => h.temp);
    const lo = Math.min(...temps) - 1.5, hi = Math.max(...temps) + 1.5;
    const y = t => bottom - ((t - lo) / Math.max(hi - lo, 4)) * (bottom - top);
    const pts = hours.map(h => [x(h.h), y(h.temp)]);
    const svg = [];
    svg.push(`<defs><linearGradient id="dayFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><linearGradient id="nightL" x1="0" x2="1"><stop offset="0" stop-color="#000014" stop-opacity=".22"/><stop offset="1" stop-color="#000014" stop-opacity=".1"/></linearGradient><linearGradient id="nightR" x1="0" x2="1"><stop offset="0" stop-color="#000014" stop-opacity=".1"/><stop offset="1" stop-color="#000014" stop-opacity=".24"/></linearGradient><pattern id="rainHatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#a9d8ff" stroke-width="1.4" stroke-opacity=".5"/></pattern></defs>`);
    const sr = dateHour(sunrise), ss = dateHour(sunset);
    if (sr > DAY_START) svg.push(`<rect class="day-night" x="${padX}" y="${top - 12}" width="${(x(sr) - padX).toFixed(1)}" height="${bottom - top + 12}" rx="6" fill="url(#nightL)"/>`);
    if (ss < DAY_END) svg.push(`<rect class="day-night" x="${x(ss).toFixed(1)}" y="${top - 12}" width="${(W - padX - x(ss)).toFixed(1)}" height="${bottom - top + 12}" rx="6" fill="url(#nightR)"/>`);
    const step = narrow ? 6 : 3;
    for (let h = DAY_START; h <= DAY_END; h += step) {
      svg.push(`<line class="day-grid" x1="${x(h).toFixed(1)}" x2="${x(h).toFixed(1)}" y1="${top - 12}" y2="${bottom}"/>`);
      svg.push(`<text class="day-hour" x="${x(h).toFixed(1)}" y="${hoursY}" text-anchor="${h === DAY_START ? 'start' : h === DAY_END ? 'end' : 'middle'}">${String(h % 24).padStart(2, '0')}:00</text>`);
    }
    const wet = wettestWindow(inDay);
    if (wet) {
      const a = x(inDay[wet.from].h - 0.5), b = x(inDay[wet.to].h + 0.5);
      const endLabel = `${String(Math.floor(inDay[wet.to].h + 1) % 24).padStart(2, '0')}:00`;
      svg.push(`<rect class="day-rain" x="${a.toFixed(1)}" y="${top - 12}" width="${(b - a).toFixed(1)}" height="${bottom - top + 12}" rx="4" fill="url(#rainHatch)"><title>Heaviest rain ${inDay[wet.from].time}–${endLabel}</title></rect>`);
      svg.push(`<text class="day-tag" x="${clampX((a + b) / 2, 40).toFixed(1)}" y="${top + 4}" text-anchor="middle">Heaviest rain</text>`);
    }
    timed.forEach(e => {
      const a = x(Math.max(DAY_START, dayRelHour(evStart(e), dayStart)));
      const b = Math.max(x(Math.min(DAY_END, dayRelHour(evEnd(e), dayStart))), a + 6);
      if (b <= padX || a >= W - padX) return;
      const colour = e.color || '#ffffff';
      svg.push(`<g class="day-event"><rect x="${a.toFixed(1)}" y="${bandY}" width="${(b - a).toFixed(1)}" height="14" rx="7" fill="${esc(colour)}"/>${b - a > 64 ? `<text x="${(a + 8).toFixed(1)}" y="${bandY + 11}">${esc(strip(e.title).slice(0, Math.floor((b - a - 12) / 6.5)))}</text>` : ''}<title>${esc(evLabel(e))} · ${esc(strip(e.title))}</title></g>`);
    });
    let maxH = null, minH = null;
    if (pts.length >= 2) {
      const path = smoothPath(pts);
      svg.push(`<path class="day-area" d="${path} L${pts[pts.length - 1][0].toFixed(1)},${bottom} L${pts[0][0].toFixed(1)},${bottom} Z" fill="url(#dayFill)"/>`);
      svg.push(`<path class="day-line" pathLength="1" d="${path}"/>`);
      maxH = inDay.reduce((m, h) => (h.temp > m.temp ? h : m), inDay[0] || hours[0]);
      minH = inDay.reduce((m, h) => (h.temp < m.temp ? h : m), inDay[0] || hours[0]);
      if (maxH) svg.push(`<text class="day-temp" x="${clampX(x(maxH.h), 14).toFixed(1)}" y="${(y(maxH.temp) - 10).toFixed(1)}" text-anchor="middle">${maxH.temp}°</text>`);
      if (minH && minH !== maxH) svg.push(`<text class="day-temp" x="${clampX(x(minH.h), 14).toFixed(1)}" y="${(y(minH.temp) + 20).toFixed(1)}" text-anchor="middle">${minH.temp}°</text>`);
    }
    [['Sunrise', sunrise, sr], ['Sunset', sunset, ss]].forEach(([label, d, h]) => {
      if (h < DAY_START || h > DAY_END) return;
      const text = narrow ? fmtTime(d) : `${label} ${fmtTime(d)}`;
      const cx = x(h);
      svg.push(`<g class="day-sun"><circle cx="${cx.toFixed(1)}" cy="${top - 12}" r="3.5"/><text x="${clampX(cx, narrow ? 18 : 44).toFixed(1)}" y="${top - 20}" text-anchor="middle">${text}</text></g>`);
    });
    const markers = [];
    const rem = window.briefReminders;
    if (rem) {
      const bin = rem.nextBinCollection(now);
      if (sameDay(bin.date, now)) markers.push(bin.recycling ? 'Recycling day' : 'Bins day');
      (rem.sortedOccasions(now) || []).filter(o => sameDay(o.nextDate, now)).forEach(o => markers.push(`${o.name}’s ${rem.typeLabel(o).toLowerCase()}`));
    }
    markers.forEach((m, i) => {
      const mx = x(DAY_START + 0.4 + i * (narrow ? 5 : 3));
      svg.push(`<g class="day-marker"><path d="M${mx.toFixed(1)} ${bottom - 4} l-4 -8 h8 z"/><text x="${(mx + 8).toFixed(1)}" y="${bottom - 5}">${esc(m)}</text></g>`);
    });
    const nh = dateHour(now);
    if (nh >= DAY_START && nh <= DAY_END) {
      let ny = bottom, nowTemp = null;
      if (pts.length >= 2) {
        const after = hours.findIndex(h => h.h >= nh);
        if (after > 0) { const a = hours[after - 1], b = hours[after]; nowTemp = a.temp + (b.temp - a.temp) * ((nh - a.h) / (b.h - a.h)); ny = y(nowTemp); }
        else if (after === 0) { nowTemp = hours[0].temp; ny = y(nowTemp); }
        else { nowTemp = hours[hours.length - 1].temp; ny = y(nowTemp); }
      }
      const nearExtreme = (maxH && Math.abs(maxH.h - nh) < 1.3) || (minH && Math.abs(minH.h - nh) < 1.3);
      const nowLabel = nowTemp != null && !nearExtreme ? `<text class="day-now-temp" x="${clampX(x(nh), 16).toFixed(1)}" y="${Math.max(top + 6, ny - 12).toFixed(1)}" text-anchor="middle">${Math.round(nowTemp)}°</text>` : '';
      svg.push(`<g class="day-now"><line x1="${x(nh).toFixed(1)}" x2="${x(nh).toFixed(1)}" y1="${top - 12}" y2="${bottom}"/><circle class="day-now-pulse" cx="${x(nh).toFixed(1)}" cy="${ny.toFixed(1)}" r="6"/><circle class="day-now-dot" cx="${x(nh).toFixed(1)}" cy="${ny.toFixed(1)}" r="4.5"/>${nowLabel}</g>`);
    }
    const note = pts.length >= 2 ? '' : `<p class="sky-day-note">${hourlyIsToday ? 'Hourly Met Office temperatures are not in this edition.' : 'Today’s hourly Met Office temperatures are not in this edition yet.'}</p>`;
    host.toggleAttribute('data-static', fromResize);
    svg.push(`<g class="day-scrub" visibility="hidden"><line y1="${top - 12}" y2="${bottom}"/><circle r="5"/></g>`);
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" tabindex="0" aria-label="Your day from 06:00 to midnight. Hover, tap or use the arrow keys to see a time."><title>Your day from 06:00 to midnight</title>${svg.join('')}</svg><div class="day-tip" role="status" aria-live="polite" hidden></div>${note}`;
    attachScrubber(host, { W, padX, top, bottom, hours, y, timed, dayStart });
  }

  /* Hover (desktop), tap (phone) or arrow keys: a precise time with the Met
     Office temperature, condition and rain chance for that hour, and any event. */
  function attachScrubber(host, g) {
    const svg = host.querySelector('svg'), tip = host.querySelector('.day-tip'), scrub = svg?.querySelector('.day-scrub');
    if (!svg || !tip || !scrub) return;
    const span = DAY_END - DAY_START;
    const hourAt = px => DAY_START + ((px - g.padX) / (g.W - g.padX * 2)) * span;
    const xAt = h => g.padX + ((h - DAY_START) / span) * (g.W - g.padX * 2);
    let current = null;
    const fmt = h => `${String(Math.floor(h) % 24).padStart(2, '0')}:${String(Math.round((h % 1) * 60) % 60).padStart(2, '0')}`;
    function show(h) {
      h = Math.min(DAY_END, Math.max(DAY_START, Math.round(h * 12) / 12)); // 5-minute steps
      current = h;
      const parts = [`<b>${fmt(h)}</b>`];
      let cy = g.bottom;
      if (g.hours.length >= 2 && h >= g.hours[0].h && h <= g.hours[g.hours.length - 1].h + 0.99) {
        let i = 0;
        while (i + 1 < g.hours.length && g.hours[i + 1].h <= h) i++;
        const a = g.hours[i], b = g.hours[i + 1];
        const t = b ? a.temp + (b.temp - a.temp) * Math.min(1, Math.max(0, (h - a.h) / (b.h - a.h))) : a.temp;
        cy = g.y(t);
        parts.push(`${Math.round(t)}°`);
        if (a.condition) parts.push(esc(a.condition));
        if (a.rainChance != null) parts.push(`${a.rainChance}% rain`);
        if (a.earlier) parts.push('<span class="day-tip-event">earlier forecast</span>');
      } else parts.push('No hourly forecast');
      const ev = g.timed.filter(e => { const s = dayRelHour(evStart(e), g.dayStart), f = dayRelHour(evEnd(e), g.dayStart); return h >= Math.max(DAY_START, s) && h < Math.max(Math.min(DAY_END, f), Math.max(DAY_START, s) + 0.25); });
      ev.slice(0, 2).forEach(e => parts.push(`<span class="day-tip-event">${esc(strip(e.title))}</span>`));
      const x = xAt(h);
      scrub.setAttribute('visibility', 'visible');
      scrub.querySelector('line').setAttribute('x1', x); scrub.querySelector('line').setAttribute('x2', x);
      scrub.querySelector('circle').setAttribute('cx', x); scrub.querySelector('circle').setAttribute('cy', cy);
      tip.innerHTML = parts.join(' · ');
      tip.hidden = false;
      const scale = svg.getBoundingClientRect().width / g.W;
      const left = Math.min(Math.max(x * scale, 70), svg.getBoundingClientRect().width - 70);
      tip.style.left = `${left}px`;
      tip.style.top = `${Math.max(0, (cy * scale) - 14)}px`;
    }
    function hide() { current = null; tip.hidden = true; scrub.setAttribute('visibility', 'hidden'); }
    const fromEvent = e => { const r = svg.getBoundingClientRect(); return hourAt(((e.clientX - r.left) / r.width) * g.W); };
    svg.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') show(fromEvent(e)); });
    svg.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') hide(); });
    svg.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') { show(fromEvent(e)); e.stopPropagation(); } });
    svg.addEventListener('keydown', e => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); const base = current ?? Math.max(DAY_START, Math.min(DAY_END, dateHour(new Date()))); show(base + (e.key === 'ArrowRight' ? 1 : -1) * 0.5); }
      else if (e.key === 'Escape') hide();
    });
    svg.addEventListener('blur', hide);
    // One document listener for the life of the page (renderDay runs every few
    // minutes and on resize; adding one per render piled them up).
    hideDayTip = hide;
    if (!dayTipListener) {
      dayTipListener = e => { const h = $('#skyDayChart'); if (hideDayTip && h && !h.contains(e.target)) hideDayTip(); };
      document.addEventListener('pointerdown', dayTipListener, { passive: true });
    }
  }
  if ('ResizeObserver' in window) {
    let pending = 0;
    new ResizeObserver(entries => {
      const w = Math.round(entries[0].contentRect.width);
      if (!dayData || Math.abs(w - dayWidth) < 4) return;
      cancelAnimationFrame(pending);
      pending = requestAnimationFrame(() => renderDay(dayData, true));
    }).observe(document.getElementById('skyDayChart') || document.body);
  }

  /* Pete only uses Claude: Anthropic/Claude stories always lead the AI tile.
     Every group is newest first (29 Nov 2026); other labs follow in the AI
     page's tiers (Google/DeepMind, then the rest, Chinese labs last). */
  const CLAUDE_RE = /\b(?:anthropic|claude)\b/i;
  function claudeFirst(items) {
    const finance = x => /\bstocks?\b|\bshares?\b|\bIPO\b|\brall(y|ied|ies)\b|\$\d|\bvaluation\b/i.test(x.title || '');
    const other = x => /\b(?:google|deepmind|gemini|gemma)\b/i.test(`${x.title} ${x.source}`) ? 2 : /\b(?:deepseek|qwen|alibaba|moonshot|kimi|baidu|ernie|zhipu|minimax|01\.ai)\b/i.test(`${x.title} ${x.source} ${x.summary || ''}`) ? 4 : 3;
    const rank = x => (CLAUDE_RE.test(`${x.title} ${x.source} ${x.url}`) ? (finance(x) ? 1 : 0) : other(x));
    const time = x => Date.parse(x.publishedAt || '') || 0;
    const article = x => (String(x.title || '').match(/[A-Za-z0-9’']+/g) || []).length >= 3 && !(/^https?:\/\/(www\.)?anthropic\.com\//i.test(x.url || '') && !/anthropic\.com\/(news|research|engineering)\//i.test(x.url || ''))
      && !/stock price,? news,? (&|and )?quote|\(\d{3,5}\.(HK|SS|SZ|T|KS)\)|co-?founders? (&|and) executives/i.test(`${x.title} ${x.source}`);
    return (items || []).filter(article).sort((a, b) => rank(a) - rank(b) || time(b) - time(a));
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
    const next = (wx.daily || []).filter(d => d.date > londonKey()).slice(0, 3);
    face.innerHTML = `<div class="wx-now"><div class="wx-temp"><b${rollAttr(temp)}>${Number.isFinite(temp) ? temp : '—'}</b><span>°</span></div><div class="wx-icon">${icon}</div></div>
      <p class="wx-cond">${esc(cond || wx.summary || 'Forecast unavailable')}</p>
      <p class="wx-range">${day ? `High <b${rollAttr(day.high)}>${day.high}</b>° · Low <b${rollAttr(day.low)}>${day.low ?? '—'}</b>°` : ''}${day?.rainChance != null ? ` · Rain chance ${day.rainChance}%` : ''}</p>
      <div class="wx-next">${next.map(d => `<div><span>${new Date(`${d.date}T12:00:00`).toLocaleDateString('en-GB', { weekday: 'short' })}</span>${typeof window.weatherIcon === 'function' ? window.weatherIcon(d.condition || d.summary, 'small') : ''}<b>${d.high}°</b><small>${esc(d.condition || '')}</small></div>`).join('')}</div>`;
    const motion = $('#weatherPanel .wx-motion');
    if (motion) { motion.className = `wx-motion wx-${skyKind(cond)}`; window.skyWeatherFx?.set(motion, cond); }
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
    const nextKey = next?.date ? londonKey(new Date(next.date)) : '';
    const todayKey = londonKey(), tmwDate = new Date(); tmwDate.setDate(tmwDate.getDate() + 1);
    const tmwKey = londonKey(tmwDate);
    const dayBadge = nextKey === todayKey ? 'Matchday' : nextKey === tmwKey ? 'Tomorrow' : '';
    tile.classList.toggle('is-matchday', dayBadge === 'Matchday');
    // 30 Nov 2026 (Pete): the next game (any competition) replaces the league position on the tile.
    const nextFace = next ? `<p class="ars-kicker">Next · ${esc(next.competition)}${dayBadge ? `<span class="ars-badge">${dayBadge}</span>` : ''}</p><p class="ars-line">${esc(next.opponent)} <span>(${next.homeAway === 'home' ? 'H' : 'A'})</span></p><p class="ars-meta">${esc([next.dateLabel, next.kickoff].filter(Boolean).join(' · '))}</p>` : '';
    let main = '<p class="sky-empty">No fixture available.</p>';
    if (showResult) main = `<p class="ars-kicker">Last result · ${esc(showResult.competition)}</p><p class="ars-line">Arsenal ${esc(showResult.result)} ${esc(showResult.opponent)}</p><p class="ars-meta">${esc([showResult.dateLabel, showResult.homeAway === 'home' ? 'Home' : 'Away'].filter(Boolean).join(' · '))}</p>`;
    else if (next) main = nextFace;
    $('#arsenalFace').innerHTML = main + (showResult && next ? `<div class="ars-next">${nextFace}</div>` : '');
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
    const pill = n => (n === 0 ? 'Today' : n === 1 ? 'Tmw' : `${n}d`);
    const bin = rem.nextBinCollection(today), fest = rem.nextFestiveDate(today);
    // 30 Nov 2026 (Pete): the next birthday replaces the clock change (and the Birthday tile).
    const people = (rem.sortedOccasions(today) || []).filter(o => o.type === 'birthday');
    const nextBday = people.filter(o => people[0] && +o.nextDate === +people[0].nextDate);
    const bdayRow = nextBday.length ? { d: nextBday[0].nextDate, k: 'birthday', t: nextBday.map(o => {
      const m = rem.milestoneText(o);
      return `${o.name}’s birthday${m ? ` (${m})` : ''}`;
    }).join(' & ') } : null;
    const rows = [
      { d: bin.date, t: bin.type, k: 'bin' },
      bdayRow,
      { d: fest.date, t: fest.name, k: 'festive' }
    ].filter(Boolean).sort((a, b) => a.d - b.d);
    const comingDetail = $('#homeRemindersSection .tile-detail');
    if (comingDetail && !comingDetail.querySelector('.sheet-actions') && !openTile) {
      comingDetail.insertAdjacentHTML('beforeend', '<div class="sheet-actions"><button type="button" data-goto-view="fun">Days out nearby</button><button type="button" data-goto-view="birthdays">All birthdays</button></div>');
    }
    face.innerHTML = `<ul class="sky-coming">${rows.map(r => { const n = days(r.d); return `<li class="coming-${r.k}"><div class="coming-copy"><b>${esc(r.t)}</b><span>${r.d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' })}</span></div><span class="coming-badge${n <= 1 ? ' is-soon' : ''}">${pill(n)}</span></li>`; }).join('')}</ul>`;
  }
  /* Dida (v7.19, 3 Dec 2026): one suggestion a day, shown as a single card:
     the clay/storybook illustration (not a photo of Dida) beside its title and
     three steps. v7.20 (4 Dec 2026): the CSS confetti is replaced by a canvas
     layer of iridescent bubbles, glints and glows (js/dida-fx.js), as high
     quality as the Weather rain; the picture tilts towards the pointer. */
  function didaTile() {
    const card = document.querySelector('#didaContent .dida-card');
    const tile = $('#didaTile'), face = $('#didaFace'), detail = $('#didaDetail');
    if (!face) return;
    if (!card) { face.innerHTML = '<p class="sky-empty">Today’s activity is loading.</p>'; return; }
    const a = {
      src: card.querySelector('img')?.getAttribute('src') || '',
      alt: card.querySelector('img')?.alt || '',
      title: card.querySelector('.dida-card-title')?.textContent.trim() || '',
      colour: card.querySelector('.dida-card-title')?.style.color || '#ffd166',
      steps: [...card.querySelectorAll('.dida-step-text')].map(s => s.textContent.trim())
    };
    face.innerHTML = `<div class="dida-play"><figure class="dida-mini dida-solo" style="--c:${esc(a.colour)}"><div class="dida-mini-art">${a.src ? `<img src="${esc(a.src)}" alt="${esc(a.alt)}" loading="lazy" decoding="async">` : ''}<span class="dida-sheen" aria-hidden="true"></span><span class="dida-mini-badge">Today’s adventure</span></div><figcaption><b>${esc(a.title)}</b>${a.steps.length ? `<ol>${a.steps.map(t => `<li>${esc(t)}</li>`).join('')}</ol>` : ''}</figcaption></figure></div>`;
    detail.innerHTML = `<div class="dida-grid sheet-dida">${card.outerHTML}</div><div class="sheet-actions"><button type="button" data-goto-view="dida">Open Dida</button></div>`;
    if (tile) {
      let fxHost = tile.querySelector(':scope > .dida-fx');
      if (!fxHost) { fxHost = document.createElement('div'); fxHost.className = 'dida-fx'; fxHost.setAttribute('aria-hidden', 'true'); tile.prepend(fxHost); }
      window.didaFx?.mount(fxHost, a.colour);
    }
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
  const EDITION_SLOTS = [['Morning edition', 5, 0], ['Afternoon edition', 12, 30], ['Evening edition', 17, 30]];
  function editionLabel(data) {
    const refreshed = /refreshed\s+(\d{1,2}):(\d{2})\s*(am|pm)/i.exec(data.updatedLabel || '');
    let label = data.edition?.label;
    if (!label && refreshed) {
      const h = (+refreshed[1] % 12) + (/pm/i.test(refreshed[3]) ? 12 : 0), m = +refreshed[2];
      label = (EDITION_SLOTS.filter(([, sh, sm]) => h > sh || (h === sh && m >= sm)).pop() || EDITION_SLOTS[2])[0];
    }
    // 29 Nov 2026 (Pete): the edition name only, no time.
    return label || 'Morning edition';
  }
  function refreshGreeting(data) {
    const el = $('#greeting');
    if (el && typeof greetingFor === 'function') el.textContent = greetingFor(appState()?.profile || 'pete');
    const summary = $('#skySummary');
    if (summary && data) summary.textContent = summaryLine(data);
  }
  function footer(data) {
    const edition = document.querySelector('.sky-edition');
    if (edition) edition.textContent = editionLabel(data);
    const el = $('#skyFooter');
    if (!el) return;
    const fact = data.worldFact || {};
    const pic = fact.localImage || '';
    el.innerHTML = `${fact.id ? `<figure class="sky-fact${pic ? ' has-pic' : ''}">${pic ? `<a class="sky-fact-media" href="${esc(fact.sourceUrl)}" target="_blank" rel="noopener noreferrer" tabindex="-1" aria-hidden="true"><img alt="" decoding="async" data-src="${esc(pic)}"></a>` : ''}<figcaption class="sky-fact-copy"><span>Fact of the day</span><a href="${esc(fact.sourceUrl)}" target="_blank" rel="noopener noreferrer">${esc(fact.fact)}</a><small>${esc([fact.place, fact.locationContext || fact.country].filter(Boolean).join(' · '))}${fact.photoCredit ? ` · Photo ${esc(fact.photoCredit)}` : ''}</small></figcaption></figure>` : ''}`;
    // v7.24 (4 Dec 2026): Pete removed the "Refreshed 8:41pm" footer line; the date is in the header.
  }

  /* The fact picture appears only once it has loaded at high resolution; a small
     or failed image leaves the fact text-only rather than showing a poor picture. */
  function loadFactPicture() {
    const img = document.querySelector('.sky-fact-media img[data-src]');
    if (!img) return;
    const probe = new Image();
    probe.onload = () => {
      if (probe.naturalWidth >= 1600 && probe.naturalHeight >= 900) { img.src = probe.src; img.closest('.sky-fact')?.classList.add('pic-ready'); }
      else img.closest('.sky-fact')?.classList.remove('has-pic');
    };
    probe.onerror = () => img.closest('.sky-fact')?.classList.remove('has-pic');
    probe.src = img.dataset.src;
    img.removeAttribute('data-src');
  }

  /* ---------- Layout per profile ---------- */
  function layout() {
    const pete = isPete();
    const sweden = $('#swedenTile');
    const hasSweden = !pete;
    if (sweden) sweden.hidden = !hasSweden;
    // 4 Dec 2026 (v7.20): Sofia's Sweden sits above AI, each a full-width row.
    $('#aiTile')?.classList.add('tile-wide');
    sweden?.classList.add('tile-wide');
    // 4 Dec 2026 (v7.21): AI is the last tile in Sofia's brief; Pete keeps it above TV Picks.
    const ai = $('#aiTile'), anchor = pete ? $('#tvTile') : null;
    const last = $('#didaTile');
    if (ai && pete && anchor && ai.nextElementSibling !== anchor) anchor.before(ai);
    if (ai && !pete && last && last.nextElementSibling !== ai) last.after(ai);
    $('#homeRemindersSection')?.classList.toggle('tile-pair', $('#arsenalTile')?.hidden !== false);
    const jumpArsenal = $('#skyJump [data-goto-view="arsenal"]');
    if (jumpArsenal) jumpArsenal.hidden = !pete;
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
  // v7.23 (4 Dec 2026): Pete removed the burger menu button; navigation is the
  // page itself. The hidden menu stays for internal use (window.skyMenu).
  window.skyMenu = setMenu;
  if (menuButton && nav) {
    menuButton.addEventListener('click', () => setMenu(!document.documentElement.classList.contains('menu-open')));
    nav.addEventListener('click', e => { if (e.target.closest('[data-view-target]')) setTimeout(() => setMenu(false), 0); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && document.documentElement.classList.contains('menu-open')) setMenu(false); });
    // v7.17: close on a click outside the panel; fluid glide highlight between items.
    document.addEventListener('pointerdown', e => {
      if (document.documentElement.classList.contains('menu-open') && !nav.contains(e.target) && !menuButton.contains(e.target)) setMenu(false);
    }, true);
    const glide = document.createElement('span');
    glide.className = 'nav-glide';
    glide.setAttribute('aria-hidden', 'true');
    nav.prepend(glide);
    const glideTo = b => {
      if (!b || b.hidden || !b.offsetHeight) return;
      nav.style.setProperty('--gy', `${b.offsetTop}px`);
      nav.style.setProperty('--gh', `${b.offsetHeight}px`);
      nav.style.setProperty('--gc', getComputedStyle(b).getPropertyValue('--dest').trim() || '#fff');
      nav.classList.add('glide-on');
    };
    nav.addEventListener('pointerover', e => { if (document.documentElement.classList.contains('menu-open')) glideTo(e.target.closest('button')); });
    nav.addEventListener('focusin', e => { if (document.documentElement.classList.contains('menu-open') && e.target.matches(':focus-visible')) glideTo(e.target.closest('button')); });
    nav.addEventListener('pointermove', e => {
      if (!document.documentElement.classList.contains('menu-open')) return;
      const r = glide.getBoundingClientRect();
      nav.style.setProperty('--mx', `${e.clientX - r.left}px`);
      nav.style.setProperty('--my', `${e.clientY - r.top}px`);
    });
    nav.addEventListener('pointerleave', () => nav.classList.remove('glide-on'));
    nav.addEventListener('focusout', e => { if (!nav.contains(e.relatedTarget)) nav.classList.remove('glide-on'); });
    // The scroll "tuck" of the menu button is gone with the button (v7.23).
  }

  /* ---------- Page navigation: history + back links ---------- */
  const activeView = () => document.querySelector('.brief-view.active')?.dataset.view || 'home';
  // Each in-app entry carries its position (idx). homeIdx is the latest Home
  // entry, so "← Today's brief" goes back to it instead of adding a new entry
  // (the phone's Back gesture then leaves the brief rather than reopening a page).
  const startIdx = Number.isInteger(history.state?.idx) ? history.state.idx : 0;
  let homeIdx = activeView() === 'home' ? startIdx : -1;
  function recordView() {
    const v = activeView();
    if ((history.state?.view || 'home') === v) return;
    const url = location.pathname + location.search + (v === 'home' ? '' : `#${v}`);
    const idx = (Number.isInteger(history.state?.idx) ? history.state.idx : 0) + 1;
    history.pushState({ view: v, idx }, '', url);
    if (v === 'home') homeIdx = idx;
  }
  history.replaceState({ view: activeView(), idx: startIdx }, '', location.href);
  document.addEventListener('click', e => {
    const jump = e.target.closest('#skyJump [data-goto-view]');
    if (jump) window.showBriefView?.(jump.dataset.gotoView);
    if (e.target.closest('[data-view-target],[data-goto-view],[data-open-calendar]')) setTimeout(recordView, 0);
  });
  addEventListener('popstate', e => {
    if (sheet?.open) sheet.close();
    setMenu(false);
    if ((e.state?.view || 'home') === 'home' && Number.isInteger(e.state?.idx)) homeIdx = e.state.idx;
    window.showBriefView?.(e.state?.view || 'home');
  });
  document.querySelectorAll('.brief-view:not(#view-home)').forEach(view => {
    if (view.querySelector('.sky-back') || view.id === 'view-inbox') return;
    view.insertAdjacentHTML('afterbegin', '<button type="button" class="sky-back" data-sky-home>← Today’s brief</button>');
  });
  document.addEventListener('click', e => {
    if (!e.target.closest('[data-sky-home]')) return;
    const idx = Number.isInteger(history.state?.idx) ? history.state.idx : 0;
    if (homeIdx >= 0 && idx > homeIdx) { history.go(homeIdx - idx); return; } // popstate shows Home
    window.showBriefView?.('home');
    setTimeout(recordView, 0);
  });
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
    // 9 Dec 2026: the same lists as the News and AI pages (window.briefLists, js/tabs-dida.js).
    const lists = window.briefLists;
    newsTile('local', lists ? lists.local(data) : (window.briefLocalOrder || ((x, n) => newest(x).slice(0, n)))(withinWeek(data.sections?.['Local news']), 12), 6, 'No local stories from the last seven days.', 'news', 'Open News');
    newsTile('ai', lists ? lists.ai(data) : claudeFirst(withinWeek(data.sections?.AI)).slice(0, 10), 4, 'No AI stories from the last seven days.', 'ai', 'Open AI');
    newsTile('sweden', lists ? lists.sweden(data) : newest(withinWeek(data.sections?.Sweden)).slice(0, 10), 4, 'No Sweden stories from the last seven days.', 'news', 'Open News');
    didaTile();
    footer(data);
    loadFactPicture();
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
  document.addEventListener('brief-reminders-updated', () => { if (appState()?.data) { comingFace(); layout(); renderDay(appState().data, true); } });
  if (appState()?.data) render(appState().data);
  setInterval(() => { if (appState()?.data && !document.hidden) { applySky(appState().data.weather); renderDay(appState().data, true); refreshGreeting(appState().data); } }, 5 * 60000);
  // Morning, afternoon and evening editions: a page left open picks up a newer
  // edition by itself (checked every 15 minutes and when the tab is shown again).
  async function checkForNewEdition() {
    const st = appState();
    if (!st?.data || document.hidden || sheet?.open) return;
    try {
      const res = await fetch(`data/${st.profile}.json?cb=${Date.now()}`, { cache: 'no-store' });
      if (!res.ok) return;
      const fresh = await res.json();
      if (fresh.updatedLabel && fresh.updatedLabel !== st.data.updatedLabel && typeof window.loadProfile === 'function') window.loadProfile(st.profile);
    } catch (_) { /* offline: keep the current edition */ }
  }
  setInterval(checkForNewEdition, 15 * 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { checkForNewEdition(); if (appState()?.data) refreshGreeting(appState().data); } });
})();
