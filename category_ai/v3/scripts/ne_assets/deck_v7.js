function imgFail(im){var a=(im.getAttribute('data-alt')||'').split('|').filter(Boolean);if(a.length){im.setAttribute('data-alt',a.slice(1).join('|'));im.src=a[0];}else{var i=document.createElement('i');i.className='noimg';i.textContent='사진 없음';im.replaceWith(i);}}
(function(){
  var W=[].slice.call(document.querySelectorAll('.wrap'));
  function fit(){ var s=Math.min(innerWidth/1640, innerHeight/940); document.querySelectorAll('section').forEach(function(x){x.style.setProperty('--scale',s);}); }
  function fitMx(){ document.querySelectorAll('.mxi').forEach(function(m){ var n=m.children.length; if(!n) return;
      var w=m.clientWidth, h=m.clientHeight, g=3, best=8;
      for(var sz=50; sz>=8; sz--){ var c=Math.max(1,Math.floor((w+g)/(sz+g))); if(Math.ceil(n/c)*(sz+g)-g<=h){ best=sz; break; } }
      m.style.setProperty('--s',best+'px'); }); }
  addEventListener('resize',fit); fit(); fitMx();
  function go(i){ i=Math.max(1,Math.min(W.length,i)); W[i-1].scrollIntoView({behavior:'smooth'}); history.replaceState(null,'','#'+i); }
  document.querySelectorAll('[data-go]').forEach(function(a){ a.onclick=function(){ go(+a.getAttribute('data-go')); }; });
  function cur(){ var y=document.documentElement.scrollTop||document.body.scrollTop; return Math.round(y/innerHeight)+1; }
  var md=document.getElementById('md'), mc=document.getElementById('mc'), mt=document.getElementById('mt');
  function close(){ md.hidden=true; }
  document.getElementById('mx').onclick=close; md.onclick=function(ev){ if(ev.target===md) close(); };
  document.addEventListener('keydown',function(ev){ if(!md.hidden){ if(ev.key==='Escape') close(); return; }
    if(ev.key==='ArrowRight'||ev.key==='ArrowDown'||ev.key==='PageDown'){ev.preventDefault();go(cur()+1);}
    if(ev.key==='ArrowLeft'||ev.key==='ArrowUp'||ev.key==='PageUp'){ev.preventDefault();go(cur()-1);} });
  function esc(t){ return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  document.querySelectorAll('figure.tl').forEach(function(f){ f.onclick=function(){ var d={}; try{d=JSON.parse(f.getAttribute('data-info')||'{}');}catch(e){}
    mt.textContent=d.title||''; mc.innerHTML=(d.img?'<img referrerpolicy="no-referrer" src="'+esc(d.img)+'">':'')+'<table>'+(d.rows||[]).map(function(r){return '<tr><td>'+esc(r[0])+'</td><td>'+esc(r[1])+'</td></tr>';}).join('')+'</table>'
      +(d.link?'<a class="lk" target="_blank" rel="noopener" href="'+esc(d.link)+'">원문 보기 ↗</a>':'');
    md.hidden=false; }; });
  var h=parseInt((location.hash||'').slice(1),10); if(h>1) setTimeout(function(){ W[h-1].scrollIntoView(); },50);
})();
