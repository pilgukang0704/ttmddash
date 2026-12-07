"""주간 검토 보조 (12/7) — 이번 주 바뀐 문장의 숫자가 그 문장 자신의 근거(evidence)·derived 값에 있는지 — 다른 칸 값으로 잘못 짝지은 것 찾기."""
import json,sys,re,os
sys.path.insert(0,'scripts')
# 사용: python -X utf8 scripts/weekly_numcheck.py --prev 2026-11-29 --out review/weekly/<주>/numcheck.tsv STEM ...
#  → 지난주 사본(history/<prev>/analysis)과 다른 문장 속 숫자 중, 그 문장 evidence·derived 값에 없는 것(다른 칸 값 의심)
args=sys.argv[1:]; PREV='2026-11-29'; OUT='numcheck.tsv'
while args and args[0].startswith('--'):
    k,v=args[0],args[1]; args=args[2:]
    if k=='--prev': PREV=v
    elif k=='--out': OUT=v
from validate_analysis import nums_in, known, all_numbers
TEXTK={"text","why","short","line","title","now","next","conclusion","answer","what","read","do","head","body","summary","note","reason","plain"}
def objs(o,p=''):
    if isinstance(o,dict):
        if isinstance(o.get('evidence'),list) and o['evidence']: yield p,o
        for k,v in o.items():
            if k!='evidence': yield from objs(v,f'{p}.{k}')
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from objs(v,f'{p}[{i}]')
def get(o,p):
    try:
        for k in re.findall(r'\.([^.\[]+)|\[(\d+)\]',p):
            o=o[k[0]] if k[0] else o[int(k[1])]
        return o
    except Exception: return None
def texts(o):
    for k,v in o.items():
        if k in TEXTK and isinstance(v,str): yield k,v
out=[]
for st in args:
    a=json.load(open(f'analysis/{st}.json',encoding='utf8'))
    try: h=json.load(open(f'history/{PREV}/analysis/{st}.json',encoding='utf8'))
    except Exception: h={}
    dv=all_numbers(a.get('derived') or [],set())
    for p,o in objs(a):
        ho=get(h,p) or {}
        ev=all_numbers(o['evidence'],set())|dv
        for k,t in texts(o):
            old=ho.get(k) if isinstance(ho,dict) else None
            if old==t: continue
            oldn=set(nums_in(old or ''))
            for n in nums_in(t):
                if n in oldn or abs(n)<=31 and float(n).is_integer(): continue
                if not known(n,ev): out.append(f"{st}\t{p}.{k}\t{n:g}\t{t[:150]}")
print(len(out)); open(OUT,'w',encoding='utf8').write("\n".join(out))
from collections import Counter; print(Counter(x.split('\t')[0] for x in out).most_common())
