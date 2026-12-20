"""Checks that ISCX feature benchmark remains separate and auditable."""
import json
from pathlib import Path
from fastapi.testclient import TestClient
from server import app
ROOT=Path(__file__).resolve().parents[1]

def test_iscx_metrics_are_present():
    resp=TestClient(app).get('/webapi/iscx-benchmark')
    assert resp.status_code==200
    data=resp.json()
    assert data['available'] is True and data['feature_count']==79
    assert data['source_verified'] is False
    assert data['xgboost']['n_test']>=500

def test_iscx_predictions_on_num_features():
    f=ROOT/'models/iscx_feature_benchmark/examples_test_features.csv'
    with f.open('rb') as stream:
        r=TestClient(app).post('/webapi/iscx-predict-features',files={'file':('sample.csv',stream,'text/csv')})
    assert r.status_code==200
    assert r.json()['n']==16
    assert all(row['prediction'] in ('phishing','benign') for row in r.json()['rows'])

def test_reject_raw_url_csv():
    raw=b'url,label\nhttps://example.com,benign\n'
    r=TestClient(app).post('/webapi/iscx-predict-features',files={'file':('raw.csv',raw,'text/csv')})
    assert r.status_code==400

def test_source_classes_not_merged():
    meta=json.loads((ROOT/'models/iscx_feature_benchmark/benchmark_metrics.json').read_text())
    assert meta['raw_classes']['spam']>0
    assert meta['raw_classes']['malware']>0
    assert sum(meta['retained_classes'].values())<meta['total_input_rows']
