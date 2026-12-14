// Home page: the big logo of the first screen flies into the header at the first bit of scrolling,
// as one smooth move (not tied to the scroll distance), and comes back at the very top. The page
// itself jumps over the emptied first screen: down to the content, or back up to the top.
// The logo is scaled and moved with a transform (its place in the layout stays, the transform also
// cancels the scrolling while it flies); the header's own logo and name appear when it arrives.
(function () {
  var big = document.querySelector('.intro-mark');
  var small = document.querySelector('.top .logo-mark');
  var head = document.querySelector('.top .logo');
  var name = document.querySelector('.intro-name');
  var down = document.querySelector('.intro-down');
  if (!big || !small || !head || !name || !down) return;
  // a CSS animation with fill-mode beats inline styles: once the fade-in is over, drop it
  [name, down].forEach(function (el) {
    el.addEventListener('animationend', function (ev) {
      if (ev.animationName === 'sp-fade') { el.classList.add('shown'); update(); }
    });
  });
  var start, target;
  var p = 0, goal = 0, from = 0, t0 = 0, raf = 0;
  var TIME = 450; // ms
  var hero = document.getElementById('hero');
  var lastY = scrollY, auto = 0; // auto: until when our own smooth scroll runs
  var smooth = !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);

  function measure() {
    big.style.transform = 'none';
    var r = big.getBoundingClientRect();
    start = { x: r.left + scrollX, y: r.top + scrollY, w: r.width }; // in the page, at scroll 0
    var t = small.getBoundingClientRect(); // the header is sticky: this is where it is on screen
    target = { x: t.left + scrollX, y: t.top, w: t.width };
    update();
  }

  function update() {
    var y = scrollY;
    var e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; // ease in-out
    var s = 1 + (target.w / start.w - 1) * e;
    // where the logo should be on screen, minus where the layout puts it now
    var x = start.x + (target.x - start.x) * e - start.x;
    var top = start.y + (target.y - start.y) * e - (start.y - y);
    // no will-change: Chrome would keep the picture rasterized at the small size it reached
    big.style.transform = p > 0 ? 'translate(' + x + 'px,' + top + 'px) scale(' + s + ')' : '';
    var done = p >= 1;
    big.style.visibility = done ? 'hidden' : '';
    head.style.opacity = done ? '1' : '0';
    var fade = String(1 - Math.min(1, p * 2.5));
    if (name.classList.contains('shown')) name.style.opacity = fade;
    down.style.opacity = down.classList.contains('shown') ? fade : '';
  }

  function step(now) {
    var k = Math.min(1, (now - t0) / TIME);
    p = from + (goal - from) * k;
    update();
    raf = k < 1 ? requestAnimationFrame(step) : 0;
  }

  function fly(g) {
    if (g === goal) return;
    from = p; goal = g; t0 = performance.now();
    if (!raf) raf = requestAnimationFrame(step);
  }

  function jump(top) {
    auto = performance.now() + 900;
    scrollTo({ top: top, behavior: smooth ? 'smooth' : 'instant' });
  }

  function onScroll() {
    var y = scrollY, down = y > lastY;
    lastY = y;
    // where the content starts, under the sticky header
    var content = hero.getBoundingClientRect().top + y - document.querySelector('.top').offsetHeight;
    if (performance.now() > auto) {
      if (down && goal === 0 && y > 2 && y < content - 8) { fly(1); jump(content); }
      else if (!down && goal === 1 && y < content - 8) { fly(0); jump(0); }
    }
    if (y <= 2) fly(0);
    else if (y >= content - 8) fly(1);
    update();
  }

  // a link to a section (the menu, the arrow) scrolls by itself: don't take over that scroll
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href*="#"]');
    if (a && a.pathname === location.pathname) { auto = performance.now() + 1500; fly(scrollY > 2 || a.hash !== '' ? 1 : 0); }
  });

  p = goal = scrollY > 2 ? 1 : 0; // a reload in the middle of the page: already in the header
  measure();
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', measure);
  addEventListener('load', measure); // fonts and images can move the header logo
})();
