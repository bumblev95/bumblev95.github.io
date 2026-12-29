import os,requests,concurrent.futures,json
coords=[('US',40.72,-74),('CA',43.65,-79.4),('MX',19.43,-99.1),('BR',-23.55,-46.63),('AR',-34.6,-58.4),('CI',-33.45,-70.67),('UK',51.5,-.1),('FR',48.86,2.35),('GM',52.52,13.4),('IT',41.9,12.5),('SP',40.42,-3.7),('PL',52.23,21),('UP',50.45,30.52),('RS',55.75,37.62),('TU',41,29),('IS',32.08,34.78),('IR',35.7,51.4),('EG',30,31.2),('SF',-26.2,28.05),('NI',6.52,3.38),('IN',28.61,77.21),('PK',24.86,67),('BG',23.81,90.41),('CH',31.23,121.47),('JA',35.68,139.69),('KS',37.57,126.98),('TW',25.03,121.56),('RP',14.6,120.98),('ID',-6.2,106.85),('AS',-33.87,151.21)]
os.makedirs('station',exist_ok=True)
def pull(i):
 _,lat,lon=coords[i]
 f='station/re'+str(i)
 if os.path.exists(f):return
 try:
  r=requests.get(f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2000-01-01&end_date=2025-12-31&daily=temperature_2m_mean&models=era5&timezone=auto',timeout=90)
  print(i,r.status_code,r.text[:40],flush=True)
  if r.ok and 'daily' in r.json():open(f,'wb').write(r.content)
 except Exception as e: print(i,str(e)[:80])
with concurrent.futures.ThreadPoolExecutor(1) as ex:list(ex.map(pull,range(30)))
