"""Compare documentation-derived selective policy against independent runtime probes.
The probe set is authored, deliberately mixes changing and invariant APIs, not telemetry.
"""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from runtimefork.core import Retrieval,VERSIONS
def evaluate(filename='runtime_probe_results.json'):
    probe=json.loads((ROOT/'data'/filename).read_text())
    runtime={x['version']:x['symbols'] for x in probe}
    engine=Retrieval()
    cases=[]
    for symbol in runtime[VERSIONS[0]]:
        actual=[runtime[v][symbol] for v in VERSIONS]
        if None in actual: continue
        for v,present in zip(VERSIONS,actual):
            cases.append((symbol,v,'answered',present))
        cases.append((symbol,None,'clarify_version' if len(set(actual))>1 else 'answered',actual[0] if len(set(actual))==1 else None))
    rows={}
    for mode in ('selective','latest','time_blind','always_clarify','exact_version','latest_fallback'):
        correct=clarif=unneeded=wrong=asked=answered=0
        for symbol,v,expected,present in cases:
            method=('latest' if v is None else 'exact_version') if mode=='latest_fallback' else mode
            pred=engine.answer(symbol,v,method)
            status=pred['status']
            asked+=status=='clarify_version'
            answered+=status=='answered'
            if status=='clarify_version':
                clarif+=expected=='clarify_version'
                unneeded+=expected!='clarify_version'
            if status=='answered':
                wrong+=pred['indexed']!=present or expected!='answered'
            correct+=status==expected and (status!='answered' or pred['indexed']==present)
        rows[mode]={'correct':correct,'total':len(cases),'accuracy':round(correct/len(cases),4),'clarifications':asked,'necessary_clarifications':clarif,'unnecessary_clarifications':unneeded,'wrong_or_unsafe_assumptions':wrong,'answered':answered}
    mismatches=[]
    for symbol,v,expected,present in cases:
        if v and engine.answer(symbol,v).get('indexed')!=present:
            mismatches.append({'symbol':symbol,'version':v,'runtime_present':present,'indexed':engine.answer(symbol,v).get('indexed')})
    return {'symbols':len(runtime[VERSIONS[0]]),'cases':len(cases),'specified_cases':sum(v is not None for _,v,_,_ in cases),'unspecified_cases':sum(v is None for _,v,_,_ in cases),'runtime_versions':[p['patch'] for p in probe],'policies':rows,'documentation_runtime_mismatches':mismatches,'scope':'Authored diagnostic symbol queries, runtime-probe oracle. No user traffic, no training. Not behavioral compatibility.'}
if __name__=='__main__':
    result=evaluate('holdout_probe_results.json' if '--holdout' in sys.argv else 'runtime_probe_results.json')
    print(json.dumps(result,indent=2))
