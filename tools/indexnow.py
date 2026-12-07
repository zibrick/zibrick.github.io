"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver…) about every page in the sitemap.

Run after a deploy: python3 tools/indexnow.py  (needs _site/ from tools/build.py)
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build import INDEXNOW_KEY, OUT, SITE  # noqa: E402

urls = re.findall(r'<loc>([^<]+)</loc>', (OUT / 'sitemap.xml').read_text())
body = json.dumps({
    'host': SITE.split('//')[1],
    'key': INDEXNOW_KEY,
    'keyLocation': f'{SITE}/{INDEXNOW_KEY}.txt',
    'urlList': urls,
}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', body,
                             {'Content-Type': 'application/json; charset=utf-8'})
with urllib.request.urlopen(req, timeout=30) as r:
    print(f'IndexNow: {r.status} for {len(urls)} URLs')
