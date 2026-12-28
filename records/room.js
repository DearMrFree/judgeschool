const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],rows=$$('.led li'),N=rows.length;
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]),plain=s=>s.replace(/\\\*/g,'*').replace(/\*\*/g,'');
const load=f=>fetch(f).then(r=>{if(!r.ok)throw 0;return r.json()});let E,P;
const getE=()=>E??=load('emails.json').catch(e=>{E=null;throw e}),getP=()=>P??=load('papers.json').catch(e=>{P=null;throw e});
$('#mb').onclick=e=>{const o=$('#more').classList.toggle('on');e.target.setAttribute('aria-expanded',o)};
const isMail=li=>li.dataset.k==='E',link=li=>'https://judgeschool.org/records/#'+li.id;
function cite(li){const s=li.querySelector('summary'),t=s.querySelector('b').textContent,who=s.querySelector('.tt small').textContent,tm=s.querySelector('time'),day=tm.firstChild.textContent;
  return isMail(li)?`Email from ${who}, “${t},” ${day}, ${tm.querySelector('i').textContent} Pacific. Records of the case of Patrick D., ${link(li)}`:`${t}, ${day}, ${s.querySelector('.pg').textContent} (${who}). Records of the case of Patrick D., ${link(li)}`}
async function fill(li){const d=li.querySelector('.bd');if(d.dataset.ok)return;
  const acts=`<div class="ac">${li.dataset.p?`<a class="btn" href="${li.dataset.p}">Open the scanned pages</a>`:''}<button type="button" class="quiet" data-c="link">Copy link</button><button type="button" class="quiet" data-c="cite">Copy citation</button><a href="${li.dataset.u}">On GitHub</a></div>`;
  if(isMail(li)){d.innerHTML='<p>Opening.</p>';try{d.innerHTML=`<div class="tx">${esc(plain((await getE())[li.id]))}</div>${acts}`}catch{d.innerHTML=`<p>The email did not load. Close this line and open it again.</p>${acts}`;return}}
  else{d.innerHTML=`${acts}<details class="mrd"><summary>Read the words that software read from the pages</summary><div class="tx"></div></details>`;
    d.querySelector('.mrd').addEventListener('toggle',async ev=>{const x=ev.target.querySelector('.tx');if(!ev.target.open||x.textContent)return;x.textContent='Opening.';try{x.textContent=(await getP())[li.id]}catch{x.textContent='';ev.target.open=false}})}
  d.dataset.ok=1}
$('#list').addEventListener('toggle',ev=>{const li=ev.target.parentElement;if(!li.matches('.led li')||!ev.target.open)return;fill(li);history.replaceState(null,'',location.pathname+location.search+'#'+li.id)},true);
$('#list').addEventListener('click',async ev=>{const b=ev.target.closest('button[data-c]');if(!b)return;const li=b.closest('.led li'),t=b.dataset.c==='link'?link(li):cite(li),was=b.textContent;
  try{await navigator.clipboard.writeText(t);b.textContent='Copied'}catch{prompt('Copy this:',t)}setTimeout(()=>b.textContent=was,1800)});
const S={q:'',k:'',v:new Set()};let n=0;
const rx=q=>new RegExp(q.trim().split(/\s+/).map(w=>w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('\\s+'),'i');
function cut(x,r){const m=r.exec(x);if(!m)return'';const a=Math.max(0,m.index-90),z=m.index+m[0].length;return`${a?'… ':''}${esc(x.slice(a,m.index))}<mark>${esc(m[0])}</mark>${esc(x.slice(z,z+130))}${z+130<x.length?' …':''}`}
function sync(){$('#q').value=S.q;$('#k').value=S.k;$$('.chip').forEach(c=>c.setAttribute('aria-pressed',S.v.has(c.dataset.v)));$('#clear').hidden=!(S.q||S.k||S.v.size);
  const u=new URLSearchParams();if(S.q)u.set('q',S.q);if(S.k)u.set('kind',S.k);if(S.v.size)u.set('from',[...S.v].join(''));const s=u.toString();history.replaceState(null,'',location.pathname+(s?'?'+s:'')+location.hash)}
async function apply(){const me=++n,q=S.q.trim(),on=q.length>1;sync();let e,p,r;
  if(on){$('#st').textContent='Searching.';try{[e,p]=await Promise.all([getE(),getP()])}catch{if(me===n)$('#st').textContent='The words did not load. Check your connection and try again.';return}if(me!==n)return;r=rx(q)}
  let np=0,ne=0;for(const li of rows){const m=isMail(li);let ok=(!S.v.size||S.v.has(li.dataset.v))&&(!S.k||(S.k==='P'?!m:S.k===li.dataset.k));li.querySelector('.sn')?.remove();
    if(ok&&on){const x=m?plain(e[li.id]):p[li.id],t=li.querySelector('.tt').textContent;ok=r.test(t)||r.test(x);const c=ok&&cut(x,r);if(c)li.querySelector('.tt').insertAdjacentHTML('beforeend',`<p class="sn">${c}</p>`)}
    li.hidden=!ok;if(ok)m?ne++:np++}
  $$('.mo').forEach(m=>m.hidden=!m.querySelector('li:not([hidden])'));$$('.yr').forEach(y=>y.hidden=!y.querySelector('li:not([hidden])'));
  const t=np+ne;$('#none').hidden=!!t;$('#st').textContent=t===N?`All ${N} are shown, oldest first.`:`${t} of ${N} shown: ${np} paper${np===1?'':'s'} and ${ne} email${ne===1?'':'s'}.`}
let z;$('#q').oninput=ev=>{S.q=ev.target.value;clearTimeout(z);z=setTimeout(apply,220)};$('#k').onchange=ev=>{S.k=ev.target.value;apply()};
$$('.chip').forEach(c=>c.onclick=()=>{S.v.has(c.dataset.v)?S.v.delete(c.dataset.v):S.v.add(c.dataset.v);apply()});
const reset=()=>{S.q='';S.k='';S.v.clear();return apply()};$('#clear').onclick=reset;
const pre={'pickett-emails':'g','beyer-emails':'m','cheteni-emails':'f'};
async function route(){const h=decodeURIComponent(location.hash.slice(1)),el=h&&document.getElementById(h);$$('.led li.at').forEach(l=>l.classList.remove('at'));
  if(pre[h]){S.q='';S.k='E';S.v=new Set([pre[h]]);await apply();$('#ledger').scrollIntoView()}
  else if(el&&el.matches('.led li')){if(el.hidden)await reset();el.classList.add('at');el.querySelector('details').open=true;fill(el);el.scrollIntoView({block:'start'})}
  else if(el&&el.hidden){await reset();el.scrollIntoView()}}
addEventListener('hashchange',route);$$('.go a').forEach(a=>a.addEventListener('click',()=>{if(location.hash===a.hash)route()}));
{const u=new URLSearchParams(location.search);S.q=u.get('q')||'';S.k=u.get('kind')||'';for(const c of u.get('from')||'')if('cmgf'.includes(c))S.v.add(c);apply().then(route)}
