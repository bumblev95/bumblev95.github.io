"""Run in wes/. News-conditioned block bootstrap, no assumed event probabilities."""
import numpy as np,json
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
threadpool_limits(1)
data=json.load(open('observed.json'));series=data['series']
dates=sorted(set.intersection(*(set(v) for v in series.values())))
dates=[d for d in dates if d<=data['through']]
assert dates[-1]==data['through'] and dates[0]=='1997-01'
assert np.all(np.diff(np.array(dates,dtype='datetime64[M]').astype(int))==1)
X=np.log1p(np.array([[v[d] for v in series.values()] for d in dates]))
assert np.isfinite(X).all()
# The comparison window and all predictors end one full month before issue month.
def features(t):
 return np.r_[X[t]-X[t-12:t].mean(0),X[t]-X[t-3:t].mean(0),X[t-2:t+1].mean(0)]
F=np.stack([features(t) for t in range(12,len(X))])
origin=np.arange(12,len(X))
# Non-overlapping tests for three-month risk, 1 month release buffer.
# News target is crossing prior 60-month 90th percentile at least once.
targets=np.zeros((len(X),4),int)
for i,d in enumerate(dates):
 for j in range(2):
  targets[i,j]=int(d in data['events'][j])
  if i>=60:targets[i,2+j]=X[i,j]>np.quantile(X[i-60:i,j],.9)
starts=[dates.index('2007-07'),12,60,60]
def pred(t,h,j,length=3):
 # last training outcome <= feature cutoff, disallow overlapping future labels
 idx=origin[(origin+h>=starts[j])&(origin+h+length-1<=t)]
 train=F[idx-12];z=(train-train.mean(0))/np.where(train.std(0)>0,train.std(0),1)
 x=(F[t-12]-train.mean(0))/np.where(train.std(0)>0,train.std(0),1)
 y=np.stack([targets[idx+h+k,j] for k in range(length)],1).max(1)
 base=y.mean()
 # Analog distances in the jointly standardised panel. k grows with history.
 dist=np.linalg.norm(z-x,axis=1);k=int(np.ceil(np.sqrt(len(y))))
 near=dist.argsort()[:k]
 if y.min()!=y.max():
  model=LogisticRegression(C=1/z.shape[1],solver='lbfgs').fit(z,y)
  lr=model.predict_proba([x])[0,1]
 else:lr=base
 return np.array([base,y[near].mean(),lr]),[dates[i] for i in idx[near[:4]]]
audit=[];cases=[];forecasts=[]
for j in range(4):
 # quarterly issue dates: November data -> Jan-Mar; February -> Apr-Jun etc.
 rows=[]
 for t in range(dates.index('2013-11'),len(X)-4,3):
  p,near=pred(t,2,j);y=targets[t+2:t+5,j].max()
  rows.append([dates[t+2],dates[t],int(y),*p.tolist()])
  if (j==0 and dates[t+2]=='2020-01') or (j==1 and dates[t+2]=='2022-01'):
   cases.append(rows[-1])
 arr=np.array([r[2:] for r in rows]);a=arr[:,0];p=arr[:,1:]
 # choose only on 2014-2019, test against baseline on 2020 onward.
 split=24;dev=((p[:split]-a[:split,None])**2).mean(0)
 winner=int(1+dev[1:].argmin())
 loss=((p[split:]-a[split:,None])**2).mean(0)
 ap=[average_precision_score(a[split:],q) for q in p[split:].T]
 approved=bool(loss[winner]<loss[0] and ap[winner]>ap[0])
 cur,near=pred(len(X)-1,2,j)
 audit.append(dict(n=len(a)-split,pos=int(sum(a[split:])),dev=dev.tolist(),brier=loss.tolist(),ap=ap,winner=winner,passed=approved,latest=cur.tolist(),neighbors=near,history=rows))
 print(j,loss,ap,winner,approved,cur)
# Resample whole year blocks, not independently invented monthly events.
# Keep all four series together and preserve both timing and cross-series dependence.
train=origin[(origin+2>=max(starts))&(origin+13<len(X))]
z=F[train-12];dist=np.linalg.norm((z-F[-1])/z.std(0),axis=1)
idx=train[dist.argsort()[:int(np.ceil(np.sqrt(len(train))))]]
rng=np.random.default_rng(20261229);N=30_000_000
weights=np.bincount(rng.integers(len(idx),size=N,dtype=np.int32),minlength=len(idx))
blocks=targets[idx[:,None]+np.arange(2,14)]
counts=np.einsum('i,ijk->jk',weights,blocks)
assert weights.sum()==N and (counts<=N).all()
out=dict(end=dates[-1],sources=list(series),urls=data['urls'],cases=cases,audit=audit,
 simulation=dict(n=N,weights=weights.tolist(),blocks=[dates[t+2] for t in idx],counts=counts.tolist(),quarter=(weights@blocks[:,:3].max(1)).tolist()))
print(cases)
def offset(d,k):
 y,m=map(int,d.split('-'));n=y*12+m-1+k
 return f'{n//12}-{n%12+1:02}'
out['window']=[offset(dates[-1],i) for i in (2,4)]
out['levels']=[dict(current=float(np.expm1(X[-1,i])),last=float(np.expm1(X[-2,i])),threshold=float(np.expm1(np.quantile(X[-60:,i],.9)))) for i in (0,1)]
assert sum(weights)==N and len(cases)==2
assert all(len(r['history'])==r['n']+24 for r in audit)

# Test the published monthly threshold itself with historic and news baselines.
# Thresholds in the calendar were selected retrospectively, so these are diagnostics only.
life=json.load(open('life-input.json'))
out['calendar']={}
for m,page in enumerate(json.load(open('calendar.json'))):
 for item in page['rows']:
  if not item['key'].startswith('tail'):continue
  key=item['key'][4:].removesuffix('-1') if item['key'].endswith('-1') else item['key'][4:-1]
  import re
  cutoff=float(re.search(r'(-?[0-9.]+)%',item['rule'])[1])
  a=life[key];h=2+m
  start=dates.index('2010-01')
  valid=[];labels=[]
  for i in range(start,dates.index('2026-11')+1):
   if dates[i] in a and dates[i-1] in a:
    delta=100*(a[dates[i]]/a[dates[i-1]]-1)
    valid.append(i);labels.append(int(delta>=cutoff if cutoff>=0 else delta<=cutoff))
  valid=np.array(valid);labels=np.array(labels)
  def forecast(t):
   mask=valid<=t
   x=F[valid[mask]-h-12];z=F[t-12]
   same=valid[mask]%12==(t+h)%12
   y=labels[mask]
   dist=np.linalg.norm((x-z)/x.std(0),axis=1)
   idx=dist.argsort()[:int(np.ceil(np.sqrt(len(y))))]
   return np.array([y.mean(),y[same].mean(),y[idx].mean()])
  errors=[]
  for i,y in zip(valid,labels):
   if dates[i]<'2019-01':continue
   errors.append((forecast(i-h)-y)**2)
  scores=np.mean(errors,0)
  out['calendar'][item['key']]=dict(cutoff=cutoff,errors=scores.tolist(),n=len(errors),horizon=int(h),estimates=forecast(dates.index("2026-11")).tolist())
json.dump(out,open('learned.json','w'),separators=(',',':'))
