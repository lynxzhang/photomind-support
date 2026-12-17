"""Run 'python3 .github/check_site.py' from any directory before publishing Pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit, urldefrag
from xml.etree import ElementTree
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://lynxzhang.github.io/photomind-support/'
LANGUAGES = 'ar de en es fr he id it ja ko pl pt-BR ro ru th tr vi zh-Hans zh-Hant'.split()
ALTERNATES = {lang: BASE + lang + '.html' for lang in LANGUAGES}
ALTERNATES['x-default'] = ALTERNATES['en']
STORES = {'en': 'us', 'zh-Hans': 'cn', 'ja': 'jp', 'de': 'de'}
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
        self.alternates = []
        self.stores = []
        self.links = set()
        self.images = set()
        self.headings = 0
        self.ids = set()
        self.fragments = set()
        self.lang = None

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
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
            if link.hostname == 'apps.apple.com':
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


def check():
    pages = [item.text for item in ElementTree.parse(ROOT / 'sitemap.xml').findall('.//{*}loc')]
    assert len(set(pages)) == len(pages) and set(ALTERNATES.values()) <= set(pages)
    assert GROUPS.keys() <= set(pages)
    paths, campaigns, anchors, references = {}, {}, {}, []
    links = 0
    for url in pages:
        assert url.startswith(BASE), url
        src = ROOT / url[len(BASE):]
        page = Page()
        markup = (src / 'index.html' if url.endswith('/') else src).read_text(encoding='utf8')
        page.feed(markup)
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
    reachable, todo = set(), [BASE]
    while todo:
        current = todo.pop()
        if current in reachable:
            continue
        reachable.add(current)
        todo.extend(paths[current] & paths.keys())
    assert reachable == set(pages), set(pages) - reachable
    print(f'{len(pages)} pages, {len(LANGUAGES)} languages, {links} store links, {len(campaigns)} campaigns checked.')


if __name__ == '__main__':
    check()
