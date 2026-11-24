#!/usr/bin/env python3
"""Peintre TCG — build cards/*.webp + data/cards.json + data/embedded_data.js from data/paintings.json.
Images: free (public-domain) lead image of the English Wikipedia article (Wikimedia Commons).
Usage: python3 scripts/build_cards.py [--force]"""
import json, os, sys, subprocess, urllib.request, urllib.parse, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
RAW = os.path.join(ROOT, 'build', 'raw')  # downloaded images (untracked)
os.makedirs(RAW, exist_ok=True); os.makedirs('cards', exist_ok=True)
UA = {'User-Agent': 'PeintreTCG/1.0 (https://github.com/Mrthomaslef/peintretcg; educational card game)'}
MOV = ['nord', 'renaissance', 'baroque', 'lumieres', 'romantisme', 'impressionnisme', 'postimp', 'modernes']
RAR = ['commune', 'peu-commune', 'rare', 'legendaire']
FORCE = '--force' in sys.argv
REENCODE = '--reencode' in sys.argv  # re-encode from build/raw without downloading
MAXPX = 1000

def get(url):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            if k == 3: raise
            time.sleep(2 + 3 * k)

def lead_image(title):
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'redirects': 1, 'prop': 'pageimages',
                                'piprop': 'thumbnail|name', 'pithumbsize': 1100, 'pilicense': 'free', 'titles': title})
    d = json.loads(get('https://en.wikipedia.org/w/api.php?' + q))
    for p in d.get('query', {}).get('pages', {}).values():
        if p.get('thumbnail'): return p['thumbnail']['source'], p.get('pageimage')
    return None, None

def commons_image(file):
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url',
                                'iiurlwidth': 1100, 'titles': 'File:' + file})
    d = json.loads(get('https://commons.wikimedia.org/w/api.php?' + q))
    for p in d.get('query', {}).get('pages', {}).values():
        if p.get('imageinfo'): return p['imageinfo'][0]['thumburl'], file
    return None, None

def encode(raw, out):
    """webp, longest side <= MAXPX."""
    w, h = dims(raw)
    rs = ['-resize', str(MAXPX), '0'] if w >= h and w > MAXPX else (['-resize', '0', str(MAXPX)] if h > MAXPX else [])
    r = subprocess.run(['cwebp', '-quiet', '-q', '76', '-m', '6', *rs, raw, '-o', out], capture_output=True, text=True)
    if r.returncode != 0:  # sips rasterises formats cwebp doesn't read
        png = raw + '.png'; subprocess.run(['sips', '-s', 'format', 'png', raw, '--out', png], capture_output=True)
        subprocess.run(['cwebp', '-quiet', '-q', '76', '-m', '6', *rs, png, '-o', out], check=True)

def dims(path):
    out = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', path], capture_output=True, text=True).stdout
    v = dict(l.strip().split(': ') for l in out.splitlines()[1:] if ': ' in l)
    return int(v['pixelWidth']), int(v['pixelHeight'])

src = json.load(open('data/paintings.json'))
prev = {c['id']: c for c in json.load(open('data/cards.json'))} if os.path.exists('data/cards.json') else {}
cards, missing = [], []
for i, p in enumerate(src, 1):
    cid = f'p{i:03d}'
    out = f'cards/{cid}.webp'
    raws = [f for f in os.listdir(RAW) if f.startswith(cid + '.') and not f.endswith('.png')]
    if REENCODE and raws:
        encode(os.path.join(RAW, raws[0]), out)
    elif FORCE or not os.path.exists(out):
        url = file = None
        if p.get('commons'): url, file = commons_image(p['commons'])
        for t in ([] if url else [p['wiki']] if isinstance(p['wiki'], str) else p['wiki']):
            url, file = lead_image(t)
            if url: break
        if not url: missing.append(p['title'] + ' — ' + p['painter']); continue
        raw = os.path.join(RAW, cid + os.path.splitext(urllib.parse.urlparse(url).path)[1].lower())
        open(raw, 'wb').write(get(url)); time.sleep(0.4)
        encode(raw, out)
        p['_file'] = file
    w, h = dims(out)
    c = dict(id=cid, title=p['title'], painter=p['painter'], year=p['year'], museum=p['museum'],
             movement=p['movement'], rarity=p['rarity'], anecdote=p['anecdote'], img=out, w=w, h=h,
             file=p.get('_file') or prev.get(cid, {}).get('file'))
    cards.append(c)
cards.sort(key=lambda c: (MOV.index(c['movement']), c['id']))
for n, c in enumerate(cards, 1): c['n'] = n
json.dump(cards, open('data/cards.json', 'w'), ensure_ascii=False, indent=1)
open('data/embedded_data.js', 'w').write('window.PTCG_CARDS = ' + json.dumps(cards, ensure_ascii=False) + ';\n')
print(len(cards), 'cards;', 'missing:', missing)
