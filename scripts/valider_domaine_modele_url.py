"""Évaluation réellement disjointe par domaines pour les URLs brutes V4.

Aucun lien réseau n'est ouvert; séparations basées sur les hostnames des chaînes.
IMPORTANT : utilise un corpus de texte URL (ex. data/urls_reelles.csv de V4),
PAS les 79 features anonymisées ISCX. Aucun résultat n'est inventé si données
absentes / classe manquante / disjonction impossible.
"""
from pathlib import Path
import argparse, json, hashlib, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from datetime import datetime, timezone
import numpy as np
from sklearn.model_selection import GroupShuffleSplit
from xgboost import XGBClassifier
from src.analysis import url_matrix
from src.datasets import read_labeled
from src.metrics import measure
from src.quality import domain_group

ROOT=Path(__file__).resolve().parents[1]

def run(path,out):
    frame,audit=read_labeled(path,'url')
    urls=frame.url.astype(str).tolist()
    y=frame.label.to_numpy(dtype=int)
    groups=np.array([domain_group(u) for u in urls])
    if len(set(groups))<4:
        raise ValueError("Moins de 4 groupes de domaines indépendants : validation impossible")
    gss=GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42)
    tr,te=next(gss.split(np.arange(len(y)),y,groups=groups))
    if (len(set(y[tr]))!=2 or len(set(y[te]))!=2):
        raise ValueError('Données incompatibles : deux classes nécessaires dans train ET test')
    overlap=set(groups[tr]) & set(groups[te])
    if overlap:raise AssertionError(f'Fuite détectée: {len(overlap)} domaines partagés')
    model=XGBClassifier(n_estimators=110,max_depth=3,learning_rate=.065,subsample=.9,
         colsample_bytree=.9,eval_metric='logloss',random_state=42,n_jobs=2,tree_method='hist')
    model.fit(url_matrix([urls[i] for i in tr]),y[tr])
    probabilities=model.predict_proba(url_matrix([urls[i] for i in te]))[:,1]
    metrics=measure(y[te],probabilities)
    meta={'protocol':'XGBoost URL lexicale - GroupShuffleSplit disjoint par groupe de domaine',
      'date_utc':datetime.now(timezone.utc).isoformat(),'source':'Corpus URL brutes (Kaggle V4, distinct de ISCX 79 features)',
      'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
      'counts':{'rows_read':int(len(frame)),'train':int(len(tr)),'test':int(len(te)),
                'groups_train':int(len(set(groups[tr]))),'groups_test':int(len(set(groups[te]))),
                'overlap':len(overlap),'class_train':dict(zip(['legitime','phishing'],np.bincount(y[tr],minlength=2).astype(int).tolist())),
                'class_test':dict(zip(['legitime','phishing'],np.bincount(y[te],minlength=2).astype(int).tolist()))},
      'metrics':metrics,
      'caveats':['Séparation par groupe de domaine approximée hors-ligne (fonction src/quality.py)',
                 'Pas un split par campagne/date','Labels selon corpus public source; sans vérification manuelle des URLs réelles',
                 'Ne valide pas ISCX 79 features, qui ne contient pas les domaines']}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
    print('DOMAIN SPLIT INDEPENDANT VERIFIE; groupes partages=0')
    print('Accuracy=',metrics['accuracy'],'macro-F1=',metrics['macro_f1'],'FPR=',metrics['fpr'])
    print('Résultats:',out)
    return meta

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=ROOT/'data/urls_reelles.csv')
    p.add_argument('--output',type=Path,default=ROOT/'docs/EVALUATION_DOMAINES_URL_REELLES.json')
    a=p.parse_args()
    if not a.input.exists():
        raise SystemExit('FICHIER NON PRESENT : '+str(a.input)+'\nCopiez data/urls_reelles.csv depuis V4, puis réessayez. Aucune métrique de validation par domaine générée.')
    run(a.input,a.output)
