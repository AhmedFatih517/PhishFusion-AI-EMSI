"""Contrôles scientifiques reproductibles (aucune visite d'URL).

Mode ISCX : vérifie la taxonomie, cohérence entre All.csv et Phishing.csv,
doublons exacts de vecteurs et exemples à revoir. Les features numériques ne
permettent PAS de vérifier la vérité sémantique des labels ou les domaines.
Mode URL brutes : vérifie par groupe de domaines la disjonction des partitions
sur le corpus de données fourni (sans recherche externe ni requête DNS).
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import numpy as np

VALID={'benign':0,'phishing':1}
CLASSES={'benign','phishing','spam','malware','defacement'}


def normalize_value(s):
    try:
        x=float(str(s).strip())
        return x if math.isfinite(x) else float('nan')
    except (ValueError,TypeError):return float('nan')

def checksum(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def report_iscx(all_path:Path, ph_path:Path):
    with all_path.open('r',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        features=[x for x in reader.fieldnames if x!='URL_Type_obf_Type']
        assert len(features)==79 and 'URL_Type_obf_Type' in reader.fieldnames, 'Schéma ISCX à 79 features attendu'
        counts=Counter(); sig_labels=defaultdict(set); sig_counts=Counter(); missing=Counter(); example_by_class=defaultdict(list)
        for lineno,row in enumerate(reader,start=2):
            label=(row.get('URL_Type_obf_Type') or '').strip().lower();counts[label]+=1
            if label not in CLASSES:continue
            arr=np.fromiter((normalize_value(row.get(c,'')) for c in features),dtype='<f8',count=len(features))
            for name,val in zip(features,arr):
                if math.isnan(val):missing[name]+=1
            key=hashlib.sha256(arr.tobytes()).hexdigest()
            sig_labels[key].add(label);sig_counts[key]+=1
            if len(example_by_class[label])<5:example_by_class[label].append({'line':lineno,'feature_digest':key[:16]})
        conflicts=[(key,sorted(labels)) for key,labels in sig_labels.items() if len(labels)>1]
    with ph_path.open('r',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);same_header=(reader.fieldnames==features+['URL_Type_obf_Type'])
        p_counts=Counter();subset_missing=0;other_classes=0
        for row in reader:
            label=(row.get('URL_Type_obf_Type') or '').strip().lower();p_counts[label]+=1
            if label not in VALID:other_classes+=1
            arr=np.fromiter((normalize_value(row.get(c,'')) for c in features),dtype='<f8',count=len(features))
            key=hashlib.sha256(arr.tobytes()).hexdigest()
            if label not in sig_labels.get(key,set()):subset_missing+=1
    original_labels={k:int(v) for k,v in sorted(counts.items())}
    desired={k:v for k,v in original_labels.items() if k in VALID}
    contradicted=[{'hash':k,'labels':labels} for k,labels in conflicts[:10]]
    return {
        'dataset':'ISCX-URL2016 features numériques issus des CSV transmis',
        'files':{all_path.name:checksum(all_path),ph_path.name:checksum(ph_path)},
        'features_numeric_count':len(features),'raw_url_present':False,
        'row_count':sum(counts.values()),'all_label_counts':original_labels,
        'binary_labels_kept':desired,'excluded_categories':[k for k in original_labels if k not in VALID],
        'phishing_csv_label_counts':dict(sorted(p_counts.items())),
        'phishing_csv_same_schema':same_header,'phishing_csv_rows_missing_in_all':subset_missing,
        'phishing_csv_other_classes':other_classes,
        'unique_numeric_vectors':len(sig_labels),
        'duplicated_numeric_rows':sum(sig_counts.values())-len(sig_labels),
        'feature_vectors_with_conflicting_labels':len(conflicts),
        'conflict_examples':contradicted,
        'missing_or_nan_top_12':dict(missing.most_common(12)),
        'sample_numeric_evidence':dict(example_by_class),
        'source_taxonomy_consistency':(not(other_classes or subset_missing) and same_header and set(counts)==CLASSES),
        'manual_verification_semantic_labels':'NON POSSIBLE avec des caractéristiques numériques seules : URL originales absentes',
        'domain_group_validation_iscx':'NON POSSIBLE : domaine, URL et dates absents des CSV ISCX',
        'interpretation':'Audit automatique de cohérence des étiquettes de source ; ne constitue pas une nouvelle annotation humaine',
    }

# Domain extraction prefers public suffix list if installed, else performs conservative
# hostname grouping (last two labels; approximation recorded). Never visits URL.
def group_for_url(raw:str):
    try:
        host=(urlsplit(raw.strip() if '://' in raw else 'http://'+raw.strip()).hostname or '').strip('.').lower()
    except ValueError:return None
    if not host:return None
    try:
        import tldextract
        ex=tldextract.TLDExtract(suffix_list_urls=None)(host)
        if ex.domain and ex.suffix:return ex.domain+'.'+ex.suffix
    except ImportError:pass
    parts=host.split('.')
    return '.'.join(parts[-2:]) if len(parts)>1 else host

def audit_raw_url(path:Path,train_fraction=.8):
    rows=[];counts=Counter();conflicts=defaultdict(set);duplicates=0
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        cols={str(c).strip().lower():c for c in reader.fieldnames}
        if 'url' not in cols or 'label' not in cols:
            raise ValueError('Fichier URL brut doit avoir les colonnes url,label')
        seen=set()
        for row in reader:
            url=(row.get(cols['url']) or '').strip()
            label=(row.get(cols['label']) or '').strip().lower()
            if label in ('1','1.0','phishing'):lab=1
            elif label in ('0','0.0','benign','legitimate'):lab=0
            else:continue
            domain=group_for_url(url)
            if not domain:continue
            norm=url.casefold();conflicts[norm].add(lab)
            if norm in seen:duplicates+=1;continue
            seen.add(norm);rows.append((domain,lab,norm))
    bad={u for u,s in conflicts.items() if len(s)>1}
    rows=[t for t in rows if t[2] not in bad]
    groups=defaultdict(list)
    for domain,lab,_ in rows:groups[domain].append(lab)
    # Deterministic disjoint domain-group assignment via hash, preserving whole groups.
    train_domains={d for d in groups if int(hashlib.sha256(d.encode()).hexdigest()[:8],16)/0xffffffff<train_fraction}
    test_domains=set(groups)-train_domains
    train_labs=Counter(x for d in train_domains for x in groups[d]);test_labs=Counter(x for d in test_domains for x in groups[d])
    return {'url_sha256':checksum(path),'unique_urls':len(rows),'domains':len(groups),'duplicate_urls_ignored':duplicates,
            'contradictory_urls_excluded':len(bad),'train_domains':len(train_domains),'test_domains':len(test_domains),
            'domain_overlap':len(train_domains & test_domains),'train_labels':dict(train_labs),'test_labels':dict(test_labs),
            'grouping':'tldextract offline if available, otherwise last-two-hostname-label approximation',
            'domain_disjoint_partition_verified':len(train_domains & test_domains)==0 and bool(train_domains and test_domains),
            'note':'Validation de structure train/test uniquement. Ne prouve ni la justesse des labels ni la performance du classifieur si les prédictions ne sont pas recalculées.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--all',type=Path,default=Path('data/raw/iscx2016/All.csv'))
    p.add_argument('--phishing',type=Path,default=Path('data/raw/iscx2016/Phishing.csv'))
    p.add_argument('--url-csv',type=Path,default=None)
    p.add_argument('--output',type=Path,default=Path('docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json'))
    a=p.parse_args();r={'created_utc':datetime.now(timezone.utc).isoformat(),'iscx':report_iscx(a.all,a.phishing)}
    if a.url_csv and a.url_csv.exists():r['raw_url_domain_holdout']=audit_raw_url(a.url_csv)
    else:r['raw_url_domain_holdout']={'status':'NON_EXECUTE','reason':'urls_reelles.csv à URLs brutes absent dans ce ZIP ; disponible sur le PC V4 de l’étudiant'}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8')
    print('ÉVALUATION DE COHÉRENCE DES LABELS :',r['iscx']['source_taxonomy_consistency'])
    print('DUPLICATIONS:',r['iscx']['duplicated_numeric_rows'],'CONTRADICTIONS:',r['iscx']['feature_vectors_with_conflicting_labels'])
    print('DOMAIN SPLIT ISCX: impossible sans chaînes URL brutes / domaines')
    print('Rapport JSON:',a.output)
    return r
if __name__=='__main__':main()
