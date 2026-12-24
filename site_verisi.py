"""docs/ altındaki tanıtım sitesinin verisini üretir: model.json ve rapor.json."""
import json
import sqlite3
from pathlib import Path
from ai.siniflandir import model,veri
m = model().fit(*veri())
v, l = m[0], m[1]
W={t:[round(float(v.idf_[i]),3)]+[round(float(c),3) for c in l.coef_[:,i]] for t,i in v.vocabulary_.items()}
json.dump({"siniflar":list(l.classes_),"sabit":[round(float(x),4) for x in l.intercept_],"agirlik":W},open('docs/model.json','w', encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
db=sqlite3.connect('itsm.db')
out=[]
for f in sorted(Path('sql/analizler').glob('*.sql')):
    s = f.read_text(encoding='utf-8')
    c = db.execute(s)
    out.append(dict(ad=f.stem,sql=s.strip(),b=[d[0] for d in c.description],r=[list(x) for x in c]))
h={}
for a in ('SAP-PRD','YEDEK-01'):
    d=dict(db.execute("select cast((julianday(acilis)-julianday('2026-01-01'))/7 as int),count(*) from kayit where varlik=? group by 1",(a,)))
    h[a]=[d.get(i,0) for i in range(26)]
json.dump({"sorgular":out,"hafta":h},open('docs/rapor.json','w', encoding='utf-8'),ensure_ascii=False)
