// English at /, Russian at /ru/ (separate pages, so search engines index both).
// The language button remembers the choice; on the first visit a Russian-speaking
// browser goes to the Russian version of the page. Crawlers are never redirected.
(function () {
  var KEY = 'lang';
  var here = document.documentElement.lang;
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  if (location.hash === '#ru' || location.hash === '#en') saved = location.hash.slice(1); // old links
  var bot = /bot|crawl|spider|slurp|lighthouse|preview/i.test(navigator.userAgent);
  var want = saved || (/^(ru|be|uk|kk)\b/i.test(navigator.language || '') ? 'ru' : null);
  var alt = document.querySelector('link[rel="alternate"][hreflang="' + want + '"]');
  if (!bot && want && want !== here && alt) {
    try { localStorage.setItem(KEY, want); } catch (e) {}
    var u = new URL(alt.href); // same site: stay on this host (local preview, staging)
    location.replace(u.pathname + u.search + location.hash);
    return;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-lang]');
    if (a) try { localStorage.setItem(KEY, a.dataset.lang); } catch (err) {}
  });
})();
