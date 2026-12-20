"""ISCX-URL2016 numeric-feature benchmark, distinct from live URL string classification.

Inputs supplied by student; never contact the URLs or assume provider authenticity.
Uses only benign/phishing; excludes spam/malware/defacement. Dedup before holdout.
All missing/imputation processing is fitted only on train (baseline), XGBoost handles NaNs.

Writes to models/iscx_feature_benchmark/ without overwriting the V4/V5 live models.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, os, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, recall_score, precision_score,
                             confusion_matrix, average_precision_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

TARGET = 'URL_Type_obf_Type'
KEEP = {'benign': 0, 'phishing': 1}
IGNORE = {'spam', 'malware', 'defacement'}
SEED = 42


def sha256(path):
    digest = hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda: f.read(1_048_576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def as_numeric(s):
    s = s.strip()
    if not s or s.lower() in {'nan', 'na', 'null', 'none', '?'}:
        return float('nan')
    try:
        x = float(s)
        return x if np.isfinite(x) else float('nan')
    except ValueError:
        return float('nan')


def read_data(path):
    if not path.exists(): raise FileNotFoundError(path)
    raw_counts=Counter(); filtered={}; contradicted=set(); invalid_numeric=Counter(); rows_discarded=0
    with path.open(encoding='utf-8-sig', newline='', errors='strict') as stream:
        reader=csv.DictReader(stream)
        headers=reader.fieldnames or []
        if TARGET not in headers or len(headers) < 10:
            raise ValueError('All.csv doit avoir 79 features et URL_Type_obf_Type. Ce fichier ne contient pas des URL brutes.')
        features=[c for c in headers if c != TARGET]
        for n,row in enumerate(reader, start=2):
            label=(row.get(TARGET) or '').strip().lower()
            raw_counts[label]+=1
            if label in IGNORE:continue
            if label not in KEEP:rows_discarded+=1;continue
            vals=[]
            for c in features:
                val=as_numeric(row.get(c) or '')
                if np.isnan(val): invalid_numeric[c]+=1
                vals.append(val)
            # Stable binary hash of float vector; avoids duplicate normalized numeric rows and keeps NaNs consistent.
            v=np.array(vals,dtype='<f8')
            key=hashlib.sha256(v.tobytes()).digest()
            if key in filtered and filtered[key][1]!=KEEP[label]:
                contradicted.add(key)
            else:
                filtered.setdefault(key,(v,KEEP[label]))
    for key in contradicted: filtered.pop(key, None)
    if not filtered: raise ValueError('Aucune ligne binaire admissible.')
    X=np.stack([a for a,b in filtered.values()]).astype('float32')
    y=np.fromiter((b for a,b in filtered.values()),dtype=np.int8)
    return X,y,features,dict(raw_counts), len(contradicted),sum(raw_counts[x] for x in KEEP)-len(filtered),dict(invalid_numeric),rows_discarded


def score(y,p):
    yhat=(p>=0.5).astype(np.int8)
    tn,fp,fn,tp=map(int,confusion_matrix(y,yhat,labels=[0,1]).ravel())
    return {
        'n_test':int(len(y)),'accuracy':round(float(accuracy_score(y,yhat)),6),
        'macro_f1':round(float(f1_score(y,yhat,average='macro',zero_division=0)),6),
        'recall_phishing':round(float(recall_score(y,yhat,zero_division=0)),6),
        'precision_phishing':round(float(precision_score(y,yhat,zero_division=0)),6),
        'fpr':round(float(fp/(fp+tn)) if fp+tn else 0.,6),
        'pr_auc':round(float(average_precision_score(y,p)),6),
        'confusion_matrix':[[tn,fp],[fn,tp]],
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',default='data/raw/iscx2016/All.csv',type=Path)
    parser.add_argument('--out',default='models/iscx_feature_benchmark',type=Path)
    args=parser.parse_args()
    X,y,features,classes,contradictions,duplicates,miss,unknown=read_data(args.input)
    tr,te=train_test_split(np.arange(len(y)),test_size=.20,random_state=SEED,stratify=y)
    ytr=y[tr];yte=y[te]
    baseline=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(max_iter=1100,random_state=42,class_weight='balanced'))
    baseline.fit(X[tr],ytr)
    pbase=baseline.predict_proba(X[te])[:,1]
    # Feature benchmark only: 79 precomputed numeric features provided by ISCX corpus.
    model=XGBClassifier(n_estimators=170,max_depth=4,learning_rate=.075,subsample=.9,
        colsample_bytree=.9,objective='binary:logistic',eval_metric='logloss',random_state=SEED,
        n_jobs=4,tree_method='hist')
    model.fit(X[tr],ytr)
    pmodel=model.predict_proba(X[te])[:,1]
    args.out.mkdir(parents=True,exist_ok=True)
    model.save_model(str(args.out/'iscx_xgboost_features.json'))
    feature_importance=sorted([{'feature':name,'importance':round(float(imp),6)} for name,imp in zip(features,model.feature_importances_)],key=lambda r:-r['importance'])
    meta={
        'dataset_name':'ISCX-URL2016 feature-set candidate (source URL not independently attested)',
        'input_file':str(args.input),'input_sha256':sha256(args.input),
        'original_provider_verified':False,
        'origin_note':'Headers and class totals match known ISCX-URL2016 feature subset; direct download URL or provider receipt still required.',
        'feature_count':len(features),'features':features,'total_input_rows':sum(classes.values()),
        'raw_classes':classes,'retained_classes':{'benign':int(np.sum(y==0)),'phishing':int(np.sum(y==1))},
        'exact_feature_duplicates_removed':int(duplicates),
        'contradictory_identical_features_removed':int(contradictions),
        'invalid_numeric_by_feature':miss,'unrecognized_labels_skipped':int(unknown),
        'split':{'strategy':'stratified random after exact-feature deduplication',
                 'seed':SEED,'train':len(tr),'test':len(te),
                 'domain_grouping_possible':False,
                 'reason':'Raw URL strings, domains and campaign dates absent from these CSVs'},
        'baseline_logreg':score(yte,pbase),'iscx_xgboost_features':score(yte,pmodel),
        'top_features':feature_importance[:15],
        'interpretation':'This is a separate numeric-feature benchmark. It does not replace or retrain the live raw-URL lexical model.',
        'manual_label_audit':'not possible to verify actual URLs from numeric features alone',
        'independent_dataset':'All_BestFirst.csv and Phishing.csv are derived/overlapping subsets, not external tests.',
        'limitations':['Random split may leak domain/campaign patterns; no raw domains to group','Original downloads not authenticated solely from CSV contents','NaN sentinel values in multiple features','No claim of real-world generalization','Never interpret spam/malware/defacement as phishing'],
        'environment':{'numpy':np.__version__,'xgboost':__import__('xgboost').__version__,
                       'sklearn':__import__('sklearn').__version__},
        'run_utc':datetime.now(timezone.utc).isoformat()
    }
    (args.out/'benchmark_metrics.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
    with (args.out/'top_features.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['feature','importance']); writer.writeheader();writer.writerows(feature_importance)
    # Export deterministic example held-out rows (not used in training, numbers only).
    with (args.out/'examples_test_features.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(features+['label'])
        for idx in te[:16]:
            writer.writerow([('' if np.isnan(z) else format(float(z),'.9g')) for z in X[idx]]+['phishing' if y[idx] else 'benign'])
    print('BENCHMARK ISCX NUMERIC FEATURES - TRAINING FINISHED')
    print('Loaded classes:',classes,'retained unique:',len(y),'deduplicated:',duplicates)
    print('Benchmark test:',len(te),'labels',int(sum(yte==0)),int(sum(yte==1)))
    print('LogReg:',meta['baseline_logreg'])
    print('XGBoost:',meta['iscx_xgboost_features'])
    print('Output:',args.out.resolve())
    return meta

if __name__=='__main__':main()
