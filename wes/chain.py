"""Weekly hindcasts with timestamped news features. Run from wes/."""
import json,gzip,numpy as np,datetime as dt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
threadpool_limits(1)
feed=json.load(gzip.open('bulletins.json.gz'))
start=dt.date(2006,1,1)
day=lambda s:(dt.date.fromisoformat(s)-start).days
date=lambda i:str(start+dt.timedelta(days=int(i)))
end=day('2026-12-29')
# First decisions only. Conflict list as in observed.json, plus 2022 escalation.
events=[['2009-04-25','2014-05-05','2014-08-08','2016-02-01','2019-07-17','2020-01-30','2022-07-23','2024-08-14','2026-05-17'],
['2006-06-28','2008-08-01','2011-03-19','2012-03-26','2014-02-20','2020-09-27','2022-02-24','2022-03-27','2025-05-07','2025-06-13','2026-02-21','2026-02-28']]
places='US CA MX BR AR CL GB FR DE IT ES PL UA RU TR IL IR EG ZA NG IN PK BD CN JP KR TW PH ID AU CD UG SL LR GN AF SY IQ KP GE PS LB AZ AM SD RW LY VE CU BY MM TH KH SA YE ET SO VN KE NZ SG NP NE ML RS RO NL GR QA AE'.split()
D=len(places);T=end//7+1
assert start.weekday()==6
rows=feed['r'];out={'dates':events,'total':sum(x[1] for x in feed['months'].values()),'matched':len(rows),'results':[]}
# Each row: ISO date, ordinal, topic mask, places, audit tag (not a feature), source.
def vec(row,j):
 f=row[2]
 if j==0:return np.array([1,bool(f&2),bool(f&4),bool(f&8),len(row[3])>1],float)
 return np.array([1,bool(f&32),bool(f&64),bool(f&128),bool(f&256),len(row[3])>1],float)
def use(r,j):return bool(r[2]&(1 if j==0 else 16|32|64))
def model(j):
 data=[r for r in rows if day(r[0])<=7*(T-1) and use(r,j)]
 weeks=[[] for _ in range(T)]
 for r in data:weeks[(day(r[0])+6)//7].append(r)
 C=np.zeros((T,D));A=np.zeros((T,5+j))
 for t,w in enumerate(weeks):
  for r in w:C[t,r[3]]+=1;A[t]+=vec(r,j)
 # Learn directional spillovers from lagged residuals. Refit on expanding history,
 # ridge regression of next week innovations, accounting for own/global persistence.
 def network(t):
  L=np.log1p(C[:t-4]);L=L-L.mean(1,keepdims=True);L-=L.mean(0)
  X=L[:-1];Y=L[1:]
  W=np.linalg.solve(X.T@X+np.eye(D)*D,X.T@Y)
  np.fill_diagonal(W,0)
  return W
 W={t:network(t) for t in range(60,T)}
 def feat(t,r=None):
  u=A[t].copy();c=C[t].copy()
  if r is not None:
   for item in r:u-=vec(item,j);c[item[3]]-=1
  prev=C[t-1];z=np.log1p(prev)
  pred=(z-z.mean())@W[t]
  change=np.log1p(c)-z
  gain=pred*change
  return np.r_[np.log1p(u),np.log1p(A[t-4:t].mean(0)),np.log1p(A[t-16:t-4].mean(0)),(c>0).sum(),(c>prev).sum(),c.max(),np.log1p(c).std(),pred.max(),pred.std(),gain.sum(),gain.max(),np.maximum(pred,0)@np.log1p(c),np.maximum(np.log1p(c)@W[t],0).sum()]
 F=np.array([feat(t) if t>=60 else np.zeros_like(feat(60)) for t in range(T)])
 E=np.array(list(map(day,events[j])))
 ys=np.array([int(any((E>i*7)&(E<=i*7+28))) for i in range(T)])
 # Every evaluation uses only fully observed targets, and current-week information.
 logs=[];traces=[];effects=[];edges=[];snap=[];without=[];monthdrop=[]
 target=day(['2020-01-30','2022-02-24'][j])
 first=day('2015-01-01')//7+1
 for t in range(first,T):
  idx=np.arange(max(60,day('2007-07-01')//7 if not j else 60),t-3)
  assert (idx[-1]+4)<=t
  y=ys[idx];base=y.mean()
  scores=[base];tags=[r for r in weeks[t] if r[4]==j+1]
  for n in (F.shape[1]-6,F.shape[1]):
   X=F[idx,:n];mu=X.mean(0);sd=X.std(0);sd[sd<1e-6]=1
   x=(X-mu)/sd
   clf=LogisticRegression(C=1/n,max_iter=400).fit(x,y)
   def predict(f):return float(clf.predict_proba(((f[:n]-mu)/sd)[None,:])[0,1])
   scores.append(predict(F[t]))
   if n<F.shape[1]:plain=max(2*base,float(np.quantile(clf.predict_proba(x)[:,1],.9)))
  th=max(2*base,float(np.quantile(clf.predict_proba(x)[:,1],.9)))
  alert=scores[-1]>=th
  logs.append([date(t*7),ys[t] if t*7+28<=end else None,*scores,th,int(alert),len(tags),plain])
  if target-28<=7*t<target:
   without.append(predict(feat(t,tags)))
   ac=A[t-3:t+1].copy();cc=C[t-3:t+1].copy()
   for k in range(t-3,t+1):
    for r in weeks[k]:
     if r[4]==j+1:
      A[k]-=vec(r,j);C[k,r[3]]-=1
   monthdrop.append(predict(feat(t)))
   A[t-3:t+1]=ac;C[t-3:t+1]=cc
  if target-90<=7*t<target or t==T-1:
   one=[]
   for r in weeks[t]:
    change=scores[-1]-predict(feat(t,[r]))
    one.append(dict(day=r[0],number=r[1],source=r[5],places=[places[k] for k in r[3]],flags=r[2],case=r[4]==j+1,delta=change))
   one.sort(key=lambda r:-abs(r['delta']))
   effects.append([date(t*7),one])
   # Explanatory lag links from prior week to current week's rising mentions.
   z=np.log1p(C[t-1]);contrib=(z-z.mean())[:,None]*W[t]
   mask=(C[t-1][:,None]>0)&(C[t]>C[t-1])[None,:]&(W[t]>0)
   links=[(places[a],places[b],float(contrib[a,b])) for a,b in zip(*np.where(mask&(contrib>0)))]
   edges.append([date(t*7),sorted(links,key=lambda x:-x[2])[:6]])
 if any(r[1] is None for r in logs):valid=[r for r in logs if r[1]!=None]
 hist=np.array([r[1:5] for r in valid])
 loss=((hist[:,1:]-hist[:,0,None])**2).mean(0)
 ap=[average_precision_score(hist[:,0],hist[:,k]) for k in range(1,4)]
 warnings=[r for r in valid if r[6]]
 covered=[date(k) for k in E if any(day(r[0])<k<=day(r[0])+28 for r in warnings)]
 observed=[date(k) for k in E if k>day(valid[0][0])]
 near=[r for r in logs if target-28<=day(r[0])<target]
 # require event-specific evidence in the same week, never used in fitting
 hits=[r for r in near if r[6] and r[7]]
 # Historical trajectories of real news and event labels, no artificial probabilities.
 # Residuals for a full year are not available from the last 52 weeks.
 train=np.arange(first,T-52)
 past=F[train];sd=past.std(0);sd[sd==0]=1
 distance=np.linalg.norm((past-F[-1])/sd,axis=1)
 neighbors=train[np.argsort(distance)[:int(np.ceil(np.sqrt(len(train))))]]
 # Paired moving-block bootstrap of the out-of-sample Brier difference.
 rng=np.random.default_rng(900+j)
 ix=(rng.integers(0,len(hist)-25,size=(10000,24,1))+np.arange(26)).reshape(10000,-1)[:,:len(hist)]
 errors=(hist[:,1:]-hist[:,0,None])**2
 ci=[np.quantile((errors[:,2]-errors[:,a])[ix].mean(1),[.025,.975]).tolist() for a in (0,1)]
 print(j,len(data),len(hist),loss,ap,len(warnings),len(covered),len(observed),len(hits),near,flush=True)
 return dict(monthdrop=monthdrop,ci=ci,without=without,n=len(data),loss=loss.tolist(),ap=ap,alerts=len(warnings),false=sum(not r[1] for r in warnings),matched=covered,observed=observed,lead=target-day(hits[0][0]) if hits else None,near=near,log=logs,effects=effects,edges=edges),distance,train
dist=[]
for j in range(2):
 result,x,train=model(j);out['results'].append(result);dist.append(x/np.median(x))
idx=train[np.argsort(np.sum(dist,axis=0))[:int(np.ceil(np.sqrt(len(train))))]]
N=30000000;rng=np.random.default_rng(20261229)
weights=np.bincount(rng.integers(len(idx),size=N,dtype=np.int32),minlength=len(idx))
assert sum(weights)==N and max(idx)*7+364<=end
paths=np.zeros((len(idx),13,2),int)
for k,t in enumerate(idx):
 for j,event in enumerate(events):
  for d in map(day,event):
   if 0<d-t*7<=364:paths[k,(d-t*7-1)//28,j]=1
out['sim']=dict(n=N,asof=date(7*(T-1)),blocks=[date(t*7+1) for t in idx],counts=weights.tolist(),hits=np.einsum('i,ijk->jk',weights,paths).tolist(),annual=(weights@paths.max(1)).tolist())
out['coverage']={'first':'2006-01-01','last':date((T-1)*7),'places':places,'months':len(feed['months'])}
assert all(r['lead'] is None or 1<=r['lead']<=28 for r in out['results'])
with open('chain.json' ,'w') as f:json.dump(out,f,separators=(',',':'),default=int)
