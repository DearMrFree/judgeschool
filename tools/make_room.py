"""Build the Records room from records/records.json and records/text.json.
Usage: python3 tools/make_room.py   (run tools/make_records.py first when the public repository changes)
Writes records/index.html, emails.json, papers.json and records.csv. room.js and room.css are kept by hand."""
import json,re,os,html,hashlib,csv,collections,datetime
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');R=H+'/records/'
G='https://github.com/DearMrFree/fathernewmexico/blob/main/';F='https://fathernewmexico.com/'
MO='January February March April May June July August September October November December'.split();e=html.escape
def nice(d):
    p=d.split('-');return p[0] if len(p)==1 else f'{MO[int(p[1])-1]} {p[0]}' if len(p)==2 else f'{MO[int(p[1])-1]} {int(p[2])}, {p[0]}'
V={'c':'Courts','m':'Beyer','g':'Pickett','f':'Cheteni'}
VL={'c':'Judges and courts','m':'Marci Beyer and her offices, for the mother','g':'The Pickett Law Firm, for the grandparents','f':'Freedom Cheteni, the father, and his lawyers'}
def voice(w):
    w=w.lower()
    return 'g' if 'pickett' in w or 'swaim' in w else 'm' if 'beyer' in w or 'hubert' in w else 'f' if 'cheteni' in w or 'rodey' in w else 'c'
meta=json.load(open(R+'records.json'));T=json.load(open(R+'text.json'));I=[];seen=collections.Counter()
for p in meta['papers']:
    assert p['u'].startswith(G) and p['u'].endswith('.pdf'),p['u']
    i='p-'+p['u'].rsplit('/',1)[1][:-4];seen[i]+=1;assert seen[i]==1,i
    if 'his-draft-court-papers' in p['u']:p['n']=((p.get('n') or '')+' Copy from an email, with no court stamp.').strip()
    I.append(dict(id=i,d=p['d'],s=p['d'].ljust(10,'-')+' 00:00',k=p['k'],v=voice(p['w']),t=p['t'],who=p['w'],n=p.get('n') or '',pg=p['p'],u=p['u'],pdf=F+p['u'][len(G):],x=T['papers'][p['i']]))
for m in T['emails']:
    h=datetime.datetime.strptime(m['c'],'%I:%M %p').strftime('%H%M');v=voice(m['w']);i=f"e-{m['d'].replace('-','')}-{h}{v}";seen[i]+=1
    if seen[i]>1:i+=chr(96+seen[i])
    I.append(dict(id=i,d=m['d'],s=f"{m['d']} {h[:2]}:{h[2:]}",k='E',v=v,t=m['t'],who=f"{m['f']} to {m['o']}",c=m['c'],u=m['u'],x=m['x']))
I.sort(key=lambda r:(r['s'],r['k']=='E'));assert len({r['id'] for r in I})==len(I)
P=[r for r in I if r['k']!='E'];Em=[r for r in I if r['k']=='E'];np,ne,ng=len(P),len(Em),sum(r['pg'] for r in P)
dump=lambda o,f:json.dump(o,open(R+f,'w'),ensure_ascii=False,separators=(',',':'))
dump({r['id']:r['x'] for r in Em},'emails.json');dump({r['id']:r['x'] for r in P},'papers.json')
with open(R+'records.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','date','time_pacific','kind','from_group','from_and_to','title','pages','link','scanned_pages','source'])
    for r in I:w.writerow([r['id'],r['d'],r.get('c',''),'Email' if r['k']=='E' else r['k'],V[r['v']],r['who'],r['t'],r.get('pg',''),'https://judgeschool.org/records/#'+r['id'],r.get('pdf',''),r['u']])
def row(r):
    em=r['k']=='E';day=nice(r['d'])
    return (f'<li id="{r["id"]}" data-v="{r["v"]}" data-k="{e(r["k"])}" data-u="{e(r["u"])}"'+(f' data-p="{e(r["pdf"])}"' if not em else '')+'>'
      f'<details><summary><time datetime="{r["d"]}">{day}'+(f'<i>{r["c"]}</i>' if em else '')+f'</time><span class="tg v{r["v"]}">{V[r["v"]]}</span>'
      f'<span class="tt"><b>{e(r["t"])}</b><small>{e(r["who"])}</small>'+(f'<small class="nt">{e(r["n"])}</small>' if r.get('n') else '')+'</span>'
      f'<span class="pg">{"Email" if em else str(r["pg"])+" page"+"s"*(r["pg"]>1)}</span></summary><div class="bd"></div></details></li>')
years=sorted({r['d'][:4] for r in I});body=''
for y in years:
    body+=f'<section class="yr" id="y{y}"><h3>{y}</h3>'
    keys=[]
    for r in I:
        if r['d'][:4]==y:
            k=r['d'][:7] if len(r['d'])>4 else y+'-00'
            if k not in keys:keys.append(k)
    for k in sorted(keys):
        rs=[r for r in I if (r['d'][:7] if len(r['d'])>4 else r['d']+'-00')==k]
        name=f'{y}, month not given' if k.endswith('-00') else f'{MO[int(k[5:])-1]} {y}'
        body+=f'<div class="mo" id="m-{k}"><h4>{name} <span>{len(rs)}</span></h4><ol class="led">{"".join(row(r) for r in rs)}</ol></div>'
    body+='</section>'
# the case, month by month
cnt=collections.defaultdict(collections.Counter)
for r in I:
    if len(r['d'])>=7:cnt[r['d'][:7]][r['v']]+=1
months=[f'{y}-{m:02d}' for y in range(2009,2014) for m in range(1,13)];M=max(sum(c.values()) for c in cnt.values())
W,BASE,TOP=1180,196,52;cw=W/60;sc=(BASE-TOP)/M;svg=''
for j,k in enumerate(months):
    c=cnt.get(k);x=j*cw
    if k.endswith('-01'):svg+=f'<line x1="{x:.1f}" y1="{BASE}" x2="{x:.1f}" y2="{BASE+10}" class="ax"/><text x="{x+4:.1f}" y="{BASE+26}" class="yl">{k[:4]}</text>'
    if not c:continue
    lab=f'{MO[int(k[5:])-1]} {k[:4]}: '+', '.join(f'{c[v]} {V[v]}' for v in 'cmgf' if c[v]);y=BASE;g=''
    for v in 'cmgf':
        if c[v]:
            hgt=c[v]*sc;y-=hgt;g+=f'<rect x="{x+1.5:.1f}" y="{y:.1f}" width="{cw-3:.1f}" height="{max(hgt-1,1):.1f}" class="v{v}"/>'
    svg+=f'<a href="#m-{k}" aria-label="{lab}"><title>{lab}</title><rect x="{x:.1f}" y="{TOP}" width="{cw:.1f}" height="{BASE-TOP}" fill="transparent"/>{g}</a>'
for n,(k,lab) in enumerate([('2009-11','Guardianship ordered'),('2011-03','Reversed on appeal'),('2012-05','Supreme Court rules for the grandparents'),('2012-10','Guardianship continued')]):
    x=months.index(k)*cw+cw/2;yy=38 if n==2 else 16
    svg+=f'<line x1="{x:.1f}" y1="{yy+6}" x2="{x:.1f}" y2="{BASE}" class="dc"/><text x="{x+6:.1f}" y="{yy+4}" class="dl"{" text-anchor=end" if n==2 else ""}{f" dx=-12" if n==2 else ""}>{lab}</text>'
svg=f'<svg viewBox="0 0 {W} {BASE+34}" role="group" aria-label="Papers and emails in each month, 2009 to 2013. Choose a month to jump to it."><line x1="0" y1="{BASE}" x2="{W}" y2="{BASE}" class="ax"/>{svg}</svg>'
tot=collections.Counter(r['v'] for r in I)
legend=''.join(f'<li><span class="tg v{v}">{V[v]}</span>{VL[v]}: {tot[v]}</li>' for v in 'cmgf')
old=open(H+'/lessons/index.html').read();css=re.search(r'<style>.*?(?=\n\.ls h2)',old,re.S)[0];nav=re.search(r'<nav.*?</nav>',old,re.S)[0];foot=re.search(r'<footer.*?</footer>',old,re.S)[0]
if '../records/' not in nav:nav=nav.replace('<a href="../join/">Join</a>','<a href="../join/">Join</a><a href="../records/">Records</a>',1)
nav=nav.replace('<a href="../records/">Records</a>','<a href="../records/" aria-current="page">Records</a>',1)
pid=lambda d,word:next(r['id'] for r in P if r['d']==d and r['k']=='Orders and opinions' and word in r['t'].lower())
KEY=[('November 4, 2009','Judge Michael T. Murphy makes the grandparents guardians. A second order that day makes the father’s visits depend on releasing his immigration records.','#'+pid('2009-11-04','immigration'),'Read the second order'),
 ('December 4, 2009','Judge Murphy enters an amended guardianship order.','#'+pid('2009-12-04','guardianship'),'Read it'),
 ('March 14, 2011','The Court of Appeals reverses the guardianship.','#'+pid('2011-03-14','opinion'),'Read it'),
 ('May 30, 2012','The New Mexico Supreme Court reverses the Court of Appeals, rules for the grandparents and orders a prompt hearing.','https://app.midpage.ai/document/freedom-c-v-brian-d-891808','Read it'),
 ('October 2, 2012','Judge Nelson J. Goodin continues the guardianship.','#'+pid('2012-10-02','guardianship'),'Read it')]
key=''.join(f'<li><b>{d}</b><span>{s}</span><a href="{u}">{a}</a></li>' for d,s,u,a in KEY)
kinds=''.join(f'<option>{k}</option>' for k in sorted({r['k'] for r in P}))
chips=''.join(f'<button type="button" class="chip" aria-pressed="false" data-v="{v}"><span class="sw v{v}"></span>{V[v]} <i>{tot[v]}</i></button>' for v in 'cmgf')
ver=lambda f:hashlib.sha256(open(R+f,'rb').read()).hexdigest()[:8]
desc=f'{np} court papers and {ne} emails from the case of Patrick D., New Mexico. Every one is listed by date, can be read in place and can be cited by its own link.'
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Records of the case of Patrick D. - Judge School</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{desc}"><link rel="canonical" href="https://judgeschool.org/records/"><meta property="og:title" content="The records of the case of Patrick D."><meta property="og:description" content="{desc}"><meta property="og:image" content="https://judgeschool.org/card.png"><meta property="og:url" content="https://judgeschool.org/records/"><link rel="icon" href="../icon.svg" type="image/svg+xml">{css}</style><link rel="stylesheet" href="room.css?v={ver("room.css")}"></head><body>
{nav}
<main><section class="band b"><div class="in"><h1>The records of the case of Patrick D.</h1><p class="lede">Court orders, filings, briefs, letters and emails from New Mexico, {years[0]} to {years[-1]}. The child’s father is Freedom Cheteni, the founder of Judge School. He posted them so that anyone can check what the courts and the lawyers did.</p><ul class="fact"><li><b>{np}</b>papers</li><li><b>{ng}</b>pages</li><li><b>{ne}</b>emails</li></ul><div class="row"><a class="btn" href="#ledger">Read all {np+ne} in order</a><a class="btn quiet" href="#decided">What the courts decided</a><a class="btn quiet" href="#not-here">What is not here</a></div></div></section>
<section class="band" id="months"><div class="in"><h2>The case, month by month</h2><p>Each column is one month. Its height is the number of papers and emails from that month. Choose a column to read that month. The chart covers 2009 to 2013, when nearly all of them were written.<span class="nar"> On a phone, slide the chart sideways.</span></p><div class="chart">{svg}</div><ul class="legend">{legend}</ul></div></section>
<section class="band leaf" id="decided"><div class="in"><h2>What the courts decided</h2><ul class="key">{key}</ul><p style="margin-top:18px">Third Judicial District Court, No. D-307-DM-2008-01417. Court of Appeals, No. 30,041. Supreme Court, No. 32,944.</p></div></section>
<section class="band" id="ledger"><div class="in"><h2>Every paper and email, in order</h2><p>Open any line to read it. Each one has its own link, so it can be cited.</p>
<div class="find" id="find"><label class="q">Search the words of every page and email<input id="q" type="search" autocomplete="off" placeholder="immigration records"></label><label class="k">Kind<select id="k"><option value="">Papers and emails</option><option value="P">All papers</option>{kinds}<option value="E">Emails</option></select></label><div class="chips" role="group" aria-label="Show only these senders">{chips}<button type="button" id="clear" class="quiet" hidden>Show everything</button></div><p id="st" role="status"></p></div>
<div class="row go"><a class="btn" href="#pickett-emails">{sum(r["v"]=="g" for r in Em)} emails from The Pickett Law Firm</a><a class="btn quiet" href="#beyer-emails">{sum(r["v"]=="m" for r in Em)} from Marci Beyer’s offices</a><a class="btn quiet" href="#cheteni-emails">{sum(r["v"]=="f" for r in Em)} from Freedom Cheteni</a></div>
<noscript><p>This page needs JavaScript to open an email or search. Everything is also on <a href="https://github.com/DearMrFree/fathernewmexico">GitHub</a>.</p></noscript>
<div class="yrs">{"".join(f'<a href="#y{y}">{y}</a>' for y in years)}</div><p id="none" hidden>Nothing matches. Try one word, or choose Show everything.</p>
<div id="list">{body}</div></div></section>
<section class="band leaf" id="not-here"><div class="in two"><div><h2>What is covered</h2><ul><li>The last name, home address and phone of the mother’s family. Published court opinions call them D.</li><li>The child’s middle name, birth date, school, health and activities.</li><li>Social Security, immigration and account numbers.</li><li>Passages about health, or claims of abuse or crime, in emails.</li></ul><p>Each folder on GitHub says exactly what is covered in it.</p></div><div><h2>What is not here</h2><ul><li>One paper from the criminal case about Judge Murphy, because a 2012 order sealed part of that file.</li><li>The court expert’s custody report. The father’s lawyers wrote in 2010 that it had not been filed.</li><li>Mail between the father and his own lawyers, except one 2011 email.</li><li>33 of the father’s emails to the other side’s lawyers.</li><li>The family’s tax, medical and school papers, the child’s birth certificate and family photographs.</li><li>A visiting agency’s notes about the child, and attached files that no one has reviewed.</li></ul><p>Dr. Cheteni asked for all of it to be posted. Claude, the AI model that built this page, declined these and covered more than he asked. <a href="{G}what-claude-published-and-withheld-2026-12-27.pdf">Read the full account</a>.</p></div></div></section>
<section class="band"><div class="in two"><div><h2>How to read these</h2><p>Briefs, letters and emails say what one side claimed. Orders and opinions say what a court decided. Accusations are not findings, and Ms. Beyer, and Mr. Pickett for his clients, denied them.</p><p>This is the founder’s own case, so it is kept apart from the School’s work. It is not a course, and no judge or agent of the School rules on it. One lesson uses <a href="../lessons/#patrick-d">the two published opinions</a>.</p><p>If something here is wrong, <a href="https://github.com/DearMrFree/fathernewmexico/issues">say so on GitHub</a>.</p></div><div><h2>Take a copy</h2><p>Email times are Pacific. The text of the papers was read by software from the scanned pages, so it has errors. The scanned pages are the record.</p><ul><li><a href="records.csv" download>The whole list as a spreadsheet (CSV)</a></li><li><a href="emails.json">The words of every email (JSON)</a></li><li><a href="papers.json">The machine-read words of every paper (JSON)</a></li><li><a href="https://github.com/DearMrFree/fathernewmexico">Every file, on GitHub</a></li></ul></div></div></section></main>
{foot}<script src="room.js?v={ver("room.js")}"></script><script type="module" src="../count.js"></script></body></html>'''
page=re.sub(r'<script src="records\.js[^>]*></script>','',page);assert '—' not in page
open(R+'index.html','w').write(page);print(np,ng,ne,len(page),M,dict(tot))
