import json, numpy as np,math
from sklearn.linear_model import LogisticRegression
from bis import countries
from functools import lru_cache
def read(p):return json.load(open(p))
d=read('monthly.json');ev=read('wes/evidence.json');raw=read('corpus')|read('recent.json')|read('dec.json')
def mk(y,m):return 100*y+m
def values(s):
 return {int(t.replace('-','')):v for t,v in s.items()}
regions=[0,0,0,1,1,1,2,2,2,2,2,2,3,3,3,4,4,4,5,5,6,6,6,7,7,7,7,7,7,7]
series=[];orig=[]
for i,c in enumerate(countries):
 a='XM' if c in ['DE','FR','IT','ES'] else c
 rates=values(d['CBPOL'].get(a,{}))
 typ='EER' if c in d['EER'] else 'XRU'
 fx=values(d[typ].get(c,{}))
 def diff(v,t,kind):
  prev=t-1 if t%100!=1 else t-89
  if prev not in v or t not in v:return None
  if kind==1:return int(abs(v[t]-v[prev])>=.24999)
  return int((v[t]/v[prev] if typ=='EER' else v[prev]/v[t])<=.95)
 ts=[mk(y,m) for y in range(2010,2027) for m in range(1,13)]
 rating={int(x[0][:7].replace('-','')) for x in ev['rat'][i]}
 series.append([{t:diff(v,t,j) for t in ts if diff(v,t,j)!=None and not(i==16 and j==0)} for j,v in enumerate([fx,rates])]+[{t:int(t in rating) for t in ts if t<202600 and i!=16 and not(i==13 and t>=202204)},{t:int(t in ev['pro'][i]) for t in ts if 201700<t<202600}])
 orig.append([typ,a,max(fx,default=None),max(rates,default=None)])
@lru_cache(None)
def stats(i,k,y):
 a={t:v for t,v in series[i][k].items() if t<mk(y-1,11) and (k<2 or t<mk(y-1,1))}
 freq=(sum(a.values())+.5)/(len(a)+1)
 last=[x for t,x in a.items() if t>=mk(y-2,11 if k<2 else 1)]
 return len(a),freq,(sum(last)+4*freq)/(len(last)+4),a
@lru_cache(None)
def signals(i,y):
 def count(js):
  return sum(sum(v[1].get(f'c{i}-{j}',0) for j in js) for t,v in raw.items() if mk(y-1,10)<=int(t)<=mk(y-1,12))
 return [math.log1p(count(g)) for g in [[0,1,2],[3,4,5],[6,7,8,9]]]
@lru_cache(None)
def linked(i,y):
 own=[stats(i,k,y)[2] if stats(i,k,y)[0] else 0 for k in range(4)]
 others=[j for j in range(30) if i!=j and regions[j]==regions[i]]
 regional=[np.mean([stats(j,k,y)[2] for j in others if stats(j,k,y)[0]] or [0]) for k in range(4)]
 return own+regional+signals(i,y)+list(np.mean([signals(j,y) for j in others],axis=0))
def features(i,k,y,m):
 n,b,r,a=stats(i,k,y)
 same=[x for t,x in a.items() if t%100==m]
 s=(sum(same)+10*b)/(len(same)+10)
 f=math.exp(-(m-1)/4)
 own=[math.log(b/(1-b)),r,s-b,f*(r-b),math.sin(m*math.pi/6),math.cos(m*math.pi/6)]
 z=linked(i,y)
 return [b]+own+z[:8]+[f*x for x in z[:8]]+z[8:]+[f*x for x in z[8:]]
out={'meta':orig,'countries':[{} for _ in countries],'scores':[],'signals':[signals(i,2027) for i in range(30)]}
for k in range(4):
 X=[];Y=[];sc=[];idx=[];fut=[]
 for y in [*range(2012,2026),2027]:
  batch=[(i,m) for i in range(30) for m in range(1,13) if stats(i,k,y)[0]>=10 and (mk(y,m) in series[i][k] if y<2027 else (k>=2 and not(k==2 and i==13) or k<2 and max(series[i][k],default=0)>=202608))]
  if not batch:continue
  A=np.array([features(i,k,y,m) for i,m in batch])
  if y>=(2021 if k==3 else 2015):
   cols=[A[:,0]]
   for stop in [7,23,A.shape[1]]:
    x=np.array(X)[:,1:stop];test=A[:,1:stop]
    mu=x.mean(0);sd=x.std(0).clip(.04)
    model=LogisticRegression(C=.03,max_iter=300,solver='liblinear',intercept_scaling=10).fit((x-mu)/sd,Y)
    cols.append(model.predict_proba((test-mu)/sd)[:,1])
   pred=np.array(cols).T
   if y==2027:fut=list(zip(batch,pred));break
   for (i,m),p in zip(batch,pred):
    a=series[i][k][mk(y,m)]
    if k==1 and i in [8,9,10]:continue
    sc.append([a,*((p-a)**2)]);idx.append((i,y))
  for row,(i,m) in zip(A,batch):
   if k==1 and i in [8,9,10]:continue
   X.append(row);Y.append(series[i][k][mk(y,m)])
 def loss(v):
  return [len(v),int(sum(r[0] for r in v)),*np.mean(v,axis=0)[1:].tolist()] if v else []
 score=loss(sc);late=loss([r for r,(_,y) in zip(sc,idx) if y>=2023])
 print(k,score,late)
 out['scores'].append([score,late])
 for (i,m),p in fut:
  if k==1 and i in [8,9,10]:continue
  cell=out['countries'][i].setdefault(k,{'test':loss([r for r,(j,_) in zip(sc,idx) if j==i]),'p':[]})
  cell['p'].append([round(float(x),6) for x in p])
json.dump(out,open('panel.json','w'),separators=(',',':'))
for i in [8,9,10]:out['countries'][i][1]=out['countries'][7][1]
out['weather']=read('heat.json');out['context']=read('context.json')
json.dump(out,open('wes/world.json','w'),ensure_ascii=False,separators=(',',':'))
