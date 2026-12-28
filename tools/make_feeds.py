"""Write the RSS feeds from data/reports.json. Usage: python3 tools/make_feeds.py"""
import json,os,sys,datetime as dt
from email.utils import format_datetime as F
from xml.sax.saxutils import escape as e
R=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');U='https://judgeschool.org/reports/'
D=json.load(open(os.path.join(R,'data/reports.json'),encoding='utf-8'))['reports'][:60]
when=lambda d:F(dt.datetime.fromisoformat(d+'T14:00:00+00:00'))
def feed(f,title,about,items):
    x=''.join(f'<item><title>{e(t)}</title><link>{e(l)}</link><guid isPermaLink="false">{e(g)}</guid><pubDate>{when(d)}</pubDate><description>{e(w)}</description></item>\n'for t,l,g,d,w in items)
    open(os.path.join(R,'reports',f),'w',encoding='utf-8').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{e(title)}</title><link>{U}</link><description>{e(about)}</description><language>en-us</language>\n{x}</channel></rss>\n')
os.makedirs(os.path.join(R,'reports'),exist_ok=True)
feed('feed.xml','Judge School daily report','AI in the courts, and how judges are chosen. Drafted by an AI agent and judged by people.',[(f"{r['title']}, {r['date']}",U+'#'+r['date'],r['date'],r['date'],r['summary'])for r in D])
pick=lambda ks:[(i['head'],i['source'],f"{r['date']}-{n}",r['date'],i['what'])for r in D for n,i in enumerate(r['items'])if i['kind']in ks]
feed('laws.xml','Judge School: new law on courts and judges','Bills and court rules on AI in the courts and on how judges are chosen.',pick(('law','rule')));feed('cases.xml','Judge School: cases we follow','Public docket news in the cases on our list.',pick(('case',)))
