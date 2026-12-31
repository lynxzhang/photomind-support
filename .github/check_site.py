"""Run 'python3 .github/check_site.py' from any directory before publishing Pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit, urldefrag
from xml.etree import ElementTree
import argparse
import csv
from datetime import date
import hashlib
import io
import json
import zipfile
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://lynxzhang.github.io/photomind-support/'
LANGUAGES = 'ar de en es fr he id it ja ko pl pt-BR ro ru th tr vi zh-Hans zh-Hant'.split()
ALTERNATES = {lang: BASE + lang + '.html' for lang in LANGUAGES}
ALTERNATES['x-default'] = ALTERNATES['en']
STORES = {'en': 'us', 'zh-Hans': 'cn', 'ja': 'jp', 'de': 'de'}
# Editorial citations are separate from PhotoMind download buttons and campaigns.
APP_SOURCES = {
    'https://apps.apple.com/us/app/photoscope-best-photo-picker/id6474432385',
    'https://apps.apple.com/us/app/findmmm-find-photos-videos/id6801284535',
}
GROUPS = {}
for slug in ('ai-photo-search/', 'guides/find-family-photos-and-videos-on-iphone/',
             'guides/delete-duplicate-photos-iphone/'):
    versions = {lang: BASE + slug + ('' if lang == 'en' else lang.lower() + '/') for lang in STORES}
    for lang, url in versions.items():
        GROUPS[url] = (lang, {**versions, 'x-default': versions['en']})


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = []
        self.robots = set()
        self.alternates = []
        self.stores = []
        self.sources = set()
        self.links = set()
        self.images = set()
        self.headings = 0
        self.ids = set()
        self.fragments = set()
        self.lang = None

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == 'meta' and (attr.get('name') or '').lower() in ('robots', 'googlebot'):
            self.robots.update(re.findall(r'[a-z]+', (attr.get('content') or '').lower()))
        if tag == 'html':
            self.lang = attr.get('lang')
        if 'id' in attr:
            self.ids.add(attr['id'])
        if tag == 'link' and attr.get('rel') == 'canonical':
            self.canonical.append(attr['href'])
        if tag == 'link' and attr.get('hreflang'):
            self.alternates.append((attr['hreflang'], attr['href']))
        if tag == 'a' and 'href' in attr:
            link = urlsplit(attr['href'])
            if attr.get('class') == 'source-link':
                assert attr['href'] in APP_SOURCES, attr['href']
                self.sources.add(attr['href'])
            elif link.hostname == 'apps.apple.com':
                self.stores.append(link)
            dest, fragment = urldefrag(attr['href'])
            self.links.add(dest)
            if fragment:
                self.fragments.add((dest, fragment))
        if tag == 'img':
            self.images.add(attr['src'])
            assert 'alt' in attr, attr['src']
        if tag == 'h1':
            self.headings += 1


def check_samples():
    folder = ROOT / 'guides/iphone-photo-search-test'
    manifest = {name: digest for digest, name in
                (line.split() for line in (folder / 'sha256.txt').read_text().splitlines())}
    with zipfile.ZipFile(folder / 'photomind-samples.zip') as samples:
        assert sorted(samples.namelist()) == sorted(manifest)
        for name, digest in manifest.items():
            assert Path(name).name == name
            content = samples.read(name)
            assert hashlib.sha256(content).hexdigest() == digest, name
            if (folder / name).is_file():
                assert (folder / name).read_bytes() == content, name
    assert manifest['pm-dog.jpg'] == manifest['pm-dog-copy.jpg']
    assert manifest['pm-family-beach-01.jpg'] != manifest['pm-family-beach-02.jpg']
    markup = (folder / 'index.html').read_text()
    # Older links use photo-results.csv. Keep both downloads byte-identical.
    assert (folder / 'photo-results.csv').read_bytes() == (folder / 'search-results.csv').read_bytes()
    with (folder / 'search-results.csv').open() as f:
        results = list(csv.DictReader(f))
    assert len(results) == 9
    # A direct link to any query must show the same ranking and confidence as the CSV.
    for row in results:
        anchor = row['query'].replace(' ', '-')
        recorded = markup.split(f'<tr id="{anchor}">')
        assert len(recorded) == 2, anchor
        record = recorded[1].split('</tr>')[0]
        assert f'href="#{anchor}">{row["query"]}</a>' in record, anchor
        label = {'match': 'Match', 'closest': 'Closest only'}[row['fit']]
        assert f'<td>{label}</td>' in record, anchor
        ranked = [row[key] for key in ('rank_1', 'rank_2', 'rank_3') if row[key]]
        assert ranked and all(name in manifest for name in ranked), row
        assert re.findall(r'href="([^"]+\.jpg)"', record) == ranked, row


def check_review_kit(write=False):
    folder = ROOT / 'guides/iphone-photo-search-test'
    press = ROOT / 'press'
    with (folder / 'search-results.csv').open(encoding='utf-8') as f:
        tests = [('Scene search', row['query'], 'First file and confidence label')
                 for row in csv.DictReader(f)]
    tests.extend([
        ('Offline', 'Use a new phrase after setup with local originals and radios off',
         'Can you search and open the original?'),
        ('Visible text', 'Search for PARKING in pm-sign.mov', 'Suggested time and first visible time'),
        ('Duplicate files', 'Compare both dog files', 'Imported count and exact group membership'),
        ('Best shot', 'Compare the two sandcastle shots', 'Your pick, suggested keeper and selection changes'),
        ('Mac', 'Compare samples with a test Photos library containing only pm-sunset.jpg',
         'Which paths are flagged as library matches?'),
        ('Optional albums', 'File two unfiled photos in a new album', 'Unfiled and library totals before and after'),
        ('Optional compression', 'Preview a local clip, then export if available',
         'Preview duration, resolution, bytes before and after, paid steps'),
    ])
    sheet = io.StringIO(newline='')
    writer = csv.writer(sheet, lineterminator='\n')
    writer.writerow(['Task', 'Input', 'What to record', 'App and version', 'Device and OS',
                     'Access and setup', 'Observed result', 'Limitations'])
    for test in tests:
        writer.writerow([*test, '', '', '', '', ''])
    worksheet = sheet.getvalue().encode('utf-8')
    target = press / 'comparison.csv'
    if write:
        target.write_bytes(worksheet)
    assert target.read_bytes() == worksheet, 'Regenerate the review kit'
    # Build the offline field sheet from the public page so the two tests stay identical.
    page = (press / 'index.html').read_text()
    section = page.split('<section id="field-test">', 1)[1].split('</section>', 1)[0]
    assert section.count('<fieldset>') == 3 and 'id="notes"' in section
    queries = ['blue boat on the sand', 'a boat by the water', 'snowy mountains']
    instructions = section.split('<details', 1)[0]
    assert re.findall(r'<legend>([^<]+)</legend>', section) == queries
    assert re.findall(r'<li>.*?<strong>([^<]+)</strong>', instructions) == queries
    short_test = (press / 'README.txt').read_text().split('Full test,', 1)[0]
    assert all(text in instructions and text in short_test for text in ['field-notes.html', *queries])
    css = (press / 'field-notes.css').read_text()
    js = (press / 'field-notes.js').read_text()
    offline = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Compare photo search apps offline</title>
<style>
body {{ font: 1rem/1.6 system-ui,sans-serif; margin: 2rem auto; padding: 0 1rem; max-width: 46rem; color: #192d29 }}
{css}
</style></head><body><main><h1>Photo search field notes</h1>
<section>{section}</section><p>PhotoMind developer kit · Compare any apps you choose.</p></main>
<script>{js}</script></body></html>
"""
    files = {
        'field-notes.html': offline.encode('utf-8'),
        'README.txt': (press / 'README.txt').read_bytes(),
        'comparison.csv': worksheet,
        'sha256.txt': (folder / 'sha256.txt').read_bytes(),
        'developer-data/search-results.csv': (folder / 'search-results.csv').read_bytes(),
        'developer-data/bike-1440p-results.csv':
            (ROOT / 'guides/compress-video-iphone/bike-1440p-results.csv').read_bytes(),
    }
    with zipfile.ZipFile(folder / 'photomind-samples.zip') as samples:
        for name in samples.namelist():
            files['samples/' + name] = samples.read(name)
    archive = press / 'photomind-review-kit.zip'
    if write:
        with zipfile.ZipFile(archive, 'w') as kit:
            for name, data in files.items():
                kit.writestr(zipfile.ZipInfo(name), data)
    with zipfile.ZipFile(archive) as kit:
        assert sorted(kit.namelist()) == sorted(files)
        for name, data in files.items():
            assert kit.read(name) == data, f'Outdated review kit entry: {name}'


def check_free_limits():
    # A video counts toward the total. The five-second export preview is separate.
    mac = (ROOT / 'support-mac.html').read_text()
    for tag in LANGUAGES:
        mobile = (ROOT / (tag + '.html')).read_text()
        plan = mobile.split('<h2 id="pro">', 1)[1].split('</p>', 1)[0]
        versions = mac.split(f'<h3 id="pro-{tag}">', 1)[1].split('</section>', 1)[0]
        earlier, later = versions.split('<h4>Mac 2.1</h4>', 1)
        assert 'Mac 1.4.6' in earlier
        for description in (plan.split('</h2>')[1], later.split('</p>')[0]):
            numbers = re.findall(r'[0-9]+', description)
            assert sorted(numbers[:2]) == ['2', '20'], (tag, numbers)
            assert '50' not in numbers and '45' not in numbers
    files = [ROOT / 'press/README.txt', ROOT / 'press/index.html',
             ROOT / 'guides/iphone-photo-cleaner-without-subscription/index.html']
    for filename in files:
        text = filename.read_text()
        assert '20 ' in text and '2 videos' in text and '2 GB' in text, filename
        assert not re.search(r'\b(50 (items|daily|deletions)|5 videos|45 photos)\b', text), filename


def check_video_sample():
    folder = ROOT / 'guides/search-inside-iphone-videos'
    html = (folder / 'index.html').read_text()
    for asset in ('sign.mp4', 'moment.css', 'moment.js', 'sign-frames.csv'):
        assert (folder / asset).is_file() and f'"{asset}"' in html, asset
    with (folder / 'sign-frames.csv').open(newline='') as stream:
        frames = list(csv.DictReader(stream))
    assert [(int(f['start_seconds']), int(f['end_seconds_exclusive'])) for f in frames] == [
        (i, i + 1) for i in range(4)]
    assert [f['visible_text'] for f in frames] == ['', '', 'PARKING B2', 'PARKING B2']
    assert re.findall(r'aria-controls="sign-clip">([^<]+)', html) == [
        f"0:0{frame['start_seconds']}" for frame in frames]


def check(write_text_sitemap=False, write_review_kit=False):
    check_samples()
    check_review_kit(write_review_kit)
    root = ElementTree.parse(ROOT / 'sitemap.xml').getroot()
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    assert root.tag == ns + 'urlset'
    pages = [item.findtext(ns + 'loc') for item in root.findall(ns + 'url')]
    assert len(set(pages)) == len(pages) and set(ALTERNATES.values()) <= set(pages)
    assert GROUPS.keys() <= set(pages)
    image_ns = '{http://www.google.com/schemas/sitemap-image/1.1}'
    sitemap_images = {}
    for entry in root.findall(ns + 'url'):
        url = entry.findtext(ns + 'loc')
        date.fromisoformat(entry.findtext(ns + 'lastmod'))
        images = [img.findtext(image_ns + 'loc') for img in entry.findall(image_ns + 'image')]
        assert len(images) == len(set(images)), url
        assert all(image and image.startswith(BASE) for image in images), url
        sitemap_images[url] = set(images)
    paths, campaigns, anchors, references = {}, {}, {}, []
    links = 0
    for url in pages:
        assert url.startswith(BASE) and not re.search(r'[\s?#]', url), url
        src = ROOT / url[len(BASE):]
        page = Page()
        markup = (src / 'index.html' if url.endswith('/') else src).read_text(encoding='utf8')
        page.feed(markup)
        assert not page.robots.intersection({'noindex', 'none'}), url
        comparison = url == BASE + 'guides/apple-photos-vs-photo-cleaner/'
        assert page.sources == (APP_SOURCES if comparison else set()), url
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', markup, re.S):
            data = json.loads(block)
            if 'mainEntityOfPage' in data:
                assert data['mainEntityOfPage'] == url, url
            if 'inLanguage' in data:
                assert data['inLanguage'] == page.lang, url
            for part in data.get('hasPart', []):
                assert part['url'] in pages, part
        assert page.canonical == [url] and page.headings == 1, url
        if url in ALTERNATES.values():
            assert sorted(page.alternates) == sorted(ALTERNATES.items()), url
        if url in GROUPS:
            lang, expected = GROUPS[url]
            assert page.lang == lang and sorted(page.alternates) == sorted(expected.items()), url
            assert page.stores and page.stores[0].path.startswith('/' + STORES[lang] + '/'), url
        anchors[url] = page.ids
        references.extend((url, urljoin(url, dest), frag) for dest, frag in page.fragments)
        paths[url] = {urljoin(url, dest) for dest in page.links}
        assert sitemap_images[url] <= {urljoin(url, src) for src in page.images}, url
        for image in page.images:
            target = urljoin(url, image)
            if target.startswith(BASE):
                assert (ROOT / target[len(BASE):]).is_file(), target
        if '/guides/' in url and not url.endswith('/guides/'):
            assert len(page.images) >= (2 if '/app-icon.png' in ' '.join(page.images) else 1), url
        if url not in (BASE+'privacy.html', BASE+'privacy-mac.html'):
            assert page.stores, url
        codes = set()
        for store in page.stores:
            q = parse_qs(store.query)
            assert store.scheme == 'https' and store.path.endswith('/id6813139494'), url
            assert q.get('pt') == ['120380823'] and q.get('mt') in (['8'], ['12']), url
            assert len(q.get('ct', [])) == 1, url
            code = q['ct'][0]
            assert re.fullmatch(r'[a-zA-Z0-9_-]{1,30}', code), (url, code)
            assert campaigns.setdefault(code, url) == url, (code, url)
            codes.add(code)
            links += 1
        assert len(codes) <= 1, (url, codes)
        if url.endswith('/') or url == BASE + 'support-mac.html':
            assert {'us','cn'} <= {link.path.split('/')[1] for link in page.stores}, url
    for origin, destinations in paths.items():
        for dest in destinations:
            if dest.startswith(BASE):
                assert dest in paths or (ROOT / dest[len(BASE):]).is_file(), (origin, dest)
    for origin, dest, fragment in references:
        if dest.startswith(BASE):
            assert fragment in anchors.get(dest, set()), (origin, dest, fragment)
    # The home page and the support URL linked from the App Store both expose
    # the examples directly, even with JavaScript disabled.
    for slug in ('find-photos-by-description', 'delete-duplicate-photos-iphone',
                 'find-similar-photos-iphone', 'search-inside-iphone-videos',
                 'compress-video-iphone', 'organize-thousands-of-photos-iphone',
                 'find-duplicate-photos-external-drive-mac'):
        dest = BASE + 'guides/' + slug + '/'
        assert dest in paths[BASE] and dest in paths[BASE + 'en.html'], dest
    for slug in ('find-delete-large-videos-iphone', 'organize-iphone-vacation-photos',
                 'is-photo-cleaner-app-safe'):
        assert BASE + 'guides/' + slug + '/' in paths[BASE], slug
    check_video_sample()
    check_free_limits()
    # Older App Store and support links must lead to the current public resources.
    for entry in ('en.html', 'guides/organize-iphone-vacation-photos/',
                  'guides/find-family-photos-and-videos-on-iphone/'):
        for dest in ('press/', 'guides/search-inside-iphone-videos/', 'guides/iphone-photo-search-test/'):
            assert BASE + dest in paths[BASE + entry], (entry, dest)
    # Active links from the home page must reach each canonical URL in two clicks.
    shallow = {BASE} | paths[BASE]
    assert set(pages) <= shallow.union(*(paths.get(dest, set()) for dest in shallow))
    reachable, todo = set(), [BASE]
    while todo:
        current = todo.pop()
        if current in reachable:
            continue
        reachable.add(current)
        todo.extend(paths[current] & paths.keys())
    assert reachable == set(pages), set(pages) - reachable
    # Keep a plain-text fallback for Search Console, generated from validated XML.
    target = ROOT / 'sitemap.txt'
    expected = ''.join(url + '\n' for url in pages).encode('utf-8')
    if write_text_sitemap:
        target.write_bytes(expected)
    assert target.is_file() and target.read_bytes() == expected, (
        'Run python3 .github/check_site.py --write-text-sitemap after changing sitemap URLs')
    print(f'{len(pages)} pages, {len(LANGUAGES)} languages, {links} store links, {len(campaigns)} campaigns checked.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write-text-sitemap', action='store_true',
                        help='Regenerate sitemap.txt from sitemap.xml after validation')
    parser.add_argument('--write-review-kit', action='store_true',
                        help='Rebuild the comparison worksheet and reviewer ZIP')
    args = parser.parse_args()
    check(args.write_text_sitemap, args.write_review_kit)
