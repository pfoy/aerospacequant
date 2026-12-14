"""Check rendered product links, including targets in the same page and cross-page fragments."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote,urljoin,urlsplit

class Links(HTMLParser):
    def __init__(self,body):
        super().__init__()
        self.ids=Counter()
        self.links=[]
        self.feed(body)
        self.close()

    def handle_starttag(self,tag,attrs):
        values=dict(attrs)
        if values.get('id'):
            self.ids[values['id']]+=1
        if tag=='a' and values.get('href') and '#' in values['href']:
            self.links.append(values['href'])

dist=Path(sys.argv[1])
pages={'/'+str(path.relative_to(dist)).removesuffix('index.html'):Links(path.read_text()) for path in dist.rglob('*.html')}
prefixes=('/launches/','/defense/','/satellites/','/changes/')
checked=0
for route,page in pages.items():
    if route.startswith(prefixes):
        duplicates=[key for key,v in page.ids.items() if v>1]
        assert not duplicates,(route,duplicates)
    for href in page.links:
        link=urlsplit(urljoin('https://aerospacequant.com'+route,href))
        if link.hostname!='aerospacequant.com' or not link.path.startswith(prefixes) or not link.fragment:
            continue
        assert link.path in pages and pages[link.path].ids[unquote(link.fragment)]==1,(route,href)
        checked+=1
print(f'Validated {checked} product fragment links across {len(pages)} rendered pages')
