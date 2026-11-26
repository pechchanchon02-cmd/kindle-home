"""Render everything the Kindle needs from index.html with headless Chrome/Edge.

out/home.png        full page (preview, with time + battery)
out/base.png        page without time + battery (the Kindle pastes those in itself)
out/time/HHMM.png   48 half-hour time pictures (672x201)
out/batt/NNN.png    21 battery pictures, 0..100 step 5 (150x24)
out/layout.txt      "TIME_X TIME_Y BATT_X BATT_Y" for the Kindle script

Works on Windows (Edge) and on the GitHub robot (google-chrome).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
URL = (ROOT / 'index.html').as_uri()

BROWSERS = [os.environ.get('CHROME', ''), 'google-chrome', 'chromium', 'chromium-browser',
            r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
            r'C:\Program Files\Google\Chrome\Application\chrome.exe']
BROWSER = next(b for b in BROWSERS if b and (shutil.which(b) or Path(b).exists()))
FLAGS = ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
         '--force-device-scale-factor=1', '--virtual-time-budget=8000']


def shot(query, size, dest):
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'raw.png'
        subprocess.run([BROWSER, *FLAGS, f'--user-data-dir={tmp}/prof', f'--window-size={size[0]},{size[1]}',
                        f'--screenshot={raw}', f'{URL}?{query}'], capture_output=True, timeout=120)
        im = Image.open(raw).convert('L').crop((0, 0, *size))
    im.save(dest, optimize=True)
    return im


def layout():
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([BROWSER, *FLAGS, f'--user-data-dir={tmp}/prof', '--window-size=758,1024',
                            '--dump-dom', f'{URL}?kindle'], capture_output=True, text=True, timeout=120)
    m = re.search(r'<title>LAYOUT (.*?)</title>', r.stdout)
    if not m:
        sys.exit('could not read layout from the page')
    return json.loads(m.group(1).replace('&quot;', '"'))


def main(full=True):
    OUT.mkdir(exist_ok=True)
    shot('kindle', (758, 1024), OUT / 'home.png')
    shot('kindle&base' + (f"&ahead={os.environ['AHEAD']}" if os.environ.get('AHEAD') else ''), (758, 1024), OUT / 'base.png')
    if full:
        (OUT / 'time').mkdir(exist_ok=True); (OUT / 'batt').mkdir(exist_ok=True)
        sheet = shot('sprites=time', (672, 48 * 201), OUT / 'time-sheet.png')
        for i in range(48):
            sheet.crop((0, i * 201, 672, (i + 1) * 201)).save(OUT / 'time' / f'{i // 2:02d}{"30" if i % 2 else "00"}.png', optimize=True)
        sheet = shot('sprites=batt', (150, 21 * 24), OUT / 'batt-sheet.png')
        for i in range(21):
            sheet.crop((0, i * 24, 150, (i + 1) * 24)).save(OUT / 'batt' / f'{i * 5:03d}.png', optimize=True)
        L = layout()
        (OUT / 'layout.txt').write_text(f"{L['time'][0]} {L['time'][1]} {L['batt'][0]} {L['batt'][1]}\n")
        print('layout', L)
    print('built', sorted(p.name for p in OUT.iterdir()))


if __name__ == '__main__':
    main(full='--base-only' not in sys.argv)
