"""Render a short market comparison without changing the sales forecast."""
from html import escape as e
from urllib.parse import urlencode, urlsplit


def update_coverage(obj):
    """Discard obsolete no-coverage notices only for reports with eligible RED observations."""
    if isinstance(obj,dict):
        return {k:update_coverage(v) for k,v in obj.items()}
    if isinstance(obj,list):
        return [update_coverage(v) for v in obj]
    if isinstance(obj,str):
        for notice in ('RedNote(샤오홍슈)는 자료 없음입니다.', 'RedNote(샤오홍슈)는 자료 없음.',
                       '중국 SNS(샤오홍슈) 자료는 이 팩에 없습니다.'):
            if notice in obj:
                obj=obj.replace(notice,'').strip() or 'RED 착장 사례는 시장 비교에서 확인할 수 있습니다.'
    return obj


def span(period):
    if not period:
        return ''
    first,last=period
    return first.replace('-','.') + (' – '+last[5:].replace('-','.') if first!=last else '')


def brand(value):
    name=value or ''
    return e({'蕉下':'Beneunder','裘真':'추전(裘真)','ARC‘TERYX':'ARC’TERYX'}.get(name,name))


def link(name,url):
    return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(name)} ↗</a>'


def line(name,value,note=''):
    return f'<div class="mk-row"><b>{name}</b><div>{value}'+(f'<small>{note}</small>' if note else '')+'</div></div>'


def social(name,r,url):
    if not r['n']:
        return line(link(name,url),'해당 기간 일치 게시물 없음')
    first=r['terms'][0]
    tied=[t for t in r['terms'] if t['n']==first['n']]
    label=' · '.join(e(t['label']) for t in tied[:2])
    if len(tied)>1:
        label+=(' 등' if len(tied)>2 else '')+' 각'
    n,authors=r['n'],r['authors']
    text=f"{label} <strong>{first['n']}건</strong> / {n:,}건"
    note=f"표본 {authors}개 계정 · {span(r['period'])}"
    if n<5 or authors<3:
        note+=' · 소수 사례'
    return line(link(name,url),text,note)


def mall(r,url,detail=False):
    interval=r['period']
    href=url+'#'+urlencode(dict(p=r['freq'],d=interval[0],i=r['code']))
    label=link('티몰' if not detail else r['name'],href)
    p=r['product']
    parts=[]
    if r['signals'] and r['n']>1:
        for s in r['signals'][:3 if detail else 1]:
            change=s['change']
            delta='' if change is None else ('전주' if r['freq']=='weekly' else '전월')+f" {change:+.2f}%p"
            parts.append(f"{s['axis']} {e(s['value'])} 판매액 비중 <strong>{s['pct']:.1f}%</strong> <span>{delta}</span>")
    sold=f"판매액 1위 {brand(p['brand'])}"
    if p.get('fit') and p['fit']!='미상':
        sold+=' · '+e(p['fit'])
    if p['qty'] is not None:
        sold+=f" · {p['qty']:,.0f}개"
    name=e(r['name'])
    if detail:
        amount=f" · {p['amt']:,.0f}위안" if p['amt'] is not None else ''
        return line(label,'<br>'.join([sold+amount,*parts]),f"{span(interval)} · 순위 상품 {r['n']}개")
    return line(label,' · '.join([name,*(parts or [sold])]),(sold+' · ' if parts else '')+span(interval))


def render(r,urls):
    red,ig,tm,mu,br=r['red'],r['ig'],r['tmall'],r['musinsa'],r['brand']
    title=r.get('insight')
    if not title:
        if tm and tm[0]['signals'] and tm[0]['n']>1:
            s=tm[0]['signals'][0]
            title=f"티몰 {tm[0]['name']} · {s['axis']}별 판매액 1위 {s['value']}"
        elif red['n']:
            title=f"RED {red['n']}건에서 확인한 디자인"
        else:
            title='시즌 내 시장 근거'
    rows=[]
    if red['n']:rows.append(social('RED',red,urls['red']))
    if tm:rows.append(mall(tm[0],urls['tmall']))
    more=[]
    if not red['n']:more.append(social('RED',red,urls['red']))
    if not tm:more.append(line(link('티몰',urls['tmall']),'해당 시즌에 일치하는 품목별 순위 없음'))
    if ig['n']:
        (rows if len(rows)<2 else more).append(social('IG',ig,urls['ig']))
    if mu:
        for i,x in enumerate(mu):
            price=f" · {x['price']:,.0f}원" if x['price'] else ''
            mu_label='무신사' if len(mu)==1 else '무신사 · '+x['code']
            (rows if (len(rows)<2 and i==0) else more).append(line(link(mu_label,urls['musinsa']),
                 f"품목 {x['pos']}위 {brand(x['brand'])}{price}",'남녀 전체 · '+span(x['period'])))
    if br:
        more.append(line(link('브랜드',urls['brand']),f"{e(br['label'])} {br['count']} / {br['n']:,}스타일",
                         f"{br['brands']}개 브랜드 · {br['date'].replace('-','.')} 기준"))
    elif not mu and not ig['n']:
        more.append(line('기타 자료','같은 기간에 비교할 품목 자료 없음'))
    if red['n'] and len(red['terms'])>1:
        more.append(line('RED 착장',' · '.join(e(t['label'])+' '+str(t['n'])+'건' for t in red['terms'])))
    more.extend(mall(x,urls['tmall'],True) for x in tm)
    note=[]
    if red['n'] or ig['n']:
        note.append('SNS는 디자인별로 게시물당 한 번 집계합니다. 한 게시물에 여러 디자인이 있을 수 있습니다.')
    if tm:
        note.append('티몰 비중은 해당 품목 전체 추정 판매액 기준입니다. 상품 순위와 판매량은 같은 기간 상위 상품 기준입니다.')
    if mu:
        note.append('무신사 가격은 순위 집계 당시의 최종가입니다.')
    photos=[]
    for p in sorted(r['photos'],key=lambda p:p['source']):
        url=urlsplit(p['photo'])
        if url.scheme!='https' or url.hostname not in {'static-dashff.fnf.co.kr','img.alicdn.com','gw.alicdn.com'}:
            continue
        src=e(p['photo'])
        text='RED · '+p['date'][5:].replace('-','.') if p['source']=='red' else f"티몰 · {p['pos']}위"
        desc=brand(p['label'])
        photos.append(f'<a href="{src}" title="{text} · {desc}" target="_blank" rel="noopener noreferrer"><img loading="lazy" alt="{text} · {desc}" referrerpolicy="no-referrer" src="{src}" onerror="this.closest(\'a\').remove()"><small>{text}</small><b>{desc}</b></a>')
    return (f'<div id="market-signals" class="card mk-panel"><div class="mk-top"><div class="mk-body">'
            f'<span class="mk-tag">{e(r["sales"])} 시장 비교</span><h3>{e(title)}</h3>{"".join(rows)}</div>'
            f'<div class="mk-gallery">{"".join(photos)}</div></div>'
            f'<details class="brief-more"><summary>채널별 수치와 집계 기준</summary>{"".join(more)}'
            f'<p class="note">Snowflake · {" ".join(note)}</p></details></div>')

