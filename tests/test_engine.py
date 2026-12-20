from pathlib import Path
import pytest
import pandas as pd
from src.analysis import parse_eml,extract_urls,url_features,score_message,load_bundle,defang
from src.datasets import normalized_label,read_labeled
from src.metrics import measure
from api import app
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]

def test_eml_parsing_html_and_plain():
    r=parse_eml((ROOT/'examples/exemple_phishing.eml').read_bytes())
    assert 'URGENT' in r['subject']
    assert r['urls'] and '198.51.100.12' in r['urls'][0]
    assert 'bank' in r['text']

def test_eml_legitimate():
    r=parse_eml((ROOT/'examples/exemple_legitime.eml').read_bytes())
    assert 'Réunion' in r['subject']
    assert r['urls']==[]

def test_extract_html_href_and_deduplicate():
    u=extract_urls('https://example.com/x https://example.com/x', '<a href="https://safe.example.org/">Link</a>')
    assert u==['https://example.com/x','https://safe.example.org/']

def test_url_lexical_not_network():
    f=url_features('http://192.0.2.10/login/verify?password=1')
    assert f['ip_hostname']==1 and f['https']==0 and f['text_tokens']>=2

def test_invalid_port_safe():
    assert url_features('http://example.com:BAD/path')['port']==1

def test_spam_not_phishing():
    assert normalized_label('spam') is None
    assert normalized_label('phishing')==1
    assert normalized_label('benign')==0
    assert normalized_label('malware') is None

def test_single_score_and_fusion():
    b=load_bundle()
    r=score_message(b,'Urgent! Verify your account password now at http://192.0.2.10/login/verify')
    assert r['url_count']==1 and r['url_score'] is not None
    assert abs(r['risk_score'] - (.65*r['text_score']+.35*r['url_score'])) < .00002
    assert r['signals']

def test_text_only_no_false_url_score():
    b=load_bundle()
    r=score_message(b,'Bonjour, réunion de projet demain matin.')
    assert r['url_count']==0 and r['url_score'] is None and r['mode']=='texte uniquement'

def test_defang():
    assert 'hxxps[:]//' in defang('https://example.com')
    assert '[.]' in defang('https://example.com')

def test_confusion_and_metrics():
    m=measure([0,0,1,1],[.1,.8,.7,.9])
    assert m['fpr']==.5 and m['recall_phishing']==1.0

def test_api_local():
    c=TestClient(app)
    assert c.get('/health').json()['status']=='ok'
    r=c.post('/analyze',json={'text':'Suspicious email, verify password immediately at http://198.51.100.10/login/verify'})
    assert r.status_code==200 and r.json()['url_count']==1

def test_limit_eml():
    with pytest.raises(ValueError):parse_eml(b'a'*2_000_001)

def test_distilbert_is_available_when_weights_exist():
    from src.analysis import predict_distilbert_score
    from pathlib import Path

    model_dir = Path("models/distilbert_model")
    if not (model_dir / "config.json").exists():
        import pytest
        pytest.skip("DistilBERT weights are not installed")

    score = predict_distilbert_score(
        'A normal email body with enough characters.'
    )
    assert score is not None
    assert 0.0 <= score <= 1.0


def test_fusion_uses_bundle_weights():
    b=load_bundle()
    b['weights']={'text':0.2,'url':0.8}
    text='Urgent! Verify your account password now at http://192.0.2.10/login/verify'
    r=score_message(b,text)
    expected=0.2*r['text_score']+0.8*r['url_score']
    assert abs(r['risk_score']-expected)<0.00002
