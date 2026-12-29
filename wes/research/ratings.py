from get import countries
from lxml import html
import json,re
grades=["Aaa Aa1 Aa2 Aa3 A1 A2 A3 Baa1 Baa2 Baa3 Ba1 Ba2 Ba3 B1 B2 B3 Caa1 Caa2 Caa3 Ca C".split(),"AAA AA+ AA AA- A+ A A- BBB+ BBB BBB- BB+ BB BB- B+ B B- CCC+ CCC CCC- CC C D".split()]
out={}
for i,c in enumerate(countries):
 s=html.parse('raw/'+c)
 records=[]
 for name in s.xpath('//div[@class="tabletit" and starts-with(.,"Rating ")]'):
  if not name.getnext() is not None:continue
  a=name.text_content().split()[1]
  if a not in ["Moody's","Fitch","S&P"]:continue
  g=grades[int(a!="Moody's")]
  r=[]
  for row in name.getnext().xpath('.//tbody/tr'):
   if len(row)<2:continue
   d=row[0].text_content().strip();v=row[1].text_content().split('(')[0].strip()
   if re.match('^(19|20)\\d\\d-',d) and v in g+['RD','SD']:r.append((d,v))
  last=None
  for d,v in reversed(sorted(r,reverse=True)):
   k=g.index('D' if v in ['SD','RD'] else v)
   if last is not None and k>last and '2010'<=d<'2026':records.append([d,a,g[last],v])
   last=k
 if c=='usa':records.append(['2023-08-01','Fitch','AAA','AA+'])
 out[c]=sorted(records)
 print(c,len(records),','.join(x[0][:7] for x in sorted(records)))
json.dump(out,open('ratings','w'))
