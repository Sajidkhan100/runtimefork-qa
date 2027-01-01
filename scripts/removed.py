"""Extract removal-page identities from official library removal TOCs."""
import hashlib, json, re, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
result={}
for v in ('3.12','3.13','3.14'):
    url=f'https://docs.python.org/{v}/library/removed.html'
    raw=urllib.request.urlopen(url,timeout=30).read()
    pages=sorted(set(re.findall(r'<li class="toctree-l1"><a class="reference internal" href="([\w.]+\.html)">',raw.decode())))
    if not pages: raise RuntimeError(f'No removed page links: {v}')
    result[v]={'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'pages':['library/'+p for p in pages]}
(ROOT/'data/removed.json').write_text(json.dumps(result,indent=2)+'\n')
