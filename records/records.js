const $=s=>document.querySelector(s),L=[...document.querySelectorAll('.rl li')],esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
let D,get=()=>D??=fetch('text.json').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(e=>{D=null;throw e});
const mo='January February March April May June July August September October November December'.split(' '),nice=d=>{const p=d.split('-');return`${mo[p[1]-1]} ${+p[2]}, ${p[0]}`};
$('#mb').onclick=e=>{const o=$('#more').classList.toggle('on');e.target.setAttribute('aria-expanded',o)};
const plain=s=>s.replace(/\\\*/g,'*').replace(/\*\*/g,'');
const mail=(m,h='')=>`<details class="ml"><summary><time>${nice(m.d)}</time><div><b>${esc(m.t)}</b><small>${esc(m.f)} to ${esc(m.o)}, ${m.c}</small>${h}</div></summary><div class="bd">${esc(plain(m.x))}</div><a class="g" href="${m.u}">On GitHub</a></details>`;
document.querySelectorAll('.em').forEach(d=>d.addEventListener('toggle',async()=>{const b=d.querySelector('div');if(!d.open||b.innerHTML)return;b.textContent='Opening the emails.';try{b.innerHTML=(await get()).emails.filter(m=>m.d.startsWith(d.dataset.y)).map(m=>mail(m)).join('')}catch{b.textContent='The emails did not load. Close this and open it again.'}}));
const re=q=>new RegExp(q.trim().split(/\s+/).map(w=>w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('\\s+'),'i');
function cut(x,r){const m=r.exec(x);if(!m)return'';const a=Math.max(0,m.index-90),z=m.index+m[0].length;return`<p>${a?'… ':''}${esc(x.slice(a,m.index))}<mark>${esc(m[0])}</mark>${esc(x.slice(z,z+130))}${z+130<x.length?' …':''}</p>`}
let n=0;async function run(){const q=$('#q').value.trim(),k=$('#k').value,w=$('#w').value,me=++n,wr=w&&new RegExp(w,'i');
if(q.length<2&&!k&&!w){$('#res').innerHTML='';$('#st').textContent='';$('#list').hidden=false;return}
$('#st').textContent='Searching.';let t;try{t=await get()}catch{if(me===n)$('#st').textContent='The text did not load. Check your connection and try again.';return}if(me!==n)return;
const r=q.length>1&&re(q),o=[];
if(k!=='E')for(const l of L){if(k&&l.dataset.k!==k||wr&&!wr.test(l.dataset.w))continue;const a=l.querySelector('a'),x=t.papers[l.id];if(r&&!r.test(a.textContent)&&!r.test(x))continue;o.push([l.querySelector('time').dateTime,`<div class="hit"><a href="${a.href}">${esc(a.textContent)}</a><small>${esc(l.querySelector('time').textContent)}. ${esc(l.dataset.w)}. ${l.lastChild.textContent}.</small>${r?cut(x,r):''}</div>`])}
const p=o.length;if(!k||k==='E')for(const m of t.emails){if(wr&&!wr.test(m.w+' '+(m.w==='Ms. Beyer’s office'?'beyer':'')))continue;const x=plain(m.x);if(r&&!r.test(m.t)&&!r.test(x))continue;o.push([m.d,mail(m,r?cut(x,r):'')])}
o.sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);const e=o.length-p;$('#st').textContent=o.length?[p&&`${p} paper${p===1?'':'s'}`,e&&`${e} email${e===1?'':'s'}`].filter(Boolean).join(' and ')+', oldest first.':'Nothing matches. Try one word, or choose Everything and Anyone.';$('#res').innerHTML=o.map(x=>x[1]).join('');$('#list').hidden=true}
let z;$('#q').oninput=()=>{clearTimeout(z);z=setTimeout(run,220)};$('#k').onchange=$('#w').onchange=run;
const go={'#pickett-emails':'pickett|swaim','#beyer-emails':'beyer|hubert','#cheteni-emails':'cheteni|rodey'};
function jump(){const w=go[location.hash];if(!w)return;$('#q').value='';$('#k').value='E';$('#w').value=w;run().then(()=>$('#all').scrollIntoView())}
addEventListener('hashchange',jump);document.querySelectorAll('.go a').forEach(a=>a.addEventListener('click',()=>{if(location.hash===a.hash)jump()}));jump();
