# Link preview cards (og.png, og.ru.png)

`en.html` and `ru.html` are the 1200×630 cards behind `img/og.png` and `img/og.ru.png`.
To redo them: copy both files into `_site/_og/`, serve `_site` (`python3 -m http.server 8000`),
open `http://localhost:8000/_og/en.html` and take a 1200×630 screenshot of the top-left corner
(Chrome DevTools: device toolbar 1200×630, "Capture screenshot"). They use `/style.css` for the
fonts and the screenshots in `img/`.
