#!/usr/bin/env python3
"""Copy research JSON into data/, dropping sources without a real URL and unverified markers."""
import json, os, glob
R='/home/claude/ephraimslaw-research'; D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'data')
def clean(o):
    if isinstance(o,dict):
        if 'sources' in o:
            o['sources']=[s for s in o['sources'] if isinstance(s,dict) and str(s.get('url','')).startswith('http')]
        return {k:clean(v) for k,v in o.items() if not (isinstance(v,str) and v.upper().startswith('UNVERIFIED'))}
    if isinstance(o,list): return [clean(x) for x in o]
    return o
for f in glob.glob(R+'/*.json'):
    try: d=json.load(open(f))
    except Exception as e: print('skip',f,e); continue
    json.dump(clean(d),open(os.path.join(D,os.path.basename(f)),'w'),ensure_ascii=False,indent=1); print('imported',os.path.basename(f))
