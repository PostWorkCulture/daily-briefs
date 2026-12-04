/* Dida tile motion (v7.20, 4 Dec 2026).
   A canvas layer behind the Dida card, built like the Weather rain
   (js/sky-weather-fx.js): iridescent soap bubbles rise and wobble, catch a
   thin-film rainbow rim and a specular highlight, and pop into a ring and a
   spray of droplets; four-point glints twinkle and soft bokeh glows drift in the
   activity colour. Bubbles drift away from the pointer and pop when tapped.
   The picture tilts in 3D towards the pointer with a moving sheen.
   DPR-aware; pauses off-screen and in hidden tabs; never starts under
   prefers-reduced-motion. */
(() => {
  const DPR_CAP = 2;
  const TAU = Math.PI * 2;
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rand = (a, b) => a + Math.random() * (b - a);

  function hueOf(colour = '') {
    const m = colour.match(/\d+(\.\d+)?/g);
    let r, g, b;
    if (m && m.length >= 3) [r, g, b] = m.slice(0, 3).map(Number);
    else if (/^#([0-9a-f]{6})$/i.test(colour)) [r, g, b] = [1, 3, 5].map(i => parseInt(colour.slice(i, i + 2), 16));
    else return 40;
    r /= 255; g /= 255; b /= 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
    if (!d) return 40;
    const h = max === r ? ((g - b) / d) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return (h * 60 + 360) % 360;
  }

  class Fx {
    constructor(host, colour) {
      this.host = host;
      this.hue = hueOf(colour);
      this.canvas = document.createElement('canvas');
      this.canvas.className = 'dida-fx-canvas';
      this.canvas.setAttribute('aria-hidden', 'true');
      host.replaceChildren(this.canvas);
      this.ctx = this.canvas.getContext('2d');
      this.conic = typeof this.ctx.createConicGradient === 'function';
      this.visible = true; this.running = false; this.last = 0;
      this.pointer = null; this.pops = []; this.drops = [];
      this.zone = host.closest('.tile') || host.parentElement;
      this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(host);
      if ('IntersectionObserver' in window) {
        this.io = new IntersectionObserver(e => { this.visible = e[0].isIntersecting; this.kick(); });
        this.io.observe(host);
      }
      this.onVis = () => this.kick();
      document.addEventListener('visibilitychange', this.onVis);
      this.onMove = e => this.move(e);
      this.onLeave = () => { this.pointer = null; this.tilt(0, 0); };
      this.onDown = e => this.tap(e);
      this.zone?.addEventListener('pointermove', this.onMove);
      this.zone?.addEventListener('pointerleave', this.onLeave);
      this.zone?.addEventListener('pointerdown', this.onDown);
      this.resize();
      this.kick();
    }
    destroy() {
      this.running = false;
      this.ro.disconnect(); this.io?.disconnect();
      document.removeEventListener('visibilitychange', this.onVis);
      this.zone?.removeEventListener('pointermove', this.onMove);
      this.zone?.removeEventListener('pointerleave', this.onLeave);
      this.zone?.removeEventListener('pointerdown', this.onDown);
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
    seed() {
      const { w, h } = this;
      const area = Math.max(.45, Math.min(1.7, (w * h) / (1000 * 420)));
      this.bubbles = Array.from({ length: Math.round(14 * area) }, () => this.bubble(true));
      this.glints = Array.from({ length: Math.round(22 * area) }, () => this.glint());
      this.bokeh = Array.from({ length: 7 }, (_, i) => ({
        x: rand(0, w), y: rand(0, h), r: rand(.12, .26) * Math.max(w, h * 1.6),
        vx: rand(-8, 8), vy: rand(-6, 6), a: rand(.05, .1), hue: (this.hue + [0, 0, 40, -40, 180, 0, 20][i] + 360) % 360, ph: rand(0, TAU)
      }));
    }
    bubble(initial) {
      const z = rand(.35, 1);
      return {
        z, r: 7 + 26 * z * z, x: rand(.03, .97) * this.w,
        y: initial ? rand(.1, 1.1) * this.h : this.h + rand(20, 80),
        v: 16 + 30 * (1.1 - z), sway: rand(8, 22), wf: rand(.5, 1.2), ph: rand(0, TAU),
        rot: rand(0, TAU), spin: rand(-.5, .5), a: .55 + .45 * z, life: rand(5, 14), age: 0,
        vx: 0, vy: 0
      };
    }
    glint() {
      return { x: rand(0, this.w), y: rand(0, this.h), s: rand(2.5, 7), ph: rand(0, TAU), f: rand(.6, 1.6), drift: rand(4, 10) };
    }
    local(e) {
      const r = this.host.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    }
    move(e) {
      this.pointer = this.local(e);
      const art = this.zone?.querySelector('.dida-mini-art');
      if (!art || reduced()) return;
      const r = art.getBoundingClientRect();
      const nx = (e.clientX - r.left) / r.width - .5, ny = (e.clientY - r.top) / r.height - .5;
      this.tilt(Math.max(-1, Math.min(1, nx * 2)), Math.max(-1, Math.min(1, ny * 2)), (e.clientX - r.left) / r.width);
    }
    tilt(nx, ny, sx = .5) {
      const art = this.zone?.querySelector('.dida-mini-art');
      if (!art) return;
      art.style.setProperty('--rx', `${(-ny * 5).toFixed(2)}deg`);
      art.style.setProperty('--ry', `${(nx * 7).toFixed(2)}deg`);
      art.style.setProperty('--sheen', `${(sx * 100).toFixed(1)}%`);
      art.classList.toggle('is-tilting', !!(nx || ny));
    }
    tap(e) {
      if (reduced()) return;
      const p = this.local(e);
      let best = null, bd = 1e9;
      for (const b of this.bubbles) { const d = Math.hypot(b.x - p.x, b.y - p.y) - b.r; if (d < bd) { bd = d; best = b; } }
      if (best && bd < 60) this.pop(best);
      else for (let i = 0; i < 3; i++) { const b = this.bubble(false); b.x = p.x + rand(-20, 20); b.y = p.y + rand(-10, 10); b.r *= .7; this.bubbles.push(b); }
      if (this.bubbles.length > 40) this.bubbles.splice(0, this.bubbles.length - 40);
    }
    pop(b) {
      this.pops.push({ x: b.x, y: b.y, r: b.r, t: 0, hue: (this.hue + b.rot * 57) % 360 });
      const n = 8 + Math.round(b.r / 4);
      for (let i = 0; i < n; i++) {
        const a = (i / n) * TAU + rand(-.2, .2), sp = rand(60, 150) * (.6 + b.r / 40);
        this.drops.push({ x: b.x + Math.cos(a) * b.r, y: b.y + Math.sin(a) * b.r, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 30, r: rand(.8, 2), a: .8 });
      }
      Object.assign(b, this.bubble(false));
    }
    kick() {
      const go = this.visible && !document.hidden && !reduced() && this.host.isConnected;
      if (go && !this.running) { this.running = true; this.last = performance.now(); requestAnimationFrame(t => this.frame(t)); }
      if (!go) this.running = false;
    }
    frame(t) {
      if (!this.running) return;
      if (!(this.visible && !document.hidden && !reduced() && this.host.isConnected)) { this.running = false; return; }
      const dt = Math.max(0, Math.min(.05, (t - this.last) / 1000));
      this.last = t;
      const { ctx, w, h } = this;
      ctx.clearRect(0, 0, w, h);
      this.drawBokeh(dt, t);
      this.drawGlints(dt, t);
      this.drawBubbles(dt, t);
      this.drawPops(dt);
      requestAnimationFrame(n => this.frame(n));
    }
    drawBokeh(dt, t) {
      const { ctx, w, h } = this;
      ctx.globalCompositeOperation = 'lighter';
      for (const o of this.bokeh) {
        o.x += o.vx * dt; o.y += o.vy * dt;
        if (o.x < -o.r) o.x = w + o.r; if (o.x > w + o.r) o.x = -o.r;
        if (o.y < -o.r) o.y = h + o.r; if (o.y > h + o.r) o.y = -o.r;
        const a = o.a * (.7 + .3 * Math.sin(t / 3200 + o.ph));
        const g = ctx.createRadialGradient(o.x, o.y, 0, o.x, o.y, o.r);
        g.addColorStop(0, `hsla(${o.hue},90%,70%,${a})`); g.addColorStop(.55, `hsla(${o.hue},90%,65%,${a * .35})`); g.addColorStop(1, `hsla(${o.hue},90%,60%,0)`);
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(o.x, o.y, o.r, 0, TAU); ctx.fill();
      }
      ctx.globalCompositeOperation = 'source-over';
    }
    drawGlints(dt, t) {
      const { ctx, h } = this;
      ctx.globalCompositeOperation = 'lighter';
      for (const s of this.glints) {
        s.y -= s.drift * dt;
        if (s.y < -10) { Object.assign(s, this.glint()); s.y = h + 10; }
        const k = Math.pow(Math.max(0, Math.sin(t / 1000 * s.f + s.ph)), 6);
        if (k < .02) continue;
        const L = s.s * (.4 + k), a = .85 * k;
        const g = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, L * 1.6);
        g.addColorStop(0, `hsla(${this.hue},100%,92%,${a * .55})`); g.addColorStop(1, `hsla(${this.hue},100%,80%,0)`);
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(s.x, s.y, L * 1.6, 0, TAU); ctx.fill();
        ctx.fillStyle = `rgba(255,255,255,${a})`;
        ctx.beginPath();
        ctx.moveTo(s.x, s.y - L); ctx.quadraticCurveTo(s.x, s.y, s.x + L, s.y);
        ctx.quadraticCurveTo(s.x, s.y, s.x, s.y + L); ctx.quadraticCurveTo(s.x, s.y, s.x - L, s.y);
        ctx.quadraticCurveTo(s.x, s.y, s.x, s.y - L); ctx.fill();
      }
      ctx.globalCompositeOperation = 'source-over';
    }
    drawBubbles(dt, t) {
      const { ctx, pointer } = this;
      const sec = t / 1000;
      this.bubbles.sort((a, b) => a.z - b.z);
      for (const b of this.bubbles) {
        b.age += dt;
        b.y -= b.v * dt;
        b.rot += b.spin * dt;
        let px = Math.sin(sec * b.wf + b.ph) * b.sway * dt;
        if (pointer) {
          const dx = b.x - pointer.x, dy = b.y - pointer.y, d = Math.hypot(dx, dy), R = 110 + b.r;
          if (d < R && d > .1) { const f = (1 - d / R) * 260 * dt; b.vx += (dx / d) * f; b.vy += (dy / d) * f; }
        }
        b.vx *= Math.pow(.18, dt); b.vy *= Math.pow(.18, dt);
        b.x += px + b.vx * dt; b.y += b.vy * dt;
        if (b.y < -b.r * 2 || b.x < -60 || b.x > this.w + 60) { Object.assign(b, this.bubble(false)); continue; }
        if (b.age > b.life && b.y < this.h * .85) { this.pop(b); continue; }
        this.drawBubble(b, sec);
      }
    }
    drawBubble(b, sec) {
      const { ctx } = this;
      const r = b.r, fade = Math.min(1, b.age / .8) * b.a;
      const sq = Math.sin(sec * 2.2 * b.wf + b.ph) * .045;
      ctx.save();
      ctx.translate(b.x, b.y);
      ctx.scale(1 + sq, 1 - sq);
      ctx.globalAlpha = fade;
      // Body: almost clear, a whisper of tint towards the edge.
      const body = ctx.createRadialGradient(-r * .2, -r * .25, r * .1, 0, 0, r);
      body.addColorStop(0, 'rgba(255,255,255,.02)');
      body.addColorStop(.72, `hsla(${this.hue},80%,80%,.05)`);
      body.addColorStop(.93, 'rgba(255,255,255,.16)');
      body.addColorStop(1, 'rgba(255,255,255,.02)');
      ctx.fillStyle = body; ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fill();
      // Thin-film rim: a turning rainbow, strongest on the lower-right.
      ctx.globalCompositeOperation = 'lighter';
      let film;
      if (this.conic) {
        film = ctx.createConicGradient(b.rot, 0, 0);
        const hs = [190, 280, 330, 40, 120, 190];
        hs.forEach((hh, i) => film.addColorStop(i / (hs.length - 1), `hsla(${hh},95%,70%,${i % 2 ? .55 : .35})`));
      } else {
        film = ctx.createLinearGradient(-r, -r, r, r);
        film.addColorStop(0, 'hsla(190,95%,70%,.4)'); film.addColorStop(.5, 'hsla(320,95%,70%,.45)'); film.addColorStop(1, 'hsla(50,95%,70%,.4)');
      }
      ctx.strokeStyle = film; ctx.lineWidth = Math.max(1.2, r * .13);
      ctx.beginPath(); ctx.arc(0, 0, r * .93, 0, TAU); ctx.stroke();
      ctx.globalCompositeOperation = 'source-over';
      // Crisp outer edge.
      ctx.strokeStyle = 'rgba(255,255,255,.38)'; ctx.lineWidth = .8;
      ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.stroke();
      // Specular highlight (window reflection) and a softer bounce light.
      const hx = -r * .38, hy = -r * .42;
      const spec = ctx.createRadialGradient(hx, hy, 0, hx, hy, r * .42);
      spec.addColorStop(0, 'rgba(255,255,255,.95)'); spec.addColorStop(.35, 'rgba(255,255,255,.35)'); spec.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = spec; ctx.beginPath(); ctx.ellipse(hx, hy, r * .34, r * .22, -.7, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = Math.max(.8, r * .05); ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(0, 0, r * .78, Math.PI * 1.08, Math.PI * 1.32); ctx.stroke();
      const bx = r * .42, by = r * .48;
      const bounce = ctx.createRadialGradient(bx, by, 0, bx, by, r * .3);
      bounce.addColorStop(0, 'rgba(255,255,255,.35)'); bounce.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = bounce; ctx.beginPath(); ctx.arc(bx, by, r * .3, 0, TAU); ctx.fill();
      ctx.restore();
    }
    drawPops(dt) {
      const { ctx } = this;
      for (let i = this.pops.length - 1; i >= 0; i--) {
        const p = this.pops[i];
        p.t += dt;
        const k = p.t / .35;
        if (k >= 1) { this.pops.splice(i, 1); continue; }
        ctx.strokeStyle = `hsla(${p.hue},90%,85%,${.7 * (1 - k)})`;
        ctx.lineWidth = 1.4 * (1 - k) + .3;
        ctx.setLineDash([3, 5]);
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r * (1 + k * .7), 0, TAU); ctx.stroke();
        ctx.setLineDash([]);
      }
      for (let i = this.drops.length - 1; i >= 0; i--) {
        const d = this.drops[i];
        d.vy += 260 * dt; d.vx *= Math.pow(.3, dt);
        d.x += d.vx * dt; d.y += d.vy * dt; d.a -= dt * 1.4;
        if (d.a <= 0) { this.drops.splice(i, 1); continue; }
        const g = ctx.createRadialGradient(d.x, d.y, 0, d.x, d.y, d.r * 2);
        g.addColorStop(0, `rgba(255,255,255,${d.a})`); g.addColorStop(1, 'rgba(220,240,255,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(d.x, d.y, d.r * 2, 0, TAU); ctx.fill();
      }
    }
  }

  let fx = null;
  window.didaFx = {
    mount(host, colour) {
      if (!host) return;
      if (fx && fx.host === host) return;
      fx?.destroy();
      fx = new Fx(host, colour);
    },
    hueOf
  };
})();
