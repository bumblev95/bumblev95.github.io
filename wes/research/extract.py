from get import countries
import re,json,collections,os,calendar
from lxml import html
def reg(s):return re.compile(r'\b(?:'+s+r')\b',re.I)
countryTerms=['United States|U\\.S\\.?|American[s]?|Washington, D.C.|New York City','Canad(?:a|ians?)|Ottawa|Toronto','Mexic(?:o|ans?)','Brazil(?:ians?)?','Argentin(?:a|e|ians?)','Chile(?:ans?)?','BRITISH|Britain|United Kingdom|U\\.K\\.?|London|England','French|France|Paris','German(?:y|s)?|Berlin','Ital(?:y|ians?)|Rome','Spain|Spanish|Madrid','Poland|Polish|Warsaw','Ukrain(?:e|ians?)|Kyiv|Kiev','Russia(?:ns?)?|Moscow','Turkey|Türkiye|Turkish|Istanbul|Ankara','Israel(?:is?)?|Tel Aviv','Iran(?:ians?)?|Tehran','Egypt(?:ians?)?|Cairo','South Africa(?:ns?)?|Johannesburg','Nigeria(?:ns?)?|Lagos','India(?:ns?)?|New Delhi','Pakistan(?:is?)?|Islamabad','Bangladesh(?:is?)?|Dhaka','China|Chinese|Beijing','Japan(?:ese)?|Tokyo','South Korea(?:ns?)?|Seoul','Taiwan(?:ese)?|Taipei','Philippines|Filipinos?|Manila','Indonesia(?:ns?)?|Jakarta','Australia(?:ns?)?|Sydney']
topics=['protest(?:s|ers|ing)?|demonstrators?|demonstrations?|anti-government rallies','resign(?:ation|s|ed|ing)?|steps? down|stepped down|ousted|no.confidence|impeach(?:ment|ed)?','industrial action|walkouts?|striking workers|general strike|go on strike|on strike|labor strike|transport strike','evacuat(?:e|es|ed|ion|ions|ing)|fleeing|displaced','power outages?|power cuts?|blackouts?|electricity outages?|without (?:electricity|power)|power failures?','data breach(?:es)?|personal data|data leak(?:s)?|data theft|stolen records|personal information|customer data','layoffs?|lay off|lays off|laid off|jobs? cuts?|cuts? [0-9,]+ jobs|cutting [0-9,]+ jobs|redundancies|job losses','credit ratings?|downgrade(?:s|d)?|sovereign rating','merger|merges?|acquires?|acquisition|takeover|buyout|agrees? to buy','sanctions?|asset freeze|freez(?:e|es|ing) assets|blacklist(?:ed|s)?']
world=[
['United States|U\\.S|American|Biden|Trump','China|Chinese','semiconductors?|chips?|Nvidia|export controls?'],
['China|Chinese','rare earths?|minerals?|gallium|germanium|graphite|antimony','export(?:s|ing)?|restrictions?|bans?'],
['Taiwan(?:ese)?','naval|maritime|strait|blockade|ships?|warships?|drills?'],
['United States|American|U\\.S','Cuba|Cuban','strike|attack|military|missile|naval|airstrikes?|invasion|bombing'],
['Hormuz|Red Sea|Gulf of Aden|Persian Gulf|Suez|Yemen|Iran|Iraq|Saudi Arabia','oil|tankers?|petroleum|pipeline|shipping|refinery'],
['ships?|shipping|vessels?|canal|cargo|maritime','divert(?:ed|s)?|rerout(?:ed|e|es)|suspend(?:ed|s)?|halt(?:ed|s)?|block(?:ed|s)?|disrupt(?:ions?|ed)|closed'],
['artificial intelligence|AI|automation',topics[6]],['Amazon|AWS|Azure|Microsoft|Google|cloud','outages?|down|disruption|failure'],
['bank(?:s|ing)?','bailouts?|bankruptcy|insolven(?:t|cy)|bail.out|rescue|collapses?|bank run|liquidation'],
[countryTerms[12],'cease.fire|ceasefire|truce|peace talks'],
[countryTerms[1],'wildfires?|forest fires?',topics[3]],['Canada|United States|Mexico|California|Texas|American','heat(?:wave| waves?)?|temperatures?',topics[4]],
['data cent(?:ers?|res?)|artificial intelligence','electricity|power grid|energy needs|power supply'],
['humanoids?|robots?|robotics','contracts?|orders?|deploy(?:ed|s|ments?)?|factory|manufacturing'],
[countryTerms[7],'elections?|presidential|vote|voting',topics[0]],
['wheat|rice|maize|corn|grain','export(?:s|ing)?|quotas?|bans?','India|Russia|Ukraine|Argentina|United States']]
C=list(map(reg,countryTerms));T=list(map(reg,topics));W=[list(map(reg,l)) for l in world]
def parse(ym):
 h=html.parse('raw/'+str(ym),html.HTMLParser(encoding='utf-8'))
 days=h.xpath('//*[contains(concat(" ",@class," ")," current-events-content ")]')
 if len(days)!=calendar.monthrange(ym//100,ym%100)[1]:print('gap',ym,len(days));return
 items=[]
 for d in days:
  for li in d.xpath('.//li[not(.//li)]'):
   line=' '.join(li.text_content().split());suffix=''
   for parent in li.iterancestors('li'):
    suffix+=' '+''.join(parent.itertext())[:min(110,len(''.join(parent.itertext()).split('\n')[0]))]
   items.append(line+' '+suffix)
 matches=collections.Counter()
 for line in items:
  top=[i for i,r in enumerate(T) if r.search(line)]
  if top:
   for i,rule in enumerate(C):
    if rule.search(line):
     for j in top:matches[f'c{i}-{j}']+=1
  for k,tests in enumerate(W):
   if all(t.search(line) for t in tests):matches['w'+str(k+6)]+=1
 return [len(items),dict(matches)]
if __name__=='__main__':
 cache=json.load(open('corpus')) if os.path.exists('corpus') else {}
 for f in sorted(os.listdir('raw')):
  if f.isdigit() and int(f)<202601 and f not in cache and os.stat('raw/'+f).st_size>30000:
   z=parse(int(f))
   if z:cache[f]=z
   if len(cache)%10==0:json.dump(cache,open('corpus','w'))
 json.dump(cache,open('corpus','w'))
 print(len(cache),sum(v[0] for v in cache.values()))
