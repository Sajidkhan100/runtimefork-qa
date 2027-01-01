"""Probe curated allowlisted symbols on local interpreters, never user input."""
import importlib, json, sys, warnings
from pathlib import Path
warnings.simplefilter('ignore')
symbols=json.loads((Path(__file__).parent/('holdout_symbols.json' if '--holdout' in sys.argv else 'probe_symbols.json')).read_text())
def probe(name):
    parts=name.split('.')
    for cut in range(len(parts),0,-1):
        try:
            obj=importlib.import_module('.'.join(parts[:cut]))
        except ModuleNotFoundError as exc:
            # Treat unrelated dependency errors as unknown.
            if exc.name not in ['.'.join(parts[:i]) for i in range(1,cut+1)]:
                return None
            continue
        except ImportError:
            return None
        try:
            for attr in parts[cut:]: obj=getattr(obj,attr)
            return True
        except AttributeError: return False
    return False
print(json.dumps({'version':'.'.join(map(str,sys.version_info[:2])), 'patch':sys.version.split()[0], 'symbols':{s:probe(s) for s in symbols}},sort_keys=True))
