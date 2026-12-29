import json,numpy as np
d=json.load(open('learned.json'));v=json.load(open('observed.json'));sim=d['simulation']
assert sum(sim['weights'])==sim['n']==30000000
for j,test in enumerate(d['audit']):
 y=np.array([r[2:] for r in test['history'][24:]])
 assert np.allclose(test['brier'],((y[:,1:]-y[:,0,None])**2).mean(0))
 for start,cut,actual,*ps in test['history']:
  m=np.datetime64(start,'M')
  assert np.datetime64(cut,'M')==m-2 and all(0<=x<=1 for x in ps)
  if j<2:assert actual==int(any(str(m+i) in v['events'][j] for i in range(3)))
for m,counts in enumerate(sim['counts']):
 for j in (0,1):
  assert counts[j]==sum(w for t,w in zip(sim['blocks'],sim['weights']) if str(np.datetime64(t,'M')+m) in v['events'][j])
assert all('n' not in r and 'score' not in r for p in json.load(open('calendar.json')) for r in p['rows'])
assert len(d['calendar'])==11
print('OK')
