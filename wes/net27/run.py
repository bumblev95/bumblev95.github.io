"""Reproduce the 2027 monthly pressure simulation from frozen analog paths."""
import numpy as np,json
from pathlib import Path
root=Path(__file__).parent
a=json.loads((root/'model.json').read_text())
rng=np.random.default_rng(29122026)
N=30000000
w=np.array(a['weights']);cdf=w.cumsum(1);cdf[:,-1]=1
Y=np.unpackbits(np.array(a['signals'],dtype=np.uint8),axis=-1)[:,:,:,:12]
counts=np.zeros_like(w,dtype=np.int64)
# Inverse CDF with a lookup table, correcting all values crossing a boundary.
grid=65536
lut=np.array([np.searchsorted(row,np.arange(grid)/grid,side='right') for row in cdf])
for block in range(60):
 shared=rng.random(500000);link=rng.random(500000)<1/3
 for i,row in enumerate(cdf):
  u=np.where(link,shared,rng.random(500000))
  idx=lut[i,(u*grid).astype(np.int32)]
  mask=u>=row[idx]
  idx[mask]=np.searchsorted(row,u[mask],side='right')
  if not block:assert np.array_equal(idx,np.searchsorted(row,u,side='right'))
  counts[i]+=np.bincount(idx,minlength=len(row))
 if block%10==9:print((block+1)*500000,flush=True)
hits=np.einsum('ck,ckmt->cmt',counts,Y)
assert (counts.sum(1)==N).all() and abs(hits/N-np.einsum('ck,ckmt->cmt',w,Y)).max()<.001
(root/'results.json').write_text(json.dumps(dict(seed=29122026,paths=N,draws=counts.tolist(),hits=hits.tolist()),separators=(',',':')))
print(N,hits.shape)
