// Cookie banner: asks once, remembers the answer, tells Google Consent Mode.
// Defaults (everything denied) are set inline in <head> before Tag Manager loads.
(function () {
  var KEY = 'zibrick.consent';
  var bar = document.querySelector('.consent');
  function saved() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function choose(value) {
    try { localStorage.setItem(KEY, value); } catch (e) {}
    gtag('consent', 'update', { analytics_storage: value });
    bar.hidden = true;
  }
  document.querySelectorAll('[data-consent]').forEach(function (b) {
    b.addEventListener('click', function () { choose(b.dataset.consent); });
  });
  document.querySelectorAll('[data-consent-open]').forEach(function (b) {
    b.addEventListener('click', function () { bar.hidden = false; });
  });
  if (!saved()) bar.hidden = false;
})();
