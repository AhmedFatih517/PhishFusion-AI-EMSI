import importlib.util
import csv, json
from pathlib import Path
import pytest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('iscx',ROOT/'scripts'/'prepare_iscx2016.py')
iscx=importlib.util.module_from_spec(spec);spec.loader.exec_module(iscx)

def test_combined_import_keeps_only_two_classes(tmp_path):
    src=tmp_path/'ISCX-URL2016.csv';out=tmp_path/'prepared.csv';meta=tmp_path/'meta.json'
    rows=[['URL','Type']]
    rows += [[f'https://safe{i}.example/','benign'] for i in range(12)]
    rows += [[f'http://fraud{i}.example/verify','phishing'] for i in range(12)]
    rows += [['http://other.example/m','malware'],['http://spam.example/x','spam']]
    with src.open('w',newline='',encoding='utf-8') as fh:csv.writer(fh).writerows(rows)
    info=iscx.prepare([(src,None)],out,meta)
    assert info['counts']=={'benign':12,'phishing':12}
    assert info['official_original_confirmed'] is False
    assert info['excluded']['other_class_malware']==1
    assert sum(1 for _ in csv.DictReader(out.open()))==24

def test_separate_import_rejects_label_conflict(tmp_path):
    a=tmp_path/'a.csv'; b=tmp_path/'b.csv'
    with a.open('w') as f:f.write('url\n'+''.join(f'https://good{i}.example/\n' for i in range(12))+'https://both.example/link\n')
    with b.open('w') as f:f.write('url\n'+''.join(f'https://bad{i}.example/\n' for i in range(12))+'https://both.example/link\n')
    x=iscx.prepare([(a,'benign'),(b,'phishing')],tmp_path/'out.csv',tmp_path/'proof.json')
    assert x['excluded']['contradictions_excluded']==1
    assert x['counts']=={'benign':12,'phishing':12}

def test_numeric_feature_csv_rejected(tmp_path):
    p=tmp_path/'features.csv';p.write_text('URL_Type_obf_Type,length,special\nphishing,54,4\n')
    with pytest.raises(ValueError,match='URL'):
        iscx.prepare([(p,None)],tmp_path/'o.csv',tmp_path/'m.json')

def test_training_provenance_guard(tmp_path):
    spec2=importlib.util.spec_from_file_location('guard',ROOT/'scripts'/'verify_iscx_training.py')
    guard=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(guard)
    d=tmp_path/'data';d.mkdir()
    (d/'emails_reels.csv').write_text('text,label\nhello,0\n')
    (d/'urls_iscx2016.csv').write_text('url,label\nhttps://example.com,benign\n')
    (d/'iscx_import_provenance.json').write_text(json.dumps({'output_sha256':guard.sha(d/'urls_iscx2016.csv')}))
    (d/'provenance.json').write_text(json.dumps({'ISCX_2016_original_used':False}))
    with pytest.raises(ValueError,match='confirme pas ISCX'):
        guard.verify(tmp_path)
