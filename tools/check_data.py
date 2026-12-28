"""Test the open data before it is published. Usage: python3 tools/check_data.py [older data folder]"""
import json,re,sys,os,datetime as dt
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data');bad=[];L=lambda f,h=H:json.load(open(os.path.join(h,f+'.json'),encoding='utf-8'))
S=L('states');ids={s['id']for s in S['states']};today=dt.date.today()+dt.timedelta(days=1)
def need(c,m):
    if not c:bad.append(m)
def date(s,m):
    try:need(dt.date(1950,1,1)<=dt.date.fromisoformat(s)<=today,m+': date out of range '+s)
    except Exception:bad.append(m+': bad date '+str(s))
url=lambda u:isinstance(u,str)and re.match(r'https://[\w.-]+\.\w{2,}(/|$)',u)
gov=lambda u:url(u)and re.match(r'https://([\w-]+\.)*[\w-]+\.(gov|us|org)(/|$)',u)
need(len(ids)==51,'states: expected 51');[need(s['selection']in'CGLPNM'and s['ai']in('yes','limit','ban','guide','dev','none','unknown')and s['ai_note'],'states: '+s['id'])for s in S['states']]
V=L('vacancies');need(V['source'].startswith('https://www.uscourts.gov/'),'vacancies: the source must be uscourts.gov');need(0<=len(V['rows'])<=200,'vacancies: strange number of rows')
for r in V['rows']:need(r['state']in ids or r['state']=='','vacancies: state '+r['state']);need(r['court']and r['seat_of'],'vacancies: empty field');date(r['since'],'vacancies')
B=L('bills')
for r in B['rows']:need(r['state']in ids|{'US'},'bills: state '+r['state']);need(url(r['source']),'bills: source for '+r['number']);need(r['topic']in('AI and judges','AI and courts','How judges are chosen'),'bills: topic '+r['topic']);need(10<len(r['what'])<=260,'bills: length of '+r['number']);date(r['date'],'bills')
need(len({(r['state'],r['number'])for r in B['rows']})==len(B['rows']),'bills: the same bill twice')
for r in L('judges')['rows']:need(set(r)<={'state','court','judge','source','chosen','term_ends','checked_by','checked_on'},'judges: extra field for '+r.get('judge','?'));need(r.get('state')in ids and r.get('court')and r.get('judge')and url(r.get('source'))and r.get('checked_by')and r.get('checked_on'),'judges: incomplete '+r.get('judge','?'))
for r in L('records')['rows']:need(len(r.get('sources',[]))>=2 and any(gov(u)for u in r['sources']),'records: two sources, one official: '+r.get('judge','?'));need(r.get('approved_by')and r.get('approved_on'),'records: no person approved '+r.get('judge','?'))
C=L('cases');cid={r['id']for r in C['rows']};need(len(cid)==len(C['rows']),'cases: the same case twice')
for r in C['rows']:
    need(re.fullmatch(r'[a-z0-9-]{3,60}',r['id'])and r['name']and r['court']and r['number']and url(r['link'])and url(r['read']),'cases: incomplete '+r['id']);need(10<len(r['last'])<=400,'cases: length '+r['id']);date(r['last_date'],'cases')
    need(not re.search(r'\b(in re guardianship|juvenile|adoption|custody|sealed|cheteni)\b',r['name'],re.I),'cases: this kind of case is not followed '+r['id'])
P=L('reports')['reports'];need([r['date']for r in P]==sorted({r['date']for r in P},reverse=True),'reports: newest first, one a day')
for r in P:
    date(r['date'],'reports');need(20<len(r['summary'])<=700 and 0<len(r['title'])<=120 and r['missed']and r['drafted'],'reports: incomplete '+r['date'])
    for i in r['items']:need(i['kind']in('law','rule','seat','case','other')and i['state']in ids|{'US'}and 3<len(i['head'])<=140 and 10<len(i['what'])<=500 and url(i['source']),'reports: item in '+r['date']+': '+str(i.get('head')));need(i['kind']!='case'or i.get('case')in cid,'reports: unknown case '+str(i.get('case')))
for f in('states','vacancies','bills','judges','records','cases','reports'):
    t=json.dumps(L(f));need(not re.search(r'[\w.+-]+@[\w-]+\.\w|\b\d{3}[-. ]\d{3}[-. ]\d{4}\b|<\w|\b(home address|lives at|resides at)\b',t,re.I),f+': personal details or markup')
if len(sys.argv)>1:
    O=sys.argv[1]
    for f,k in(('vacancies','court'),('bills','number')):
        a,b=len(L(f,O)['rows']),len(L(f)['rows']);need(b>=a*.6,f'{f}: fell from {a} to {b}. A person should look.')
    if os.path.exists(os.path.join(O,'cases.json')):need([(r['id'],r['name'],r['number'])for r in L('cases',O)['rows']]==[(r['id'],r['name'],r['number'])for r in C['rows']],'cases: only a person may add or remove a case')
    if os.path.exists(os.path.join(O,'reports.json')):
        now={r['date']:{k:v for k,v in r.items()if k!='correction'}for r in P};need(all(now.get(r['date'])=={k:v for k,v in r.items()if k!='correction'}for r in L('reports',O)['reports']),'reports: an old report was changed. Add a correction instead.')
    for f in('judges','records'):need(L(f,O)==L(f),f+': only a person may change this file')
print('\n'.join(bad)if bad else'All data checks passed.');sys.exit(bool(bad))
