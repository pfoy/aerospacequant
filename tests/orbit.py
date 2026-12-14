import sys
sys.path.insert(0,'scripts')
from orbit_history import group
from datetime import datetime,timezone
at=datetime(2026,12,14,tzinfo=timezone.utc)
row={'NORAD_CAT_ID':1,'EPOCH':'2026-12-10T00:00:00'}
assert group([row],at)['olderThan48h']==1
for bad in ([],[row,row]):
    try: group(bad,at)
    except ValueError: continue
    raise AssertionError
