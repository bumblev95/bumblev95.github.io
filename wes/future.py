"""Run in wes/ with NumPy 2.3.5 and SciPy 1.17.0. Frozen inputs, 2026-12-29."""
import numpy as np, json, re, runpy
from scipy.optimize import milp,LinearConstraint,Bounds
read=lambda x:json.load(open(x+'.json'))
anchors=read('anchors');life=read('life-input');world=read('world')
base=runpy.run_path('replay-2026-12-29.py')
N=30_000_000
assert N==base['N']
rng=np.random.default_rng(271229)
# Explicit paths for two persistent binary factors. Sample conditional events
# in exchangeable blocks; counts are sufficient for marginal rankings.
states=np.zeros(N,np.uint8)
hist=[]
for t in range(12):
 for bit,(p,q) in enumerate([(15,55),(23,61)]):
  active=(states>>bit)&1
  mask=rng.integers(100,size=N,dtype=np.uint8)<(p+(q-p)*active)
  states^=(active^mask.astype(np.uint8))<<bit
 hist.append(np.bincount(states,minlength=4))
hist=np.array(hist)
assert np.all(hist.sum(axis=1)==N)
rows=[]
def add(key,typ,g,title,why,rule,url,p,impact,novel,interest,cluster,place='',axis=0):
 p=np.broadcast_to(np.array(p,float),(12,))
 f=np.array([.85,1.45,.85,1.45] if not axis else [.84,.75,1.4,1.26])
 q=np.clip(p[:,None]*f,0,.97)
 n=rng.binomial(hist,q).sum(axis=1)
 rows.append(dict(key=key,typ=typ,group=g,title=title,why=why,rule=rule,url=url,n=n.tolist(),cluster=cluster,place=place,
 low=(np.minimum(q*.5,1)*hist).sum(axis=1).round().astype(int).tolist(),high=(np.minimum(q*1.5,1)*hist).sum(axis=1).round().astype(int).tolist(),
 ratings=[impact,novel,interest]))
# Scenario priors from a uniform rubric, not observations. Give each option
# one opportunity at the event. Additional hurdles reduce the conditional rate.
sports={'스포츠','축구','럭비','육상'}
for i,a in enumerate(anchors):
 for j,title in enumerate(a['options']):
  public=a['group'] in sports|{'영화','우주','에너지'}
  demo=bool(re.search('시연|전시|선보|공개|등장',title))
  multi=bool(re.search('두 곳|세 곳|세 나라|개국|세 국가|두 국가|5개국|두 브랜드|두 정부|두 대륙|세 종목|두 모델',title))
  barrier=bool(re.search('사상|처음|세계기록|중단|탈락|지연|교신에 실패|미룬|역대|한 국가|패한다|우승|연장|퇴장',title))
  mass=bool(re.search('가정|소비자|휴대|로봇|전기차|게임|위성|선수|배터리|스마트|채용|관람객|관광|열차|무료|일식|우주|통신|소행성',title))
  p=.24 if demo else .18 if public else .13
  p*=.66 if multi else 1
  p*=.62 if barrier else 1
  # Additional public-verification hurdles: hard numeric cutoffs, binding launches
  # and simultaneous prerequisites. Never tune to the identity of a winner.
  p*=.84**min(2,len(re.findall(r'\d+[가-힣%]|이상|미만|이하',title)))
  p*=.8 if re.search('계약|서명|정규|의무|약속|실제|출시|보장',title) else 1
  p*=.86 if re.search('동시|연속|공동|직접|현장',title) else 1
  probs=np.zeros(12);probs[a['m']-1]=p
  tag=a['anchor']
  why=tag+' · '+a['question']
  rule=f"2027년 {a['m']}월 중 "+tag+" 관련 결과가 주최 측·기관·기업의 공개 기록으로 확인돼야 합니다. 일정 자체나 계획만으로는 적중하지 않습니다."
  add(f'new{i}-{j}','일정 연계',a['group'],title,why,rule,a['url'],probs, .72 if public else .85 if multi else .77,.93 if barrier or demo else .78,.96 if mass else .77,'event'+str(i),str(a['s']),int(not barrier))
countries='미국 캐나다 멕시코 브라질 아르헨티나 칠레 영국 프랑스 독일 이탈리아 스페인 폴란드 우크라이나 러시아 튀르키예 이스라엘 이란 이집트 남아공 나이지리아 인도 파키스탄 방글라데시 중국 일본 한국 대만 필리핀 인도네시아 호주'.split()
areas={'북미':[0,1,2],'남미':[3,4,5],'서유럽':[6,7,8,9,10],'동유럽':[11,12,13],'중동·북아프리카':[14,15,16,17],'남아시아':[20,21,22],'동아시아':[23,24,25,26],'동남아·호주':[27,28,29]}
catalog=[
('교통','운송 파업으로 이틀 이상 예정편 30%가 취소된다','한 운송 부문 전국 예정 운행의 30% 이상이 파업으로 이틀 이상 취소','여행객이 대체 노선을 찾아야 할 수 있어요.'),
('대피','재난 한 건으로 5만 명 이상에게 대피 명령이 내려진다','폭풍·홍수·산불 중 단일 사건으로 당국이 5만 명 이상에 대피를 명령','여러 도시의 숙박·교통 수요가 한꺼번에 바뀔 수 있어요.'),
('전력','한 번의 정전으로 100만 가구 이상이 전기를 잃는다','전력 운영사 집계상 비계획 정전 한 건으로 100만 가구 이상 공급 중단','대중교통과 매장 결제도 영향을 받을 수 있어요.'),
('개인정보','한 번에 주민 100만 명 이상의 정보가 유출된 사실이 드러난다','기관이 새로 확인한 단일 사건의 실제 피해자 수 기준, 중복 레코드 제외','피해 사실을 알게 되는 달을 예측해요.'),
('일자리','한 회사가 국내 일자리 3천 개 이상을 줄이겠다고 발표한다','한 기업이 해당 국가에서 3천 개 이상 일자리 감축 계획을 공식 발표','협력사와 지역 상권도 영향을 받을 수 있어요.')]
catalog.extend([
 ('정치','국가 수반이 임기를 채우지 않고 사임을 발표한다','대통령제 대통령 또는 의원내각제 총리의 중도 사임 발표. 선거에 따른 교체 제외','예정된 정권 교체는 세지 않아요.'),
 ('기업','본사가 있는 기업이 50억 달러 이상에 매각되는 계약이 체결된다','피인수 회사 본사 기준 50억 미국 달러 이상 구속력 있는 계약 체결','인수 협상 보도만 나온 경우는 제외해요.'),
 ('외교','정부가 해외 법인 10곳 이상을 자산 동결 명단에 추가한다','중앙정부 단독 조치로 외국 법인 10곳 이상 신규 지정. EU 공동조치 제외','해당 기업과 거래하는 업체들이 결제 차질을 겪을 수 있어요.'),
 ('시위','한 도시에서 하루 5만 명 이상이 정부 정책에 반대해 거리로 나온다','당국 또는 독립 기관 집계로 단일 도시에서 하루 5만 명 이상 정책 반대 시위','여러 도시의 참가자를 더하지 않아요.')])
mentions=read("evidence")["mentions"]
res=np.array(base['res'])/N
for area,ids in {**areas,**{x:[i] for i,x in enumerate(countries)}}.items():
 for j,(g,title,rule,why) in enumerate(catalog):
  a=[]
  for k in ids:
   idx=[2,3,4,5,6,1,8,9,0][j]
   v=res[:,22+10*k+idx].copy()
   # Prior mentions are a timing proxy only, shrunk towards no seasonality.
   dates=mentions.get(f'c{k}-{idx}',[])
   counts=np.bincount([d%100-1 for d in dates if 201000<d<202600],minlength=12)
   v*=np.clip((counts+10)/(counts.mean()+10),.85,1.2)
   h=np.array(world['weather']['sites'][str(k)][3])[:,1].reshape(2,12).sum(axis=0)
   if j in (1,2):v=v*(1+(h-h.mean())*(1.15 if j==2 else .75))
   a.append(v)
  probs=1-np.prod(1-np.array(a),axis=0)
  where='·'.join(countries[k] for k in ids)
  add('shock'+str(ids[0])+'-'+str(len(ids))+'-'+str(j),'지역 모형',g,area+(' 중 한 나라에서 ' if len(ids)>1 else '에서 ')+title,why,where+' 중 한 국가에서 '+rule+'. 권역별 합산은 제외.','wes/world.json',probs,.95,.84,.91,'shock'+str(j),area)
# Outlier moves, seasonality removed using expanding prior-year same-month median.
for key,name,unit,threshold in [
 ('CUUR0000SAF11','식료품 가격','%p',.5),('CUUR0000SAF113','과일·채소 가격','%p',2),('CUUR0000SETG01','항공료','%p',6),('CUUR0000SETB01','휘발유 가격','%p',7),('CUUR0000SETA02','중고차 가격','%p',2),('CUUR0000SEHF01','전기요금','%p',1.5),('CUUR0000SEHF02','도시가스 요금','%p',4),('CUUR0000SEEE01','컴퓨터·주변기기·스마트홈 기기 가격','%p',1.5),('CUUR0000SETD','차량 정비비','%p',.6),('CUUR0000SEFV','외식비','%p',.4),('TRFVOLUSM227NFWA','도로 총주행거리','%p',4),('TOTALNSA','자동차 판매량','%p',10),('HOUSTNSA','신규 주택 착공','%p',15),('IPG3344N','반도체·전자부품 생산','%p',4),('MRTSSM4541USN','온라인·통신판매 매출','%p',7)]:
 a=life[key];samples=[[] for _ in range(12)]
 for d,v in sorted(a.items()):
  y,m=map(int,d.split('-'));prev=f'{y-int(m==1)}-{m-1 or 12:02}'
  if prev in a:samples[m-1].append((v/a[prev]-1)*100)
 for sign in [1,-1]:
  test=[[int(sign*(v[k]-np.median(v[:k]))>=threshold and sign*v[k]>0) for k in range(5,len(v))] for v in samples]
  rate=(sum(map(sum,test))+.5)/(sum(map(len,test))+1)
  p=[(sum(v)+5*rate)/(len(v)+5) for v in test]
  limits=[round(float(np.median(v))+sign*threshold,3) for v in samples]
  add('tail'+key+str(sign),'과거 편차','생활비' if key.startswith('CU') else '소비·생산','미국 '+name+(' 상승률이 평년보다 ' if sign==1 else ' 변화율이 평년보다 ')+str(threshold)+'%p 이상 '+('높아진다' if sign==1 else "낮아진다"),'2010년 이후 같은 달의 전월 대비 변화율 중앙값과 비교했어요.', '계절조정 전 전월비가 '+('양수이면서 {limit}% 이상' if sign==1 else '음수이면서 {limit}% 이하')+'이어야 합니다.','https://fred.stlouisfed.org/series/'+key,p,.82,.73,.93,'tail'+key,'USA')
  rows[-1]['limits']=limits
def score(r,m):
 n=r['n'][m]/N
 return .4*n+np.dot(r['ratings'],[.25,.2,.15])
pairs=[]
for i,r in enumerate(rows):
 for m,n in enumerate(r['n']):
  if n<.035*N or n<.55*max(r['n']):continue
  if r['typ']=='지역 모형' and n<np.mean(r['n'])*1.04:continue
  pairs.append((i,m))
constraints=[]
def bound(f,l,h):
 constraints.append(LinearConstraint([[int(f(rows[i],m)) for i,m in pairs]],l,h))
for t in range(12):
 bound(lambda r,m:m==t,3,4)
 bound(lambda r,m:m==t and r['typ']=='일정 연계',1,3)
 bound(lambda r,m:m==t and r['typ']=='과거 편차',0,1)
 for g in set(r['group'] for r in rows):
  bound(lambda r,m:m==t and r['group']==g,0,1)
for k in set(r['cluster'] for r in rows):bound(lambda r,m:r['cluster']==k,0,1)
for g in set(r['group'] for r in rows):bound(lambda r,m:r['group']==g,0,8 if g=='생활비' else 4)
for area in areas:
 bound(lambda r,m:r['place']==area,0,2)
for t in range(12):
 bound(lambda r,m:r['typ']=='지역 모형' and m==t,0,1)
cost=[.54-score(rows[i],m) for i,m in pairs]
fit=milp(cost,integrality=1,bounds=Bounds(0,1),constraints=constraints)
if not fit.success:
 for t in range(12):print(t,set(rows[i]['cluster'] for i,m in pairs if m==t))
assert fit.success,fit.message
months=[[] for _ in range(12)]
for (i,m),v in zip(pairs,fit.x):
 if v>.5:months[m].append(i)
for m,a in enumerate(months):
 a.sort(key=lambda i:(rows[i]['typ']=='과거 편차',-score(rows[i],m)))
 print(m+1,' / '.join(rows[i]['title']+' '+str(round(rows[i]['n'][m]/300000,1)) for i in a))
assert len(set(rows[i]['cluster'] for a in months for i in a))==sum(map(len,months))
assert len(set(r['key'] for r in rows))==len(rows)
print(len(rows),len(pairs),sum(map(len,months)))
json.dump(dict(N=N,seed=271229,hist=hist.tolist(),months=months,rows=rows),open('future.json','w'),ensure_ascii=False,separators=(',',':'))
