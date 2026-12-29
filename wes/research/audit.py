"""From repo root, copy sources.json here, install lxml and download kr[0] to bok and kr[2] to kma. Compare output with wes/verified.json. Dynamic source tables can change."""
import json,re,statistics as st
from lxml import html
d=json.load(open('sources.json'))
def tr(f):
 return [[' '.join(x.text_content().split()) for x in row.xpath('./th|./td')] for row in html.parse(f,html.HTMLParser(encoding='utf8')).xpath('//tr')]
rates=[int(y+m[:2]) for y,m,v in tr('bok')[1:] if '2010'<=y<='2025' and not(y=='2018' and m.startswith('04'))]
storms=[int(row[0])*100+i for row in tr('kma') if len(row)==14 and re.fullmatch('20[12][0-9]',row[0]) and row[0]<'2026' for i,v in enumerate(row[1:13],1) if re.search(r'\([1-9]',v)]
print(rates,storms)
def model(h,rate):
 tests=[]; pp=[]
 for y in [*range(2015,2026),2027]:
  data=[(k,m,int(k*100+m in h)) for k in range(2010,min(y,2026)) for m in range(1,13)]
  avg=(sum(a for _,_,a in data)+.5)/(len(data)+1)
  for m in range(1,13):
   def sched(y,m):return y<2017 or m%3!=0
   subset=[a for k,l,a in data if (sched(k,l)==sched(y,m) if rate else m==l)]
   b=(sum(subset)+4*avg)/(len(subset)+4)
   if y==2027:pp.append(b)
   else:tests.append([y,m,avg,b,int(y*100+m in h)])
 def score(t):
  return [st.mean((r[i]-r[-1])**2 for r in t) for i in (2,3)]
 print(score(tests),score(tests[72:]),pp)
 return dict(p=pp,obs=sorted(h),scores=score(tests),late=score(tests[72:]),test=tests)
d['bok']=model(rates,True);d['ty']=model(storms,False)
cfg=json.loads(open('wes/wes.cjs').read().split('const cfg=')[1].split(';\n')[0])
prior={**{'c%d-%d'%(i,j):g[3] for i in range(30) for j,g in enumerate(cfg['groups']) if j!=7 or i in [13,16]},**{'w%d'%k:0 for k in range(6,22)}}
assert len(prior)==288
def bounds(id):
 h=set(t for key,t,*_ in d['rows'] if key==id)
 test=[];pp=[]
 for y in [*range(2015,2026),2027]:
  n=12*(min(y,2026)-2010)
  for m in range(1,13):
   p=prior[id] or cfg['prior'][m-1][int(id[1:])]
   q=max(p,(sum(t//100<y for t in h)+48*p)/(n+48))
   if y==2027:pp.append(q)
   else:
    a=y*100+m in h
    test.append([2*(q-p)*a+p*p-q*q,2*(q-p)+p*p-q*q])
 return [len(h),st.mean(z[0] for z in test),st.mean(z[0] for z in test[72:]),st.mean(z[1] for z in test),pp]
d['bounds']={i:bounds(i) for i in prior}
for k,b in d['bounds'].items():
 if abs(b[1])>1e-9:print(k,b[:4],b[4][0])
print(len(set(x[0] for x in d['rows'])))
d['terms']={}
for i in (0,1,6,7,8,20,25,26):
 key=f'c{i}-1'
 h={t for id,t,*_ in d['rows'] if id==key}
 def est(y):return (len([t for t in h if t//100<y])+48*.008)/(12*(min(y,2026)-2010)+48)
 test=[[int(y*100+m in h),est(y)] for y in range(2015,2026) for m in range(1,13)]
 def bs(t):return [st.mean((a-.008)**2 for a,p in t),st.mean((a-p)**2 for a,p in t)]
 d['terms'][key]=[sum(a for a,_ in test),*bs(test),*bs(test[72:]),est(2027)]
print('terms',*[st.mean(x[k] for x in d['terms'].values()) for k in range(5)])
json.dump(d,open('verified.json','w'),separators=(',',':'),ensure_ascii=False)
