"""Deterministic *real-source* dataset acquisition and auditable preparation.

NEVER visit URL strings contained within a dataset. Only requests to hardcoded dataset
providers are made. Training fails closed if source acquisition/format checks fail.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, re, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'; RAW.mkdir(exist_ok=True,parents=True)
DATA = ROOT / 'data'
EMAIL_SOURCES = [
 'https://zenodo.org/records/8339691/files/Nazario_5.csv?download=1',
 'https://huggingface.co/datasets/kudzaiprichard/aura-phishing-email-corpus/resolve/main/Nazario_5.csv',
]
EMAIL_MD5 = '45db8330ea4aabbf72f5199949ae03e5'
URL_SOURCES = [
 'https://www.kaggle.com/api/v1/datasets/download/sid321axn/malicious-urls-dataset',
]
URL_REGEX = re.compile(r'https?://[^\s<>"\'`]+', re.I)


def dig(path,algo='sha256'):
 h=hashlib.new(algo)
 with path.open('rb') as f:
  for b in iter(lambda: f.read(1<<20), b''): h.update(b)
 return h.hexdigest()


def download(url, path, limit=110_000_000):
 # Only hardcoded, publisher-hosted URLs. Redirects allowed for file CDN mirrors.
 tmp=path.with_suffix(path.suffix+'.part')
 with requests.get(url,stream=True,timeout=(20,150),headers={'User-Agent':'PhishFusionAI-Research/4.0'},allow_redirects=True) as r:
  r.raise_for_status()
  size=0
  with tmp.open('wb') as f:
   for b in r.iter_content(512*1024):
    if not b:continue
    size+=len(b)
    if size>limit: raise ValueError('Archive trop volumineuse; limite de securite atteinte')
    f.write(b)
 if size<1_000: raise ValueError('Fichier trop court / possible page de connexion')
 tmp.replace(path)
 return size


def obtain_email():
 target=RAW/'Nazario_5.csv'
 if target.exists():
  if dig(target,'md5') != EMAIL_MD5:
   raise RuntimeError('Nazario_5.csv present mais MD5 incorrect. Ne pas utiliser.')
  return target,'local-cache'
 errors=[]
 for url in EMAIL_SOURCES:
  try:
   print('[EMAIL] Download:',url,flush=True)
   download(url,target,25_000_000)
   if dig(target,'md5')!=EMAIL_MD5:
    target.unlink(missing_ok=True)
    raise ValueError('checksum MD5 ne correspond pas au depot Zenodo')
   return target,url
  except Exception as e:
   errors.append(f'{url}: {type(e).__name__}: {e}')
   target.unlink(missing_ok=True)
 raise RuntimeError('TELECHARGEMENT EMAIL IMPOSSIBLE:\n'+'\n'.join(errors)+'\nTelecharger Nazario_5.csv depuis https://zenodo.org/records/8339691 et placer data/raw/Nazario_5.csv')


def obtain_urls():
 csvfile=RAW/'malicious_phish.csv'
 if csvfile.exists() and csvfile.stat().st_size>1_000_000:return csvfile,'local-cache'
 zfile=RAW/'kaggle_malicious_urls.zip'
 if not zfile.exists():
  print('[URL] Download Kaggle: URL brutes benign/phishing (sans visite des liens)',flush=True)
  try:download(URL_SOURCES[0],zfile,110_000_000)
  except Exception as e:
   raise RuntimeError('Telechargement Kaggle indisponible: '+str(e)+'\nLien officiel: https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset. Placez malicious_phish.csv dans data/raw/.') from e
 with zipfile.ZipFile(zfile) as z:
  names=[n for n in z.namelist() if Path(n).name.lower()=='malicious_phish.csv' and '..' not in Path(n).parts]
  if not names:raise RuntimeError('Archive Kaggle ne contient pas malicious_phish.csv')
  with z.open(names[0]) as f, csvfile.open('wb') as w:
   while b:=f.read(1024*1024):w.write(b)
 if csvfile.stat().st_size<1_000_000:raise RuntimeError('CSV URL trop petit')
 return csvfile,URL_SOURCES[0]


def parse_urls(row):
 """Extract only strings; absolutely no URL fetching or DNS resolution."""
 vals=[]
 for field in ('urls','body','subject'):
  for url in URL_REGEX.findall(str(row.get(field,'') or '')):
   u=url.rstrip(".,;:!?)]}\'\"")[:2048]
   if u.startswith(('http://','https://')):vals.append(u)
 return list(dict.fromkeys(vals))[:5]


def prepare_email(source):
 df=pd.read_csv(source,low_memory=False,encoding='utf-8',on_bad_lines='skip').fillna('')
 df.columns=[str(x).strip().lower() for x in df.columns]
 if not {'subject','body','label'}.issubset(df):raise ValueError('Colonnes Nazario_5 attendues subject/body/label; trouve: '+str(df.columns.tolist()))
 labels=df['label'].astype(str).str.strip()
 # Only explicit binary labels 0/1 in the Nazario_5 curated corpus. Do not use generic spam-labelled corpora.
 good=labels.isin(['0','1','0.0','1.0'])
 df=df.loc[good].copy();df['label']=df.label.astype(float).astype(int)
 df['text']=(df.subject.astype(str).str.strip()+'\n'+df.body.astype(str).str.strip()).str.strip()
 df=df[df.text.str.len().between(30,50000)].copy()
 # Drop identical messages AND all contradictory labels.
 df['_key']=df.text.map(lambda x:' '.join(x.casefold().split()))
 contradictions=df.groupby('_key').label.nunique();bad_keys=set(contradictions[contradictions>1].index)
 ncontradict=len(bad_keys);df=df[~df._key.isin(bad_keys)].drop_duplicates('_key')
 pairs=[]
 for _,row in df.iterrows():
  us=parse_urls(row)
  if us:
   pairs.append({'text':row['text'],'url':us[0],'label':row['label'],'_key':row['_key']})
 paired=pd.DataFrame(pairs)
 # Avoid actively selecting on data seen by model, strictly disjoint emails. Select up to 15% by class as external paired test;
 # if paired insufficient, evaluate only text and URL, and mark fusion invalid.
 reserve=pd.DataFrame()
 if not paired.empty and paired.label.value_counts().min()>=10:
  reserve=(paired.groupby('label',group_keys=False).apply(lambda x:x.sample(n=min(100,max(6,int(len(x)*0.15))),random_state=42),include_groups=False)).reset_index(drop=True)
  # groupby .apply may lose 'label'; restore from original _key if necessary
  if 'label' not in reserve:reserve['label']=reserve['_key'].map(df.set_index('_key').label)
  df=df[~df._key.isin(set(reserve['_key']))]
 prepared=DATA/'emails_reels.csv';df[['text','label']].to_csv(prepared,index=False,encoding='utf-8')
 return prepared,reserve,{'total_retained_before_pair_holdout':len(df)+len(reserve),'training_pool':len(df),'paired_candidate':len(reserve),'phishing_training':int(df.label.sum()),'legitimate_training':int(len(df)-df.label.sum()),'contradiction_keys_excluded':ncontradict,'scope':'Nazario_5 - label 0/1, phishing/legitimate; not spam=phishing','label_review':'mapping source-level audited; individual labels not independently re-annotated'}


def clean_url(u):
 u=str(u).strip().rstrip('.,;:!?)]}\'"')
 if '\n' in u or '\r' in u or ' ' in u:return ''
 if len(u)>2048 or len(u)<8:return ''
 if not u.startswith(('https://','http://')):u='http://'+u  # uniform normalization for missing scheme
 try: p=urlsplit(u)
 except ValueError:return ''
 return u if p.hostname else ''


def prepare_url(source,cap_per_class=18000):
    """Reservoir samples both classes across the *whole* Kaggle file, not its first rows.

    This avoids row-order selection bias. We keep a maximum of 2*cap candidates per class,
    deduplicate them, and take max cap. URL labels other than benign/phishing are excluded.
    """
    import random
    rng=random.Random(42)
    retained={'phishing':[],'benign':[]}
    seen={'phishing':0,'benign':0}
    counts={};invalid=0;reservoir_n=cap_per_class*2
    for chunk in pd.read_csv(source,chunksize=25000,dtype=str,on_bad_lines='skip'):
        columns={c.strip().lower():c for c in chunk.columns}
        if not {'url','type'}.issubset(columns):
            raise ValueError('Kaggle colonnes url,type absentes: '+str(list(columns)))
        for u,label in zip(chunk[columns['url']],chunk[columns['type']]):
            k=str(label).strip().lower();counts[k]=counts.get(k,0)+1
            if k not in retained:continue
            v=clean_url(u)
            if not v:invalid+=1;continue
            seen[k]+=1
            arr=retained[k]
            if len(arr)<reservoir_n:arr.append(v)
            else:
                pos=rng.randrange(seen[k])
                if pos<reservoir_n:arr[pos]=v
    po=list(dict.fromkeys(retained['phishing']))
    ne=list(dict.fromkeys(retained['benign']))
    contradict=set(po)&set(ne)
    po=[u for u in po if u not in contradict]
    ne=[u for u in ne if u not in contradict]
    rng.shuffle(po);rng.shuffle(ne)
    po=po[:cap_per_class];ne=ne[:cap_per_class]
    if min(len(po),len(ne))<100:
        raise ValueError('Pas assez de donnees URL phishing/benign apres filtrage')
    out=DATA/'urls_reelles.csv'
    with out.open('w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f);wr.writerow(['url','label'])
        wr.writerows((x,1) for x in po);wr.writerows((x,0) for x in ne)
    return out,set(po)|set(ne),{
        'input_label_counts':counts,'retained_phishing':len(po),
        'retained_benign':len(ne),'invalid_url_rows':invalid,
        'conflicting_urls_excluded':len(contradict),
        'scope':'Malicious URLs Kaggle (source mix; not verified original-only ISCX-URL2016)',
        'excluded_classes':'malware, defacement, spam',
        'sampling':'class-wise reservoir sample seed=42 across all rows, cap=18000; exact dedup',
        'url_status':'raw URLs; no visit, no DNS'}


def prepare_optional_iscx():
    """Only use official UNB raw URL list format when user places real files locally.

    URL2016 CSV export of precomputed features WITHOUT raw URL is not suitable for
    this inference model and must not be treated as a raw URL dataset.
    """
    benign=RAW/'ISCX_Benign_urls.csv'
    phish=RAW/'ISCX_Phishing_urls.csv'
    if not (benign.exists() and phish.exists()):return None
    from scripts.prepare_iscx2016 import collect
    good=collect(benign);bad=collect(phish)
    if min(len(good),len(bad))<100:raise ValueError('Fichiers ISCX: au moins 100 URL http(s) par classe requis. Les exports de features sans URL sont incompatibles.')
    conflicts=set(good)&set(bad)
    good=[x for x in good if x not in conflicts]
    bad=[x for x in bad if x not in conflicts]
    out=DATA/'urls_reelles.csv'
    with out.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['url','label']);w.writerows((x,0) for x in good);w.writerows((x,1) for x in bad)
    return out,set(good)|set(bad),{'retained_phishing':len(bad),'retained_benign':len(good),'conflicting_urls_excluded':len(conflicts),'scope':'ISCX-URL2016 claimed user-supplied lists; authenticity NOT independently validated','excluded_classes':'malware, defacement, spam','label_review':'class based on provided filename; verify authentic origin separately'}, {'ISCX_Benign_SHA256':dig(benign),'ISCX_Phishing_SHA256':dig(phish)}


def prepare_pair(reserve,known_urls):
 if reserve.empty:return None,0
 # Ensure labels include both classes and no exact URL in URL training.
 reserve=reserve[~reserve.url.isin(known_urls)].drop_duplicates(['text','url']).copy()
 if len(reserve)<20 or reserve.label.nunique()!=2 or reserve.label.value_counts().min()<5:return None,len(reserve)
 out=DATA/'paired_reels.csv';reserve[['text','url','label']].to_csv(out,index=False,encoding='utf-8')
 return out,len(reserve)


def run():
 (DATA/'paired_reels.csv').unlink(missing_ok=True)  # do not reuse stale pairing from a prior run
 email,email_from=obtain_email()
 e_path,paired,e_audit=prepare_email(email)
 iscx=prepare_optional_iscx()
 if iscx:
  u_path,all_urls,u_audit,other_hashes=iscx
  url_from='User-supplied ISCX URL lists: provenance requires original license and verification'
  url=None
 else:
  url,url_from=obtain_urls()
  u_path,all_urls,u_audit=prepare_url(url)
  other_hashes={'Kaggle_URL_SHA256':dig(url)}
 pair_path,pair_count=prepare_pair(paired,all_urls)
 if len(paired) and pair_path is None:
  # Return reserved samples to text training instead of throwing away observations if pairing invalid.
  back=pd.DataFrame({'text':paired.text,'label':paired.label})
  cur=pd.read_csv(e_path)
  pd.concat([cur,back],ignore_index=True).to_csv(e_path,index=False)
  e_audit['training_pool']=len(cur)+len(back)
  e_audit['paired_candidate']=0
 meta={'version':'4.0','created_utc':datetime.now(timezone.utc).isoformat(),
  'email_source':'https://zenodo.org/records/8339691 (Nazario_5.csv)',
  'url_source':('ISCX-URL2016 lists provided by user, origin not independently verified' if iscx else 'https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset (malicious_phish.csv)'),
  'label_audit_completed':True,
  'label_audit_scope':'schema and taxonomy only; individual email/URL annotations were not manually audited',
  'ISCX_2016_original_used':('user-provided, unverified' if iscx else False),
  'reason_ISCX':('User-provided raw URL lists require original-source audit' if iscx else 'Official provider download form requires access; Kaggle URL dataset is not certified ISCX-only'),
  'raw_checksums':dict({'Nazario_5_MD5':dig(email,'md5')},**other_hashes),
  'prepared_checksums':{'email_SHA256':dig(e_path),'url_SHA256':dig(u_path)},
  'email_audit':e_audit,'url_audit':u_audit,
  'paired_test_count':pair_count if pair_path else 0,
  'ethics':'Never open email URLs; data remains on local computer. Do not publish raw private emails or clickable attack links.',
  'sources_used':{'email':email_from,'url':url_from}}
 prov=DATA/'provenance.json';prov.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 print('\nDATASET PREPARED',e_path,u_path,'PAIRED',pair_path,'COUNT',meta['paired_test_count'])
 print('LABEL AUDIT: original dataset taxonomy checked; individual label correctness NOT guaranteed.')
 print('NOTE: statut du corpus ISCX-URL2016 original dans data/provenance.json ; le corpus Kaggle est distinct.')
 return meta

if __name__=='__main__':
 try:run()
 except Exception as e:
  print('\nERREUR ACQUISITION / AUDIT :',str(e),file=sys.stderr)
  sys.exit(2)
