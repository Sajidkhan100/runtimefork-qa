"""Version-sliced symbol retrieval; deterministic citation-backed responses."""
import gzip
import json
import re
from pathlib import Path

VERSIONS = ("3.10", "3.11", "3.12", "3.13", "3.14")
ROOT = Path(__file__).resolve().parents[2]
NOTE = "Documentation index membership is not proof of runtime availability or behavior; removed APIs may retain tombstone pages."

class Retrieval:
    def __init__(self, source=ROOT / "data/index.json.gz"):
        with gzip.open(source, "rt", encoding="utf-8") as f:
            self.index = json.load(f)
        self.removed = json.loads((ROOT/"data/removed.json").read_text())
        self.lower = {}
        self.short = {}
        for key in self.index:
            self.lower.setdefault(key.lower(), []).append(key)
            self.short.setdefault(key.split(".")[-1].lower(), []).append(key)

    def resolve(self, query):
        # Longest exact dotted mention wins only if unique; multiple different
        # relevant qualified mentions are ambiguous, not silently dropped.
        terms = re.findall(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", query)
        qualified = set()
        for t in terms:
            if "." in t:
                qualified.update([t] if t in self.index else self.lower.get(t.lower(), []))
        if qualified:
            return sorted(qualified)
        if len(terms) == 1:
            return [terms[0]] if terms[0] in self.index else sorted(self.lower.get(terms[0].lower(), self.short.get(terms[0].lower(), [])))
        # Require qualified symbols in prose; prevents words like 'copy' or
        # 'type' from accidentally becoming a chosen API.
        return []

    def answer(self, query, version=None, mode="selective"):
        if not isinstance(query, str) or not query.strip() or len(query)>300:
            raise ValueError("Query must contain 1–300 characters.")
        if version not in (None,*VERSIONS):
            raise ValueError("Unsupported Python version.")
        if mode not in ("selective","latest","always_clarify","time_blind","exact_version"):
            raise ValueError("Unknown retrieval mode.")
        candidates = self.resolve(query)
        if len(candidates)!=1:
            return {"status":"unknown_symbol" if not candidates else "ambiguous_symbol", "candidates":candidates[:30], "note":NOTE}
        symbol=candidates[0]
        records=self.index[symbol]
        matrix={v:{"indexed": v in records and records[v].split("#")[0] not in self.removed.get(v,{}).get("pages",[]), "removed": v in records and records[v].split("#")[0] in self.removed.get(v,{}).get("pages",[]), "citation": f"https://docs.python.org/{v}/{records[v]}" if v in records else f"https://docs.python.org/{v}/objects.inv"} for v in VERSIONS}
        status="answered"
        scope=version
        if mode=="latest":
            scope=VERSIONS[-1]
        elif mode=="time_blind":
            scope=next(v for v in VERSIONS if v in records)
        elif not version and (mode in ("always_clarify","exact_version") or len({row["indexed"] for row in matrix.values()})>1):
            status="clarify_version"
        selected = matrix[scope]["indexed"] if scope else (True if status=="answered" else None)
        if status=="clarify_version":
            message=f"Which Python minor version are you using? {symbol} has differing documentation coverage."
        elif scope:
            message=f"{symbol} is {'listed as removed' if matrix[scope]['removed'] else 'actively indexed' if selected else 'not indexed'} in the Python {scope} documentation."
        else:
            message=f"{symbol} appears in every supported documentation inventory outside removed-module pages."
        return {"status":status,"symbol":symbol,"selected_version":scope,"indexed":selected,"versions":matrix,"message":message,"note":NOTE}
