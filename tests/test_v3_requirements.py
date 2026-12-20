import base64
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from api import app
from src.quality import canonical_text,domain_group,holdout
from src.datasets import normalized_label,read_labeled
from src.analysis import parse_eml,extract_urls,url_features,load_bundle,score_message
from src.reporting import make_report

ROOT=Path(__file__).resolve().parents[1]

def test_v3_domain_group():
    assert domain_group('https://a.shop.example.com/login')==domain_group('http://b.shop.example.com/verify')

def test_v3_url_holdout_disjoint_domains():
    urls=['https://d'+str(i)+'.org/a' for i in range(20)]+['https://p'+str(i)+'.com/login' for i in range(20)]
    labels=[0]*20+[1]*20
    tr,te,note=holdout(urls,labels,'url')
    if 'Domain-group' in note:
        assert {domain_group(urls[i]) for i in tr}.isdisjoint({domain_group(urls[i]) for i in te})

def test_v3_html_visible_link_mismatch():
    sample=(b'From: Security <security@example.com>\nReply-To: help@elsewhere.com\n'
            b'Subject: Account\nMIME-Version: 1.0\nContent-Type: text/html; charset=utf-8\n\n'
            b'<p>Check <a href="https://other.example.net/signin">https://example.com</a></p>')
    parsed=parse_eml(sample)
    assert any('Reply-To' in s for s in parsed['header_signals'])
    assert any('adresse affichée' in s for s in parsed['header_signals'])
    assert any('other.example.net' in u for u in parsed['urls'])

def test_v3_api_eml_base64():
    f=(ROOT/'examples'/'exemple_phishing.eml').read_bytes()
    c=TestClient(app)
    resp=c.post('/analyze-eml',json={'raw_base64':base64.b64encode(f).decode()})
    assert resp.status_code==200,resp.text
    assert resp.json()['url_count']>=1
    assert resp.json()['data_origin'] in ('demo','real')

def test_v3_api_invalid_eml():
    c=TestClient(app)
    r=c.post('/analyze-eml',json={'raw_base64':'!!!!!!!!!'})
    assert r.status_code==422

def test_v3_phishing_not_spam():
    assert normalized_label('spam') is None and normalized_label('phishing email')==1

def test_v3_no_private_content_in_report():
    b=load_bundle()
    secret='FICTIVE_PRIVATE_TOKEN_789_DO_NOT_EMBED'
    r=score_message(b,secret+' verify login now at http://192.0.2.5/login')
    pdf=Path(make_report(r))
    assert pdf.exists() and pdf.stat().st_size>1000
    assert secret.encode() not in pdf.read_bytes()

def test_v3_short_text_rejected():
    with pytest.raises(ValueError):score_message(load_bundle(),'x')
