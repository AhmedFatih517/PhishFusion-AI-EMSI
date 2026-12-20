"""Strict provenance, conservative labels, no SPAM => phishing conversions."""
from pathlib import Path
import pandas as pd
from src.quality import canonical_text

POSITIVE={'phishing','phishing email','phish','1','true'}
NEGATIVE={'legitimate','legitime','légitime','safe','safe email','benign','0','false','ham'}

def normalized_label(raw):
    s=str(raw).strip().casefold()
    return 1 if s in POSITIVE else 0 if s in NEGATIVE else None


def read_labeled(path, field):
    df=pd.read_csv(Path(path),encoding='utf-8-sig',low_memory=False)
    if field not in df.columns or 'label' not in df.columns:
        raise ValueError(f'{path}: colonnes requises: {field}, label')
    original=len(df)
    df=df[[field,'label']].dropna().copy()
    df['label']=df['label'].map(normalized_label)
    df=df.dropna(subset=['label'])
    df[field]=df[field].astype(str).str.strip()
    df=df[(df[field].str.len()>=5)&(df[field].str.len()<=(60000 if field=='text' else 2048))].copy()
    df['_dedup']=df[field].map(canonical_text if field=='text' else lambda s:s.casefold())
    contradictions=int((df.groupby('_dedup')['label'].nunique()>1).sum())
    if contradictions:
        # Contradictory labels are excluded completely, rather than keeping an arbitrary label.
        bad=df.groupby('_dedup')['label'].nunique()
        bad=set(bad[bad>1].index)
        df=df[~df._dedup.isin(bad)].copy()
    df=df.drop_duplicates(subset=['_dedup'])[[field,'label']].copy()
    df['label']=df['label'].astype(int)
    if df.label.nunique()!=2 or len(df)<24 or df.label.value_counts().min()<8:
        raise ValueError(f'Corpus trop petit / déséquilibré pour {field}: 24 lignes, 8 par classe minimum.')
    return df,{'rows_received':original,'rows_retained':len(df),'rows_excluded':original-len(df),'conflicting_duplicates_removed':contradictions,'phishing':int(df.label.sum()),'legitimate':int(len(df)-df.label.sum())}


def read_paired(path):
    df=pd.read_csv(Path(path),encoding='utf-8-sig').fillna('')
    if not {'text','url','label'}.issubset(df.columns):
        raise ValueError('Corpus apparié : colonnes text,url,label requises.')
    df=df[['text','url','label']].copy()
    df['label']=df.label.map(normalized_label)
    df=df.dropna(subset=['label'])
    df['text']=df.text.astype(str).str.strip();df['url']=df.url.astype(str).str.strip()
    df=df[(df.text.str.len()>=5)&(df.url.str.startswith(('http://','https://')))].drop_duplicates(subset=['text','url'])
    if len(df)<20 or df.label.nunique()!=2 or df.label.value_counts().min()<5:
        raise ValueError('Corpus apparié : au moins 20 lignes et 5 exemples de chaque classe.')
    df['label']=df.label.astype(int)
    return df
