import numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent
data=json.loads((P/'inputs27.json').read_text())
N=30_000_000;seed=20271229
rng=np.random.default_rng(seed)
# One path = one historical year per independent block. All events in
# a block on that path share the same annual draw. Only counts retained.
hist={k:np.zeros(16,dtype='int64') for k in data['weights']}
for start in range(0,N,500_000):
 for k,w in data['weights'].items():
  draw=rng.choice(16,size=min(N-start,500000),p=w)
  hist[k]+=np.bincount(draw,minlength=16)
assert all(v.sum()==N for v in hist.values())
for r in data['rows']:
 x=np.array(r.pop('x'));r['observed']=x.sum(axis=0).tolist();r['hits']=[];r['block']=[]
 for m in range(12):
  k=r['source']
  if k.startswith('region'):k=k+('_13' if m<2 else '_26') if m<5 else 'season'
  if k=='health' and m>=6:k='season'
  hits=int(hist[k]@x[:,m]); r['hits'].append(hits);r['block'].append(k)
  assert abs(hits/N-np.dot(data['weights'][k],x[:,m]))<.001
print('paths',N,'seed',seed,'blocks',len(hist),'events',len(data['rows']))
json.dump(dict(N=N,seed=seed,hist={k:v.tolist() for k,v in hist.items()},rows=data['rows']),open(P/'results27.json','w'),ensure_ascii=False,separators=(',',':'))
