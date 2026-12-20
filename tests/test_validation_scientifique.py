from pathlib import Path
import importlib.util
import csv
import json

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('verif',ROOT/'scripts/valider_labels_et_domaines.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

def test_iscx_complete_labels_and_exact_duplicates():
    d=mod.report_iscx(ROOT/'data/raw/iscx2016/All.csv',ROOT/'data/raw/iscx2016/Phishing.csv')
    assert d['source_taxonomy_consistency']
    assert d['phishing_csv_rows_missing_in_all']==0
    assert d['feature_vectors_with_conflicting_labels']==0
    assert d['features_numeric_count']==79
    assert d['raw_url_present'] is False

def test_domains_distinct_logic_without_network():
    assert mod.group_for_url('https://a.example.test/account')==mod.group_for_url('https://b.example.test/login')
    assert mod.group_for_url('https://a.example.test/account')!=mod.group_for_url('https://x.other.test/login')
