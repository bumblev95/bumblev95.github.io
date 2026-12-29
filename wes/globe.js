const places=[[-100,38],[-106,56],[-102,23],[-50,-10],[-64,-35],[-71,-25],[-3,55],[2,46],[10,51],[13,42],[-4,40],[20,52],[32,49],[89,61],[35,39],[35,31],[54,32],[29,26],[24,-29],[8,9],[79,21],[69,30],[90,24],[104,36],[139,37],[128,36],[121,24],[123,13],[113,-3],[135,-25]]
function globe(names,selectCountry){
 const c=document.getElementById('globe'),ctx=c.getContext('2d'),rad=Math.PI/180,N=600,R=240;
 c.width=c.height=N;
 const tex=document.createElement('canvas');tex.width=2400;tex.height=1200;let g=tex.getContext('2d');
 g.fillStyle='#15606a';g.fillRect(0,0,2400,1200);
 let lon=-104,lat=32,active=-1,points=[],drag,frame,texture;
 function draw(){
 const a=lat*rad,ca=Math.cos(a),sa=Math.sin(a),image=ctx.createImageData(N,N),data=image.data;
 for(let y=-R;y<=R;y++)for(let x=-R;x<=R;x++){
 let xx=x/R,yy=-y/R,q=1-xx*xx-yy*yy;if(q<0)continue;
 const z=Math.sqrt(q),phi=Math.asin(Math.max(-1,Math.min(1,yy*ca+z*sa)))/rad,theta=(Math.atan2(xx,z*ca-yy*sa)/rad+lon+900)%360;
 const off=4*((y+300)*N+x+300),idx=4*(Math.min(1199,Math.floor((90-phi)*1200/180))*2400+Math.floor(theta*2400/360));
 const light=.67+.31*z-.17*xx+.12*yy,tint=(1-z)**4*72;
 for(let k=0;k<3;k++)data[off+k]=texture[idx+k]*light+tint;data[off+3]=255
 }
 ctx.putImageData(image,0,0);
 function circle(x,y,r,fill,stroke,w=1){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.lineWidth=w;ctx.strokeStyle=stroke;ctx.stroke()}}
 circle(300,300,R,null,'#b7e7d4',2);circle(300,300,264,null,'#b1dfcf66');
 for(let i=0;i<120;i++){
 const ang=i*Math.PI/60;ctx.strokeStyle=i%10?'#cce4d966':'#cce4d9';ctx.beginPath();
 for(const r of [255,i%10?260:272])ctx.lineTo(300+r*Math.cos(ang),300+r*Math.sin(ang));ctx.stroke()
 }
 points=[];places.forEach(([l,b],i)=>{
 const d=(l-lon)*rad,cb=Math.cos(b*rad),sb=Math.sin(b*rad),z=sa*sb+ca*cb*Math.cos(d);
 if(z<0)return;points.push({i,x:300+R*cb*Math.sin(d),y:300-R*(ca*sb-sa*cb*Math.cos(d))})
 });
 for(const {i,x,y} of points)circle(x,y,7,'#fa6643','#fff2ce',2);
 let dot=points.find(x=>x.i===active);if(dot){let {x,y}=dot;circle(x,y,18,'#e74328aa','#fff7d5',2);circle(x,y,8,'#fff2ce');
 ctx.font='bold 23px system-ui';ctx.textAlign='center';let width=ctx.measureText(names[active]).width+28;ctx.fillStyle='#123b3b';ctx.fillRect(x-width/2,y-61,width,36);ctx.fillStyle='#fff8e3';ctx.fillText(names[active],x,y-35)}
 }
 function update(){if(!texture||frame)return;frame=requestAnimationFrame(()=>{frame=0;draw()})}
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,lon,lat]};
 c.onpointermove=e=>{if(!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];if(Math.hypot(dx,dy)<4)return;lon=(drag[2]-dx*240/c.clientWidth+3600)%360;lat=Math.max(-80,Math.min(80,drag[3]+dy*160/c.clientWidth));update()};
 c.onpointercancel=()=>drag=null;
 c.onpointerup=e=>{if(!drag)return;let moved=Math.hypot(e.clientX-drag[0],e.clientY-drag[1]);drag=null;if(moved>6)return;
 const r=c.getBoundingClientRect(),dist=p=>Math.hypot(p.x-(e.clientX-r.left)*N/r.width,p.y-(e.clientY-r.top)*N/r.height);
 let p=points.sort((p,q)=>dist(p)-dist(q))[0];if(p&&dist(p)<27)selectCountry(p.i)};
 fetch('wes/land.json').then(r=>r.json()).then(rings=>{
 for(const points of rings){g.beginPath();for(let i=0;i<points.length;i+=2)g.lineTo((1800+points[i])*2/3,(900-points[i+1])*2/3);
 g.closePath();g.fillStyle='#b8d29d';g.fill();g.strokeStyle='#638f7a';g.lineWidth=1.15;g.stroke()}
 g.strokeStyle='rgba(255,255,220,.26)';for(let i=0;i<2400;i+=100){g.beginPath();g.moveTo(i,0);g.lineTo(i,1200);g.moveTo(0,i);g.lineTo(2400,i);g.stroke()}
 texture=g.getImageData(0,0,2400,1200).data;update()
 }).catch(()=>{c.hidden=true});
 return i=>{active=i;if(i>=0)[lon,lat]=places[i];else{lon=-104;lat=32}update()}
}
function calendarView(index,country){
 const fed=[27,0,17,28,0,9,28,0,15,27,17,0],boc=[27,0,3,28,0,2,21,0,8,27,0,8];
 let dates=[[fed[index],'미국 FOMC 회의 종료','https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'],[boc[index],'캐나다 기준금리 발표','https://www.bankofcanada.ca/core-functions/monetary-policy/key-interest-rate/']];
 const add=(d,t,url)=>dates.push([d,t,url]);
 const calendarEntries=[[2,[0,0,0,0,0,6],"연방 하원 선거","https://ine.mx/voto-y-elecciones/elecciones-2027/"],[19,[16,6],"대통령·국회의원 선거","https://www.inecnigeria.org/elections/calendar/"],[3,[27,0,17,28,0,16,0,4,22,27,0,8],"브라질 통화정책회의","https://bcb.gov.br/estabilidadefinanceira/exibenormativo?numero=45452&tipo=Comunicado"],[6,[0,4,18,29,0,17,29,0,16,0,4,16],"영란은행 회의 예정","https://www.bankofengland.co.uk/news/2025/december/monetary-policy-committee-dates-for-2027"],[14,[21,0,18,22,0,10,22,0,16,21,0,16],"튀르키예 통화정책회의","https://www.tcmb.gov.tr/wps/wcm/connect/ba317f3e-6ada-4796-9a82-cfdd87a06513/2027_Para_Politikas%C4%B1_Metni_EN.pdf?MOD=AJPERES#page=9"],[15,[4,22,0,5,24,0,5,18,27,0,22,0],"이스라엘 금리 발표","https://www.boi.org.il/en/bank-of-israel/interest-rate-announcement-dates-2027-2028/"],[24,[22,0,18,28,0,11,22,0,22,29,0,17],"일본은행 회의 종료","https://www.boj.or.jp/en/mopo/mpmsche_minu/index.htm"],[29,[0,9,23,0,4,22,0,10,28,0,2,14],"호주 통화정책회의","https://www.rba.gov.au/schedules-events/board-meeting-schedules.html"],[7,[0,4,18,29,0,10,22,0,9,28,0,16],"ECB 통화정책회의","https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html"]];
 for(const [c,days,label,u] of calendarEntries){
 if(c!==country&&!(c===7&&[8,9,10].includes(country)))continue;
 if(days[index])add(days[index],c===19&&index===1?'주지사·주의회 선거':label,u)
 }
 if(index===1||index===7)add(index===1?6:2,index===1?'금환일식 · UTC':'개기일식 · UTC','https://eclipse.gsfc.nasa.gov/OH/OH2027.html');
 if(index===2)add(15,'NVIDIA GTC 개막','https://www.nvidia.com/gtc/faq/');
 if(index===3)for(let d of [11,25])add(d,d===11?'프랑스 대선 1차':'프랑스 대선 결선 예정','https://www.vie-publique.fr/en-bref/303896-election-presidentielle-2027-les-dates-sont-avancees');
 if(index===6)add(25,'여자 월드컵 결승','https://gpcustomersupportfwwc2027.tickets.fifa.com/hc/en-gb/articles/38858740996509-3-When-and-where-will-the-opening-match-and-the-final-match-of-the-FIFA-Women-s-World-Cup-Brazil-2027-be-held');
 if(country===25)add([14,25,0,9,27,0,15,26,0,15,25,0][index],'한국은행 금리 결정 회의','https://www.bok.or.kr/portal/singl/crncyPolicyDrcMtg/listYear.do?menuNo=200755&mtgSe=A&pYear=2027');
 dates=dates.filter(x=>x[0]).sort((a,b)=>a[0]-b[0]);
 const days=new Date(2027,index+1,0).getDate();
 let elements=[...'일월화수목금토'].map(x=>'<span>'+x+'</span>').join('')+'<span></span>'.repeat(new Date(2027,index,1).getDay());
 for(let j=1;j<=days;j++){let d=dates.find(x=>x[0]===j);elements+=d?'<a href="#agenda" title="'+d[1]+'">'+j+'</a>':'<span>'+j+'</span>'}
 document.getElementById('week').innerHTML=elements;
 document.getElementById('agenda').innerHTML='<small>발표된 일정 · 현지 날짜 기준</small>'+dates.map(([d,t,url])=>'<p><a href="'+url+'" target="_blank" rel="noopener"><span>'+d+'일</span>　'+t+' ↗</a></p>').join('');
 document.getElementById('monthName').textContent=new Date(2027,index,1).toLocaleString('en-US',{month:'long'})
}
