from pathlib import Path
import hashlib, json
from fastapi.testclient import TestClient
from server import app
ROOT=Path(__file__).resolve().parents[1]

def test_source_evidence_matches_local_csvs():
    p=ROOT/'docs/preuves/PROVENANCE_ISCX_2026-11-17.json'
    meta=json.loads(p.read_text(encoding='utf-8'))
    assert (ROOT/meta['user_capture']).is_file()
    for name, digest in meta['sha256_local_files'].items():
        assert hashlib.sha256((ROOT/'data/raw/iscx2016'/name).read_bytes()).hexdigest() == digest

def test_source_documented_not_cryptographically_certified():
    client=TestClient(app)
    r=client.get('/webapi/iscx-benchmark')
    assert r.status_code==200
    assert r.json()['source_documentee_par_capture'] is True
    assert r.json()['source_verified'] is False

def test_submission_documents_and_active_ui():
    assert (ROOT/'docs/Rapport_PhishFusion_AI_EMSI_FINAL.pdf').is_file()
    assert (ROOT/'docs/Presentation_PhishFusion_AI_EMSI_FINAL.pptx').is_file()
    text=(ROOT/'web/index.html').read_text(encoding='utf-8')
    assert 'Vérifier un e-mail ou une URL' in text
    assert 'Analyse de sécurité' not in text # only CSS uppercase prose
    assert 'Gradio' not in text
