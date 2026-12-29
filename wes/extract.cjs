module.exports=(i,a)=>{
let keys=['US:united states|u\\.s\\.|american|washington|pentagon','CA:canad','MX:mexic','BR:brazil','AR:argentin','CL:chile','GB:united kingdom|british|britain|england|london|u\\.k\\.','FR:france|french|paris','DE:german|berlin','IT:italy|italian','ES:spain|spanish','PL:poland|polish','UA:ukrain|kyiv|kiev|donbas|crimea','RU:russia|moscow|kremlin|putin','TR:turk','IL:israel|tel aviv','IR:iran|tehran','EG:egypt','ZA:south africa','NG:nigeria','IN:india\\b|indian\\b','PK:pakistan','BD:bangladesh','CN:china|chinese|beijing|wuhan|hubei','JP:japan|tokyo','KR:south korea|seoul','TW:taiwan','PH:philippine|filipino','ID:indonesia','AU:australia','CD:dr congo|democratic republic of the congo|congolese|kinshasa','UG:uganda','SL:sierra leone','LR:liberia','GN:guinea','AF:afghan','SY:syria','IQ:iraq','KP:north korea|pyongyang','GE:georgia','PS:gaza|palestin','LB:lebanon|hezbollah','AZ:azerbaijan','AM:armenia','SD:sudan','RW:rwanda','LY:libya','VE:venezuela','CU:cuba','BY:belarus','MM:myanmar','TH:thailand|thai\\b','KH:cambodia','SA:saudi','YE:yemen|houthi','ET:ethiopia','SO:somali','VN:vietnam','KE:kenya','NZ:new zealand','SG:singapore','NP:nepal','NE:niger\\b','ML:mali\\b','RS:serbia','RO:romania','NL:netherlands|dutch','GR:greece|greek','QA:qatar','AE:united arab emirates|uae\\b'].map(x=>new RegExp('\\b(?:'+x.split(':')[1]+')','i'))
let flags=[/outbreak|epidemic|pandemic|virus|influenza|\bflu\b|ebola|mpox|monkeypox|zika|polio\b|cholera|pneumonia|infectious|covid|sars\b|mers\b|measles|h[1-9]n[1-9]|malaria|dengue|infected|infection/i,/first (?:confirmed |reported |known |ever )?(?:case|death|infection)|spread|(?:unknown|insatiable) (?:cause|origin)|new strain|novel virus|unidentified|cluster|human.to.human/i,/quarantin|lockdown|health emergency|travel (?:ban|restric)|border closure|closes? (?:its |the )?border|screening/i,/[Ww]orld [Hh]ealth [Oo]rg|\bWHO\b/ ,/militar|troops?|army|soldiers?|invad|invasion|offensive|airstrike|naval|shelling|missile|air strike|warships?|ceasefire|artillery|armed forces|fighter jet|armed conflict|clashes|border dispute|drone strike|rocket attack|defen[sc]e minister|nato\b/i,/mobiliz|mobilis|deploy|build.up|buildup|reinforc|military (?:drill|exercise)|masses|amass|sends? (?:more )?troops|inva(?:de|sion)|warns? .*war|evacuat|reservists/i,/sanctions?|diplomat|embass|negotiat|summit|talks|warns|tensions|ultimatum|expels?/i,/ceasefire|peace deal|peace talks|truce|withdraw|disengage/i,/attack|strike|killed|wounded|fires? |armed clash|shelling|bombing/i]
let out=[],date='',n=0,dates=new Set(),seen=new Set()
for(let ln of a.split('\n')){
let l=ln.replace(/^L\d+:\s*/,'').replace(/【\d+†([^†】]+)(?:†[^】]+)?】/g,'$1').replace(/\s+/g,' ').trim()
let d=l.match(/[A-Za-z]+ \d+,? \d{4} \((\d{4}-\d\d-\d\d)\)/)
if(d){date=d[1];if(+date.slice(0,4)*12 + +date.slice(5,7)-1!==i||date>'2026-12-29')date='';else dates.add(date);n=0;continue}
if(!date|| !l.startsWith('* ')||l.length<45||!/\([^()]{2,65}\)[. ]?$/.test(l))continue
let src=l.match(/\(([^()]{2,65})\)[. ]?$/)[1]
l=l.slice(2).replace(/(?:\s*\([^()]{2,65}\)[. ]?)+$/,'').replace(/^[^:]{1,90}: /,'').split(/\. (?:The cause would|This would|It would|This is later|This was later)/)[0]
if(l.length<28||seen.has(date+l))continue;seen.add(date+l)
if(/would later|later identified|subsequently confirmed|later found|later known/i.test(l))continue
n++
let mask=flags.reduce((x,r,j)=>x+(+r.test(l)<<j),0)
if(!(mask&113))continue
let c=[];keys.forEach((r,k)=>{if(r.test(l))c.push(k)})

let tag=(/wuhan|hubei|covid|coronavirus|sars-cov-2/i.test(l)&&date>='2019-12-01'&&date<'2020-03-01')?1:((c.includes(12)&&c.includes(13)&&date>'2021-09-01'&&date<'2022-03-01')?2:0)
out.push([date,n,mask,c,tag,src.slice(0,35)])
}
return [out,dates.size,seen.size]
}