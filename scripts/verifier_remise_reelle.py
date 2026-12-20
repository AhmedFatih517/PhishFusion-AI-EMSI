"""Check the user's measured model/data shipment without unpickling.
The application itself only unpickles this model when opened by the owner.
Never replace the bundle with one from an untrusted third party.
"""
from pathlib import Path
import hashlib,json,sys
BASE=Path(__file__).resolve().parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def main():
    metrics=json.loads((BASE/'models/metrics.json').read_text(encoding='utf-8'))
    provenance=json.loads((BASE/'data/provenance.json').read_text(encoding='utf-8'))
    record=json.loads((BASE/'models/RECEPTION_MODELE_REEL.json').read_text(encoding='utf-8'))
    model=BASE/'models/bundle.joblib'
    if not model.exists() or sha(model)!=record['bundle_sha256']:
        raise SystemExit('Modele absent ou empreinte differente : contactez le responsable du projet.')
    if metrics.get('mode')!='real':
        raise SystemExit('Metriques demo : le lancement en mode reel est refuse.')
    for name,key,prov in [('emails_reels.csv','email','email_SHA256'),('urls_reelles.csv','url','url_SHA256')]:
        p=BASE/'data'/name
        if not p.exists() or sha(p)!=metrics['files_sha256'][key] or sha(p)!=provenance['prepared_checksums'][prov]:
            raise SystemExit('Controle echoue pour '+name)
    print('MODELE REEL PRESENT ; SHA256 et fichiers CSV conformes aux metriques du 16/11/2026.')
    print('Attention : verifie la coherence du livrable, pas les annotations une par une.')
if __name__=='__main__':main()
