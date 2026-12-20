"""Transfer a locally trained V5 or V4 model into V5 Final without mislabeling the bundled demo.

This importer refuses demo bundles and mismatching model/metrics/provenance. It does
not assert individual ground-truth label accuracy or independent scientific validation.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import shutil
from pathlib import Path
import joblib

BASE=Path(__file__).resolve().parents[1]

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def auto_candidates():
    home=Path.home()
    parents=[BASE.parent, BASE.parent.parent, home/'Downloads', home/'Desktop']
    candidates=[]
    for parent in parents:
        for name in ('PhishFusion_AI_V5_CLASSROOM_ISCX','PhishFusion_AI_V5_CLASSROOM_ISCX/PhishFusion_AI_V5_CLASSROOM_ISCX', 'PhishFusion_AI_V5_CLASSROOM', 'PhishFusion_AI_V5_FINAL', 'PhishFusion_AI_V5', 'PhishFusion_AI_V4', 'PhishFusion_AI_V4/PhishFusion_AI_V4'):
            p=parent/name
            if p not in candidates:candidates.append(p)
    return candidates

def check(source):
    source=Path(source).expanduser()
    if not (source/'models'/'bundle.joblib').exists():
        raise ValueError('Fichier models/bundle.joblib non trouvé dans '+str(source))
    bundle_file=source/'models'/'bundle.joblib'
    metric_file=source/'models'/'metrics.json'
    prov_file=source/'data'/'provenance.json'
    for file in [metric_file,prov_file]:
        if not file.exists():raise ValueError('Fichier nécessaire absent : '+str(file))
    # Only load a model the user trained and explicitly placed in their trusted V4 folder.
    bundle=joblib.load(bundle_file)
    metrics=json.loads(metric_file.read_text(encoding='utf-8'))
    provenance=json.loads(prov_file.read_text(encoding='utf-8'))
    if bundle.get('origin')!='real' or metrics.get('mode')!='real':
        raise ValueError('Refus : ce modèle ou ces métriques sont encore en mode DEMO.')
    if not all(k in bundle for k in ('text_baseline','text_advanced','url_xgb')):
        raise ValueError('Bundle incomplet (text_baseline, text_advanced, url_xgb).')
    if metrics.get('files_sha256',{}).get('email')!=provenance.get('prepared_checksums',{}).get('email_SHA256'):
        raise ValueError('Contrôle du hash email échoué entre metrics et provenance.')
    if metrics.get('files_sha256',{}).get('url')!=provenance.get('prepared_checksums',{}).get('url_SHA256'):
        raise ValueError('Contrôle du hash URL échoué entre metrics et provenance.')
    for key in ('text_baseline','text_embeddings_lsa','url_xgboost'):
        if not metrics.get(key) or metrics[key].get('n_test',0)<1:
            raise ValueError('Métriques du modèle absentes : '+key)
    for name,field in [('emails_reels.csv','email'),('urls_reelles.csv','url')]:
        path=source/'data'/name
        if path.exists() and sha(path)!=metrics.get('files_sha256',{}).get(field):
            raise ValueError('Checksum des données préparées incorrect : '+name)
    return bundle_file,metric_file,prov_file,metrics

def import_model(source,include_data=True):
    model_file,metric_file,prov_file,metrics=check(source)
    models=BASE/'models';data=BASE/'data'
    models.mkdir(exist_ok=True);data.mkdir(exist_ok=True)
    previous=models/'bundle.joblib'
    if previous.exists():
        try:
            old=joblib.load(previous)
            if old.get('origin')=='demo':
                shutil.copy2(previous,models/'bundle_demo_backup.joblib')
                if (models/'metrics.json').exists():
                    shutil.copy2(models/'metrics.json',models/'metrics_demo_backup.json')
        except Exception:pass
    shutil.copy2(model_file,models/'bundle.joblib')
    shutil.copy2(metric_file,models/'metrics.json')
    shutil.copy2(prov_file,data/'provenance.json')
    if include_data:
        for name in ('emails_reels.csv','urls_reelles.csv','paired_reels.csv'):
            p=Path(source)/'data'/name
            if p.exists():shutil.copy2(p,data/name)
    proof={'imported_from_local_folder':str(source),'bundle_sha256':sha(model_file),
           'metrics_sha256':sha(metric_file),'provenance_sha256':sha(prov_file),
           'model_origin':'real','original_ISCX_declared':metrics.get('provenance',{}).get('ISCX_2016_original_used'),
           'warning':'Import verified consistency of files, not correctness of individual labels, provenance ownership, or causal independence.'}
    (models/'import_receipt.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False),encoding='utf-8')
    print('IMPORTATION REUSSIE : Modele de corpus publics installe dans V5 Final.')
    print('Source locale :',source)
    print('Reference des fichiers :',models/'import_receipt.json')
    return proof

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', type=Path)
    ap.add_argument('--auto', action='store_true')
    ap.add_argument('--no-copy-data', action='store_true')
    args = ap.parse_args()
    sources = [args.source] if args.source else auto_candidates()
    errors = []
    for source in sources:
        if not source or not (Path(source) / 'models' / 'bundle.joblib').exists():
            continue
        try:
            import_model(source, include_data=not args.no_copy_data)
            raise SystemExit(0)
        except Exception as exc:
            errors.append(f'{source}: {exc}')
            # An automatic search should skip a demo V5 and still try a real V4.
            if args.source:
                break
    print('Aucun modele reel de confiance importe depuis V5 ou V4.')
    for message in errors[:5]:
        print('SOURCE IGNORE:', message)
    print('Placez V5 ou V4 ancien a cote de V5_FINAL, ou indiquez --source.')
    raise SystemExit(2)
