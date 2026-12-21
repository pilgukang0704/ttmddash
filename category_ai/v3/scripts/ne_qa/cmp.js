(()=>{const T=e=>e.innerText.replace(/\s+/g,' ').trim();
document.querySelectorAll('details').forEach(d=>d.open=false);
const r={};['top','c1','c3','c4','c5','c7','apx'].forEach(id=>{const e=document.getElementById(id); r[id]=e?[T(e).length,e.querySelectorAll('img').length]:null;});
r.H=document.body.scrollHeight; r.IMG=document.querySelectorAll('img').length;
r.CLICK=document.querySelectorAll('button.pc,[onclick],a[href^=http]').length;
r.heads=[...document.querySelectorAll('h2,h3,.card.pt .cols b, .hl, .hl0, .dh')].map(h=>T(h).slice(0,80)).filter(x=>x.length>8);
return JSON.stringify(r);})()
