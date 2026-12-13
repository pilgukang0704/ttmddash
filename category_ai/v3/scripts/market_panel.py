"""Render a short market comparison without changing the sales forecast."""
from html import escape as e
from urllib.parse import urlencode, urlsplit


def update_coverage(obj):
    """Discard obsolete no-coverage notices only for reports with eligible RED observations."""
    if isinstance(obj,dict):
        return {k:update_coverage(v) for k,v in obj.items()}
    if isinstance(obj,list):
        return [update_coverage(v) for v in obj if not (
            isinstance(v,dict) and v.get("ref")=="market.issue.rednote.status"
            and v.get("value")=="없음")]
    if isinstance(obj,str):
        for notice in ('RedNote(샤오홍슈)는 자료 없음입니다.', 'RedNote(샤오홍슈)는 자료 없음.',
                       'RedNote(샤오홍슈) 자료 없음.', '중국 SNS(샤오홍슈) 자료는 이 팩에 없습니다.'):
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


def representative(r):
    return r['n'] >= 5 and r['authors'] >= 3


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
    if not representative(r):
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
            parts.append(mall_signal(s,r['freq']))
    period='주간' if r['freq']=='weekly' else '월간'
    sold=f"{period} 단품 1위 {brand(p['brand'])}"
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
        elif representative(red):
            title=f"RED {red['n']}건에서 확인한 디자인"
        else:
            title='시즌 내 시장 근거'
    rows,more=[],[]
    (rows if representative(red) else more).append(social('RED',red,urls['red']))
    if tm:rows.append(mall(tm[0],urls['tmall']))
    if not tm:more.append(line(link('티몰',urls['tmall']),'해당 시즌에 일치하는 품목별 순위 없음'))
    if ig['n']:
        (rows if len(rows)<2 and representative(ig) else more).append(social('IG',ig,urls['ig']))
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
        photos.append(photo_card(p,limited=p['source']=='red' and not representative(red),fact=photo_fact(p,r)))
    gallery = ('<div class="mk-gallery">'+''.join(photos)+'</div>') if any(photos) else ''
    window=''
    if r['plan']=='28S' and red['period']:
        window=f'<p class="note mk-period">RED는 판매 기간 중 {span(red["period"])} 수집분만 포함합니다.</p>'
    return (f'<div id="market-signals" class="card mk-panel"><div class="mk-top"><div class="mk-body">'
            f'<span class="mk-tag">{e(r["sales"])} 시장 비교</span><h3>{e(title)}</h3>{"".join(rows)}{window}</div>'
            f'{gallery}</div>'
            f'<details class="brief-more"><summary>채널별 수치와 집계 기준</summary>{"".join(more)}'
            f'<p class="note">Snowflake · {" ".join(note)}</p></details></div>')



def mall_signal(s,freq):
    change=s['change']
    period='주간' if freq=='weekly' else '월간'
    delta='' if change is None else ('전주' if freq=='weekly' else '전월')+f" {change:+.2f}%p"
    return (f"{s['axis']} {e(s['value'])} 판매액 비중 <strong>{s['pct']:.1f}% · {period}</strong> <span>{delta}</span>")


def photo_fact(p,r):
    """Keep the comparison anchored to the selected source and its own denominator."""
    if p['source']=='red':
        red=r['red']
        label=next((t for t in red['terms'] if t['label']==p['label']),None)
        if not representative(red):
            return f"RED는 {red['authors']}개 계정의 게시물 {red['n']}건뿐이어서 착장 예시로만 봅니다."
        if label:
            return f"RED 게시물 {red['n']}건 중 {label['n']}건에서 {label['label']} 유형이 보입니다."
        return f"이 품목의 RED 표본은 게시물 {red['n']}건입니다."
    ref=next((x for x in r['tmall'] if x['code']==p['code'] and x['period'][1]==p['date']),None)
    if not ref:
        return ''
    period="주간" if ref['freq']=='weekly' else "월간"
    if ref['n']==1:
        return "티몰 순위 상품이 1개여서 핏별 선호를 판단하기 어렵습니다."
    if ref['signals']:
        sig=ref['signals'][0]
        return f"티몰 {ref['name']}의 {period} 추정 판매액 중 {sig['value']} 비중은 {sig['pct']:.1f}%입니다."
    return f"티몰 {ref['name']}의 {period} 판매액 순위입니다."


def photo_card(p,label="",limited=False,fact=""):
    url=urlsplit(p['photo'])
    if url.scheme!='https' or url.hostname not in {'static-dashff.fnf.co.kr','img.alicdn.com','gw.alicdn.com'}:
        return ''
    src=e(p['photo'])
    text='RED · '+p['date'][5:].replace('-','.') if p['source']=='red' else f"티몰 단품 {p['pos']}위"
    desc=brand(p['label'])
    if p.get('fit') and p['fit'] not in ('미상','기타','TBA','UNKNOWN'):
        desc+=' · '+e(p['fit'])
    if limited:text+=' · 참고'
    if label:text=label+' · '+text
    return (f'<a href="{src}" data-fact="{e(fact)}" title="{text} · {desc}" target="_blank" rel="noopener noreferrer"><img loading="lazy" alt="{text} · {desc}" referrerpolicy="no-referrer" src="{src}" onerror="this.closest(\'a\').remove()"><small>{text}</small><b>{desc}</b></a>')


# Shared by the item and accessory overview pages. All choices come from the
# two visible product cards and the reviewed photos on this page.
COMPARE_JS = r"""<script>
(()=>{
 function enable(){
  const mk=document.getElementById('market-signals');
  if(!mk||mk.querySelector('.compare-open'))return;
  const cards=[...document.querySelectorAll('#ptH .brief-pair .brief-item, #market-signals .mk-gallery a')];
  if(cards.length<2)return;
  const button=document.createElement('button');
  button.className='compare-open';button.type='button';button.textContent='사진 비교';
  button.setAttribute('aria-haspopup','dialog');
  const bar=document.createElement('div'),tag=mk.querySelector('.mk-tag');
  bar.className='mk-tools';tag.before(bar);bar.append(tag,button);
  button.addEventListener('click',()=>{
   const list=cards.filter(c=>c.isConnected&&c.querySelector('img')).map(el=>{
    const source=el.querySelector('img');
    const label=el.querySelector('b')?.textContent||'';
    const axis=el.querySelector('.pair-cue')?.textContent;
    const note=el.querySelector('small')?.textContent||'';
    const group=el.closest('.brief-pair');
    return {url:source.src,alt:source.alt,desc:group?label:note,fact:el.dataset.fact,
            text:group?[axis,source.alt,note].filter(Boolean).join(' · '):label};
   });
   if(list.length<2)return;
   const dialog=document.createElement('dialog');
   dialog.className='compare-dialog';dialog.setAttribute('aria-label','사진 비교');
   dialog.innerHTML='<header><strong>사진 비교</strong><button type="button">닫기</button></header><div class="compare-two"></div><p></p>';
   const insight=document.querySelector('#ptH .brief-evidence')?.textContent||document.querySelector('#ptH .brief-lead')?.textContent;
   const both=dialog.querySelector('.compare-two');
   const cols=[0,1].map((i)=>{
    const frame=document.createElement('div');
    frame.innerHTML='<select></select><a target="_blank" rel="noopener noreferrer"><img referrerpolicy="no-referrer" alt=""></a><div></div>';
    both.append(frame);
    const sel=frame.querySelector('select');
    sel.setAttribute('aria-label',i?'오른쪽 사진':'왼쪽 사진');
    list.forEach((v,n)=>sel.add(new Option((n+1)+' · '+v.desc,n)));
    return {frame,sel};
   });
   function draw(i,n){
    const {frame,sel}=cols[i], item=list[n], im=frame.querySelector('img');
    const full=item.url.replace(/dims\/resize\/200x200$/,'dims/resize/600x600');
    im.onerror=()=>{im.onerror=null;im.src=item.url};
    im.alt=item.alt;im.src=full;frame.querySelector('a').href=item.url;
    frame.querySelector('div').textContent=item.text;sel.value=n;
    const notes=[...new Set(cols.map(c=>list[c.sel.selectedIndex]?.fact).filter(Boolean))];
    dialog.querySelector('p').textContent=notes.join(' ')||insight;
    cols[1-i].sel.querySelectorAll('option').forEach((o,j)=>o.disabled=j===n);
   }
   cols.forEach(({sel},i)=>{sel.onchange=()=>draw(i,Number(sel.value));draw(i,i)});
   dialog.querySelector('button').onclick=()=>dialog.close();
   dialog.addEventListener('click',ev=>{if(ev.target===dialog)dialog.close()});
   dialog.addEventListener('close',()=>{dialog.remove();button.focus({preventScroll:true})},{once:true});
   document.body.append(dialog);dialog.showModal();
  });
 }
 if(document.querySelector('#market-signals'))enable();
 else document.addEventListener('category-market-ready',enable,{once:true});
})();
</script>"""

COMPARE_CSS = """
.mk-row strong{white-space:nowrap}
#ptH .pair-cue{color:#234896;font-size:12px;font-weight:700;margin:2px 0;overflow-wrap:anywhere}
.mk-tools{display:flex;align-items:center;justify-content:space-between;gap:6px}
.compare-open,.compare-dialog button{cursor:pointer;border:1px solid #c5d3f6;border-radius:18px;padding:4px 11px;background:#f6f9ff;color:#244da6;font:inherit;font-size:12px;font-weight:700;margin-left:10px}
.compare-open:hover,.compare-dialog button:hover{background:#e4edff}
.compare-dialog{width:min(94vw,1080px);max-height:92dvh;border:0;border-radius:18px;padding:clamp(12px,2vw,24px);color:#182956;box-sizing:border-box}
.compare-dialog::backdrop{background:rgba(9,20,48,.66)}
.compare-dialog header{display:flex;justify-content:space-between;align-items:center;font-size:19px;margin-bottom:14px}
.compare-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(8px,2vw,20px)}
.compare-two select{width:100%;font-size:14px;color:#1d2a5b;border:1px solid #dce3f1;border-radius:9px;padding:8px;background:white}
.compare-two img{width:100%;height:min(49vh,42vw);margin:8px 0;object-fit:contain;background:#f6f8fc;border-radius:10px;display:block}
.compare-two>div>div{font-weight:600;font-size:14px;line-height:1.5;word-break:keep-all;overflow-wrap:anywhere}
.compare-dialog p{margin:16px 0 0;font-size:15px;line-height:1.6;padding:10px;background:#f0f5ff;border-radius:10px;word-break:keep-all}
@media(max-width:640px){
 .compare-two select,.compare-two>div>div{font-size:12px}
 .compare-two img{height:min(43vh,64vw)}
 .mk-top:has(.mk-gallery a){display:flex;flex-direction:column;align-items:stretch;gap:8px}
 .mk-top:has(.mk-gallery a)>.mk-body{display:contents}
 .mk-top:has(.mk-gallery a) .mk-gallery{order:1;margin:0 0 5px}
 .mk-top:has(.mk-gallery a) .mk-row,.mk-top:has(.mk-gallery a) .mk-period{order:2}
 .mk-top:has(.mk-gallery a) h3{margin:0 0 2px;font-size:18px}
}
"""

# The two examples in each overview keep their own season, denominators and links.
GROUP_EXAMPLES = {
    'GRP_BAG': ('퀼팅 PU 호보백을 이월하고 쇼퍼에 같은 소재를 적용합니다.',
                '티몰', (('HOB','호보백'),('TOB','토트백'))),
    'GRP_HEADWEAR': ('비니는 Ultra Thick 후속으로, 볼캡은 기본형으로 교체합니다.',
                     'RED', (('BNE','비니'),('UBC','언스트럭처 볼캡'))),
    'GRP_SHOES': ('코트화는 Premium × Height에 집중하고 스니커즈는 Wellness × Low를 먼저 발주합니다.',
                  '티몰', (('LNR','코트화'),('SNK','스니커즈'))),
    'GRP_ETC_ACC': ('양말은 3Pack 후속을 추가하고 금속 참은 인형 키링과 이어머프로 교체합니다.',
                    'RED', (('SOX','양말'),('ETC','가방 장식'))),
}


def group_overview(stem,pack,items,markets):
    lead,channel,examples=GROUP_EXAMPLES[stem]
    main,metrics,rows,pics,more=[],[],[],[],[]
    for code,label in examples:
        info=items[code]
        r=markets[code]
        path=code+'.html'
        pic=info['photo']
        main.append(f'<a class="brief-item" href="{path}"><img src="{e(pic["img"])}" alt="{e(pic["nm"])}">'
                    f'<b>{e(r["sales"])} {label}</b><span class="item-name">{e(pic["nm"])}</span>'
                    f'<small>{e(info["code"])}</small></a>')
        metrics.append(f'<span>{label} 권고<strong>{info["qty"]:,}pcs</strong></span>')
        dest=f'<a href="{path}#market-signals">{label} →</a>'
        if channel=='RED' and representative(r['red']):
            x=r['red']
            term=x['terms'][0]
            rows.append(line(dest,f"{e(term['label'])} <strong>{term['n']}건</strong> / {x['n']}건",
                             f"RED · {x['authors']}개 계정 · {span(x['period'])}"))
        elif channel=='티몰' and r['tmall'] and r['tmall'][0]['signals']:
            x=r['tmall'][0]
            rows.append(line(dest,mall_signal(x['signals'][0],x['freq']),f"티몰 · {span(x['period'])}"))
        else:
            rows.append(line(dest,e(r.get('insight') or info['decision'])))
        source='red' if channel=='RED' else 'tmall'
        photo=next((q for q in r['photos'] if q['source']==source),None)
        if photo:
            pics.append(photo_card(photo,label,fact=photo_fact(photo,r)))
    # Some bag subcategories share BGX. Link that page once, without allocating its volume.
    members=set()
    for sub in pack['subs']:
        for ref in sub.get('pages',[])+sub.get('sections',[]):
            key=ref.split('#')[0]
            if key in items:members.add(key)
    for key in sorted(members,key=lambda x:(markets[x]['plan'],x)):
        r=markets[key]
        more.append(line(f'<a href="{key}.html">{key} →</a>',e(r.get('insight') or items[key]['decision']),
                         f"{e(r['sales'])} 판매 · {e(r['plan'])} 제안"))
    if channel=='RED':
        heading='비니와 볼캡의 대표 착용 방식' if stem=='GRP_HEADWEAR' else '양말과 가방 장식의 착용 사례'
    else:
        heading='호보백과 토트백의 용도별 판매액 비중' if stem=='GRP_BAG' else '코트화와 스니커즈의 라이프스타일별 판매액 비중'
    return (f'<div id="ptH" class="u7sum brief"><div class="brief-copy"><div class="brief-label">27F 상품 제안</div>'
            f'<p class="brief-lead">{e(lead)}</p><div class="brief-metrics">{"".join(metrics)}'
            f'<a href="#market-signals">시장 비교 →</a><a href="#c5">품목별 제안 →</a></div></div><div class="brief-pair">{"".join(main)}</div></div>',
            f'<div id="market-signals" class="card mk-panel"><div class="mk-top"><div class="mk-body">'
            f'<span class="mk-tag">26F 시장 비교 · {channel}</span><h3>{heading}</h3>{"".join(rows)}</div>'
            f'<div class="mk-gallery">{"".join(pics)}</div></div>'
            f'<details class="brief-more"><summary>시즌별 품목 근거와 제안</summary>{"".join(more)}</details></div>')
