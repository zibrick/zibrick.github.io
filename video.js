// The home page video: a poster with a play button; YouTube (the no-cookie player) is loaded
// only when the visitor presses play, so nothing is sent to Google before that.
document.querySelectorAll('.video[data-video]').forEach((box) => {
  box.querySelector('.video-play')?.addEventListener('click', () => {
    const f = document.createElement('iframe');
    f.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(box.dataset.video)}?autoplay=1&rel=0`;
    f.title = box.querySelector('.video-play').getAttribute('aria-label');
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    box.replaceChildren(f);
    box.classList.add('playing');
  });
});
