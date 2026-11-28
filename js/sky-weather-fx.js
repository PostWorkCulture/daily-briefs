/* Weather tile motion (v7.2, 28 Nov 2026).
   A canvas particle layer behind the Weather tile face, chosen from the written
   Met Office condition (never from rain probability):
   rain/drizzle/showers/thunder, snow/sleet, fog/mist, cloud/overcast, sun/partly.
   Drops fall at the same angle as the weather icon's drops. Pauses off-screen and
   in hidden tabs; never starts under prefers-reduced-motion. */
(() => {
  const DPR_CAP = 2;
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rand = (a, b) => a + Math.random() * (b - a);
  const ANGLE = -0.2; // radians from vertical; drops drift left as they fall, like the icon

  function profile(condition = '') {
    const t = condition.toLowerCase();
    if (/thunder/.test(t)) return { kind: 'rain', drops: 300, speed: 1.15, storm: true };
    if (/heavy (rain|shower)/.test(t)) return { kind: 'rain', drops: 280, speed: 1.15 };
    if (/drizzle/.test(t)) return { kind: 'rain', drops: 120, speed: .7, fine: true };
    if (/light (rain|shower)/.test(t)) return { kind: 'rain', drops: 130, speed: .9 };
    if (/rain|shower/.test(t)) return { kind: 'rain', drops: 200, speed: 1 };
    if (/snow|sleet/.test(t)) return { kind: 'snow', flakes: /heavy/.test(t) ? 150 : /light/.test(t) ? 60 : 100 };
    if (/fog|mist/.test(t)) return { kind: 'fog' };
    if (/sunny interval|partly|light cloud/.test(t)) return { kind: 'sun', clouds: true };
    if (/sunny|clear/.test(t)) return { kind: 'sun' };
    return { kind: 'cloud' };
  }

  class Fx {
    constructor(host) {
      this.host = host;
      this.canvas = document.createElement('canvas');
      this.canvas.className = 'wx-canvas';
      this.canvas.setAttribute('aria-hidden', 'true');
      host.replaceChildren(this.canvas);
      this.ctx = this.canvas.getContext('2d');
      this.visible = true;
      this.running = false;
      this.last = 0;
      this.flash = 0;
      this.p = { kind: 'cloud' };
      new ResizeObserver(() => this.resize()).observe(host);
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(entries => { this.visible = entries[0].isIntersecting; this.kick(); }).observe(host);
      }
      document.addEventListener('visibilitychange', () => this.kick());
      matchMedia('(prefers-reduced-motion: reduce)').addEventListener?.('change', () => { this.clear(); this.kick(); });
      this.resize();
    }
    resize() {
      const r = this.host.getBoundingClientRect();
      const dpr = Math.min(DPR_CAP, devicePixelRatio || 1);
      this.w = Math.max(1, r.width); this.h = Math.max(1, r.height);
      this.canvas.width = Math.round(this.w * dpr); this.canvas.height = Math.round(this.h * dpr);
      this.canvas.style.width = `${this.w}px`; this.canvas.style.height = `${this.h}px`;
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      this.seed();
    }
    set(condition) {
      const next = profile(condition);
      if (JSON.stringify(next) === JSON.stringify(this.p) && this.items) return;
      this.p = next;
      this.seed();
      this.kick();
    }
    seed() {
      const { w, h, p } = this;
      if (!w || !h) return;
      const area = (w * h) / (600 * 520);
      if (p.kind === 'rain') {
        const n = Math.round(p.drops * Math.max(.5, Math.min(1.6, area)));
        this.items = Array.from({ length: n }, () => this.drop(true));
        this.splashes = [];
        this.beads = Array.from({ length: p.fine ? 4 : 7 }, () => this.bead(true));
      } else if (p.kind === 'snow') {
        const n = Math.round(p.flakes * Math.max(.5, Math.min(1.6, area)));
        this.items = Array.from({ length: n }, () => this.flake(true));
      } else if (p.kind === 'fog') {
        this.items = Array.from({ length: 7 }, (_, i) => ({ x: rand(-.2, 1) * w, y: (i / 7) * h + rand(-20, 20), r: rand(.45, .8) * Math.max(w, h), v: rand(6, 16) * (i % 2 ? 1 : -1), a: rand(.05, .11), ph: rand(0, 6.28) }));
      } else if (p.kind === 'cloud') {
        this.items = Array.from({ length: 5 }, () => ({ x: rand(0, w), y: rand(-.1, .45) * h, r: rand(.25, .5) * w, v: rand(4, 10), a: rand(.05, .09) }));
      } else {
        this.items = Array.from({ length: 26 }, () => ({ x: rand(0, w), y: rand(0, h), r: rand(.6, 1.8), v: rand(4, 12), a: rand(.15, .5), ph: rand(0, 6.28) }));
        this.clouds = p.clouds ? Array.from({ length: 3 }, () => ({ x: rand(0, w), y: rand(.05, .35) * h, r: rand(.22, .4) * w, v: rand(5, 9), a: rand(.06, .1) })) : [];
      }
    }
    drop(initial) {
      const z = rand(.35, 1);
      return { z, x: rand(-.1, 1.25) * this.w, y: initial ? rand(-this.h, this.h) : rand(-.35, -.05) * this.h,
        len: (this.p.fine ? 6 : 12) + 20 * z, v: (520 + 760 * z) * (this.p.speed || 1), wdt: .5 + 1.1 * z, a: .12 + .5 * z,
        stop: this.h * rand(.82, 1.02) };
    }
    bead(initial) {
      return { x: rand(.04, .96) * this.w, y: initial ? rand(0, this.h) : rand(-.1, .2) * this.h, r: rand(1.6, 3.4), v: 0, wait: rand(.3, 3), trail: [] };
    }
    flake(initial) {
      const z = rand(.3, 1);
      return { z, x: rand(0, this.w), y: initial ? rand(0, this.h) : -10, r: .8 + 2.6 * z, v: 18 + 46 * z, sway: rand(.4, 1.4), ph: rand(0, 6.28), a: .35 + .55 * z };
    }
    kick() {
      const go = this.visible && !document.hidden && !reduced();
      if (go && !this.running) { this.running = true; this.last = performance.now(); requestAnimationFrame(t => this.frame(t)); }
      if (!go) this.running = false;
    }
    clear() { this.ctx.clearRect(0, 0, this.w, this.h); }
    frame(t) {
      if (!this.running) return;
      if (!(this.visible && !document.hidden && !reduced())) { this.running = false; return; }
      const dt = Math.max(0, Math.min(.05, (t - this.last) / 1000));
      this.last = t;
      this.clear();
      const k = this.p.kind;
      if (k === 'rain') this.rain(dt, t);
      else if (k === 'snow') this.snow(dt, t);
      else if (k === 'fog') this.fog(dt, t);
      else if (k === 'cloud') this.cloud(dt, this.items);
      else this.sun(dt, t);
      requestAnimationFrame(n => this.frame(n));
    }
    rain(dt, t) {
      const { ctx, w, h } = this;
      const sx = Math.sin(ANGLE), cy = Math.cos(ANGLE);
      if (this.p.storm) {
        if (this.flash <= 0 && Math.random() < dt / 7) this.flash = 1;
        if (this.flash > 0) {
          ctx.fillStyle = `rgba(210,225,255,${.13 * this.flash * (Math.sin(t / 30) * .3 + .7)})`;
          ctx.fillRect(0, 0, w, h);
          this.flash -= dt * 2.2;
        }
      }
      ctx.lineCap = 'round';
      for (const d of this.items) {
        d.x += sx * d.v * dt; d.y += cy * d.v * dt;
        const x2 = d.x - sx * d.len, y2 = d.y - cy * d.len;
        const g = ctx.createLinearGradient(x2, y2, d.x, d.y);
        g.addColorStop(0, 'rgba(200,225,255,0)');
        g.addColorStop(1, `rgba(215,235,255,${d.a})`);
        ctx.strokeStyle = g; ctx.lineWidth = d.wdt;
        ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(d.x, d.y); ctx.stroke();
        if (d.y >= d.stop) {
          if (d.z > .6 && this.splashes.length < 60) this.splashes.push({ x: d.x, y: d.y, r: 0, a: .45 * d.z, z: d.z });
          Object.assign(d, this.drop(false));
        } else if (d.x < -40) d.x += w + 80;
      }
      for (let i = this.splashes.length - 1; i >= 0; i--) {
        const s = this.splashes[i];
        s.r += 34 * dt * (s.z + .4); s.a -= dt * 1.6;
        if (s.a <= 0) { this.splashes.splice(i, 1); continue; }
        ctx.strokeStyle = `rgba(220,238,255,${s.a})`; ctx.lineWidth = .8;
        ctx.beginPath(); ctx.ellipse(s.x, s.y, s.r * 1.6, s.r * .45, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = `rgba(230,242,255,${s.a})`;
        ctx.beginPath(); ctx.arc(s.x - s.r * 1.1, s.y - s.r * 1.4, .9, 0, 6.28); ctx.arc(s.x + s.r * 1.2, s.y - s.r * 1.1, .8, 0, 6.28); ctx.fill();
      }
      for (const b of this.beads) {
        if (b.wait > 0) b.wait -= dt;
        else { b.v = Math.min(70, b.v + 140 * dt); b.y += b.v * dt; b.x += Math.sin(b.y / 23) * .15; if (Math.random() < dt * .8) { b.wait = rand(.2, 1.4); b.v = 0; } }
        b.trail.push([b.x, b.y]); if (b.trail.length > 26) b.trail.shift();
        if (b.trail.length > 2) {
          ctx.strokeStyle = 'rgba(220,235,255,.09)'; ctx.lineWidth = b.r * .9;
          ctx.beginPath(); ctx.moveTo(b.trail[0][0], b.trail[0][1]); for (const [x, y] of b.trail) ctx.lineTo(x, y); ctx.stroke();
        }
        const g = ctx.createRadialGradient(b.x - b.r * .35, b.y - b.r * .4, b.r * .1, b.x, b.y, b.r);
        g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(.45, 'rgba(210,230,255,.22)'); g.addColorStop(1, 'rgba(160,190,230,.05)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, 6.28); ctx.fill();
        if (b.y > h + 10) Object.assign(b, this.bead(false));
      }
    }
    snow(dt, t) {
      const { ctx, w, h } = this;
      for (const f of this.items) {
        f.y += f.v * dt; f.x += Math.sin(t / 1000 * f.sway + f.ph) * 14 * dt * f.z - 6 * dt;
        if (f.y > h + 6) Object.assign(f, this.flake(false));
        if (f.x < -6) f.x += w + 12;
        const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r);
        g.addColorStop(0, `rgba(255,255,255,${f.a})`); g.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.28); ctx.fill();
      }
    }
    blobs(list, dt, t, breathe) {
      const { ctx, w } = this;
      for (const b of list) {
        b.x += b.v * dt;
        if (b.x - b.r > w) b.x = -b.r; if (b.x + b.r < 0) b.x = w + b.r;
        const a = b.a * (breathe ? (.75 + .25 * Math.sin(t / 2600 + (b.ph || 0))) : 1);
        const g = ctx.createRadialGradient(b.x, b.y, 0, b.x, b.y, b.r);
        g.addColorStop(0, `rgba(235,240,248,${a})`); g.addColorStop(.6, `rgba(235,240,248,${a * .45})`); g.addColorStop(1, 'rgba(235,240,248,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(b.x, b.y, b.r, b.r * .42, 0, 0, 6.28); ctx.fill();
      }
    }
    fog(dt, t) { this.blobs(this.items, dt, t, true); }
    cloud(dt, list) { this.blobs(list, dt, 0, false); }
    sun(dt, t) {
      const { ctx, w, h } = this;
      const cx = w * .86, cy = h * .1, R = Math.hypot(w, h);
      const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, R * .55);
      glow.addColorStop(0, 'rgba(255,222,140,.34)'); glow.addColorStop(.35, 'rgba(255,205,120,.12)'); glow.addColorStop(1, 'rgba(255,200,120,0)');
      ctx.fillStyle = glow; ctx.fillRect(0, 0, w, h);
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(t / 26000);
      for (let i = 0; i < 9; i++) {
        ctx.rotate((Math.PI * 2) / 9);
        const g = ctx.createLinearGradient(0, 0, R, 0);
        g.addColorStop(0, 'rgba(255,230,170,.07)'); g.addColorStop(1, 'rgba(255,230,170,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(R, -R * .045); ctx.lineTo(R, R * .045); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
      for (const m of this.items) {
        m.y -= m.v * dt * .5; m.x += Math.sin(t / 1800 + m.ph) * 6 * dt;
        if (m.y < -4) { m.y = h + 4; m.x = rand(0, w); }
        ctx.fillStyle = `rgba(255,236,190,${m.a * (.6 + .4 * Math.sin(t / 700 + m.ph))})`;
        ctx.beginPath(); ctx.arc(m.x, m.y, m.r, 0, 6.28); ctx.fill();
      }
      if (this.clouds?.length) this.cloud(dt, this.clouds);
    }
  }

  let fx = null;
  window.skyWeatherFx = {
    set(host, condition) {
      if (!host) return;
      if (!fx || fx.host !== host) fx = new Fx(host);
      fx.set(condition || '');
    },
    profile
  };
})();
