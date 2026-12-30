from collect import *
import numpy as np,glob
names='미국 캐나다 멕시코 브라질 아르헨티나 칠레 영국 프랑스 독일 이탈리아 스페인 폴란드 우크라이나 러시아 튀르키예 이스라엘 이란 이집트 남아공 나이지리아 인도 파키스탄 방글라데시 중국 일본 한국 대만 필리핀 인도네시아 호주 사우디 UAE UAE 북한 홍콩 벨기에 네덜란드 스웨덴 노르웨이 덴마크 핀란드 오스트리아 그리스 뉴질랜드 아프가니스탄 이라크 레바논 시리아 쿠바 헝가리 베트남 말레이시아'.split()
assert len(names)==len(codes)
files=json.load(open('model.json'))['files'];L=len(names);Z=np.zeros((156,L,13));E=np.zeros((156,L,L))
for f in files:
 m=(int(f[:4])-2014)*12+int(f[4:6])-1
 y,e=json.load(open(f));Z[m]+=y
 for k,n in e.items():
  i,j=map(int,k.split(','));E[m,i,j]+=n
valid=Z.sum((1,2))>0;print(len(files),valid.sum(),Z[-1,:3,-1])
assert valid[-3:].all()
X=Z[:,:,:12]/np.maximum(Z[:,:,12:],1)
h=X[:144][valid[:144]]
X=np.clip((X-h.mean(0))/(.002+h.std(0)),-3,3);X[~valid]=0
# propagation coefficients from previous-month signals across countries
x=X[:144].transpose(0,2,1);u=x[:-1].reshape(-1,L);v=x[1:].reshape(-1,L)
W=np.linalg.solve(u.T@u+80*np.eye(L),u.T@v).T
def norm(q):
 np.fill_diagonal(q,0);return q/(q.sum(1,keepdims=True)+1e-9)
M=norm(np.sqrt(E[-1].T+.25*E[-1])*(.02+np.maximum(0,W)))
M=.72*M+.28*norm(M@M)
H=.5*X[2:]+.3*X[1:-1]+.2*X[:-2];G=M@H
T=np.array([i for i in range(2,132) if valid[i-2:i+13].all()])
def dist(q):
 r=((q[T-2]-q[-1])**2).mean(-1)
 return r/(.02+np.median(r,0))
def soft(q):
 r=np.exp(-q);return r/r.sum(0)
weight=soft(1.5*(dist(H)+dist(G)));base=soft(1.5*dist(H))
Y=X*.72+.28*(M@X);B=(Y[T[:,None]+np.arange(1,13)]>np.quantile(Y[:144][valid[:144]],.65,axis=0))
print(len(T),flush=True)
data=dict(files=files,codes=codes[:30],windows=T.tolist(),weights=weight.T[:30].tolist(),signals=np.packbits(B[:,:,:30,:].transpose(2,0,1,3),axis=3).tolist())
json.dump(data,open('model.json','w'),separators=(',',':'))
json.dump([names[:30],[[[names[j],round(100*M[i,j],1)] for j in np.argsort(-M[i])[:4]] for i in range(30)],np.einsum('kc,kmct->cmt',base,B)[:30].tolist()],open('partners','w'))
