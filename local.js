/* What the School uses when it is not open inside claude.ai: your own AI, your browser's voice and ordinary downloads. */
const KEY='judge-school-ai';
let box=null,line=[],now=null;
export const relay={who:''};
try{relay.who=localStorage.getItem(KEY)||''}catch{}
const flat=p=>(typeof p==='string'?p:p.map((m,i)=>i===0?m.content:(m.role==='user'?'\n\nTHE CHALLENGER SAYS NEXT:\n':'\n\nYOU ANSWERED:\n')+m.content).join('')).replaceAll(' (Claude, made by Anthropic)','').replaceAll(': Claude, made by Anthropic.','.');
const make=()=>{box=document.createElement('dialog');box.id='relay';box.setAttribute('aria-labelledby','ry-h');
 box.innerHTML=`<h2 id="ry-h">Ask your own AI</h2><p id="ry-n"></p><ol><li>Copy the question.</li><li>Paste it into any AI you use, in a new chat, without changing it.</li><li>Paste its whole answer here.</li></ol><div class="row"><button type="button" id="ry-c">Copy the question</button></div><details><summary>Read the question first</summary><pre id="ry-q" tabindex="0"></pre></details><label for="ry-w">Which AI answered?</label><input id="ry-w" maxlength="80" placeholder="Name and version"><label for="ry-a">Its answer</label><textarea id="ry-a" rows="8"></textarea><p class="msg" id="ry-m" role="status"></p><div class="row"><button type="button" id="ry-u">Use this answer</button><button type="button" class="quiet" id="ry-x">Cancel</button></div><small>The question goes to the AI that you choose, under its maker’s terms. Judge School does not receive it.</small>`;
 document.body.append(box);const $=i=>box.querySelector('#'+i);
 $('ry-c').onclick=async()=>{try{await navigator.clipboard.writeText($('ry-q').textContent);$('ry-m').textContent='Copied.'}catch{box.querySelector('details').open=true;const r=document.createRange();r.selectNodeContents($('ry-q'));const s=getSelection();s.removeAllRanges();s.addRange(r);$('ry-m').textContent='Your browser blocked copying. The question is selected, so copy it by hand.'}};
 $('ry-u').onclick=()=>{const w=$('ry-w').value.trim(),a=$('ry-a').value.trim();if(!w){$('ry-m').textContent='Name the AI, so that the record is honest.';$('ry-w').focus();return}if(!a){$('ry-m').textContent='Paste the answer first.';$('ry-a').focus();return}
  if(a.includes(now.q.slice(0,60))){$('ry-m').textContent='That is the question, not the answer.';return}
  if(now.end&&!new RegExp(now.end+':[^\\n]*\\s*$').test(a.replace(/\*/g,''))){$('ry-m').textContent=`The answer must end with its ${now.end} line. Ask the AI to finish it.`;return}
  relay.who=w;try{localStorage.setItem(KEY,w)}catch{}const n=now;now=null;n.ok({text:n.key?a:a.replace(/\*\*?/g,'').replace(/\.\s*$/,n.end?'':'.'),truncated:false});next()};
 const stop=()=>{const all=[now,...line].filter(Boolean);now=null;line=[];if(box.open)box.close();all.forEach(x=>x.no('Cancelled. Nothing was recorded.'))};
 $('ry-x').onclick=stop;box.addEventListener('cancel',e=>{e.preventDefault();stop()})};
const next=()=>{if(now)return;now=line.shift()||null;if(!now){if(box?.open)box.close();return}
 if(!box)make();const $=i=>box.querySelector('#'+i),more=line.length;$('ry-q').textContent=now.q;$('ry-a').value='';$('ry-w').value=relay.who;$('ry-m').textContent='';box.querySelector('details').open=false;
 $('ry-n').textContent=(now.key?'The answer holds the sealed key to your examination. Copy it and paste it without reading it. ':'')+(more?`There ${more===1?'is one more question':'are '+more+' more questions'} after this one. Use a new chat for each, so that no answer sees another.`:'');$('ry-n').hidden=!$('ry-n').textContent;
 if(!box.open)box.showModal();box.scrollTop=0;$('ry-c').focus()};
const sample=(p,o={})=>new Promise((ok,no)=>{const q=flat(p),end=[['OUTCOME','OUTCOME: PETITIONER'],['MARKS','MARKS: 3,'],['RESULT','RESULT: PASS or'],['VERDICT','VERDICT: PROFESSOR']].find(x=>q.includes(x[1]))?.[0];line.push({q,ok,no,end,key:q.includes('Return only JSON')});queueMicrotask(next)});
const voice=window.speechSynthesis;
const tts=voice&&{speak:list=>new Promise(done=>{voice.cancel();if(!list.length)return done();list.forEach((x,i)=>{const u=new SpeechSynthesisUtterance(x.text);u.lang='en-US';if(i===list.length-1)u.onend=u.onerror=()=>done();else u.onerror=e=>{if(/cancel|interrupt/.test(e.error))done()};voice.speak(u)})}),stop:()=>voice.cancel()};
const downloads={save:async({filename,data})=>{const u=URL.createObjectURL(data instanceof Blob?data:new Blob([data])),a=document.createElement('a');a.href=u;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),60000)}};
export const local={sample,tts,downloads};
