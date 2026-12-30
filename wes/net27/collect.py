import zipfile,io,json,subprocess,concurrent.futures,os,re
codes='USA CAN MEX BRA ARG CHL GBR FRA DEU ITA ESP POL UKR RUS TUR ISR IRN EGY ZAF NGA IND PAK BGD CHN JPN KOR TWN PHL IDN AUS SAU UAE ARE PRK HKG BEL NLD SWE NOR DNK ESP FIN AUT GRC NZL AFG IRQ LBN SYR CUB HUN VNM MYS'.split()
codes=list(dict.fromkeys(codes));ids={x:i for i,x in enumerate(codes)}
kw=[re.compile(r'\b('+s+r')\b') for s in 'trade|import|export|tariff|tariffs|sanctions tech|cyber|data|hack|ai|chip|chips|digital oil|gas|power|energy|fuel|coal workers|union|strike|labour|labor election|parliament|budget|minister|government court|trial|police|arrest|judge|law ambassador|diplomatic|embassy|diplomat|envoy military|airspace|army|navy|troops|missile|attack port|airport|flight|rail|trains|transport|shipping migrants|refugees|immigration|visa|asylum bank|economy|debt|financial|inflation|currency talks|agreement|deal|summit|negotiations'.split()]
def get(d):
 if os.path.exists(d):return
 try:
  f=subprocess.check_output(['curl','--max-time','55','-fsSL','--retry','1','https://data.gdeltproject.org/events/'+d+'.export.CSV.zip'])
  z=zipfile.ZipFile(io.BytesIO(f));Y=[[0]*13 for _ in codes];E={};seen=set()
  for line in z.open(z.namelist()[0]):
   x=line.decode(errors='ignore').split('\t');u=ids.get(x[7]);v=ids.get(x[17])
   if u==v==None:continue
   url=x[-1].strip().lower().split('?')[0].rstrip('/').split('/')[-1]
   if len(url)<12:continue
   if u!=None and v!=None and u!=v and (u,v,url) not in seen:
    seen.add((u,v,url));k=str(u)+','+str(v);E[k]=E.get(k,0)+1
   for i in {u,v}-{None}:
    if (i,url) in seen:continue
    seen.add((i,url));Y[i][-1]+=1
    for t,r in enumerate(kw):
     if r.search(url):Y[i][t]+=1
  json.dump([Y,E],open(d,'w'))
 except Exception as e:print(d,e,flush=True)
if __name__=='__main__':
 from pathlib import Path
 dates=json.loads(Path('model.json').read_text())['files']
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(get,dates))
 assert all(Path(d).is_file() for d in dates)
