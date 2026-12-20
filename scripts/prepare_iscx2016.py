"""Import passif d'URL brutes de fichiers ISCX-URL2016 fournis par l'utilisateur.

Ne télécharge ni n'ouvre les URL. La provenance officielle n'est pas certifiée par
un nom de fichier. Les classes spam/malware/defacement sont toujours exclues.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

URL_KEYS = ('url','raw_url','url_address','address','link','website','domainurl')
LABEL_KEYS = ('label','type','category','class','url_type','url_type_obf_type')
GOOD = {'benign','legitimate','legit','safe','0'}
BAD = {'phishing','phish','1'}
OTHER = {'spam','malware','defacement','malicious','suspicious','2','3','4'}

def fingerprint(path: Path) -> str:
    hash_obj=hashlib.sha256()
    with path.open('rb') as fh:
        for block in iter(lambda:fh.read(1024*1024),b''):hash_obj.update(block)
    return hash_obj.hexdigest()

def clean(raw):
    value=str(raw).strip().strip('"\'').replace('\x00','')
    if len(value)>2048 or not value.lower().startswith(('http://','https://')):
        return None
    try:parts=urlsplit(value)
    except ValueError:return None
    if not parts.netloc or any(ch.isspace() for ch in parts.netloc):return None
    return value

def read_file(path: Path, category: str|None):
    """Lit listes à une colonne ou CSV avec URL + label."""
    records=[];excluded=Counter()
    with path.open('r',encoding='utf-8-sig',errors='replace',newline='') as stream:
        sample=stream.read(8192);stream.seek(0)
        try:delimiter=csv.Sniffer().sniff(sample,delimiters=',;\t').delimiter
        except csv.Error:delimiter=','
        rows=csv.reader(stream,delimiter=delimiter)
        rows_iter=iter(rows)
        first=next(rows_iter,None)
        if first is None:return records,excluded
        lowered=[re.sub(r'[^a-z0-9_]+','_',x.strip().lower()).strip('_') for x in first]
        url_col=next((i for i,v in enumerate(lowered) if v in URL_KEYS),None)
        label_col=next((i for i,v in enumerate(lowered) if v in LABEL_KEYS),None)
        has_header=url_col is not None or label_col is not None
        if category is None and (url_col is None or label_col is None):
            raise ValueError(f'{path.name}: un CSV combiné doit avoir colonnes URL + classe. Un CSV de caractéristiques uniquement ne suffit pas.')
        candidates=rows_iter if has_header else iter([first]+list(rows_iter))
        for row in candidates:
            if not row:continue
            if url_col is not None:
                if url_col>=len(row):excluded['missing_url']+=1;continue
                value=row[url_col]
            else:
                value=next((x for x in row if x.strip().lower().startswith(('http://','https://'))),'')
            url=clean(value)
            if not url:excluded['invalid_url']+=1;continue
            if category is not None:label=category
            else:
                if label_col>=len(row):excluded['missing_label']+=1;continue
                raw=row[label_col].strip().lower()
                if raw in GOOD:label='benign'
                elif raw in BAD:label='phishing'
                elif raw in OTHER:excluded['other_class_'+raw]+=1;continue
                else:excluded['unknown_label_'+raw[:30]]+=1;continue
            records.append((url,label))
    return records,excluded

def prepare(sources,out,metadata):
    counts=Counter();items={};conflicted=set();hashes={}
    for path,label in sources:
        if not path.is_file():raise FileNotFoundError(path)
        hashes[path.name]=fingerprint(path)
        rows,exceptions=read_file(path,label)
        counts.update(exceptions)
        for url,cls in rows:
            k=url.casefold()
            if k in items and items[k][1]!=cls:
                conflicted.add(k);continue
            items.setdefault(k,(url,cls))
    for k in conflicted:items.pop(k,None)
    counts['contradictions_excluded']=len(conflicted)
    output=list(items.values());classes=Counter(c for _,c in output)
    if min(classes['benign'],classes['phishing']) < 8:
        raise ValueError(f'Jeu insuffisant: benign={classes["benign"]}, phishing={classes["phishing"]}. Vérifiez les colonnes et fichiers originaux.')
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w',encoding='utf-8',newline='') as out_stream:
        wr=csv.writer(out_stream);wr.writerow(['url','label']);wr.writerows(output)
    meta={
      'dataset':'ISCX-URL2016 (fichiers fournis pour import, provenance non certifiée automatiquement)',
      'origin_verification':'REQUIS : conserver preuve de téléchargement du site UNB/CIC',
      'official_original_confirmed':False,
      'review_status':'Taxonomie de classes vérifiée, révision humaine des labels à effectuer',
      'created_utc':datetime.now(timezone.utc).isoformat(),
      'source_sha256':hashes,
      'output_file':str(out),
      'output_sha256':fingerprint(out),
      'counts':dict(classes),'excluded':dict(counts),
      'notes':'Aucune URL visitée ou résolue; exclut spam, malware et defacement',
    }
    metadata.parent.mkdir(parents=True,exist_ok=True)
    metadata.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    print('IMPORTATION REUSSIE :',out)
    print('Benign:',classes['benign'],'Phishing:',classes['phishing'])
    print('Preuve de provenance / audit :',metadata)
    print('ATTENTION : fichiers non certifiés par le programme. Contrôle manuel et nouvel entraînement nécessaires.')
    return meta

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--combined',type=Path,help='CSV combiné avec colonnes URL et label/type')
    group.add_argument('--benign',type=Path,help='Fichier URL bénignes (requiert --phishing)')
    p.add_argument('--phishing',type=Path)
    p.add_argument('--out',type=Path,default=Path('data/urls_iscx2016.csv'))
    p.add_argument('--metadata',type=Path,default=Path('data/iscx_import_provenance.json'))
    a=p.parse_args()
    if a.benign and not a.phishing:p.error('--phishing est requis avec --benign')
    sources=[(a.combined,None)] if a.combined else [(a.benign,'benign'),(a.phishing,'phishing')]
    prepare(sources,a.out,a.metadata)
