"""Arrête l'entraînement si les CSV ISCX et la provenance ne correspondent pas."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def verify(root=ROOT):
    data=root/'data';urls=data/'urls_iscx2016.csv';emails=data/'emails_reels.csv'
    proof=data/'iscx_import_provenance.json';manual=data/'provenance.json'
    for p in (urls,emails,proof,manual):
        if not p.exists():raise ValueError(f'Fichier manquant : {p.name}')
    x=json.loads(proof.read_text(encoding='utf-8'))
    p=json.loads(manual.read_text(encoding='utf-8'))
    if sha(urls)!=x.get('output_sha256'):
        raise ValueError('Le hash du CSV préparé ISCX diffère du rapport d’importation. Refaire la préparation.')
    if p.get('ISCX_2016_original_used') is not True:
        raise ValueError('La provenance ne confirme pas ISCX-URL2016 original : demander les fichiers UNB et conserver une preuve.')
    if p.get('label_audit_completed') is not True:
        raise ValueError('Audit manuel des labels non confirmé dans provenance.json.')
    if not p.get('iscx_original_evidence'):
        raise ValueError('Ajoutez iscx_original_evidence : preuve ou référence du téléchargement UNB.')
    if 'unb' not in str(p.get('url_source','')).lower() and 'iscx' not in str(p.get('url_source','')).lower():
        raise ValueError('url_source ne semble pas indiquer le jeu ISCX/UNB officiel.')
    hashes=p.get('prepared_checksums') or {}
    if hashes.get('url_SHA256')!=sha(urls) or hashes.get('email_SHA256')!=sha(emails):
        raise ValueError('Les checksums des CSV email/URL ne correspondent pas à la provenance.')
    return {'status':'READY_FOR_TRAINING','url_sha256':sha(urls),'email_sha256':sha(emails),
            'caveat':'Vérification de métadonnées, pas certification scientifique des labels.'}
if __name__=='__main__':
    try:
        print(json.dumps(verify(),indent=2,ensure_ascii=False))
    except Exception as e:
        print('VALIDATION ISCX REFUSÉE:',e)
        sys.exit(2)
