import json,os,numpy as np,calendar
def days(k):
 a={}
 source=json.load(open('station/'+k))['daily']
 for t,x in zip(source['time'],source['temperature_2m_mean']):
  y,m,_=map(int,t.split('-'))
  a.setdefault((y,m),[]).append(x)
 assert len(a)==312 and all(len(v)==calendar.monthrange(*t)[1] for t,v in a.items())
 return a
def score(t):return [len(t),int(sum(v[0] for v in t)),*np.mean(t,axis=0)[1:].tolist()] if t else []
res={};total=[]
for i in range(30):
 stations=[(0,'re'+str(i),'ERA5')] if os.path.exists('station/re'+str(i)) else []
 for dist,k,name in stations:
  a=days(k)
  v=[t for (y,m),row in a.items() if y<2010 for t in row if t!=None]
  if len(v)<2500 or len([1 for (y,m),row in a.items() if 2010<=y<=2014 and None not in row])<30:continue
  thresholds=np.percentile(v,[98,2]).round(1).tolist()
  scores=[];forecast=[]
  for j,q in enumerate(thresholds):
   hits={}
   for (y,m),row in a.items():
    if y<2010 or None in row:continue
    mask=[(x>=q if not j else x<=q) for x in row]
    hits[y,m]=int(any(all(mask[l:l+3]) for l in range(len(mask)-2)))
   for y in [*range(2015,2026),2027]:
    train={(l,m):x for (l,m),x in hits.items() if l<y}
    if not train:continue
    base=(sum(train.values())+.5)/(len(train)+1)
    for m in range(1,13):
     like=[x for (l,t),x in train.items() if m==t]
     p=(sum(like)+2*base)/(len(like)+2)
     if y==2027:forecast.append([round(base,6),round(p,6)])
     elif (y,m) in hits:
      z=hits[y,m];scores.append([z,(z-base)**2,(z-p)**2])
  if len(scores)<60:continue
  total.extend(scores)
  res[i]=[k,name,thresholds,forecast,score(scores),max(y for y,m in hits)];break
print('sites',len(res),set(range(30))-set(res),score(total))
json.dump(dict(sites=res,scores=score(total)),open('heat.json','w'),separators=(',',':'))
