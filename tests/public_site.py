"""Static release checks for search, syndication and locally hosted images."""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree as ET

dist = Path(sys.argv[1])
origin = 'https://aerospacequant.com'
images = set()
errors = []
indexed = set()


def check_image(src, page):
    url = urlsplit(urljoin(page, src))
    if url.hostname != 'aerospacequant.com':
        return
    path = dist / unquote(url.path).lstrip('/')
    images.add(path)
    if not path.is_file() or not path.stat().st_size:
        errors.append(f'{page} missing image {src}')


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.url = origin + '/' + path.relative_to(dist).as_posix().removesuffix('index.html')
        self.robots = ''
        self.feed(path.read_text())
        self.close()
        if 'noindex' not in self.robots:
            indexed.add(self.url)
            if 'max-image-preview:large' not in self.robots:
                errors.append(f'{path} missing large preview')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta':
            if a.get('name') == 'robots':
                self.robots = a.get('content', '')
            if a.get('property', a.get('name')) in ('og:image', 'twitter:image'):
                check_image(a.get('content', ''), self.url)
        if tag == 'img':
            check_image(a.get('src', ''), self.url)
        if tag in ('source', 'img') and a.get('srcset'):
            for item in a['srcset'].split(','):
                check_image(item.strip().split()[0], self.url)


for folder in ('src', 'content'):
    for path in Path(folder).rglob('*'):
        if path.is_file() and '\u2014' in unescape(path.read_text(errors='ignore')):
            errors.append(f'{path} em dash')
pages = list(dist.rglob('*.html'))
assert pages and not (dist/'changes').exists() and not (dist/'comparisons').exists()
for path in pages:
    content = unescape(path.read_text())
    if re.search(r'\u2014|some feeds did not refresh|refresh failed|failed to refresh|href="/changes/|/comparisons/|saved views and changes', content, re.I):
        errors.append(f'{path} retired interface, warning or em dash')
    if content.count('class="pq-nl-form"') > 1:
        errors.append(f'{path} duplicate newsletter forms')
    Page(path)
for file in ('sitemap-index.xml', 'news-sitemap.xml'):
    root = ET.parse(dist/file).getroot()
    assert root.tag == '{http://www.sitemaps.org/schemas/sitemap/0.9}urlset'
    urls = [entry.findtext('{*}loc') for entry in root]
    assert urls and len(set(urls)) == len(urls) and set(urls) <= indexed, file
rss = ET.parse(dist/'rss.xml').getroot()
items = rss.findall('./channel/item')
assert rss.tag == 'rss' and items and all(i.findtext('title') and i.findtext('link') in indexed for i in items)
assert not errors, (len(errors), errors[:5])
print(f'{len(pages)} pages, {len(indexed)} indexable, {len(images)} local images, both sitemaps and {len(items)} RSS entries passed')
