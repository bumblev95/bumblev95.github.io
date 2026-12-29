async function showChains(){
 const root=document.getElementById('newsTest');
 try{
 const json=await fetch('wes/chain.json',{cache:'no-store'});
 if(!json.ok)throw Error(json.status);
 const s=await json.json(),pct=n=>(100*n).toFixed(2)+'%',pp=n=>(n>=0?'+':'')+(100*n).toFixed(2)+'%p';
 const cards=s.results.map((r,j)=>{
 const i=r.near.findIndex(z=>z[6]&&z[7]),row=r.near[i],all=dict=>new Map(dict).get(row[0]);
 const item=all(r.effects).filter(x=>x.case)[0],miss=r.log.filter(x=>x[0]<row[0]&&x[1]===0&&x[6]).length;
 const title=j?'우크라이나 전면 침공':'코로나19 국제 비상사태 선언';
 const link=j?'https://www.govinfo.gov/content/pkg/DCPD-202200075/html/DCPD-202200075.htm':'https://www.theguardian.com/world/2020/jan/22/coronavirus-china-measures-rein-spread-mutate-disease-death-toll';
 const headline=j?'미국과 독일 정상의 러시아 침공 대응 논의':'우한의 교통 통제 발표';
 return '<article><small>'+title+' · '+(j?'2022.02.24':'2020.01.30')+'</small><h3>'+r.lead+'일 전 <span>세계 경보</span></h3><p>'+(j?'2월 13일, 국가 간 보도 연결을 넣자 경보선을 간신히 넘었어요. 그 주 러시아·우크라이나 공동 언급을 빼도 경보는 유지됐어요.':'1월 26일, 우한의 교통 통제가 보도된 뒤 경보가 켜졌어요. 최초 발생은 이미 알려져 있었어요.')+'</p>'+
 '<div class="meter">'+[['원래 점수',row[4]],['관련 보도 4주 제외',r.monthdrop[i]]].map(([label,v])=>'<div><span>'+label+'</span><b>'+pct(v)+'</b><div><i style="width:'+Math.min(v*1000,100)+'%"></i><s style="left:'+row[5]*1000+'%"></s></div></div>').join('')+'</div><small>세로선은 당시 경보 기준 '+pct(row[5])+' · 가로축 0~10%</small>'+
 '<details><summary>보도 한 건의 영향과 주별 비교</summary><p><a href="'+link+'" target="_blank" rel="noopener">'+item.day+' · '+headline+' ↗</a></p><p>이 항목 하나를 빼면 '+pct(row[4]-item.delta)+'로 바뀝니다. 포함했을 때의 차이는 '+pp(item.delta)+'예요. 같은 사건의 다른 보도는 남아 있습니다.</p>'+
 '<p>그 주의 관련 보도 '+row[7]+'건을 빼면 '+pct(r.without[i])+', 직전 4주까지 빼면 '+pct(r.monthdrop[i])+'입니다. 모형은 고정하고 입력만 바꾼 비교입니다.</p>'+
 '<div class="scroll">'+table(['일요일','보도만','국가 연결 포함','경보선'],r.near.map(z=>[z[0],pct(z[3]),pct(z[4]),pct(z[5])]))+'</div><p>2015년부터 이 경보 직전까지 오경보 '+miss+'주. 전체 검증 기간에는 경보 '+r.alerts+'주 중 '+r.false+'주에 해당 유형의 사건이 28일 안에 없었어요.</p></details></article>';
 }).join('');
 const metrics=s.results.map((r,j)=>[j?'분쟁':'보건',...r.loss.map(v=>v.toFixed(5)),r.matched.length+' / '+r.observed.length,r.false+' / '+r.alerts]);
 root.innerHTML='<div class="chainTitle"><small>주간 검증　/　2015년 이후 622주</small><h2>뉴스에서 위험을 얼마나 일찍 읽었을까?</h2></div><p>매주 일요일에 그다음 28일의 세계 위험을 계산했어요. 두 사례 모두 관련 보도가 나온 뒤 세계 경보가 켜졌습니다. 어느 나라에서 어떤 사건이 일어날지 맞힌 기록은 아닙니다.</p><div class="chainCards">'+cards+'</div>'+
 '<details open><summary>국가 간 연결을 더하면 정확해졌을까?</summary><div class="scroll">'+table(['분야','과거 빈도','보도만','국가 연결 포함','포착 사건','오경보 주'],metrics)+'</div><p>브라이어 오차는 낮을수록 좋습니다. 분쟁은 조금 낮아졌지만 표본이 작아 개선을 확정할 수 없어요. 보건은 오히려 높아졌습니다. 연속된 경보는 주별로 세며 한 사건을 여러 주에 걸쳐 경고할 수 있어요.</p></details>'+
 '<details><summary>연결 학습과 3천만 경로 재현</summary><p>2006년부터 2026년 12월 27일까지 영어권 시사 연표에서 보건·안보 관련 요약 '+(27549).toLocaleString('ko-KR')+'건을 추렸어요. 70개 국가·지역의 언급량이 다음 주 다른 지역의 보도량과 어떻게 연결됐는지 과거 데이터로 매주 다시 학습했습니다. 실제 전파나 군사 행동의 인과관계는 알 수 없습니다.</p><p>보도 수·주제·지역과 시차 연결을 사용한 로지스틱 회귀입니다. 학습 시점까지 결과가 확정된 주만 사용하고, 훈련 점수 상위 10%이면서 과거 발생 빈도의 2배 이상이면 경보를 냈습니다. 관련 보도는 코로나·우한 또는 러시아와 우크라이나를 함께 언급한 요약을 사후 대조했습니다. 연표는 사후 수정될 수 있고 전쟁 목록도 불완전합니다.</p><p>2026년 12월 27일과 비슷한 과거 '+s.sim.blocks.length+'개 시작점에서 각각 이어지는 52주를 보건과 분쟁이 함께 움직이도록 3천만 번 복원 추출했어요. 시작점이 서로 겹치고 오경보가 많아 이 비율은 미래 확률로 제시하지 않습니다. 위 경보 날짜는 주별 재검증에서 얻었습니다.</p><p>출처　<a href="https://en.wikipedia.org/wiki/Portal:Current_events">Wikipedia 기여자 · 시사 연표</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="https://www.who.int/news-room/detail/29-06-2020-covidtimeline">WHO</a> · <a href="https://en.wikipedia.org/wiki/List_of_interstate_wars_since_1945">전쟁 표본</a> · <a href="wes/chain.json">주별 결과</a> · <a href="wes/chain.py">재현 코드</a> · <a href="wes/bulletins.json.gz">추출 데이터</a></p></details>';
 }catch(err){root.textContent='주간 재검증 자료를 읽지 못했습니다.';console.error(err)}
}
showChains();
