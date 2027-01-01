"""Build structured factual index from public Sphinx inventory metadata."""
import gzip, hashlib, json, sys, zlib, urllib.request
from pathlib import Path
from datetime import datetime, timezone
VERSIONS = ('3.10','3.11','3.12','3.13','3.14')
ROOT = Path(__file__).resolve().parents[1]
def build(cache=None):
    index={}; sources={}
    for v in VERSIONS:
        base=f'https://docs.python.org/{v}/'
        url=base+'objects.inv'
        raw=(Path(cache)/f'python-{v}.inv').read_bytes() if cache else urllib.request.urlopen(url,timeout=30).read()
        a,b,c,d,compressed=raw.split(b'\n',4)
        assert a==b'# Sphinx inventory version 2' and c.decode().strip()==f'# Version: {v}'
        count=0
        for row in zlib.decompress(compressed).decode().splitlines():
            name, kind, priority, uri, display=row.split(' ',4)
            if kind not in {'py:module','py:function','py:class','py:method','py:attribute','py:exception','py:data'} or not uri.startswith('library/'): continue
            if uri.endswith('$'): uri=uri[:-1]+name
            index.setdefault(name,{})[v]=uri
            count+=1
        sources[v]={'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'count':count}
    (ROOT/'data/index.json.gz').write_bytes(gzip.compress((json.dumps(index,sort_keys=True,separators=(',',':'))+'\n').encode(),mtime=0))
    (ROOT/'data/manifest.json').write_text(json.dumps({'sources':sources,'retrieved_utc':datetime.now(timezone.utc).isoformat(),'license':'https://docs.python.org/3/license.html','scope':'library/ Python-domain objects; factual symbol identifiers and doc paths only'},indent=2)+'\n')
if __name__=='__main__': build(sys.argv[1] if len(sys.argv)>1 else None)
