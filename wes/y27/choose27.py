import json,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
d=json.load(open('results27.json'));rows=d['rows'];N=d['N']
cand=[(r,m,n/N) for r in rows for m,n in enumerate(r['hits']) if n/N>=.30]
cons=[]
def bound(fn,lo,hi):
 cons.append(LinearConstraint([[int(fn(r,m)) for r,m,p in cand]],lo,hi))
for j in range(12):
 bound(lambda r,m:m==j,3,5)
 bound(lambda r,m:m==j and r['tag'] in ['분쟁','보건'],int(j<5),2)
 bound(lambda r,m:m==j and r['tag'] in ['환율','증시','원자재','에너지'],1,2)
 for t in set(r['tag'] for r in rows):bound(lambda r,m:m==j and r['tag']==t,0,1)
for r0 in rows:
 bound(lambda r,m:r['id']==r0["id"],0,2)
 for j in range(10):bound(lambda r,m:r['topic']==r0['topic'] and j<=m<j+3,0,1)
for k in ['분쟁','보건','국가 신용','원자재','환율','에너지']:
 bound(lambda r,m:r['tag']==k,2,9)
bound(lambda r,m:m<5 and r["tag"]=="분쟁",2,5)
c=[.335-p-.045*int(r['id']==r['topic'])-.04*int(r['tag'] in ['분쟁','보건']) for r,m,p in cand]
fit=milp(c,integrality=1,bounds=Bounds(0,1),constraints=cons)
assert fit.success,fit.message
months=[]
for j in range(12):
 group=sorted([(r['id'],round(p*100,1)) for (r,m,p),v in zip(cand,fit.x) if m==j and v>.5],key=lambda a:-a[1])
 print(j+1,group);months.append([a[0] for a in group])
json.dump(months,open('selection27.json','w'),ensure_ascii=False)
