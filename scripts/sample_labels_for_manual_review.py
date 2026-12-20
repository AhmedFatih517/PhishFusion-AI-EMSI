"""Generate a safe 40-row human-review sheet from local prepared CSVs.
This is sampling, NOT an automatic guarantee of annotation correctness.
"""
from pathlib import Path
import pandas as pd
BASE=Path(__file__).resolve().parents[1]
DATA=BASE/'data'
OUT=BASE/'docs'/'AUDIT_LABELS_A_REMPLIR.csv'
rows=[]
for name,column in [('emails_reels.csv','text'),('urls_reelles.csv','url')]:
    path=DATA/name
    if not path.exists():continue
    df=pd.read_csv(path).dropna(subset=[column,'label'])
    for label,part in df.groupby('label'):
        for _,item in part.sample(n=min(10,len(part)),random_state=42).iterrows():
            # Redact raw URLs to prevent accidental clicking from spreadsheet apps.
            snippet=str(item[column])[:180].replace('https://','hxxps[:]//').replace('http://','hxxp[:]//')
            rows.append({'corpus':'email' if column=='text' else 'url','label_source':int(label),
                         'extrait_neutralise':snippet,'revue_humaine':'',
                         'label_verifie_0_ou_1':'','commentaire':''})
if not rows:
    print('Aucune donnée réelle locale. Importez le V4 réel pour générer un échantillon d’audit.')
    raise SystemExit(2)
pd.DataFrame(rows).to_csv(OUT,index=False,encoding='utf-8-sig')
print('Audit manuel à remplir :',OUT)
