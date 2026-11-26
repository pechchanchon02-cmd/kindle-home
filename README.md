# Kindle Home

A pixel-art homepage for a Kindle Paperwhite 2, shown as its sleep screen.

- `index.html` draws the page (Bangkok weather from Open-Meteo, date, year bar, recent books, a schnauzer).
- `build.py` renders it to Kindle-sized greyscale PNGs, plus 48 half-hour time phrases and battery icons.
- `.github/workflows/render.yml` redraws it every 30 minutes and publishes it with GitHub Pages.
- `kindle/` holds the scripts that run on the (jailbroken) Kindle: it wakes every 30 minutes,
  downloads `base.png`, pastes in the time phrase and battery level, and goes back to sleep.
