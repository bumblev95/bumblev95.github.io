# Run from the repo root with Python 3.11+, scikit-learn, lxml, requests and numpy.
set -eu
mkdir -p raw station
cp wes/research/{sources.json,bis.py,weather.py,fill.py,panel.py,context.json,audit.py} .
for s in CBPOL EER XRU; do curl -fsSL "https://data.bis.org/static/bulk/WS_${s}_csv_col.zip" -o "WS_${s}.zip"; done
python bis.py
python fill.py
python weather.py
python - <<'PY'
import json,requests,time
assert len(json.load(open('heat.json'))['sites'])==30
for i,n in [(0,'bok'),(2,'kma')]:
 r=requests.get(json.load(open('sources.json'))['kr'][i],timeout=100);r.raise_for_status();open(n,'wb').write(r.content)
PY
python audit.py
python - <<'PY'
import json
for key in ('corpus','recent.json','dec.json'):
 data=json.load(open('wes/research/signals.json'))[key]
 json.dump(data,open(key,'w'))
PY
OPENBLAS_NUM_THREADS=1 python panel.py
# Review verified.json against wes/verified.json before replacing. This script does not deploy.
