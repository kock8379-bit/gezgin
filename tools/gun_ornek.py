"""Tek seferlik: 'Doğduğun gün' özelliği için örnek Vikipedi wikitext'lerini indirir (Actions'ta)."""
import json, os, time, urllib.parse, urllib.request
UA = {'User-Agent': 'gezginharita.com (kock8379-bit@users.noreply.github.com)'}
O = 'cikti/cekim-veri'; os.makedirs(O, exist_ok=True)
for s in ['15 Mart', '12 Aralık', '1998', '1975', '1962']:
    u = 'https://tr.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'parse', 'page': s, 'prop': 'wikitext', 'format': 'json', 'formatversion': 2, 'redirects': 1})
    j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
    open(f'{O}/{s}.txt', 'w').write(j['parse']['wikitext']); time.sleep(1.5)
for u in ['https://tr.wikipedia.org/api/rest_v1/feed/onthisday/events/03/15', 'https://api.wikimedia.org/feed/v1/wikipedia/tr/onthisday/selected/03/15']:
    try: open(f'{O}/feed-{len(u)}.json', 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
    except Exception as e: open(f'{O}/feed-{len(u)}.err', 'w').write(str(e))
    time.sleep(1.5)
