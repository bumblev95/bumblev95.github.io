import requests,calendar,os,concurrent.futures,time
countries='usa canada mexico brazil argentina chile uk france germany italy spain poland ukraine russia turkey israel iran egypt south-africa nigeria india pakistan bangladesh china japan south-korea taiwan philippines indonesia australia'.split()
def fetch(t):
 path,url=t
 if os.path.exists(path) and os.stat(path).st_size>35000:return
 try:
  r=requests.get(url,timeout=110,headers={'User-Agent':'BumbleVWorldEventsResearch/1.0 (+https://bumblev95.github.io/world-event-simulator.html)'})
  if r.ok:open(path,'wb').write(r.content)
  else:print(path,r.status_code,flush=True)
 except:print(path,'fail',flush=True)
if __name__=='__main__':
 os.makedirs('raw',exist_ok=True)
 jobs=[('raw/'+c,'https://countryeconomy.com/ratings/'+c) for c in countries]+[('raw/'+str(y*100+m),'https://en.wikipedia.org/wiki/Portal:Current_events/'+calendar.month_name[m]+'_'+str(y)) for y in range(2010,2026) for m in range(1,13)]
 with concurrent.futures.ThreadPoolExecutor(3) as ex:list(ex.map(fetch,jobs))
