(()=>{const out=[];const T=e=>e.innerText.replace(/\s+/g,' ').trim();
const secs=['top','neStory','c1','c3','c4','c5','c7','apx'];
document.querySelectorAll('details').forEach(d=>d.open=false);
const vis={};secs.forEach(id=>{const e=document.getElementById(id); if(e) vis[id]=[T(e).length, e.querySelectorAll('img').length, e.getBoundingClientRect().height|0];});
document.querySelectorAll('details').forEach(d=>d.open=true);
const all={};secs.forEach(id=>{const e=document.getElementById(id); if(e) all[id]=T(e).length;});
out.push('SEC closed[chars,imgs,h] / opened chars');secs.forEach(id=>out.push(id+' '+JSON.stringify(vis[id])+' / '+all[id]));
// top-level blocks per part
['c1','c3','c4','c5','c7'].forEach(id=>{const e=document.getElementById(id); if(!e) return; out.push('== '+id);
 e.querySelectorAll(':scope .sec, :scope > details, :scope .card.pt, :scope .ncard').forEach(b=>{ if(b.parentElement.closest('.sec,.card.pt,.ncard')&&!b.matches('.sec')) return;
  const h=(b.querySelector('h2,h3,.sec-h,summary,.hl,b')||{innerText:''}).innerText.replace(/\s+/g,' ').slice(0,60);
  const tb=b.querySelectorAll('table tr').length, im=b.querySelectorAll('img').length, ch=T(b).length;
  out.push(['  ',b.tagName,b.id||b.className.split(' ')[0],'ch',ch,'tr',tb,'img',im,'|',h].join(' '));});});
return out.join('\n');})()
