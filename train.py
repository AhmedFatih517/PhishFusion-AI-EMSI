"""V3 -- reproduce held-out evaluation + optional external paired ablation."""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer
from xgboost import XGBClassifier
from src.analysis import BASE, url_matrix
from src.datasets import read_labeled, read_paired
from src.demo_data import create_demo_files
from src.metrics import measure
from src.quality import holdout, canonical_text, domain_group


def digest(path: Path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
    return h.hexdigest()


def train(args):
    if args.mode=='demo':
        email_path,url_path,paired_path=create_demo_files()
        source='DEMONSTRATION : exemples fictifs crees pour les tests'
    else:
        email_path,url_path,paired_path=args.email_csv,args.url_csv,args.paired_csv
        if not email_path or not url_path:
            raise ValueError('Mode reel : --email-csv et --url-csv obligatoires')
        if not args.provenance:
            raise ValueError('Mode reel : fournir --provenance path/to/provenance.json')
        prov=json.loads(Path(args.provenance).read_text(encoding='utf-8'))
        if not prov.get('email_source') or not prov.get('url_source') or not prov.get('label_audit_completed'):
            raise ValueError('Provenance incomplete : sources et audit des labels requis')
        source='CORPUS FOURNIS : provenance dans provenance.json (validation externe à effectuer)'
    email_path=Path(email_path);url_path=Path(url_path)
    emails,e_audit=read_labeled(email_path,'text')
    urls,u_audit=read_labeled(url_path,'url')
    texts=emails.text.tolist(); el=emails.label.to_numpy()
    etrain,etest,enote=holdout(texts,el,'email')
    txtrain=[texts[i] for i in etrain];txtest=[texts[i] for i in etest]
    baseline=make_pipeline(TfidfVectorizer(ngram_range=(1,2),max_features=12000,sublinear_tf=True), LogisticRegression(max_iter=1100,random_state=42,class_weight='balanced'))
    baseline.fit(txtrain,el[etrain])
    # LSA = TF-IDF embeddings (latent semantic analysis), NOT a Transformer.
    dims=min(96,max(2,len(etrain)//3-1))
    advanced=make_pipeline(TfidfVectorizer(ngram_range=(1,2),max_features=16000,sublinear_tf=True),TruncatedSVD(n_components=dims,random_state=42),Normalizer(),LogisticRegression(max_iter=1100,random_state=42,class_weight='balanced'))
    advanced.fit(txtrain,el[etrain])
    url_list=urls.url.tolist(); ul=urls.label.to_numpy()
    utrain,utest,unote=holdout(url_list,ul,'url')
    url_xgb=XGBClassifier(n_estimators=110,max_depth=3,learning_rate=.065,subsample=.9,colsample_bytree=.9,eval_metric='logloss',random_state=42,n_jobs=2,tree_method='hist')
    url_xgb.fit(url_matrix([url_list[i] for i in utrain]),ul[utrain])
    metrics={
      'version':'3.0','mode':args.mode,'source':source,'created_utc':datetime.now(timezone.utc).isoformat(),
      'audit_email':e_audit,'audit_url':u_audit,
      'files_sha256':{'email':digest(email_path),'url':digest(url_path)},
      'splits':{'email':enote,'url':unote,'train_email':len(etrain),'test_email':len(etest),'train_url':len(utrain),'test_url':len(utest),'seed':42},
      'text_baseline':measure(el[etest],baseline.predict_proba(txtest)[:,1]),
      'text_embeddings_lsa':measure(el[etest],advanced.predict_proba(txtest)[:,1]),
      'url_xgboost':measure(ul[utest],url_xgb.predict_proba(url_matrix([url_list[i] for i in utest]))[:,1]),
      'fusion':None,'fusion_comment':'Fusion non evaluee : corpus apparie externe disjoint necessaire.',
      'limitations':'Les scores ne sont pas calibres. Qualite des labels, campagnes, temps et domaines a auditer. Les tests synthétiques ne valident pas une efficacité réelle.'}
    if args.mode=='real':metrics['provenance']=prov
    if paired_path:
        paired=read_paired(paired_path)
        if args.mode=='real':
            all_txt=set(map(canonical_text,texts))
            all_url={u.casefold() for u in url_list}
            all_domains={domain_group(u) for u in url_list}
            overlap=sum(canonical_text(t) in all_txt or u.casefold() in all_url for t,u in zip(paired.text,paired.url))
            # Exact text and URL overlaps invalidate independence. Domain overlap disclosed separately.
            if overlap:raise ValueError(f'Corpus paired non indépendant : {overlap} doublons texte/URL.')
            domain_overlap=len({domain_group(u) for u in paired.url} & all_domains)
        else:domain_overlap=-1
        pairs_txt=paired.text.tolist();pair_url=paired.url.tolist();yp=paired.label.to_numpy()
        t=advanced.predict_proba(pairs_txt)[:,1];u=url_xgb.predict_proba(url_matrix(pair_url))[:,1]
        fused=.65*t+.35*u
        metrics['fusion']={
          'text_only':measure(yp,t),'url_only':measure(yp,u),'fusion':measure(yp,fused),
          'evaluation_kind':('DÉMO IN-SAMPLE ARTIFICIELLE : ne pas citer comme résultat scientifique' if args.mode=='demo' else 'Externe indépendant sans doublon exact ; contrôle de campagnes non garanti'),
          'overlap_url_domain_groups':domain_overlap}
        metrics['fusion_comment']='Les résultats demo sont non scientifiques.' if args.mode=='demo' else 'Evaluation sur corpus apparié séparé; audits temporels / campagnes et seuils restent nécessaires.'
    out=BASE/'models';out.mkdir(exist_ok=True)
    bundle={'text_baseline':baseline,'text_advanced':advanced,'url_xgb':url_xgb,'origin':args.mode,'weights':{'text':.65,'url':.35},'version':'3.0'}
    # Atomic-ish write: model and metrics only after training succeeds.
    joblib.dump(bundle,out/'bundle.joblib',compress=3)
    (out/'metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
    print('=== ENTRAINEMENT TERMINE ===\n',source)
    for key in ['text_baseline','text_embeddings_lsa','url_xgboost']:
        print(key,metrics[key])
    print('Modele et metriques :',out)
    return metrics

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=['demo','real'],default='demo')
    p.add_argument('--email-csv',type=Path);p.add_argument('--url-csv',type=Path)
    p.add_argument('--paired-csv',type=Path);p.add_argument('--provenance',type=Path)
    train(p.parse_args())
