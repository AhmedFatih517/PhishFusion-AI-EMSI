"""Non-destructive audit of email/URL/paired CSV for student reports."""
import argparse, hashlib,json
from pathlib import Path
import pandas as pd
from src.datasets import normalized_label
from src.quality import domain_group,canonical_text


def audit(path,field):
    raw=pd.read_csv(path,encoding='utf-8-sig',low_memory=False).fillna('')
    if field not in raw or 'label' not in raw:raise ValueError('colonnes requises : '+field+', label')
    labels=raw.label.map(normalized_label)
    valid=raw[labels.notna()].copy()
    key=valid[field].astype(str).map(canonical_text if field=='text' else str.casefold)
    d={'file':str(path),'total':len(raw),'valid_explicit_label':int(labels.notna().sum()),'ambiguous_excluded':int(labels.isna().sum()),'duplicates_normalized':int(key.duplicated().sum()),'label_counts':{str(k):int(v) for k,v in labels.value_counts().to_dict().items()},'missing':int((raw[field].astype(str).str.strip()=='').sum()),'warning':'SPAM not mapped to phishing; manually verify labels and license.'}
    if field=='url': d.update({'approx_domains':int(len(set(raw[field].astype(str).map(domain_group))))})
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--email',type=Path);p.add_argument('--url',type=Path);p.add_argument('--out',type=Path,default=Path('docs/audit.json'))
    args=p.parse_args()
    results={}
    if args.email:results['email']=audit(args.email,'text')
    if args.url:results['url']=audit(args.url,'url')
    if not results:raise ValueError('fournir au moins --email ou --url')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(results,indent=2,ensure_ascii=False))
