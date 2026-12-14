// Home page first screen: a few robots drive around the field behind the logo, like on the
// simulator field of the app (robot colours 1–4 of webnxt/src/stores/fleet.js). Tank driving:
// straight runs, turns on the spot, pauses; a bump backs off and turns away. They keep out of the
// logo. The pointer (mouse or finger) calls the nearest robot. Paused when the first screen is
// off view or the tab is hidden; still with prefers-reduced-motion.
(function () {
  var intro = document.querySelector('.intro');
  if (!intro || !window.HTMLCanvasElement) return;
  var cv = document.createElement('canvas');
  cv.className = 'intro-bots';
  cv.setAttribute('aria-hidden', 'true');
  intro.insertBefore(cv, intro.firstChild);
  var ctx = cv.getContext('2d');
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#c6ff3d';
  var COLORS = [accent, '#29b6f6', '#ff4fd8', '#ffb300'];
  var L = 30, W = 24; // body, px
  var R = 19; // collision radius
  var SPEED = 46, TURN = 2.2; // px/s, rad/s
  var W2 = 0, H2 = 0, dpr = 1, keep = null, bots = [], pointer = null, caller = null;
  var running = false, visible = true, last = 0;

  function rnd(a, b) { return a + Math.random() * (b - a); }

  // the logo and its name: a circle the robots keep out of
  function measureKeep() {
    var box = intro.getBoundingClientRect();
    var mark = intro.querySelector('.intro-mark').getBoundingClientRect();
    var name = intro.querySelector('.intro-name').getBoundingClientRect();
    var top = mark.top - box.top, bottom = name.bottom - box.top;
    keep = { x: mark.left - box.left + mark.width / 2, y: (top + bottom) / 2, r: Math.max(mark.width, name.width) / 2 + 10 };
    keep.r = Math.max(keep.r, (bottom - top) / 2 + 10);
  }

  function resize() {
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W2 = intro.clientWidth; H2 = intro.clientHeight;
    cv.width = W2 * dpr; cv.height = H2 * dpr;
    measureKeep();
    var n = W2 < 700 ? 2 : 4;
    while (bots.length > n) bots.pop();
    while (bots.length < n) bots.push(spawn(bots.length));
    bots.forEach(function (b) { if (blocked(b.x, b.y, b)) place(b); });
    draw();
  }

  function blocked(x, y, self) {
    if (x < R || y < R || x > W2 - R || y > H2 - R) return true;
    if (Math.hypot(x - keep.x, y - keep.y) < keep.r + R) return true;
    for (var i = 0; i < bots.length; i++) {
      var o = bots[i];
      if (o !== self && Math.hypot(x - o.x, y - o.y) < 2 * R) return o;
    }
    return false;
  }

  function place(b) {
    for (var k = 0; k < 200; k++) {
      b.x = rnd(R, W2 - R); b.y = rnd(R, H2 - R);
      if (!blocked(b.x, b.y, b)) break;
    }
    b.trail = [];
  }

  function spawn(i) {
    var b = { color: COLORS[i], a: rnd(0, 2 * Math.PI), mode: 'wait', t: rnd(0.2, 1.5), v: 0, w: 0, trail: [] };
    place(b);
    return b;
  }

  // what to do next
  function choose(b) {
    var r = Math.random();
    if (r < 0.55) { b.mode = 'drive'; b.v = SPEED * rnd(0.7, 1.2); b.w = 0; b.t = rnd(1, 3.5); }
    else if (r < 0.85) { b.mode = 'turn'; b.v = 0; b.w = TURN * (Math.random() < 0.5 ? -1 : 1); b.t = rnd(0.3, 1.2); }
    else if (r < 0.95) { b.mode = 'drive'; b.v = SPEED * 0.8; b.w = rnd(-0.8, 0.8); b.t = rnd(1.5, 3); } // an arc
    else { b.mode = 'wait'; b.v = 0; b.w = 0; b.t = rnd(0.5, 1.5); }
  }

  function bump(b) {
    // like the simulator: stopped by the obstacle, back off, turn away
    b.mode = 'back'; b.v = -SPEED * 0.6; b.w = 0; b.t = 0.35;
    b.next = { w: TURN * (Math.random() < 0.5 ? -1 : 1), t: rnd(0.6, 1.4) };
  }

  function follow(b, dt) {
    var dx = pointer.x - b.x, dy = pointer.y - b.y;
    var d = Math.hypot(dx, dy);
    if (d < 36) { b.v = 0; b.w = 0; if (pointer.touch) pointer = null; return; } // a tap: arrived
    var diff = Math.atan2(dy, dx) - b.a;
    diff = Math.atan2(Math.sin(diff), Math.cos(diff));
    // turn on the spot first, then drive with small corrections
    if (Math.abs(diff) > 0.5) { b.v = 0; b.w = TURN * 1.3 * Math.sign(diff); }
    else { b.v = SPEED * 1.6; b.w = diff * 3; }
  }

  function tick(dt) {
    var near = null, best = Infinity;
    if (pointer && Math.hypot(pointer.x - keep.x, pointer.y - keep.y) < keep.r + R) pointer = null; // over the logo: no one can get there
    if (pointer) bots.forEach(function (b) { var d = Math.hypot(pointer.x - b.x, pointer.y - b.y); if (d < best) { best = d; near = b; } });
    if (near !== caller) { if (caller) { caller.mode = 'wait'; caller.t = 0.6; caller.v = caller.w = 0; } caller = near; }

    bots.forEach(function (b) {
      if (b === caller && b.mode !== 'back') follow(b, dt);
      else {
        b.t -= dt;
        if (b.t <= 0) {
          if (b.mode === 'back') { b.mode = 'turn'; b.v = 0; b.w = b.next.w; b.t = b.next.t; }
          else choose(b);
        }
      }
      b.a += b.w * dt;
      var nx = b.x + Math.cos(b.a) * b.v * dt, ny = b.y + Math.sin(b.a) * b.v * dt;
      var hit = b.v !== 0 && blocked(nx, ny, b);
      if (hit) {
        if (b.mode !== 'back') bump(b);
        if (hit !== true && hit.mode !== 'back' && hit !== caller) bump(hit);
      } else { b.x = nx; b.y = ny; }
      var p = b.trail[b.trail.length - 1];
      if (!p || Math.hypot(p.x - b.x, p.y - b.y) > 5) {
        b.trail.push({ x: b.x, y: b.y, a: b.a });
        if (b.trail.length > 70) b.trail.shift();
      }
    });
  }

  function drawBot(b) {
    ctx.save();
    ctx.translate(b.x, b.y);
    ctx.rotate(b.a);
    ctx.strokeStyle = b.color;
    ctx.lineWidth = 1.5;
    ctx.fillStyle = 'rgba(7,7,12,0.85)';
    // wheels
    [-1, 1].forEach(function (s) {
      ctx.beginPath(); ctx.rect(-8, s * (W / 2 + 1) - (s > 0 ? 0 : 5), 16, 5); ctx.fill(); ctx.stroke();
    });
    // body, the front with a sensor
    ctx.beginPath();
    ctx.moveTo(-L / 2, -W / 2); ctx.lineTo(L / 2 - 6, -W / 2); ctx.lineTo(L / 2, -W / 2 + 6);
    ctx.lineTo(L / 2, W / 2 - 6); ctx.lineTo(L / 2 - 6, W / 2); ctx.lineTo(-L / 2, W / 2); ctx.closePath();
    ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(L / 2 - 5, -4); ctx.lineTo(L / 2 - 5, 4); ctx.stroke();
    ctx.restore();
  }

  function draw() {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W2, H2);
    ctx.globalAlpha = 1;
    bots.forEach(function (b) {
      // wheel tracks, fading
      var n = b.trail.length;
      ctx.strokeStyle = b.color;
      ctx.lineWidth = 1;
      for (var s = -1; s <= 1; s += 2) {
        for (var i = 1; i < n; i++) {
          var p = b.trail[i - 1], q = b.trail[i];
          var ox = -Math.sin(q.a) * s * (W / 2 + 3), oy = Math.cos(q.a) * s * (W / 2 + 3);
          var px = -Math.sin(p.a) * s * (W / 2 + 3), py = Math.cos(p.a) * s * (W / 2 + 3);
          ctx.globalAlpha = 0.22 * (i / n);
          ctx.beginPath(); ctx.moveTo(p.x + px, p.y + py); ctx.lineTo(q.x + ox, q.y + oy); ctx.stroke();
        }
      }
      ctx.globalAlpha = 0.6;
      drawBot(b);
    });
    ctx.globalAlpha = 1;
  }

  function frame(now) {
    if (!running) return;
    var dt = Math.min(0.05, (now - last) / 1000 || 0);
    last = now;
    tick(dt);
    draw();
    requestAnimationFrame(frame);
  }

  function setRunning() {
    var go = !still && visible && !document.hidden;
    if (go === running) return;
    running = go;
    if (go) { last = performance.now(); requestAnimationFrame(frame); }
  }

  function setPointer(ev) {
    var box = intro.getBoundingClientRect();
    pointer = { x: ev.clientX - box.left, y: ev.clientY - box.top, touch: ev.pointerType !== 'mouse' };
  }
  intro.addEventListener('pointermove', setPointer);
  intro.addEventListener('pointerdown', setPointer);
  intro.addEventListener('pointerleave', function (ev) { if (ev.pointerType === 'mouse') pointer = null; });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; setRunning(); }).observe(intro);
  }
  document.addEventListener('visibilitychange', setRunning);
  addEventListener('resize', resize);
  addEventListener('load', resize); // fonts move the name
  resize();
  setRunning();
})();
