"""Builds the Appzone site into the repository root.
Store descriptions, icons and screenshots come from the App Store and Google Play."""
import html, io, json, os, re, time, urllib.request
from PIL import Image, ImageDraw
from lxml import html as LH

IOS = {'gptzero': 6754876362, 'musicfy': 6755963473, 'spacely': 6762197667, 'comic': 6770480711, 'ink': 6789696823, 'xmath': 6775264691}
PLAY = {'zerogpt': 'com.ai.detector.app', 'songer': 'com.music.ai.song.generator.app'}
NAME = {'gptzero': 'GPTZero', 'musicfy': 'Musicfy', 'spacely': 'Spacely AI', 'comic': 'Comic AI', 'ink': 'Ink AI', 'xmath': 'xMath', 'zerogpt': 'ZeroGPT', 'songer': 'Songer'}
KIND = {'gptzero': 'AI detector and humanizer', 'musicfy': 'AI music generator', 'spacely': 'AI home design', 'comic': 'AI comic maker', 'ink': 'AI tattoo generator', 'xmath': 'AI math problem solver', 'zerogpt': 'AI detector and humanizer', 'songer': 'AI music maker'}
LEGAL = {'privacy-policy': ('Privacy Policy', '7d74dc03e9053a626ae3d8888dddea2b'), 'terms-of-use': ('Terms of Use', '00c151014455f291ea982cc5d3d1d9c8')}
SITE = 'https://www.appzonedev.com/'
AP = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.4 12.6c0-2.4 2-3.5 2-3.6-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.1-2.8.9-3.5.9s-1.8-.9-3-.8C7 7.3 5.6 8.2 4.8 9.6c-1.6 2.8-.4 7 1.2 9.2.8 1.1 1.7 2.4 2.9 2.3 1.1 0 1.6-.7 3-.7s1.8.7 3 .7c1.2 0 2-1.1 2.8-2.2.9-1.3 1.2-2.5 1.3-2.6-.1 0-2.6-1-2.6-3.7zM14.1 5.6c.6-.8 1.1-1.8 1-2.9-.9 0-2 .6-2.7 1.4-.6.7-1.1 1.8-1 2.8 1 .1 2-.5 2.7-1.3z"/></svg>'
PL = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 2.6v18.8c0 .5.5.8.9.5l13.6-9.2c.5-.3.5-1 0-1.4L5.9 2.1c-.4-.3-.9 0-.9.5z"/></svg>'
LOGO = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="2" width="9" height="9" rx="2.6" fill="currentColor"/><rect x="13" y="2" width="9" height="9" rx="2.6" fill="currentColor" opacity=".4"/><rect x="2" y="13" width="9" height="9" rx="2.6" fill="currentColor" opacity=".4"/><rect x="13" y="13" width="9" height="9" rx="4.5" fill="var(--dot,#0057ff)"/></svg>'

def get(u):
    for n in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
        except Exception as x:
            print('retry', u[:80], x); time.sleep(3 + 4 * n)
    raise SystemExit('could not load ' + u)
def pic(u):
    for n in range(5):
        try: return Image.open(io.BytesIO(get(u))).convert('RGB')
        except OSError: time.sleep(3)
    raise SystemExit('broken image ' + u)
def write(p, s):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
def save(i, n, w, q=88):
    if i.width > w: i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    os.makedirs('img', exist_ok=True); i.save(f'img/{n}.webp', quality=q)
def crop(i, a, b, c, d, u=240):
    f = i.width / u; return i.crop(tuple(round(v * f) for v in (a, b, c, d)))

# ---- store data ----
D, S = {}, {}
rows = json.loads(get('https://itunes.apple.com/lookup?country=us&id=' + ','.join(map(str, IOS.values()))))['results']
for k, i in IOS.items():
    r = next(x for x in rows if x['trackId'] == i)
    icon = r['artworkUrl512']; D[k] = dict(name=r['trackName'], desc=r['description'], cat=r['primaryGenreName'])
    S[k] = [re.sub(r'/\d+x\d+bb\.\w+$', '/1290x2796bb.png', u) for u in r['screenshotUrls'][:6]]
    im = pic(icon).resize((256, 256), Image.LANCZOS)
    if k in ('comic', 'xmath'): im = im.crop((11, 11, 245, 245)).resize((256, 256), Image.LANCZOS)
    save(im, k + '-icon', 256)
for k, i in PLAY.items():
    t = get(f'https://play.google.com/store/apps/details?id={i}&hl=en&gl=US').decode()
    d = json.loads(re.search(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S)[1], strict=False)
    s = re.search(r'data-g-id="description"[^>]*>(.*?)</div>', t, re.S)[1]
    D[k] = dict(name=html.unescape(d['name']), desc=html.unescape(re.sub('<[^>]+>', '', re.sub(r'<br\s*/?>', '\n', s))), cat={'PRODUCTIVITY': 'Productivity', 'MUSIC_AND_AUDIO': 'Music and audio'}.get(d['applicationCategory'], 'Apps'))
    sh = []
    for m in re.findall(r'<img[^>]+>', html.unescape(t)):
        u = 'Screenshot' in m and re.search(r'src="(https://play-lh[^"=]+)', m)
        if u and u[1] not in sh: sh.append(u[1])
    S[k] = [u + '=w1080' for u in sh[:6]]
    save(pic(d['image'] + '=w512'), k + '-icon', 256)
SIZE = {}
for k, us in S.items():
    for n, u in enumerate(us):
        i = pic(u); SIZE[k, n] = round(560 * i.height / i.width)
        if k == 'comic':
            for p in ((0, 0), (i.width - 1, 0), (0, i.height - 1), (i.width - 1, i.height - 1)): ImageDraw.floodfill(i, p, (6, 5, 12), thresh=330)
        save(i, f'{k}-s{n+1}', 560, 84)
        c = lambda name, *b, w=900, q=88, u=240: save(crop(i, *b, u=u), name, w, q)
        if (k, n) == ('gptzero', 1):
            c('gptzero', 31.3, 142.5, 209, 519); c('pop-tone', 64, 1755, 360, 1877, q=90, u=1242); c('pop-human', 200, 1926, 1042, 2560, w=760, q=90, u=1242)
        if (k, n) == ('musicfy', 0): c('musicfy', 41, 124, 199.3, 470)
        if (k, n) == ('musicfy', 1):
            c('pop-rapper', 836, 546, 1132, 944, q=90, u=1242); c('pop-voice', 110, 1430, 406, 1828, q=90, u=1242); c('pop-indie', 836, 2122, 1132, 2520, q=90, u=1242)
        if (k, n) == ('spacely', 0): c('spacely', 0, 160, 240, 519, w=1000)
        if (k, n) == ('comic', 0): c('comic', 0, 108, 240, 446, w=1000, q=92)
        if (k, n) == ('ink', 0): c('ink', 30.6, 134, 209.6, 503)

# ---- page frame, taken from the home page ----
home = open('tools/index.src.html', encoding='utf-8').read().replace('@AP@', AP).replace('@PL@', PL).replace('@LOGO@', LOGO)
write('index.html', home)
HEADER = re.search(r'<header.*?</header>', home, re.S)[0]; FOOTER = re.search(r'<footer>.*?</footer>', home, re.S)[0]
def page(title, desc, path, r, body, css='', extra=''):
    desc = html.escape(desc)
    h = home[:home.index('</head>')]; h = h[:h.index('<title>')] + f'''<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{SITE}{path}"><meta property="og:type" content="website"><meta property="og:image" content="{SITE}img/share.png"><meta name="twitter:card" content="summary_large_image">
''' + h[h.index('<meta name="theme-color"'):].replace('href="img/', f'href="{r}img/').replace('href="style.css"', f'href="{r}style.css"')
    top = HEADER.replace('class="logo" href="#top"', f'class="logo" href="{r}index.html"').replace('href="#', f'href="{r}index.html#')
    foot = FOOTER.replace('href="terms', f'href="{r}terms').replace('href="privacy', f'href="{r}privacy')
    return f'{h}{extra}<style>{css}</style>\n</head>\n<body>\n{top}\n<main>{body}</main>\n{foot}\n</body>\n</html>\n'

# ---- app pages ----
e = lambda s: html.escape(s, quote=False)
def lead(s):
    m = re.match(r'^([^:.!?]{3,48}):\s+(.+)$', s); return f'<strong>{e(m[1])}:</strong> {e(m[2])}' if m else e(s)
def heading(s):
    s = s.rstrip(':')
    if s.isupper(): s = re.sub(r'\bai\b', 'AI', s.lower()); s = s[0].upper() + s[1:]
    return e(s)
def body(k):
    o, cur = [], ''
    def sw(n):
        nonlocal cur
        if cur != n: o.extend(([f'</{cur}>'] if cur else []) + ([f'<{n}>'] if n else [])); cur = n
    for x in (y.strip() for y in D[k]['desc'].split('\n')):
        if not x or ('appzonedev.com' in x and len(x) < 90) or x == D[k]['name']: continue
        b, n = re.match(r'^[•\-]\s*(.+)$', x), re.match(r'^\d+\.\s+(.+)$', x)
        if b: sw('ul'); o.append(f'<li>{lead(b[1])}</li>'); continue
        if n: sw('ol'); o.append(f'<li>{e(n[1])}</li>'); continue
        sw('')
        if o and len(x) < 75 and (x.isupper() or not re.search(r'[.!?]$', x)) and ' is ' not in x: o.append(f'<h2>{heading(x)}</h2>'); continue
        s = re.match(r'^([A-Z][^:.]{5,60}):\s+(.{170,})$', x)
        o.append(f'<p>{e(x)}</p>' if not o else f'<h2>{e(s[1])}</h2>\n<p>{e(s[2])}</p>' if s else f'<p>{lead(x)}</p>')
    sw(''); return '\n'.join(o)
APPCSS = open('tools/app.css').read()
for k in NAME:
    d, an = D[k], k in PLAY
    if k == 'xmath': d['desc'] = d['desc'].replace('Delta', 'xMath')
    store, dev = ('Google Play', 'Android') if an else ('App Store', 'iPhone and iPad')
    url = 'https://play.google.com/store/apps/details?id=' + PLAY[k] if an else f'https://apps.apple.com/app/id{IOS[k]}'
    fs = re.split(r'(?<=[.!?])\s', next(x for x in d['desc'].split('\n') if x.strip() and x.strip() != d['name']))
    sd = fs[0] + (' ' + fs[1] if len(fs[0]) < 100 and len(fs) > 1 else '')
    if len(sd) > 165: sd = sd[:160].rsplit(' ', 1)[0].rstrip(',;') + '…'
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': d['name'], 'description': sd, 'operatingSystem': 'Android' if an else 'iOS', 'applicationCategory': d['cat'], 'url': f'{SITE}apps/{k}/', 'installUrl': url, 'image': f'{SITE}img/{k}-icon.webp', 'author': {'@type': 'Organization', 'name': 'Appzone Dijital Hizmetler A.Ş.', 'url': SITE}}, ensure_ascii=False)
    sh = ''.join(f'<img src="../../img/{k}-s{n+1}.webp" alt="{NAME[k]} screenshot {n+1}" width="560" height="{SIZE[k, n]}">' for n in range(len(S[k])))
    more = ''.join(f'<a href="../{q}/index.html"><img src="../../img/{q}-icon.webp" alt="" width="56" height="56" loading="lazy"><span><b>{NAME[q]}</b>{"Android" if q in PLAY else "iPhone and iPad"}</span></a>' for q in NAME if q != k)
    write(f'apps/{k}/index.html', page(f"{e(d['name'])} for {'Android' if an else 'iPhone'} | Appzone", sd, f'apps/{k}/', '../../', f'''
<section class="ah"><div class="w ai"><img src="../../img/{k}-icon.webp" alt="{NAME[k]} icon" width="136" height="136"><div><h1>{e(d['name'])}</h1><p class="k">{KIND[k]} for {dev}</p><a class="pill" href="{url}">{PL if an else AP}Get it on {'' if an else 'the '}{store}</a></div></div><div class="ss" tabindex="0" role="group" aria-label="{NAME[k]} screenshots">{sh}</div></section>
<div class="w ab"><article>{body(k)}</article><dl><dt>Available on</dt><dd><a href="{url}">{store}</a></dd><dt>Device</dt><dd>{dev}</dd><dt>Category</dt><dd>{e(d['cat'])}</dd><dt>Developer</dt><dd>Appzone Dijital Hizmetler A.Ş.</dd><dt>Support</dt><dd><a href="mailto:help@appzonedev.com">help@appzonedev.com</a></dd><dt>Legal</dt><dd><a href="../../privacy-policy/index.html">Privacy Policy</a><br><a href="../../terms-of-use/index.html">Terms of Use</a></dd></dl></div>
<section class="mo"><div class="w"><h2>More from Appzone</h2><div class="g">{more}</div></div></section>
''', APPCSS, f'<script type="application/ld+json">{ld}</script>\n'))

# ---- legal pages: wording copied from the previous site once, then kept in this repository ----
for slug, (title, h) in LEGAL.items():
    src = f'tools/{slug}.html'
    if not os.path.exists(src): write(src, get(f'https://www-appzonedev-com.filesusr.com/html/edb2c2_{h}.html').decode())
    root = LH.fromstring(open(src, encoding='utf-8').read()); h1 = root.xpath('//h1')[0]; on = dl = False; b = toc = ''; n = 0
    for x in root.iter():
        if x is h1: on = True; continue
        if not on or x.tag not in ('h2', 'h3', 'h4', 'p', 'li', 'dt', 'dd') or x.xpath('ancestor::nav|ancestor::footer|ancestor::li|ancestor::dd|ancestor::p'): continue
        s = ' '.join(x.text_content().split())
        if not s or s == 'Appzone Dijital Hizmetler A.Ş.': continue
        if (x.tag in ('dt', 'dd')) != dl: dl = not dl; b += '<dl>' if dl else '</dl>'
        s = e(s).replace('help@appzonedev.com', '<a href="mailto:help@appzonedev.com">help@appzonedev.com</a>')
        if x.tag == 'h2': n += 1; b += f'<h2 id="s{n}">{s}</h2>\n'; toc += f'<a href="#s{n}">{s}</a>'
        else: b += f'<{x.tag}>{s}</{x.tag}>\n'
    assert n > 10, slug
    write(f'{slug}/index.html', page(f'{title} | Appzone', f'{title} for apps by Appzone Dijital Hizmetler A.Ş.', slug, '../', f'<div class="lh"><div class="w"><h1>{" ".join(h1.text_content().split())}</h1><p>Appzone Dijital Hizmetler A.Ş.</p></div></div><div class="w lb"><nav class="toc" aria-label="On this page">{toc}</nav><article>{b}{"</dl>" if dl else ""}</article></div>', APPCSS))

write('404.html', page('Page not found | Appzone', 'This page does not exist on appzonedev.com.', '404', '/', '<div class="w" style="padding-block:96px"><h1 style="font-size:56px">This page doesn’t exist</h1><p style="margin-top:18px;font-size:20px">Go back to <a href="/">all Appzone apps</a>.</p></div>'))
write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p in [''] + [f'apps/{k}/' for k in NAME] + ['privacy-policy/', 'terms-of-use/']) + '</urlset>\n')
write('.nojekyll', '')
i = Image.new('RGB', (384, 384), '#0057ff'); d = ImageDraw.Draw(i)
for x, y, r, c in ((67, 67, 33, '#fff'), (204, 67, 33, '#99bcff'), (67, 204, 33, '#99bcff'), (204, 204, 56, '#fff')): d.rounded_rectangle((x, y, x + 112, y + 112), r, fill=c)
i.resize((192, 192), Image.LANCZOS).save('img/favicon.png')
print('built', len(os.listdir('img')), 'images')
