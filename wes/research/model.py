import json,re,calendar,collections,math
from lxml import html
from get import countries
from statistics import mean
rat=json.load(open('ratings'))
for c,d,a,p,n in [('usa','2011-08-05','S&P','AAA','AA+'),('france','2025-09-12','Fitch','AA-','A+'),('israel','2024-08-12','Fitch','A+','A'),('egypt','2023-11-03','Fitch','B','B-'),('nigeria','2023-01-27',"Moody's",'B3','Caa1')]:
 rat[c].append([d,a,p,n])
s=html.parse('prot',html.HTMLParser(encoding='utf-8'))
names=[{'usa':'United States','uk':'United Kingdom','turkey':'Türkiye'}.get(c,c.replace('-',' ').title()) for c in countries]
pro=[[] for i in names]
for row in s.xpath('//tr[td[@data-th="Peak Size"]]'):
 country=row[0].text_content()[1:].strip()
 if country not in names:continue
 t,size=[x.text_content().strip() for x in row[2:4]]
 if not t[-4:].isdigit() or not 2017<=int(t[-4:])<=2025 or size.startswith('<'):continue
 if int(re.sub('[^0-9]','',size) or 0)<50000:continue
 m=list(calendar.month_abbr).index(t[:3]);pro[names.index(country)].append(int(t[-4:])*100+m)
raw=json.load(open('corpus'));dates=sorted(int(x) for x in raw if int(x)<202601)
ids=['w'+str(i) for i in range(6,22)]+['c%d-%d'%(i,j) for i in range(30) for j in range(10)]
Y={id:[m for m in dates if raw[str(m)][1].get(id,0)] for id in ids}
R={i:sorted(set(int(x[0][:7].replace('-','')) for x in rat[c])) for i,c in enumerate(countries) if c!='iran'}
P={i:sorted(set(t)) for i,t in enumerate(pro)}
def vals(y,dt,start,first,kind):
 res={k:[] for k in y}
 fit={}
 for yr in list(range(first,2026))+[2027]:
  train=[d for d in dt if start<=d//100<yr]
  test=[d for d in dt if d//100==yr] if yr!=2027 else [202700+i for i in range(1,13)]
  n=len(train)
  sums=collections.defaultdict(list)
  for k,v in y.items():
   hist=[d for d in v if d in train and not(kind=='r' and k==13 and d>=202204)]
   group=k.split('-')[-1] if kind=='n' else 'all'
   sums[group].append(len(hist))
  for k,v in y.items():
   if kind=='r' and k==13 and yr>2022:continue
   hits=[d for d in v if d in train];h=len(hits)
   g=sums[k.split('-')[-1] if kind=='n' else 'all']
   globalrate=(sum(g)+.5)/(n*len(g)+1-(sum(d>=202204 for d in train) if kind=="r" else 0))
   local=(h+.5)/(n+1)
   shrink=(h+48*globalrate)/(n+48)
   recent=(sum(0.80**(yr-1-d//100) for d in hits)+18*globalrate)/(sum(.8**(yr-1-d//100) for d in train)+18)
   for d in test:
    if kind=='r' and k==13 and d>=202204:continue
    mo=(sum(t%100==d%100 for t in hits)+24*recent)/(sum(t%100==d%100 for t in train)+24)
    p=[.012 if kind=='r' else local,local,shrink,recent,mo]
    if yr==2027:fit.setdefault(k,[]).append(p)
    else:res[k].append((d,int(d in v),p))
 def score(r):
  return [mean((a-p[j])**2 for d,a,p in r) for j in range(5)] if r else []
 allr=sum(res.values(),[])
 dev=score([r for r in allr if r[0]<202101]);hold=score([r for r in allr if r[0]>=202101])
 chosen=3 if kind=="n" else 2
 def summary(r):
  b=score(r)
  return [len(r),sum(x[1] for x in r),round(b[0],8),round(b[chosen],8)]
 print(kind,summary(allr),dev,hold,score(allr),len([k for k,v in y.items() if v]))
 return {'hold':hold,'dev':dev,'all':score(allr),'sum':summary(allr),'countries':{k:summary(v) for k,v in res.items()},'estimate':{k:round(v[0][chosen],7) for k,v in fit.items()},'countryHold':{k:summary([r for r in v if r[0]>=202101]) for k,v in res.items()}}
D=[yr*100+m for yr in range(2010,2026) for m in range(1,13)]
N=vals(Y,dates,2010,2015,'n');r=vals(R,D,2010,2015,'r');pr=vals(P,D,2017,2021,'p')
N.pop('countryHold')
print('missing',set(D)-set(dates),'stories',sum(raw[str(x)][0] for x in dates))
db=dict(slugs=countries,rating=r,protest=pr,news=N,months=dates,articles=sum(raw[str(x)][0] for x in dates),rat=[rat[c] for c in countries],pro=pro,mentions=Y)
json.dump(db,open('wes/evidence.json','w'),separators=(',',':'))
