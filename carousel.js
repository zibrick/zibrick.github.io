// Screenshot carousel on the home page: native horizontal scroll with snap (swipe works by
// itself), plus arrows, dots and autoplay that stops once the visitor touches it.
// While the first screenshot loads, the logo builds itself in its place (.car-splash).
(function () {
  var root = document.querySelector('.carousel');
  if (!root) return;
  var track = root.querySelector('.carousel-track');
  var slides = track.querySelectorAll('.slide');
  var dots = root.querySelectorAll('.dot');
  var current = 0;
  var timer = null;
  var touched = false;
  var reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  dots.forEach(function (d, i) {
    var cap = slides[i].querySelector('figcaption');
    if (cap) d.setAttribute('aria-label', cap.textContent);
    d.addEventListener('click', function () { stop(); go(i); });
  });
  function go(i) {
    current = (i + slides.length) % slides.length;
    track.scrollTo({ left: current * track.clientWidth, behavior: reduced ? 'auto' : 'smooth' });
  }
  function mark() {
    current = Math.round(track.scrollLeft / track.clientWidth);
    dots.forEach(function (d, i) { d.setAttribute('aria-current', i === current ? 'true' : 'false'); });
  }
  track.addEventListener('scroll', function () { window.requestAnimationFrame(mark); }, { passive: true });
  root.querySelector('.prev').addEventListener('click', function () { stop(); go(current - 1); });
  root.querySelector('.next').addEventListener('click', function () { stop(); go(current + 1); });
  track.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { stop(); go(current - 1); e.preventDefault(); }
    if (e.key === 'ArrowRight') { stop(); go(current + 1); e.preventDefault(); }
  });
  // autoplay until the visitor takes over (a swipe, a click, the keyboard)
  function stop() { touched = true; clearInterval(timer); timer = null; }
  ['pointerdown', 'wheel', 'focusin'].forEach(function (ev) { root.addEventListener(ev, stop, { passive: true }); });
  // the preloader (the logo building itself) stays until its animation is over and the first
  // screenshot has loaded; then the screenshots appear and autoplay starts
  var t0 = Date.now();
  var first = slides[0].querySelector('img');
  function ready() {
    if (root.classList.contains('ready')) return;
    setTimeout(function () {
      root.classList.add('ready');
      if (!reduced && !touched) timer = setInterval(function () { if (!document.hidden) go(current + 1); }, 5000);
    }, reduced ? 0 : Math.max(0, 1750 - (Date.now() - t0)));
  }
  if (first.complete) ready();
  else { first.addEventListener('load', ready); first.addEventListener('error', ready); }
  setTimeout(ready, 5000); // a slow network: show what there is
  mark();
})();
