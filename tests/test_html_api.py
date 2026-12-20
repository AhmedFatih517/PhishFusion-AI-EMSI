from pathlib import Path
from fastapi.testclient import TestClient
from server import app

ROOT=Path(__file__).resolve().parents[1]
c=TestClient(app)


def test_home_is_plain_html():
    r=c.get('/')
    assert r.status_code==200
    assert 'text/html' in r.headers['content-type']
    assert 'Vérifier un e-mail ou une URL' in r.text
    assert 'gradio' not in r.text.lower()


def test_static_css_and_js():
    for path in ('/static/style.css','/static/app.js'):
        r=c.get(path)
        assert r.status_code==200
        assert len(r.content)>1000


def test_real_status_not_misrepresented():
    r=c.get('/webapi/status')
    assert r.status_code==200
    p=r.json()
    assert p['model']['kind'] in {'demo','real'}
    assert p['provenance']['iscx_original_used'] is False
    assert p['observed_metrics']['mode']=='real'


def test_analyze_text_and_url():
    r=c.post('/webapi/analyze', data={'text':'Urgent, verify your bank account password now.',
                                       'url':'http://192.0.2.15/login/verify'})
    assert r.status_code==200, r.text
    data=r.json()
    assert data['url_count']==1 and data['url_score'] is not None
    assert all('http://' not in u['url'] for u in data['urls'])


def test_only_url_scores():
    r=c.post('/webapi/analyze', data={'text':'', 'url':'https://example.org/verify'})
    assert r.status_code==200, r.text
    assert r.json()['mode']=='URL uniquement'
    assert r.json()['text_score'] is None


def test_eml_analyze():
    raw=(ROOT/'examples/exemple_phishing.eml').read_bytes()
    r=c.post('/webapi/analyze', data={'text':''}, files={'eml':('example.eml',raw,'message/rfc822')})
    assert r.status_code==200, r.text
    assert r.json()['url_count']>=1


def test_report_pdf_from_text_and_from_url():
    for data in ({'text':'Urgent: verify your account right now'},
                 {'url':'http://example.org/login/verify'}):
        r=c.post('/webapi/report', data=data)
        assert r.status_code==200, r.text[:400]
        assert r.headers['content-type']=='application/pdf'
        assert r.content.startswith(b'%PDF')
        assert len(r.content)>2000


def test_invalid_eml_and_csv_sizes():
    r=c.post('/webapi/analyze', files={'eml':('x.eml',b'x'*2_000_001,'message/rfc822')})
    assert r.status_code==413
    r=c.post('/webapi/batch', files={'file':('b.csv',b'x'*5_000_001,'text/csv')})
    assert r.status_code==413


def test_csv_batch():
    r=c.post('/webapi/batch', files={'file':('test.csv',b'text,url\n"Bonjour notre reunion demain",\n"Urgent verify your password",http://192.0.2.10/login\n','text/csv')})
    assert r.status_code==200,r.text
    assert r.json()['count']==2


def test_no_external_browser_origin():
    r=c.post('/webapi/analyze', data={'text':'Urgent account login'}, headers={'Origin':'https://untrusted.example'})
    assert r.status_code==403
