"""PhishFusion AI V5 Final – local FastAPI API and plain HTML/CSS/JS UI.

No external assets, remote inference, URL fetching or DNS resolution.
The UI binds to localhost only. Not a production email security gateway.
"""
from __future__ import annotations

from io import BytesIO
import csv
import math
from pathlib import Path
from functools import lru_cache
import json
import tempfile

import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles

from src.analysis import (
    BASE, detect_signals, defang, extract_urls, load_bundle,
    parse_eml, score_message, url_matrix,
)
from src.reporting import make_report

WEB = BASE / 'web'
EML_MAX = 2_000_000
CSV_MAX = 5_000_000

app = FastAPI(
    title='PhishFusion AI - EMSI Projet 03', version='5.1',
    description='Analyse locale de texte, URL et .eml. Les URL ne sont jamais visitees.',
)
app.mount('/static', StaticFiles(directory=WEB / 'static'), name='static')


@app.middleware('http')
async def localhost_security(request: Request, call_next):
    # Browser interaction should originate only from the local UI.
    if request.url.path.startswith('/webapi/'):
        origin = request.headers.get('origin', '')
        if origin and origin not in {'http://127.0.0.1:7860', 'http://localhost:7860'}:
            return JSONResponse({'detail': 'Origine externe refusee.'}, status_code=403)
    result = await call_next(request)
    result.headers['Cache-Control'] = 'no-store'
    result.headers['X-Content-Type-Options'] = 'nosniff'
    result.headers['Referrer-Policy'] = 'no-referrer'
    result.headers['X-Frame-Options'] = 'DENY'
    return result


@lru_cache(maxsize=1)
def bundle():
    return load_bundle()


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    except (ValueError, OSError):
        return {}


def model_status():
    b = bundle()
    active = read_json(BASE / 'models' / 'metrics.json')
    if b.get('origin') == 'real' and active.get('mode') == 'real':
        return {'label': 'Modele entraine sur corpus publics', 'kind': 'real',
                'description': 'Resultats calcules sur corpus declares; generalisation non certifiee.'}
    return {'label': 'Modele de demonstration', 'kind': 'demo',
            'description': 'Mode demonstration: ne pas presenter les scores comme une validation scientifique.'}


@app.get('/', include_in_schema=False)
def home():
    return FileResponse(WEB / 'index.html', media_type='text/html')


@app.get('/healthz')
def health():
    return {'status': 'ok', 'app': 'PhishFusion AI', 'version': 'V5 Final HTML/CSS'}


@app.get('/webapi/iscx-benchmark')
def iscx_benchmark():
    """Separate ISCX benchmark using precomputed numeric features, not raw-URL live inference."""
    m = read_json(BASE / 'models' / 'iscx_feature_benchmark' / 'benchmark_metrics.json')
    if not m:
        return {'available': False, 'message': "Le benchmark ISCX n'a pas encore ete entraine."}
    return {'available': True, 'dataset': m.get('dataset_name'),
            'feature_count': m.get('feature_count'),
            'input_sha256': m.get('input_sha256'),
            'raw_classes': m.get('raw_classes'),
            'retained_classes': m.get('retained_classes'),
            'duplicates_removed': m.get('exact_feature_duplicates_removed'),
            'split': m.get('split'),
            'baseline': m.get('baseline_logreg'),
            'xgboost': m.get('iscx_xgboost_features'),
            'features': m.get('top_features', [])[:8],
            'source_verified': m.get('original_provider_verified', False),
            'source_documentee_par_capture': m.get('source_verified_via_browser_capture', False),
            'note': m.get('interpretation'),
            'limitations': m.get('limitations', [])}


@lru_cache(maxsize=1)
def iscx_feature_model():
    """Loads only the native XGBoost JSON format; no external pickle files."""
    from xgboost import XGBClassifier
    m = read_json(BASE / 'models' / 'iscx_feature_benchmark' / 'benchmark_metrics.json')
    f = BASE / 'models' / 'iscx_feature_benchmark' / 'iscx_xgboost_features.json'
    if not m or not f.is_file():
        raise HTTPException(503, 'Modele ISCX numerique indisponible.')
    model = XGBClassifier()
    model.load_model(str(f))
    return model, m['features']


@app.post('/webapi/iscx-predict-features')
async def iscx_predict_features(file: UploadFile = File(...)):
    """Evaluate at most 50 numeric-feature rows. Does not support raw URLs."""
    if not (file.filename or '').lower().endswith('.csv'):
        raise HTTPException(400, 'Utilisez un fichier CSV avec les 79 colonnes numeriques du corpus ISCX.')
    raw = await file.read(2_000_001)
    if len(raw) > 2_000_000:
        raise HTTPException(413, 'Fichier limite a 2 Mo.')
    _, cols = iscx_feature_model()
    try:
        decoded=raw.decode('utf-8-sig')
        reader=csv.DictReader(decoded.splitlines())
        if not reader.fieldnames or not all(c in reader.fieldnames for c in cols):
            raise HTTPException(400, 'Il manque une ou plusieurs des 79 colonnes numeriques du dataset. Ne pas envoyer des URL brutes.')
        matrix=[]
        for row in reader:
            if len(matrix)>=50:
                raise HTTPException(400, 'Maximum 50 lignes pour cet essai local.')
            values=[]
            for c in cols:
                raw_value=(row.get(c) or '').strip()
                try:
                    f=float(raw_value) if raw_value else float('nan')
                except ValueError:
                    f=float('nan')
                values.append(f if math.isfinite(f) else float('nan'))
            matrix.append(values)
    except UnicodeError as exc:
        raise HTTPException(400, 'CSV doit etre encode en UTF-8.') from exc
    except csv.Error as exc:
        raise HTTPException(400, 'CSV illisible.') from exc
    if not matrix:
        raise HTTPException(400, 'CSV vide.')
    model,_=iscx_feature_model()
    p=model.predict_proba(np.array(matrix,dtype=np.float32))[:,1]
    return {'n':len(p), 'rows':[{'row':i+1,'probability':round(float(v),5),
             'prediction':'phishing' if v>=0.5 else 'benign'} for i,v in enumerate(p)],
            'note':"Modele offline: colonnes numeriques ISCX deja calculees. Ne remplace pas le modele de URL brutes dans l'application."}


@app.get('/webapi/status')
def status():
    active = read_json(BASE / 'models' / 'metrics.json')
    observed = read_json(BASE / 'models' / 'metrics_V4_observed.json')
    provenance = read_json(BASE / 'data' / 'provenance.json') or read_json(BASE / 'data' / 'provenance_V4_observed.json')
    return {'model': model_status(), 'active_metrics': active,
            'observed_metrics': observed, 'provenance': {
                'email_source': provenance.get('email_source'),
                'url_source': provenance.get('url_source'),
                'iscx_original_used': provenance.get('ISCX_2016_original_used') is True,
                'label_scope': provenance.get('label_audit_scope'),
                'paired_count': provenance.get('paired_test_count'),
            },
            'limits': {'eml_megabytes': 2, 'csv_megabytes': 5, 'csv_rows': 250}}


def normalize_url_entry(user_value: str):
    val = (user_value or '').strip()
    if not val:
        return []
    found = extract_urls(val)
    if found:
        return found
    if ' ' not in val and '\n' not in val and len(val) <= 2048:
        return extract_urls('https://' + val)
    return []


def score_urls_only(b, urls):
    scores = b['url_xgb'].predict_proba(url_matrix(urls))[:, 1]
    top = float(max(scores))
    return {
        'verdict': 'Phishing suspect' if top >= .5 else 'Aucun phishing detecte',
        'risk_score': round(top, 5), 'text_score': None, 'baseline_score': None,
        'url_score': round(top, 5), 'distilbert_score': None,
        'urls': [{'url': defang(url), 'score': round(float(score), 5)}
                 for url, score in zip(urls, scores)],
        'signals': detect_signals('', urls),
        'advice': ["Verifiez le domaine par un canal independant.",
                   "N'ouvrez pas le lien analyse sans verification humaine.",
                   "Un score faible ne constitue pas une preuve de securite."],
        'url_count': len(urls), 'mode': 'URL uniquement',
        'data_origin': b.get('origin', 'demo'),
    }


async def calculate(text: str, url: str, eml: UploadFile | None):
    contents = (text or '').strip()
    urls = normalize_url_entry(url)
    sender = ''
    header_signals = []
    if eml is not None and eml.filename:
        if not eml.filename.lower().endswith('.eml'):
            raise HTTPException(400, 'Le fichier doit avoir une extension .eml.')
        raw = await eml.read(EML_MAX + 1)
        if len(raw) > EML_MAX:
            raise HTTPException(413, 'Taille .eml superieure a 2 Mo.')
        try:
            parsed = parse_eml(raw)
        except Exception as exc:
            raise HTTPException(400, 'Fichier .eml invalide ou illisible.') from exc
        contents = (f"Subject: {parsed['subject']}\n{parsed['text']}").strip()
        sender = parsed.get('sender', '')
        header_signals = parsed.get('header_signals', [])
        urls = parsed.get('urls', []) + urls
    if len(contents) > 60000:
        raise HTTPException(413, 'Texte trop long (maximum 60 000 caracteres).')
    urls = list(dict.fromkeys(extract_urls(contents) + urls))[:30]
    if len(contents) < 5 and not urls:
        raise HTTPException(400, 'Saisissez un texte de 5 caracteres minimum, une URL ou un .eml.')
    try:
        if len(contents) >= 5:
            result = score_message(bundle(), contents, urls, sender, extra_signals=header_signals)
        else:
            result = score_urls_only(bundle(), urls)
        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post('/webapi/analyze')
async def analyze(text: str = Form(''), url: str = Form(''), eml: UploadFile | None = File(None)):
    return await calculate(text, url, eml)


@app.post('/webapi/report')
async def report(text: str = Form(''), url: str = Form(''), eml: UploadFile | None = File(None)):
    data = await calculate(text, url, eml)
    path = Path(make_report(data))
    try:
        content = path.read_bytes()
    finally:
        path.unlink(missing_ok=True)
    return Response(content=content, media_type='application/pdf', headers={
        'Content-Disposition': 'attachment; filename="Rapport_Analyse_PhishFusion.pdf"',
    })


@app.post('/webapi/batch')
async def batch(file: UploadFile = File(...)):
    if not (file.filename or '').lower().endswith('.csv'):
        raise HTTPException(400, 'Selectionnez un fichier CSV.')
    raw = await file.read(CSV_MAX + 1)
    if len(raw) > CSV_MAX:
        raise HTTPException(413, 'CSV limite a 5 Mo.')
    try:
        df = pd.read_csv(BytesIO(raw), nrows=251, encoding='utf-8-sig', dtype=str).fillna('')
    except Exception as exc:
        raise HTTPException(400, 'CSV illisible : format UTF-8 et colonnes text,url attendus.') from exc
    if 'text' not in df.columns:
        raise HTTPException(400, 'La colonne text est obligatoire.')
    if not 1 <= len(df) <= 250:
        raise HTTPException(400, 'Le CSV doit contenir de 1 a 250 lignes.')
    output = []
    for i, row in df.iterrows():
        try:
            t = str(row['text']).strip()
            urls = list(dict.fromkeys(extract_urls(t) + normalize_url_entry(str(row.get('url', '')))))[:30]
            if len(t) >= 5:
                result = score_message(bundle(), t, urls)
            elif urls:
                result = score_urls_only(bundle(), urls)
            else:
                raise ValueError('Saisie vide')
            output.append({'row': int(i)+1, 'verdict': result['verdict'],
                           'risk_score': result['risk_score'], 'text_score': result['text_score'],
                           'url_score': result['url_score'], 'distilbert_score': result.get('distilbert_score')})
        except (ValueError, TypeError):
            output.append({'row': int(i)+1, 'verdict': 'Entree invalide',
                           'risk_score': None, 'text_score': None, 'url_score': None, 'distilbert_score': None})
    return {'count': len(output), 'rows': output,
            'note': 'Toutes les URL sont analysees passivement, sans visite reseau.'}


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=7860, log_level='info')
