import sys
sys.path.insert(0,'scripts')
from check_product_release import verify,origin,routes

def rejected(route,baseline,changed):
    try:verify(route,baseline,changed)
    except ValueError:return
    raise AssertionError('Accepted obsolete public evidence')

page=b'<link rel="canonical" href="https://aerospacequant.com/launches/"><main><a href="/news/">News</a><script id="snapshot">{"a":1}</script></main>'
verify('/launches/',page,page)
for old,new in [(b'/launches/',b'/wrong/'),(b'/news/',b'/old/'),(b'News',b'Old'),(b'":1',b'":2')]:
    rejected('/launches/',page,page.replace(old,new))
rejected('/outlooks.csv',b'one',b'two')
if len(sys.argv)>1:
    from pathlib import Path
    dist=Path(sys.argv[1])
    for route in routes(dist):
        body=(dist/route[1:]/'index.html' if route.endswith('/') else dist/route[1:]).read_bytes()
        verify(route,body,body)
