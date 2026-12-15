"""Read the five released market sources from Snowflake for category AI.

Use --pull to refresh all sources, then build_site.py. Only curated evidence images
are exported. Warehouse IDs and unreviewed candidate rows stay in the local cache.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import re
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'review' / 'market_source'
OUTPUT = ROOT / 'plan' / 'market_signals.json'
CURATED = ROOT / 'plan' / 'market_media.json'
DB = 'FNF.ORG_MLB_AX.'
LINKS = {
    'red': 'https://static-dashff.fnf.co.kr/mlb_ax/rednote_dashboard/site/index.html',
    'ig': 'https://static-dashff.fnf.co.kr/mlb_ax/trend_dashboard/site/index.html',
    'tmall': 'https://static-dashff.fnf.co.kr/mlb_ax/tmall_rank/index.html',
    'musinsa': 'https://static-dashff.fnf.co.kr/mlb_ax/musinsa_rank/site/index.html',
    'brand': 'https://static-dashff.fnf.co.kr/mlb_ax/brand_crawling/site/index.html',
}


def queries():
    # Both released social views already resolve design overrides and exclude held posts.
    social = """select item_code code,published_date day_kst,post_id pid,sha2(username,256) creator,
        design_type_key term,design_type_label label,design_confidence conf,fit,garment_length length_label,
        {photo}
        from {source}
        where is_design_trend_eligible and not coalesce(is_not_visible,false)
        and design_confidence>=0.70 and design_type_key is not null and design_type_label is not null
        and ((upper(parent_kind)='APPAREL' and presentation_context='worn')
        or (upper(parent_kind)='ACC' and presentation_context in ('worn','held','carried')))
        and published_date between %s and %s and username is not null
        {dedup}"""
    yield 'red', social.format(source=DB+'V_XHS_TREND_ITEM', photo='asset_id aid,media_url photo,item_id iid', dedup='')
    yield 'ig', social.format(source=DB+'V_TREND_ITEM',photo='asset_id aid',dedup='''
        qualify row_number() over (partition by post_id,item_code,design_type_key
        order by design_confidence desc,asset_index,item_id)=1''')
    yield 'tmall', f"""select item_code code,item_name,period_type freq,start_date start_at,end_date end_at,
        rank pos,prdt_id sku,brand,sale_amt amt,sale_qty qty,avg_price,main_img_url photo,product_url,
        fit_cd fit,len_cd length_label,lfstl_cd life,adult_kids_cd audience
        from {DB}V_TMALL_RANKING_LABEL where start_date>=%s and end_date<=%s
        and end_date<=sale_max_date and period_type in ('weekly','monthly')
        and not endswith(item_code,':ALL') and rank between 1 and 20"""
    yield 'labels', f"""select item_code code,period_type freq,start_date start_at,end_date end_at,
        label_key axis,label_value label,sale_share share,prev_sale_share prev_share,share_diff_pp diff,
        sale_amt amt,product_count n
        from {DB}V_TMALL_LABEL_SHARE where start_date>=%s and end_date<=%s and end_date<=sale_max_date
        and period_type in ('weekly','monthly') and not endswith(item_code,':ALL')
        and label_key in ('FIT_CD','LEN_CD','LFSTL_CD','SCENE_CD','FABRIC_GRP_CD')"""
    yield 'musinsa', f"""select item_code code,period_date day_kst,period_type freq,item_rank pos,goods_no sku,
        brand_name brand,final_price price
        from {DB}V_MUSINSA_RANKING where gf='A' and period_date between %s and %s
        and period_type in ('weekly','monthly') and item_rank between 1 and 20 and item_code is not null
        qualify row_number() over (partition by period_type,period_date,item_code,goods_no
        order by item_rank,rank,category_code)=1"""
    yield 'brand', f"""select item_code code,catalog_season season,brand,
        coalesce(nullif(style_group_id,''),product_id) style_id,design_type_label label,
        design_type_key term,to_date(last_seen_at) day_kst from {DB}V_BRAND_PRODUCT
        where catalog_presence in ('current_new','current_carryover') and catalog_season is not null
        and duplicate_listing_of is null and design_confidence>=0.70 and design_type_key is not null
        and design_type_label is not null and to_date(last_seen_at) between %s and %s
        qualify row_number() over (partition by catalog_season,brand,item_code,coalesce(nullif(style_group_id,''),product_id)
        order by design_confidence desc,last_seen_at desc,product_id)=1"""


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj, ensure_ascii=False, separators=(',',':')), encoding='utf8')
    temp.replace(path)


def pull(start, end):
    sys.path.insert(0, str(ROOT.parents[1] / 'hub'))
    import sf
    import snowflake.connector
    batch = {}
    with closing(sf.connect()) as db, closing(db.cursor(snowflake.connector.DictCursor)) as cursor:
        for name, sql in queries():
            cursor.execute(sql, (start, end))
            rows = [{k.lower(): v.isoformat() if isinstance(v, dt.date) else v if isinstance(v, (str,int,type(None))) else float(v)
                     for k,v in row.items()} for row in cursor]
            if not rows:
                raise ValueError(f'No rows for {name} in {start}..{end}')
            batch[name] = rows
            print(name, len(rows), flush=True)
    write(CACHE/'latest.json', dict(start=start,end=end,
          pulled=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec='seconds'),rows=batch))
    return batch


# The reporting keys are assigned upstream, including material and construction overrides.
# The two cap structures have one joint Tmall series. Never apportion that total.
def key(value):
    return (value or '').replace(' ','').upper()


def season_meta(stem):
    meta = read(ROOT/'packs'/f'{stem}.json')['meta']
    s = meta['seasons']
    start, end = s['windows']['instagram']
    return start, end, s['sales'], s['plan']


def codes(stem, acc):
    code = stem.split('_')[0]
    return [key(s) for s in acc.get(stem, 'KC · KP' if code == 'SWT' else code).split(' · ')]


def by_code(rows):
    result = collections.defaultdict(list)
    for row in rows:
        result[key(row['code'].split(':')[-1])].append(row)
    return result


def best_terms(rows, limit=3):
    support = collections.defaultdict(set)
    creators = collections.defaultdict(set)
    names = {}
    for row in rows:
        term = row['term']
        support[term].add(row['pid'])
        creators[term].add(row['creator'])
        names[term] = row['label']
    order = sorted(support,key=lambda k:(-len(support[k]),-len(creators[k]),k))
    return [dict(key=k,label=names[k],n=len(support[k]),authors=len(creators[k])) for k in order[:limit]]


def social(rows, period):
    return dict(period=period, n=len({r['pid'] for r in rows}),
                authors=len({r['creator'] for r in rows}), terms=best_terms(rows))


def period_rows(rows, start, end, source):
    # Use one complete latest interval per season. Do not mix weekly and monthly sales.
    dated = []
    for row in rows:
        if source=='tmall':
            first,last = row['start_at'],row['end_at']
        else:
            first = row['day_kst']
            if row['freq']=='monthly':
                import calendar
                last = first[:8]+str(calendar.monthrange(int(first[:4]),int(first[5:7]))[1])
            else:
                last = first  # the date of a Musinsa ranking observation
        if start<=first and last<=end:
            dated.append(((last,row['freq']=='weekly',first),row))
    if not dated:
        return [],None
    picked = max(k for k,_ in dated)
    return [r for k,r in dated if k==picked], [picked[2],picked[0]]


AXES = {'FIT_CD':'핏','LEN_CD':'기장','LFSTL_CD':'라이프스타일','SCENE_CD':'착용 상황','FABRIC_GRP_CD':'소재군'}
UNKNOWN = {'미상','UNKNOWN','OTHER','그 외','기타','N/A','TBA',''}


def tmall_view(rows, labels):
    ranked=sorted(rows,key=lambda r:r['pos'])
    first=ranked[0]
    code=first['code']
    if first['pos']!=1 or len({r['sku'] for r in ranked})!=len(ranked):
        raise ValueError('Check Tmall ranking '+code)
    signals=[]
    for axis,name in AXES.items():
        group=[r for r in labels if r['axis']==axis and r['code']==code and r['freq']==first['freq']
               and r['start_at']==first['start_at'] and r['end_at']==first['end_at'] and r['share'] is not None]
        if not group:
            continue
        known=[r for r in group if (r['label'] or '').strip().upper() not in UNKNOWN]
        if not known or sum(r['share'] for r in known)<.50:
            continue
        lead=max(known,key=lambda r:(r['share'],r['label']))
        if lead['share']<=0 or lead['share']>1:
            continue
        signals.append(dict(axis=name,value=lead['label'],pct=round(lead['share']*100,1),
                            change=lead['diff'] if lead['prev_share'] is not None else None))
    return dict(code=code,name='볼캡 전체' if code=='Headwear:BALLCAP' else first['item_name'],
                freq=first['freq'],period=[first['start_at'],first['end_at']], signals=signals,
                product={k:first[k] for k in ('sku','brand','amt','qty','avg_price','fit','length_label','life')},
                n=len(ranked))


def make_season(data, meta):
    start,end,sales,plan=meta
    part={'sales':sales,'plan':plan,'periods':{}}
    for source in ('red','ig'):
        rows=[r for r in data[source] if start<=r['day_kst']<=end]
        dates=[r['day_kst'] for r in rows]
        part[source]=by_code(rows)
        part['periods'][source]=[min(dates),max(dates)] if dates else []
    for source in ('tmall','musinsa'):
        part[source]={}
        part['periods'][source]={}
        for code, observations in by_code(data[source]).items():
            rows,interval=period_rows(observations,start,end,source)
            if rows:
                part[source][code]=rows
                part['periods'][source][code]=interval
    part['labels']=by_code(data['labels'])
    season=sales[:3]+('W' if sales.endswith('F') else 'S')
    part['brand']=by_code(r for r in data['brand'] if r['season']==season and start<=r['day_kst']<=end)
    return part


def make_category(stem, part, acc, curated):
    route=codes(stem,acc)
    periods=part['periods']
    def items(source):
        return [r for code in route for r in part[source].get(code,[])]
    red,ig=items('red'),items('ig')
    result={'sales':part['sales'],'plan':part['plan'],'red':social(red,periods['red']),
            'ig':social(ig,periods['ig']),'tmall':[], 'musinsa':[], 'brand':None, 'photos':[]}
    if red:
        term=result['red']['terms'][0]['key']
        result['ig']['red_matches']=len({r['pid'] for r in ig if r['term']==term})
    t_codes=list(dict.fromkeys('BALLCAP' if c in ('STRUCTUREDBALLCAP','UNSTRUCTUREDBALLCAP') else c for c in route))
    selected_tm=[]
    for code in t_codes:
        ranked=part['tmall'].get(code)
        if ranked:
            result['tmall'].append(tmall_view(ranked,part['labels'].get(code,[])))
            selected_tm.extend(ranked)
    for code in route:
        mu=part['musinsa'].get(code,[])
        if mu:
            first=min(mu,key=lambda r:(r['pos'],r['sku']))
            result['musinsa'].append(dict(code=first['code'],period=periods['musinsa'][code],freq=first['freq'],
                  pos=first['pos'],sku=first['sku'],brand=first['brand'],price=first['price']))
    brand=items('brand')
    result['tmall'].sort(key=lambda v:(v['period'][1],bool(v['signals'])),reverse=True)
    if brand:
        group=collections.defaultdict(set)
        for r in brand:
            group[r['label']].add((r['brand'],r['style_id']))
        label=min(group,key=lambda k:(-len(group[k]),k))
        result['brand']=dict(n=len({(r['brand'],r['style_id']) for r in brand}),label=label,
                             brands=len({r['brand'] for r in brand}),count=len(group[label]),
                             date=max(r['day_kst'] for r in brand))
    photos=result['photos']
    # Keep a reviewed photo only while the identical asset, URL and observation are in the current release.
    for ref in curated.get(stem,[]):
        if ref['source']=='red':
            match=next((r for r in red if r['iid']==ref['id'] and r['photo']==ref['photo']
                        and r['term']==ref['term']),None)
            if match and not any(p.get('post')==match['pid'] for p in photos):
                photos.append(dict(source='red',photo=match['photo'],post=match['pid'],asset=match['aid'],
                                   label=match['label'],date=match['day_kst']))
        elif ref['source']=='tmall':
            match=next((r for r in selected_tm if r['sku']==ref['id'] and r['photo']==ref['photo'] and r['code']==ref['code']),None)
            if match and not any(p.get('sku')==match['sku'] for p in photos):
                photos.append(dict(source='tmall',photo=match['photo'],sku=match['sku'],code=match['code'],
                                   label=match['brand'],pos=match['pos'],date=match['end_at'],fit=match.get('fit')))
    return result,red,selected_tm


def fingerprint(report):
    facts = {k:report[k] for k in ('sales','plan','red','ig','tmall','musinsa','brand')}
    return hashlib.sha256(json.dumps(facts,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def build(data, metas, acc, media):
    groups={k:make_season(data,k) for k in set(metas.values())}
    file=ROOT/'plan'/'market_focus.json'
    focus=read(file) if file.exists() else {}
    reports={}
    for stem,meta in metas.items():
        r=reports[stem]=make_category(stem,groups[meta],acc,media)[0]
        entry=focus.get(stem,{})
        # A market comparison can cite our sales too. Do not reuse it across sales updates.
        if entry.get('basis_sha256'):
            layout=ROOT/'analysis'/'layout'/f'{stem}.json'
            content=read(layout) if layout.exists() else read(ROOT/'analysis'/f'{stem}.json').get('layout',{})
            brief=content.get('ui',{}).get('v47',{}).get('focus',{})
            if (entry.get('as_of')!=brief.get('as_of') or
                    entry['basis_sha256']!=hashlib.sha256(brief.get('basis','').encode()).hexdigest()):
                continue
        if entry.get('source')==fingerprint(r):
            r['insight']=entry['insight']
    return reports


def main():
    import build_site
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pull',action='store_true')
    args=cli.parse_args()
    stems=[f.stem for f in sorted((ROOT/'analysis').glob('*.json')) if (ROOT/'packs'/f.name).exists()
           and f.stem not in ('HD_A','HD_B','TR_codex') and not f.stem.startswith(('GRP_','_'))]
    metas={k:season_meta(k) for k in stems}
    first=min(m[0] for m in metas.values())
    last=max(m[1] for m in metas.values())
    if args.pull:
        pull(first,last)
    raw=read(CACHE/'latest.json')
    if raw['start']>first or raw['end']<last:
        raise SystemExit("Refresh market sources with --pull")
    media=read(CURATED) if CURATED.exists() else {}
    result=build(raw['rows'],metas,build_site.ACC_TYPE1,media)
    write(OUTPUT,dict(pulled=raw['pulled'],sources=LINKS,categories=result))
    print('reports',len(result),'photos',sum(len(v['photos']) for v in result.values()))
    for src in ('red','ig','tmall','musinsa','brand'):
        print(src,sum(bool(v[src]['n'] if src in ('red','ig') else v[src]) for v in result.values()))


if __name__=='__main__':
    main()

