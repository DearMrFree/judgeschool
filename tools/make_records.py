"""Build records/ from the public repository DearMrFree/fathernewmexico.
Usage: python3 tools/make_records.py <clone of fathernewmexico> <folder of page text>
Only files that are already public there are read.
Then run tools/make_room.py, which builds the page people see."""
import hashlib,json,re,sys,os,glob,html,subprocess
R,T=sys.argv[1:3];H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');G='https://github.com/DearMrFree/fathernewmexico/blob/main/'
MO='January February March April May June July August September October November December'.split()
def nice(d):
    p=d.split('-')
    return p[0] if len(p)==1 else f'{MO[int(p[1])-1]} {p[0]}' if len(p)==2 else f'{MO[int(p[1])-1]} {int(p[2])}, {p[0]}'
KIND={'trial-court-orders-2009-2012':'Orders and opinions','trial-court-filings-2009-2012':'Court filings','pickett-law-firm-court-papers-2009-2012':'Court filings','appeal-briefs-2010-2011':'Appeal papers','his-appeal-papers-2010-2012':'Appeal papers','law-firm-letters-and-drafts-2009-2012':'Letters and drafts','more-law-firm-letters-2009-2012':'Letters and drafts','his-draft-court-papers-2009-2012':'Court filings','immigration-records-2009':'Immigration records'}
P=[]
for d,k in KIND.items():
    s=open(f'{R}/{d}/README.md').read()
    for f in sorted(glob.glob(f'{R}/{d}/*.pdf')):
        b=os.path.basename(f);n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout)[1])
        w='';t='';note=''
        for l in s.split('\n'):
            if l.startswith('|') and f']({b})' in l:
                c=[x.strip() for x in l.strip('|').split('|')];i=next(i for i,x in enumerate(c) if f']({b})' in x)
                m=re.match(r'\[(.+?)\]\([^)]*\)(.*)$',c[i]);t=m[1];note=m[2].lstrip('., ').strip()
                if d=='appeal-briefs-2010-2011':w='Mr. Pickett';t+=', '+('Supreme Court' if 'supreme' in b or 'cert' in b else 'Court of Appeals');note=''
                elif len(c)>3:w=c[2]
        if b.startswith('immigration-court'):t,w='Immigration court order on a lawyer’s request to withdraw','Immigration judge'
        if b.startswith('immigration-foia'):t,w='Letters and release forms about his immigration file','Hubert & Hernandez, EOIR and Freedom Cheteni'
        assert t,f
        dm=re.match(r'(\d{4}(?:-\d\d(?!\d))?(?:-\d\d)?)(?=-)',b);dt=dm[1] if dm else {'immigration-court-order-2009-05-19.pdf':'2009-05-19','immigration-foia-letters-2009.pdf':'2009-06'}[b]
        if d.startswith('law-firm-letters') and 'draft' in b and dt=='2009':dt='2009-10-28' if 'august-31' not in b else '2009'
        kk=k
        if re.search(r'^Judge|^Immigration judge|^Court of|^Supreme',w) or k=='Orders and opinions':kk='Orders and opinions'
        if k=='Orders and opinions' and not w.startswith('Judge'):w='Judge '+w
        if 'argument-calendar' in b:kk='Appeal papers'
        if b=='2011-03-14-court-of-appeals-opinion.pdf':t='Court of Appeals opinion, in the father’s favor'
        if b.endswith('mandate.pdf'):t='Supreme Court mandate'
        w={'Judge Murphy':'Judge Michael T. Murphy','Judge Palomino':'Judge Jacinto Palomino','Judge Goodin':'Judge Nelson J. Goodin'}.get(w,w);note=note.replace('My copy','This copy')
        if b.startswith('immigration'):kk='Immigration records'
        x=' '.join(open(q).read() for q in sorted(glob.glob(f'{T}/{d}~{b[:-4]}-*.txt')));x=re.sub(r'\s+',' ',x).strip();assert len(x)>200 or 'request-for-hearing' in b or n<3,(b,len(x))
        note=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',note);note=note[:1].upper()+note[1:]
        P.append(dict(d=dt,k=kk,t=t.replace('**',''),n=note,w=w.replace('Mr. Pickett','Mark Pickett').replace('Ms. Beyer','Marci Beyer').replace('Dr. Cheteni','Freedom Cheteni').replace('Mr. Swaim','Stephen Swaim').replace('His lawyers','His lawyers, the Rodey firm'),p=n,u=G+f'{d}/{b}',x=x))
E=[]
def add(f,w):
    for b in re.split(r'\n### ',open(f'{R}/{f}').read())[1:]:
        h,_,r=b.partition('\n');m=re.match(r'(\d+)\. \w+, (\w+) (\d+), (\d{4}), (.+)',h)
        fr=re.search(r'\*\*From:\*\* (.*?)\s*\n',r);to=re.search(r'\*\*To:\*\* (.*?)\s*\n',r);su=re.search(r'\*\*Subject:\*\* (.*?)\s*\n',r)
        E.append(dict(d=f'{m[4]}-{MO.index(m[2])+1:02d}-{int(m[3]):02d}',c=m[5],w=w,f=fr[1],o=to[1] if to else 'Freedom Cheteni',t=su[1],x=re.split(r'\n## ',r.split('\n\n',2)[-1])[0].strip(),u=G+f+'#'+re.sub(r'[^\w\- ]','',h.lower()).replace(' ','-')))
add('law-firm-emails-2010-2012/README.md','Ms. Beyer’s office');add('law-firm-emails-2010-2012/pickett-law-firm-2009-2013.md','The Pickett Law Firm');add('law-firm-emails-2010-2012/hubert-hernandez-2009-2010.md','Hubert & Hernandez')
for y in('2009-2010','2011','2012-2013','more-emails-2009-2026'):add(f'his-emails-2009-2013/{y}.md','Freedom Cheteni')
for b in re.split(r'\n### ',open(f'{R}/law-firm-emails-2010-2012/pickett-law-firm-2013.md').read())[1:]:
    h,_,r=b.partition('\n');E.append(dict(d='2013-08-12',c=h.strip(),w='The Pickett Law Firm',f='Mark Pickett',o='Freedom Cheteni',t=re.search(r'\*\*Subject:\*\* (.*)',r)[1].strip(),x=r.split('\n\n',2)[-1].strip(),u=G+'law-firm-emails-2010-2012/pickett-law-firm-2013.md'))
for b in re.split(r'\n### ',open(f'{R}/his-emails-may-2011.md').read())[1:]:
    h,_,r=b.partition('\n');m=re.match(r'May (\d+), 2011, (\S+ [AP]M), to (.+)',h);E.append(dict(d=f'2011-05-{m[1]}',c=m[2],w='Freedom Cheteni',f='Freedom Cheteni',o=m[3].split(',')[0],t=re.search(r'\*\*Subject:\*\* (.*)',r)[1].strip(),x=r.split('\n\n',2)[-1].strip(),u=G+'his-emails-may-2011.md'))
P.sort(key=lambda r:(r['d'],r['t']));t24=lambda c:(lambda h,m,a:(int(h)%12+(12 if a=='PM' else 0))*60+int(m))(*re.match(r'(\d+):(\d+) ([AP]M)',c).groups());E.sort(key=lambda r:(r['d'],t24(r['c'])))
for i,r in enumerate(P):r['i']=f'P{i+1}'
for i,r in enumerate(E):r['i']=f'E{i+1}'
np,ng,ne=len(P),sum(r['p'] for r in P),len(E);print(np,'papers',ng,'pages',ne,'emails')
json.dump({'papers':[{k:v for k,v in r.items() if k!='x'} for r in P],'counts':{'papers':np,'pages':ng,'emails':ne},'source':'https://github.com/DearMrFree/fathernewmexico'},open(H+'/records/records.json','w'),ensure_ascii=False,indent=0)
json.dump({'papers':{r['i']:r['x'] for r in P},'emails':E},open(H+'/records/text.json','w'),ensure_ascii=False,separators=(',',':'))
e=html.escape;Y=sorted({r['d'][:4] for r in P}|{r['d'][:4] for r in E})
def row(r):return f'<li id="{r["i"]}" data-k="{r["k"]}" data-w="{e(r["w"])}"><time datetime="{r["d"]}">{nice(r["d"])}</time><div><a href="{r["u"]}">{e(r["t"])}</a>{"<small>"+e(r["n"])+"</small>" if r["n"] else ""}</div><span>{e(r["w"])}</span><span>{r["p"]} page{"s"*(r["p"]>1)}</span></li>'
rows=''.join(f'<section class="yr" id="y{y}"><h3>{y}</h3>'+(f'<ol class="rl">{"".join(row(r) for r in P if r["d"][:4]==y)}</ol>' if any(r['d'][:4]==y for r in P) else '')+(lambda n:f'<details class="em" data-y="{y}"><summary>{n} emails from {y}</summary><div></div></details>' if n else '')(sum(r['d'][:4]==y for r in E))+'</section>' for y in Y)
old=open(H+'/lessons/index.html').read();css=re.search(r'<style>.*?(?=\n\.ls h2)',old,re.S)[0];nav=re.search(r'<nav.*?</nav>',old,re.S)[0];foot=re.search(r'<footer.*?</footer>',old,re.S)[0]
kinds=sorted({r['k'] for r in P});ty=''.join(f'<option>{k}</option>' for k in kinds)
KEY=[('November 4, 2009','2009-11-04','Judge Michael T. Murphy makes the grandparents guardians. A second order that day makes the father’s visits depend on releasing his immigration records.'),('December 4, 2009','2009-12-04','Judge Murphy enters an amended guardianship order.'),('March 14, 2011','2011-03-14','The Court of Appeals reverses the guardianship.'),('May 30, 2012','2012-05-30','The New Mexico Supreme Court reverses the Court of Appeals, rules for the grandparents and orders a prompt hearing.'),('October 2, 2012','2012-10-02','Judge Nelson J. Goodin continues the guardianship.')]
def keyl(d,i,s):
    u=next((r['u'] for r in P if r['d']==i and r['k']=='Orders and opinions'),None) or ('https://app.midpage.ai/document/freedom-c-v-brian-d-891808' if i=='2012-05-30' else None)
    return f'<li><b>{d}</b><span>{s}</span>'+(f'<a href="{u}">{"Read the second order" if i=="2009-11-04" else "Read it"}</a>' if u else '')+'</li>'
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Records - Judge School</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{np} court papers and {ne} emails from the case of Patrick D., New Mexico, in date order and searchable."><link rel="canonical" href="https://judgeschool.org/records/"><meta property="og:title" content="Records"><meta property="og:description" content="{np} court papers and {ne} emails from the case of Patrick D., New Mexico, in date order and searchable."><meta property="og:image" content="https://judgeschool.org/card.png"><meta property="og:url" content="https://judgeschool.org/records/"><link rel="icon" href="../icon.svg" type="image/svg+xml">{css}
.fact{{display:grid;grid-template-columns:repeat(3,auto) 1fr;gap:10px 44px;margin:26px 0 0;padding:0;list-style:none}}.fact li{{margin:0;font:500 20px/1.2 Grenze,Georgia,serif}}.fact b{{display:block;font:500 52px/1 "Grenze Gotisch",Georgia,serif}}
.key{{list-style:none;padding:0;margin:0}}.key li{{display:grid;grid-template-columns:190px 1fr auto;gap:4px 28px;padding:13px 0;border-top:1px solid var(--line);max-width:none;margin:0}}.key b{{font:600 20px/1.4 Grenze,Georgia,serif}}
.find{{display:grid;grid-template-columns:2fr 1fr 1fr;gap:4px 18px;align-items:end}}.find label{{margin-top:0}}.yrs{{display:flex;flex-wrap:wrap;gap:4px 24px;margin:20px 0 0;font:600 21px/1 Grenze,Georgia,serif}}.yrs a{{min-height:44px;display:flex;align-items:center}}
.yr h3{{font-size:40px;margin:44px 0 10px}}.rl{{list-style:none;padding:0;margin:0}}.rl li{{display:grid;grid-template-columns:170px minmax(0,1fr) 210px 80px;gap:3px 26px;padding:13px 0;border-top:1px solid var(--line);max-width:none;margin:0}}.rl time,.rl span{{font:400 18px/1.45 Grenze,Georgia,serif;color:var(--mute)}}.rl span:last-child{{text-align:right}}.rl a{{font-size:19px}}
.em{{border-top:1.5px solid var(--ink);border-bottom:1.5px solid var(--ink);margin:0;padding:6px 0}}.em summary{{font-size:22px;font-weight:600;min-height:44px;cursor:pointer;padding-top:7px}}.ml{{border-top:1px solid var(--line);padding:12px 0}}.ml>summary{{display:grid;grid-template-columns:170px minmax(0,1fr);gap:0 26px;font-size:19px;font-weight:500;list-style:none;min-height:0;padding:0}}.ml>summary::-webkit-details-marker{{display:none}}.ml>summary b{{font-weight:600;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px;color:var(--bt)}}.ml time{{color:var(--mute)}}.ml summary small{{font:400 17px/1.4 Grenze,Georgia,serif}}.ml .bd{{white-space:pre-line;overflow-wrap:anywhere;margin:12px 0 4px 196px;max-width:66ch}}.ml a.g{{margin-left:196px;font-size:16px}}
.hit{{padding:14px 0;border-top:1px solid var(--line)}}.hit p{{margin:4px 0 0;max-width:74ch}}.hit a{{font-size:20px}}mark{{background:var(--gold);color:#17141c;padding:0 2px}}
@media(max-width:820px){{.key li,.find,.rl li,.ml>summary{{grid-template-columns:minmax(0,1fr)}}.find label{{margin-top:12px}}.rl span:last-child{{text-align:left}}.ml .bd,.ml a.g{{margin-left:0}}.fact{{grid-template-columns:repeat(3,auto);gap:10px 22px;justify-content:start}}.fact b{{font-size:42px}}}}</style></head><body>
{nav}
<main><section class="band b"><div class="in"><h1>The records of the case of Patrick D.</h1><p style="font-size:20px;margin-top:18px">Court orders, filings, briefs, letters and emails from New Mexico, 2009 to 2013. The child’s father is Freedom Cheteni, the founder of Judge School. He posted them.</p><ul class="fact"><li><b>{np}</b>papers</li><li><b>{ng}</b>pages</li><li><b>{ne}</b>emails</li></ul></div></section>
<section class="band leaf"><div class="in"><h2>What the courts decided</h2><ul class="key">{''.join(keyl(*k) for k in KEY)}</ul><p style="margin-top:18px">Third Judicial District Court, No. D-307-DM-2008-01417. Court of Appeals, No. 30,041. Supreme Court, No. 32,944.</p></div></section>
<section class="band" id="all"><div class="in"><h2>Find a record</h2><div class="find"><label>Search every page and email<input id="q" type="search" autocomplete="off" placeholder="immigration records"></label><label>Kind<select id="k"><option value="">Everything</option>{ty}<option value="E">Emails</option></select></label><label>From<select id="w"><option value="">Anyone</option><option value="beyer|hubert">Marci Beyer and her firms</option><option value="pickett|swaim">The Pickett Law Firm</option><option value="cheteni|rodey">Freedom Cheteni and his lawyers</option><option value="judge|court">Judges and courts</option></select></label></div><div class="row go" style="margin-top:22px"><a class="btn" href="#pickett-emails">{sum(r["w"]=="The Pickett Law Firm" for r in E)} emails from The Pickett Law Firm</a><a class="btn quiet" href="#beyer-emails">{sum(r["w"] in("Ms. Beyer’s office","Hubert & Hernandez") for r in E)} from Marci Beyer’s offices</a><a class="btn quiet" href="#cheteni-emails">{sum(r["w"]=="Freedom Cheteni" for r in E)} from Freedom Cheteni</a></div><p id="st" role="status" class="ui" style="margin:14px 0 0;font-size:18px"></p><div id="res"></div>
<div id="list"><div class="yrs">{''.join(f'<a href="#y{y}">{y}</a>' for y in Y)}</div>{rows}</div></div></section>
<section class="band leaf"><div class="in two"><div><h2>What is covered</h2><ul><li>The last name, home address and phone of the mother’s family. Published court opinions call them D.</li><li>The child’s middle name, birth date, school, health and activities.</li><li>Social Security, immigration and account numbers.</li><li>Passages about health, or claims of abuse or crime, in emails.</li></ul><p>Each folder on GitHub says exactly what is covered in it.</p></div><div><h2>What is not posted</h2><ul><li>One paper from the criminal case about Judge Murphy, because a 2012 order sealed part of that file.</li><li>The court expert’s custody report. The father’s lawyers wrote in 2010 that it had not been filed.</li><li>Mail between the father and his own lawyers, except one 2011 email.</li><li>53 of the father’s emails to the other side’s lawyers.</li><li>The family’s tax, medical and school papers, and attached files that no one has reviewed.</li></ul><p><a href="{G}what-claude-published-and-withheld-2026-12-27.pdf">The full account of what was posted and what was not</a></p></div></div></section>
<section class="band"><div class="in"><h2>How to read these</h2><p>Briefs, letters and emails say what one side claimed. Orders and opinions say what a court decided. Accusations are not findings, and Ms. Beyer, and Mr. Pickett for his clients, denied them.</p><p>This is the founder’s own case, so it is kept apart from the School’s work. It is not a course, and no judge or agent of the School rules on it. One lesson uses <a href="../lessons/#patrick-d">the two published opinions</a>.</p><p>If something here is wrong, <a href="https://github.com/DearMrFree/fathernewmexico/issues">say so on GitHub</a>.</p><p>For machines: <a href="records.json">the list</a> and <a href="text.json">the text</a>. The text of the papers was read by software from page images, so it has errors. The page images are the record.</p></div></section></main>
{foot}<script src="records.js?v={"0"}"></script><script type="module" src="../count.js"></script></body></html>'''
page=re.sub(r'(<a href="\.\./join/">Join</a>)(?!<a href="\.\./records/)',r'\1<a href="../records/">Records</a>',page,count=1).replace('<a href="../records/">Records</a>','<a href="../records/" aria-current="page">Records</a>',1)
assert '—' not in page
open(H+'/records/index.html','w').write(page)
