"""Download public EMAIL dataset as unverified candidates; do NOT auto-approve labels.
Run manually on Internet-enabled machine. Never fetch URLs found inside dataset.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import requests

SOURCE='https://huggingface.co/datasets/zefang-liu/phishing-email-dataset/resolve/main/Phishing_Email.csv'
EXPECTED_SHA='18ef4fff1acb8986f0ab01e83ede6025420c829656af5a377560fce17e153b97'

def main():
    p=argparse.ArgumentParser(description='Télécharge emails publics (labels candidats NON validés)')
    p.add_argument('--limit',type=int,default=0,help='0 = all available rows')
    args=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=root/'data'/'emails_CANDIDATS_NON_AUDITES.csv'
    raw=root/'data'/'Phishing_Email_public.csv'
    print('Source:',SOURCE,'\n~52MB; nécessite Internet. Les liens présents dans les emails NE sont pas visités.')
    with requests.get(SOURCE,timeout=(10,120),stream=True,allow_redirects=True) as r:
        r.raise_for_status()
        with raw.open('wb') as f:
            for chunk in r.iter_content(1024*1024):
                if chunk:f.write(chunk)
    checksum=hashlib.sha256(raw.read_bytes()).hexdigest()
    if checksum!=EXPECTED_SHA:
        print('ATTENTION: empreinte SHA256 différente de la version de référence. Vérifier le fichier.')
    with raw.open(encoding='utf-8-sig',errors='replace',newline='') as inp, out.open('w',encoding='utf-8-sig',newline='') as target:
        reader=csv.DictReader(inp)
        if not {'Email Text','Email Type'}.issubset(reader.fieldnames or []):
            raise ValueError('Colonnes inattendues dans le dataset HuggingFace.')
        w=csv.writer(target);w.writerow(['text','label','audit_status','source_label'])
        n=0
        for row in reader:
            lab=row.get('Email Type','').strip()
            if lab not in ('Safe Email','Phishing Email'):continue
            # This mapping is only a CANDIDATE, not proof; spam/non-phishing may be mislabeled.
            w.writerow([row.get('Email Text',''), 'phishing' if lab=='Phishing Email' else 'legitimate','TO_REVIEW',lab])
            n+=1
            if args.limit and n>=args.limit:break
    (root/'data'/'public_email_receipt.json').write_text(json.dumps({'source':SOURCE,'sha256':checksum,'expected_sha256':EXPECTED_SHA,'rows':n,'status':'NOT AUDITED - DO NOT TRAIN BEFORE LABEL AUDIT','license_as_advertised':'LGPL-3.0 - verify original Kaggle license'},indent=2),encoding='utf-8')
    print(f'OK: {out} | {n} candidats. Ne pas renommer en emails_reels.csv avant revue des labels et suppression des SPAM ambigus.')

if __name__=='__main__':main()
