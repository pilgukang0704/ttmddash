"""주간 검토 보조 (12/7) — plan_top.lifestyles 의 지역·전체 물량(volume_to·volume_pct)·share_to 가 scale.alloc 계산식과 같은지. share_to 는 정의 차이로 0.5%p 안팎 차이가 원래 있음."""
import json,glob,os,sys,importlib.util as u,io,contextlib
sp=u.spec_from_file_location('s','scripts/scale.py');S=u.module_from_spec(sp);sp.loader.exec_module(S)
bad=[]
for f in sorted(glob.glob('analysis/*.json')):
    st=os.path.basename(f)[:-5]
    if st in('WP','TR_codex','HD_A','HD_B') or st.startswith('GRP'): continue
    an=json.load(open(f,encoding='utf8')); pt=an.get('plan_top') or {}; LS=pt.get('lifestyles') or []
    if not LS: continue
    pk=json.load(open(f'packs/{st}.json',encoding='utf8')); sc=(pk.get('internal') or {}).get('scale')
    if not sc: continue
    with contextlib.redirect_stdout(io.StringIO()):
        try: A=S.alloc(sc,{x['value']:x.get('models_to') or 0 for x in LS},{x['value']:{r:((x.get('regions') or {}).get(r) or {}).get('models_to') for r in('KOR','CHN')} for x in LS},pt.get('cells'))
        except Exception as e: bad.append((st,'alloc 실패',str(e)[:60])); continue
    base={x['value']:x for x in sc['lifestyles']}
    for i,x in enumerate(LS):
        o=A.get(x['value']); b=base.get(x['value'])
        if not o or not b: continue
        if x.get('share_to') is not None and o.get('share_kc') is not None and abs(float(x['share_to'])-o['share_kc'])>0.05:
            bad.append((st,f'lifestyles[{i}]({x["value"]}).share_to',x['share_to'],o['share_kc']))
        tk=0;tb=0
        for r in('KOR','CHN'):
            rr=(x.get('regions') or {}).get(r) or {}; v=o.get(r); bb=b['regions'][r]['vol_base']
            if v is None: continue
            tk+=v; tb+=bb or 0
            if rr.get('volume_to') is not None and abs(float(rr['volume_to'])-v)>0.5: bad.append((st,f'lifestyles[{i}]({x["value"]}).regions.{r}.volume_to',rr['volume_to'],v))
            if rr.get('volume_pct') is not None and bb:
                p=round((v/bb-1)*100,1)
                if abs(float(rr['volume_pct'])-p)>0.05: bad.append((st,f'lifestyles[{i}]({x["value"]}).regions.{r}.volume_pct',rr['volume_pct'],p))
        if x.get('volume_pct') is not None and tb:
            p=round((tk/tb-1)*100,1)
            if abs(float(x['volume_pct'])-p)>0.05: bad.append((st,f'lifestyles[{i}]({x["value"]}).volume_pct',x['volume_pct'],p))
for b in bad: print(*b,sep='\t')
print(len(bad))
