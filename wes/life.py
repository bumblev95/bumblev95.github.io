"""Run from wes/ with Python, NumPy 2.3.5 and SciPy."""
import json,runpy,numpy as np,scipy
from scipy.optimize import milp,LinearConstraint,Bounds
base=runpy.run_path('replay-2026-12-29.py')
N=base['N']
assert N==30000000
rng=np.random.default_rng(2026122902)
data=json.load(open('life-input.json'))
sites=json.load(open('world.json'))['weather']['sites']
rows=[]
def add(key,group,title,rule,prob,source='',tag='기록 기반',region=0):
 hits=rng.binomial(N,np.array(prob))
 rows.append(dict(key=key,group=group,title=title,rule=rule,n=hits.tolist(),url=source,tag=tag,region=region))
def freq(a):
 b=(sum(a.values())+.5)/(len(a)+1)
 return [(sum(r)+3*b)/(len(r)+3) for m in range(1,13) for r in [[v for d,v in a.items() if int(d[-2:])==m]]]
def series(key,name,value,group='물가'):
 job=key.startswith('CEU')
 if not job:key='CUUR0000'+key
 a=data[key]
 y={}
 for d,v in a.items():
  yr,m=map(int,d.split('-'))
  prev=f'{yr-int(m==1)}-{m-1 or 12:02}'
  if prev in a:
   change=v-a[prev] if job else (v/a[prev]-1)*100
   y[d]=int(change>=value if value>0 else change<=value)
 assert len(y)>190
 title='미국 '+name+' '+((f'{abs(value)/10:g}만 명' if abs(value)>=10 else f'{abs(value)}천 명') if job else f'{abs(value):g}%')+' 이상 '+(('증가' if value>0 else '감소') if job else ('상승' if value>0 else '하락'))
 rule='미국 노동통계국 '+('비농업 사업체 일자리 수' if job else '도시 소비자물가지수 해당 품목')+'의 계절조정 전 전월 대비 변화. 2010년 1월~2026년 11월 중 연속 관측된 달만 사용.'
 add(key,group,title,rule,freq(y),'https://fred.stlouisfed.org/series/'+key)
for item in [('SAF11','식료품 가격',.6),('SAF113','과일·채소 가격',1.5),('SETG01','항공권 가격',4),('SETB01','휘발유 가격',4),('SEHF01','전기요금',2),('SEHF02','도시가스 요금',2),('SETA02','중고차 가격',-1),('SETA01','신차 가격',-.3),('SEEE01','컴퓨터·주변기기·스마트홈 기기 가격',-1),('SEFR','설탕·과자류 가격',1),('SEFV','외식비',.4),('SETD','차량 정비비',.5),('SEHA','주택 임대료',.4)]:series(*item)
series("SEFW","가정용 주류 가격",.3)
series("CEU6500000001","민간 교육·보건 일자리",100,"고용")
series("CEU6054160001","경영·과학·기술 컨설팅 일자리",5,"고용")
series("CEU5552200001","신용 중개·관련 서비스 일자리",-3,"고용")
for code,name,v in [('43492','택배·퀵서비스',40),('70721','숙박업',30),('605415','컴퓨터 시스템 설계·관련 서비스',-5),('42','소매업',-250),('70','여가·숙박·외식업',-250),('20','건설업',100),('6561','민간 교육기관',150),('43481','항공 운송업',3),('50511','출판업',-3)]:
 series('CEU'+code.ljust(8,'0')+'01',name+' 일자리',v,'고용')
add('cancel','여행','미국 국내선 한 달 1만 편 이상 결항','BTS 마케팅 항공사 전체 출발편 월간 결항 집계. 2021~2025년 5개년만 사용.',freq({k:int(v>=10000) for k,v in data['BTS'].items()}),data['url'],'단기 기록')
cities='뉴욕 토론토 멕시코시티 상파울루 부에노스아이레스 산티아고 런던 파리 베를린 로마 마드리드 바르샤바 키이우 모스크바 이스탄불 텔아비브 테헤란 카이로 요하네스버그 라고스 뉴델리 카라치 다카 상하이 도쿄 서울 타이베이 마닐라 자카르타 시드니'.split()
for i,city in enumerate(cities):
 h=sites[str(i)]
 for j in range(2):
  add('temp'+str(i)+'-'+str(j),'날씨',city+' 일평균 기온 '+str(h[2][j])+'°C '+['이상','이하'][j]+' 사흘 연속','ERA5 도시 기준점에서 해당 월 안에 3일 연속 충족. 2010~2025년 같은 달 기록을 전체 빈도로 보정한 계절 추정치.',[r[1] for r in h[3][12*j:12*j+12]],'wes/world.json','계절 기록',i)
v=json.load(open('verified.json'))
add('tykr','태풍','한국에 영향을 미칠 태풍 발생','기상청 영향 태풍의 발생월 기준. 한반도 상륙일과 다를 수 있음.',v['ty']['p'],v['kr'][2],'계절 기록',25)
for key,name,x,g in [
 ('TOTALNSA','자동차 판매 대수',10,'자동차'),('TRFVOLUSM227NFWA','도로 총주행거리',6,'교통'),
 ('HOUSTNSA','민간 주택 착공 가구 수',10,'주택'),('PERMITNSA','민간 주택 허가 가구 수',-10,'주택'),
 ('MRTSSM4541USN','온라인·통신판매 매출',20,'쇼핑'),('MRTSSM443USN','가전·전자제품 매장 매출',20,'쇼핑'),
 ('MRTSSM45322USN','선물·기념품 매장 매출',30,'쇼핑'),('MRTSSM448USN','의류·액세서리 매장 매출',10,'쇼핑'),
 ('MRTSSM45111USN','스포츠용품점 매출',10,'쇼핑'),('MRTSSM444USN','건축·정원용품점 매출',15,'쇼핑'),
 ('MRTSSM7225USN','음식점 매출',-7,'외식'),('IPG3344N','반도체·전자부품 생산',3,'기술'),
 ('IPG3361T3N','자동차·부품 생산',-8,'자동차')]:
 a=data[key];y={}
 for d,val in a.items():
  yr,m=map(int,d.split('-'));prev=f'{yr-int(m==1)}-{m-1 or 12:02}'
  if prev in a:
   z=100*(val/a[prev]-1)
   y[d]=int(z>=x if x>0 else z<=x)
 add(key,g,'미국 '+name+' '+str(abs(x))+'% 이상 '+('증가' if x>0 else '감소'),'FRED '+key+' 계절조정 전 전월 대비. 2010년 1월~'+max(y)+' 관측치 기준. 월별 일수와 연휴 영향 포함.',freq(y),'https://fred.stlouisfed.org/series/'+key)
# Explicit judgement scenarios, kept out of the empirical rankings.
add('mobile','통신','미국 대형 이동통신사에서 여러 주에 걸쳐 통신 장애','AT&T·Verizon·T-Mobile 중 한 곳이 두 주 이상에서 통화 또는 데이터 장애가 2시간 이상 지속됐다고 확인. 매월 5%로 가정.',[.05]*12,'','가정',0)
add('device','신기술','스마트폰에서 인터넷 없이 실시간 영상 통역 기능 출시','애플·삼성·구글 중 한 곳이 오프라인 양방향 영상통화 음성 번역을 일반 사용자에게 최초 배포. 베타 제외. 2·9·10월 10%, 그 외 3% 가정.',[.10 if m in (2,9,10) else .03 for m in range(1,13)],'','가정',-1)
for i in [0,6,7,8,9,10,11,12,13,16,17,18,19,20,21]:
 rows.append(dict(key='w'+str(i),group='세계',tag='기존 모형',region=-1,n=[r[i] for r in base['res']]))
# Jointly allocate 36 slots. One weather story per month, no reused series or city.
pairs=[(m,i) for m in range(12) for i,r in enumerate(rows) if r['tag'] not in ('가정','기존 모형') and r['n'][m]>=.40*N]
cons=[]
def constraint(fn,lo,hi):
 cons.append(LinearConstraint([[int(fn(m,rows[i])) for m,i in pairs]],lo,hi))
for t in range(12):
 constraint(lambda m,r:m==t,3,3)
 for g in ['날씨','물가','고용','쇼핑','주택','자동차']:
  constraint(lambda m,r:m==t and r['group']==g,0,1)
for key in set(r['key'].split('-')[0] for r in rows):
 constraint(lambda m,r:r['key'].split('-')[0]==key,0,1)
cost=[-rows[i]['n'][m]/N for m,i in pairs]
fit=milp(cost,integrality=1,bounds=Bounds(0,1),constraints=cons)
if not fit.success:print([(r["key"],round(max(r["n"])/N,2)) for r in rows[:27]])
assert fit.success,fit.message
out=[[] for _ in range(12)]
for (m,i),v in zip(pairs,fit.x):
 if v>.5:out[m].append(i)
for m,a in enumerate(out):
 a.sort(key=lambda i:-rows[i]['n'][m])
 print(m+1,[(rows[i]['title'],round(rows[i]['n'][m]/N,2)) for i in a])
# Watchlist only. Never promote weak assumptions into the three headline slots.
watch=[[] for _ in range(12)]
for i,r in enumerate(rows):
 if r['tag'] in ('기존 모형','가정') or r['key'] in ('CUUR0000SAF11','CUUR0000SETG01'):
  if r['key']=='mobile':continue # no monthly signal
  t=int(np.argmax(r['n']))
  watch[t].append(i)
assert len(set(i for a in out for i in a))==36
assert all(len(a)==3 and len(set(rows[i]['group'] for i in a))==3 for a in out)
assert all(0<=n<=N for r in rows for n in r['n'])
json.dump(dict(N=N,rows=rows,months=out,watch=watch,scipy=scipy.__version__),open('life.json','w'),ensure_ascii=False,separators=(',',':'))
