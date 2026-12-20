import json
from pathlib import Path
import pytest
from server import model_status, read_json
from scripts.check_scientific_integrity import audit, BASE
from scripts.import_v4_model import check


def test_plain_html_css_without_gradio():
    page=(BASE/'web/index.html').read_text(encoding='utf-8')
    css=(BASE/'web/static/style.css').read_text(encoding='utf-8')
    app=(BASE/'app.py').read_text(encoding='utf-8')
    assert '<html lang="fr">' in page and 'PhishFusion AI' in page
    assert ':root' in css and '.analysis-grid' in css
    assert 'gradio' not in app.lower()
    assert 'gradio' not in page.lower()
    assert 'src="http' not in page and 'href="https' not in page


def test_distinguishes_demo_model_from_real():
    status=model_status()
    assert status['kind'] in ('demo','real')
    assert status['label']


def test_real_metrics_have_explicit_limits():
    metrics=read_json(BASE/'models/metrics_V4_observed.json')
    provenance=read_json(BASE/'data/provenance_V4_observed.json')
    evaluation=audit(metrics, provenance)
    assert evaluation['matrices_and_metrics_consistent']
    assert any('ISCX' in x for x in evaluation['methodological_limits'])
    assert any('fusion' in x for x in evaluation['methodological_limits'])


def test_importer_respects_bundle_status():
    status=model_status()
    if status['kind']=='demo':
        with pytest.raises(ValueError):
            check(BASE)
    else:
        assert check(BASE)[0].name=='bundle.joblib'
