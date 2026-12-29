const history=[[1610,1709,1810,1909,2209,2309,2407,2410,2508,2509,2510],[1002,1103,1204,2507],[1405,1408,1602,1907,2001,2207,2408],[1302,1601,1609,1709],[1512,1612,1703,1706,1712,1803,1806,1809,1812,2203,2205,2206,2207,2209,2211,2212,2302,2303,2305,2307],[1908,1909,1910,2003,2409,2411,2412,2509,2510,2512]];
function predictors(y,m,k,H=history){
 const a=H[k].filter(x=>x<100*y), t=y-10, freq=(a.length+.5)/(12*t+1), seasonal=k==0||k>=4;
 const old=seasonal?(a.filter(x=>x%100==m).length+4*freq)/(t+4):freq;
 // exponentially weighted recent years and neighboring months
 let sum=0,n=0;
 for(let j=10;j<y;j++)for(let l=1;l<=12;l++){
 const w=Math.pow(.8,y-j-1)*(seasonal?(m===l?1:Math.abs(l-m)===1?.2:.04):1);
 sum+=w*a.includes(j*100+l);n+=w
 }
 const recent=(sum+2*freq)/(n+2);
 // prior-year state: previous six months, pooled across the two rate directions
 let base=0,count=0,hits=0;
 if(k>=4){
 let state=(j,i)=>Math.sign(H[i].filter(x=>Math.floor(x/100)==j-1&&x%100>=7).length);
 for(let j=11;j<y;j++)for(let i of [4,5]){
 if(state(j,i)==state(y,k)&&state(j,9-i)==state(y,9-k)){
 hits+=H[i].filter(x=>Math.floor(x/100)==j).length;count+=12;
 }}
 base=(hits+12*freq)/(count+12)
 }else base=freq;
 const regime=k>=4?Math.min(.95,old*(.35+.65*base/freq)):old;
 return [freq,old,recent,regime]
}
function test(){
 let loss=[0,0,0,0,0],rows=[],pairs=[],bytype=[];
 function weights(){let z=loss.slice(0,4).map(x=>Math.exp(-1.5*(x-Math.min(...loss))));return z.map(x=>x/z.reduce((a,b)=>a+b))}
 for(let y=15;y<=25;y++){
 let w=weights(),items=[];
 for(let k=0;k<6;k++)for(let m=1;m<=12;m++){
 let p=predictors(y,m,k),a=+history[k].includes(y*100+m);
 p.push(p.reduce((s,x,i)=>s+w[i]*x,0));
 p.forEach((x,i)=>loss[i]+=(x-a)**2);items.push({k,m,p,a});pairs.push({k,m,p,a,y});
 }
 let top=[1,4].map(i=>{let cut=items.map(x=>x.p[i]).sort((a,b)=>b-a)[9],tie=(10-items.filter(x=>x.p[i]>cut).length)/items.filter(x=>x.p[i]===cut).length;return items.reduce((s,x)=>s+x.a*(x.p[i]>cut?1:x.p[i]===cut?tie:0),0)});
 rows.push([y+2000,items.reduce((s,x)=>s+x.a,0),...top])
 }
 function bs(arr){return [1,4].map(i=>arr.reduce((s,x)=>s+(x.p[i]-x.a)**2,0)/arr.length)}
 return {scores:loss.map(x=>x/pairs.length),rows,weights:weights(),late:bs(pairs.filter(x=>x.y>=21)),types:history.map((_,k)=>bs(pairs.filter(x=>x.k===k)))}
}

const cfg={"core":[["대서양에서 5등급 허리케인 발생","해당 월에 최대 지속풍속이 5등급에 이른 폭풍 1개 이상","기후"],["세계 어디서든 규모 8.5 이상 강진","같은 달 여러 지진도 한 건으로 집계","재난"],["WHO 국제 공중보건 비상사태 신규 선언","기존 비상사태 연장 제외","보건"],["북한의 추가 핵실험","CTBTO가 핵실험에 부합하는 신호를 확인하고 북한이 발표","안보"],["미 연준이 정책금리 인상","목표 범위가 실제 오른 달 기준","경제"],["미 연준이 정책금리 인하","목표 범위가 실제 낮아진 달 기준","경제"],["미국이 중국행 AI 칩 수출을 추가 제한","새 칩 또는 업체에 허가 의무를 확대하는 규정 발표","통상"],["중국이 핵심 광물 수출 통제 확대","기존 대상 외 광물이나 국가에 새 허가·금지 조치 발표","통상"],["대만 주변 선박 통행 제한이 하루 이상 지속","중국 당국의 신규 통제로 민간 선박의 우회가 확인된 경우","안보"],["미국과 쿠바 사이에 새로운 무력 충돌","양국 군대의 직접 공격이 새로 발생한 달","안보"],["중동 분쟁으로 주요 석유 수송로 차질","무력 충돌로 주요 해협이나 송유관 운송이 48시간 이상 중단","에너지"],["주요 컨테이너 선사 두 곳 이상이 항로 우회","안보·재난을 이유로 국제 항로 변경을 새로 공지","물류"],["한 기업이 AI 전환을 이유로 5천 명 이상 감원 발표","한 달 내 단일 기업 발표 기준, 회사가 AI를 이유로 명시","AI"],["세계 주요 클라우드 서비스의 다지역 장애","AWS·Azure·Google Cloud 중 한 곳이 두 개 이상 리전에서 2시간 이상 장애 확인","기술"],["대형 은행에 긴급 구제 조치","자산 미화 1천억 달러 이상 은행의 공적 구제 또는 당국 주도 인수 발표","경제"],["우크라이나 전선에서 7일 이상 전면 휴전","양측 합의 후 전선 전반에서 7일을 채운 달, 부분 휴전 제외","안보"],["캐나다 산불로 1만 명 이상 신규 대피 명령","한 주 또는 준주에서 해당 월 명령 대상 인구 기준","기후"],["북미 폭염으로 전력 순환 차단","미국 또는 캐나다 전력망 운영자가 폭염 관련 순환 정전을 실제 시행","기후"],["AI 데이터센터 전력 연결 신규 제한","미국 주정부 또는 전력망 운영기관이 대형 센터 접속 유예를 발표","AI"],["휴머노이드 1천 대 이상 현장 배치 계약","단일 제조·물류 고객과의 확정 계약 공개, 시범사업과 의향서 제외","AI"],["프랑스 대선 관련 대규모 거리 시위","선거를 명시한 시위에 하루 전국 5만 명 이상 참여, 당국 집계","정치"],["주요 곡물 수출국이 수출 제한 도입","미국·러시아·인도·우크라이나·아르헨티나 중 밀·쌀·옥수수 신규 금지 또는 쿼터","식량"]],"prior":[[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.021243523316062177,0.010880829015544042,0.14,0.05,0.055,0.08600000000000001,0.045,0.035,0.12,0.065,0.021,0.035,0.001,0.001,0.05,0.04,0.002,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.00854922279792746,0.0013056994818652849,0.14,0.05,0.055,0.06332250484590314,0.045,0.035,0.065,0.065,0.021,0.035,0.001,0.001,0.05,0.044,0.006,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.22124352331606217,0.060880829015544036,0.07,0.05,0.055,0.047073369522607364,0.045,0.035,0.065,0.065,0.021,0.035,0.001,0.001,0.05,0.048,0.04,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.021243523316062177,0.010880829015544042,0.07,0.05,0.055,0.03543035529371539,0.045,0.035,0.12,0.065,0.021,0.035,0.022500000000000003,0.016,0.05,0.052000000000000005,0.27,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.01454922279792746,0.0013056994818652849,0.07,0.05,0.055,0.027087771049258143,0.045,0.035,0.065,0.065,0.021,0.035,0.08700000000000001,0.061,0.05,0.056,0.13,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.17124352331606219,0.010880829015544042,0.07,0.05,0.055,0.02111004822700495,0.045,0.035,0.065,0.065,0.021,0.035,0.17300000000000001,0.121,0.05,0.06,0.025,0.035],[0.061917098445595856,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.12124352331606218,0.010880829015544042,0.07,0.05,0.055,0.016826822658929017,0.045,0.035,0.12,0.065,0.021,0.035,0.216,0.151,0.05,0.064,0.005,0.035],[0.061917098445595856,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.002549222797927461,0.007305699481865284,0.07,0.05,0.055,0.013757757429152404,0.045,0.035,0.065,0.065,0.021,0.035,0.1945,0.136,0.05,0.068,0.002,0.035],[0.26191709844559585,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.12124352331606218,0.16088082901554404,0.07,0.05,0.055,0.011558676097824124,0.045,0.035,0.065,0.065,0.021,0.035,0.08700000000000001,0.061,0.05,0.07200000000000001,0.002,0.035],[0.21191709844559586,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.021243523316062177,0.11088082901554404,0.07,0.05,0.055,0.009982965469429117,0.045,0.035,0.12,0.065,0.021,0.035,0.022500000000000003,0.016,0.05,0.07600000000000001,0.002,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.07124352331606218,0.060880829015544036,0.07,0.05,0.055,0.008853919467780191,0.045,0.035,0.065,0.065,0.021,0.035,0.001,0.001,0.05,0.08,0.002,0.035],[0.011917098445595855,0.023316062176165803,0.038860103626943004,0.023316062176165803,0.032549222797927456,0.013305699481865284,0.07,0.05,0.055,0.008044922656520593,0.045,0.035,0.065,0.065,0.021,0.035,0.001,0.001,0.05,0.08399999999999999,0.002,0.035]],"countries":["미국","캐나다","멕시코","브라질","아르헨티나","칠레","영국","프랑스","독일","이탈리아","스페인","폴란드","우크라이나","러시아","튀르키예","이스라엘","이란","이집트","남아공","나이지리아","인도","파키스탄","방글라데시","중국","일본","한국","대만","필리핀","인도네시아","호주"],"groups":[["대규모 반정부 시위","하루 한 도시에서 정부 정책 반대 시위 5만 명 이상, 당국 또는 독립 집계","정치",0.023],["내각 수반 중도 사퇴","임기 중 대통령제 국가의 대통령 또는 의원내각제 총리 사임 공식 발표, 통상 선거 교체 제외","정치",0.008],["주요 교통망 파업","철도·항공·항만 중 하나가 파업으로 이틀 이상 예정 운행의 30% 이상 취소, 전국 기준","물류",0.015],["재난 대피 명령","단일 홍수·폭풍·산불에 따른 공식 대피 명령 대상 5만 명 이상","기후",0.018],["대규모 정전","단일 비계획 정전으로 100만 가구 이상 전력 공급 중단, 운영사 집계","에너지",0.014],["대규모 개인정보 유출 확인","단일 사건으로 주민 100만 명 이상 피해를 당국·기관이 새로 확인, 레코드 수 제외","기술",0.017],["대기업 국내 감원","단일 기업이 해당 국가 일자리 3천 개 이상 감축 계획을 공식 발표","고용",0.021],["국가 신용등급 하락","무디스·피치·S&P 중 한 곳 이상 장기 외화 국가등급 하향, 전망만 변경은 제외","경제",0.012],["대형 인수합병 발표","피인수 기업 본사 소재국 기준 미화 50억 달러 이상 구속력 있는 인수 계약 발표","경제",0.019],["신규 대외 제재","중앙정부가 외국 법인 10곳 이상을 자산동결 명단에 신규 지정, EU 공동조치 중복 제외","통상",0.012]],"extra":[]};
const validDate=d=>/^20\d\d-\d\d-\d\d$/.test(d)&&new Date(d).toISOString().slice(0,10)===d;
const day=d=>Date.parse(d)/86400000;
const assert=(b,msg)=>{if(!b)throw Error(msg)};
const cap=x=>Math.max(.00001,Math.min(.99999,x));
const round=x=>Math.round(x*1e6)/1e6;
const ratingHistory={"0": 0.0189265, "1": 0.0105932, "2": 0.0230932, "3": 0.0439265, "4": 0.0772598, "5": 0.0314265, "6": 0.0314265, "7": 0.0522598, "8": 0.0064265, "9": 0.0480932, "10": 0.0439265, "11": 0.0105932, "12": 0.0980932, "14": 0.0647598, "15": 0.0272598, "17": 0.0772598, "18": 0.0564265, "19": 0.0355932, "20": 0.0105932, "21": 0.0314265, "22": 0.0189265, "23": 0.0147598, "24": 0.0272598, "25": 0.0064265, "26": 0.0064265, "27": 0.0064265, "28": 0.0064265, "29": 0.0064265};
const verifiedPrior={"c0-8": 0.11213333333333333, "c6-1": 0.018266666666666667, "c9-1": 0.030766666666666668};
function catalog(extra){
 let list=cfg.core.map(([name,rule,group],i)=>({id:'w'+i,name,rule,group,kind:i<6?'기록':'가정'}));
 cfg.countries.forEach((country,i)=>cfg.groups.forEach(([name,rule,group,prior],j)=>{
 list.push({id:'c'+i+'-'+j,name:country+' · '+name,rule,group,prior:j===7?(ratingHistory[i]??prior):prior,kind:j===7&&ratingHistory[i]?'등급 기록':'가정'})
 }));
 for(let x of list)if(verifiedPrior[x.id]){x.prior=verifiedPrior[x.id];x.kind="사례 보정"}
 return list.concat(extra)
}
function run(prev,delta){
 const {asof,signals=[],resolutions=[],add=[]}=delta;
 assert(validDate(asof)&&asof>(prev?.asof||'')&&asof<'2028-04-01','invalid or duplicate issue date');
 const extra=(prev?.extra||[]).concat(add);
 for(const a of extra)assert(/^x[0-9]+$/.test(a.id)&&a.name&&a.rule&&a.group&&a.kind==='가정'&&a.prior>0&&a.prior<.5,'bad new event');
 const events=catalog(extra),ids=events.map(a=>a.id);
 assert(new Set(ids).size===ids.length&&new Set(events.map(a=>a.name)).size===ids.length,'duplicate');
 const evidence=x=>assert(ids.includes(x.id)&&validDate(x.date)&&x.date<=asof&&/^https:\/\/[^\s]+$/.test(x.url)&&x.note?.length>=5,'invalid evidence');
 let news=(prev?.news||[]).filter(x=>day(asof)-day(x.date)<=60);
 for(let x of signals){
 evidence(x);assert([1,-1].includes(x.sign),'sign');
 if(!news.some(y=>x.id===y.id&&x.url===y.url))news.push(x)
 }
 const outcomes={...prev?.outcomes},locked={...prev?.locked};
 const months=Array.from({length:12},(_,i)=>'2027-'+String(i+1).padStart(2,'0'));
 // Freeze the last issued forecast before each month. Never fill gaps using future data.
 for(const m of months)if(m<=asof.slice(0,7)&&!locked[m]&&prev?.asof<m+'-01'&&prev?.forecast[m])
 locked[m]={asof:prev.asof,p:prev.forecast[m]};
 for(const x of resolutions){
 evidence(x);assert(months.includes(x.month)&&x.month<=asof.slice(0,7)&&[0,1].includes(x.actual),'bad resolution');
 if(x.actual===0)assert(asof.slice(0,7)>x.month&&x.complete===true&&x.date.slice(0,7)>x.month,'negative requires completed coverage');
 else assert(validDate(x.occurred)&&x.occurred.slice(0,7)===x.month&&x.occurred<=x.date,'bad occurrence');
 let key=x.month+'/'+x.id;
 if(outcomes[key])assert(outcomes[key].actual===x.actual,'conflicting outcome');
 else outcomes[key]=x;
 }
 const audit=test(),forecast={},scores=[],byGroup={};
 const historyNow=history.map(a=>a.slice());
 historyNow[4].push(2609,2612);
 const obs=Object.values(outcomes);
 for(const x of obs){
 const lock=locked[x.month],p=lock?.p[x.id];
 if(p!=null)scores.push({month:x.month,id:x.id,p,actual:x.actual,loss:round((p-x.actual)**2),issue:lock.asof});
 if(x.month>=asof.slice(0,7))continue;
 let key=x.id.startsWith('c')?'type'+x.id.split('-')[1]:x.id;
 (byGroup[key]??=[]).push(x)
 }
 // Learn links only from fully resolved source and target pairs.
 let lag=null,weights={};
 const link=(i,j,prior,d=1)=>{
 const key=i+'>'+j+'+'+d;
 if(weights[key]!==undefined)return weights[key];
 const cells=[[0,0],[0,0]];
 for(let a=0;a<12-d;a++){
 let s=outcomes[months[a]+'/'+ids[i]],t=outcomes[months[a+d]+'/'+ids[j]];
 if(s&&t&&months[a+d]<asof.slice(0,7))cells[s.actual][t.actual]++
 }
 let [no,yes]=cells,na=no[0]+no[1],nb=yes[0]+yes[1];
 let change=na>=2&&nb>=2?(yes[1]/nb-no[1]/na):prior;
 let confidence=na>=2&&nb>=2?Math.min(na,nb)/(12+Math.min(na,nb)):0;
 return weights[key]=round(prior+confidence*(change-prior))
 };
 for(let [idx,month] of months.entries()){
 if(month<asof.slice(0,7)){lag=ids.map(id=>outcomes[month+'/'+id]?.actual??locked[month]?.p[id]??0);continue}
 const horizon=Math.max(0,day(month+'-01')-day(asof)),m=idx+1;
 const p=events.map((event,k)=>{
 let b=event.prior??cfg.prior[idx][k];
 if(k<6){
 const pred=predictors(k>=4?27:26,m,k,historyNow);
 b=pred.reduce((s,x,i)=>s+x*audit.weights[i],0);
 if(k>=4&&![1,3,4,6,7,9,10,11].includes(m))b*=.12;
 }
 const key=event.id.startsWith('c')?'type'+event.id.split('-')[1]:event.id;
 const sample=byGroup[key]||[];
 // Require positive and negative coverage, avoid training on reported positives alone.
 if(sample.length>=5&&sample.length >= (event.id.startsWith("c")?30:1)*Math.max(1,months.filter(m=>m<asof.slice(0,7)).length)*.8&&sample.some(x=>!x.actual)&&sample.some(x=>x.actual))
 b=.75*b+.25*(sample.reduce((s,x)=>s+x.actual,0)+20*b)/(sample.length+20);
 let boost=0;
 for(const z of news)if(z.id===event.id)boost+=z.sign*.42*Math.exp(-(day(asof)-day(z.date)+horizon)/21);
 const factor=Math.exp(Math.max(-1,Math.min(1,boost)));
 return cap(b*factor/(1-b+b*factor))
 });
 const fixed=k=>outcomes[month+'/'+ids[k]]?.actual;
 function edge(i,j,c,d=1){
 const v=d?lag?.[i]:fixed(i)??p[i];
 if(v!==undefined)p[j]=cap(p[j]+v*link(i,j,c,d))
 }
 edge(8,6,.12);edge(6,7,.25,0);edge(6,7,.13);edge(7,8,.075);
 edge(10,11,.4,0);edge(8,11,.32,0);edge(0,11,.1,0);edge(1,11,.08,0);
 edge(6,12,.09);edge(19,12,.075);edge(17,13,.06);edge(4,14,.07);
 edge(17,18,.24,0);edge(17,18,.13);edge(17,21,.07);
 if(p[4]>.01){edge(10,4,.12);edge(11,4,.06);edge(21,4,.06)}
 edge(14,5,.18);p[5]*=1-p[4];
 for(let i=22;i<322;i+=10){
 edge(i,i+1,.035);edge(i+3,i+4,.12,0);edge(i+4,i+6,.025);
 edge(i+7,i+6,.05);edge(i+6,i,.04);edge(i+2,11,.002)
 }
 edge(11,21,.06,0);
 forecast[month]=Object.fromEntries(ids.map((id,i)=>[id,round(p[i])]));
 lag=p.map((v,k)=>fixed(k)??v)
 }
 return {asof,extra,events,news,forecast,locked,outcomes,scores,audit,weights,history};
}
function compact(r){
 let {events,weights,history,...o}=r;
 const ids=events.map(x=>x.id);
 const pack=p=>ids.map(id=>p[id]??null);
 o.ids=ids;o.forecast=Object.fromEntries(Object.entries(r.forecast).map(([m,p])=>[m,pack(p)]));
 o.locked=Object.fromEntries(Object.entries(r.locked).map(([m,x])=>[m,{asof:x.asof,p:pack(x.p)}]));
 return o
}
function expand(o){
 let ids=o.ids,unpack=p=>Object.fromEntries(p.flatMap((v,i)=>v==null?[]:[[ids[i],v]]));
 return {...o,forecast:Object.fromEntries(Object.entries(o.forecast).map(([m,p])=>[m,unpack(p)])),locked:Object.fromEntries(Object.entries(o.locked).map(([m,x])=>[m,{asof:x.asof,p:unpack(x.p)}]))}
}
if(typeof module!=='undefined'){
 module.exports={run,test,catalog,compact,expand};
 if(require.main===module){
 const fs=require('fs'),[prev,delta]=process.argv.slice(2);
 const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
 process.stdout.write(JSON.stringify(compact(run(prev==='-'?null:expand(read(prev)),read(delta)))));
 }
}
