import json,datetime as dt,numpy as np,gzip
s=json.load(open('chain.json'));D=dt.date.fromisoformat
f=json.load(gzip.open('bulletins.json.gz'))
assert len(f['months'])==252 and s['matched']==len(f['r'])
b=s['sim'];assert sum(b['counts'])==30000000 and max(map(D,b['blocks']))+dt.timedelta(days=363)<=D(b['asof'])
for j,r in enumerate(s['results']):
 dates=list(map(D,s['dates'][j]))
 valid=[z for z in r['log'] if z[1] is not None]
 assert all((D(z[0]).weekday()==6 and z[1]==int(any(0<(t-D(z[0])).days<=28 for t in dates)) and z[6]==int(z[4]>=z[5])) for z in valid)
 assert r['alerts']==sum(z[6] for z in valid) and r['false']==sum(z[6]*(1-z[1]) for z in valid)
 err=np.array([[(z[k]-z[1])**2 for k in (2,3,4)] for z in valid])
 assert np.allclose(err.mean(0),r['loss'])
 assert len(r['near'])==len(r['monthdrop'])==4
 for k in range(13):
  assert b['hits'][k][j]==sum(w for t,w in zip(b['blocks'],b['counts']) if any(28*k<=(d-D(t)).days<28*(k+1) for d in dates))
 print(j,r['lead'],r['alerts'],r['false'],len(valid))
