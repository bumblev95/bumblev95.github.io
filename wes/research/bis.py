import csv,zipfile,io,json,re
countries='US CA MX BR AR CL GB FR DE IT ES PL UA RU TR IL IR EG ZA NG IN PK BD CN JP KR TW PH ID AU'.split()
def read(s):
 z=zipfile.ZipFile('WS_'+s+'.zip')
 r=csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]),encoding='utf8'))
 header=next(r)
 ix={i:k for i,k in enumerate(header) if re.fullmatch('20[012][0-9]-[0-9]{2}',k)}
 for a in r:
  if a[0]!='M':continue
  if s=='XRU' and a[6]!='E':continue
  if s=='EER' and (a[2]!='N' or a[4]!='B'):continue
  k=a[6 if s=='EER' else 2]
  if k not in countries+['XM','U2']:continue
  d={t:float(a[i]) for i,t in ix.items() if a[i]}
  if d:yield k,d
if __name__=='__main__':
 out={s:dict(read(s)) for s in ['CBPOL','XRU','EER']}
 json.dump(out,open('monthly.json','w'))
 for s,v in out.items():print(s,[(k,max(v[k]),round(list(v[k].values())[-1],3)) for k in v])
