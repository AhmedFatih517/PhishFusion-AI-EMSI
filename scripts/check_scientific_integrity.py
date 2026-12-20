"""Recompute confusion-matrix-derived metrics and flag methodological blockers.
Does not claim PR-AUC recalculation without prediction scores.
"""
import json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
M=BASE/'models'/'metrics_V4_observed.json'
P=BASE/'data'/'provenance_V4_observed.json'

def round_ok(actual,expected,tol=0.00013):
    return abs(float(actual)-float(expected))<=tol

def audit(m,p):
    checks=[]
    for key in ['text_baseline','text_embeddings_lsa','url_xgboost']:
        row=m[key];tn,fp=row['confusion_matrix'][0];fn,tp=row['confusion_matrix'][1]
        n=tn+fp+fn+tp
        accuracy=(tn+tp)/n
        recall=tp/(fn+tp)
        fpr=fp/(fp+tn)
        precision=tp/(tp+fp)
        for metric,calc in [('accuracy',accuracy),('recall_phishing',recall),('fpr',fpr),('precision_phishing',precision)]:
            if not round_ok(row[metric],calc):
                checks.append(f'INCOHERENCE {key}/{metric}: valeur attendue {calc:.6f}, fichier {row[metric]}')
        if row['n_test']!=n:checks.append(f'INCOHERENCE n_test {key}')
    caution=[]
    if p.get('ISCX_2016_original_used') is not True:caution.append('Le modèle URL brut de V4 utilise Kaggle, pas les 79 features ISCX ; benchmark ISCX séparé.')
    if 'not manually audited' in p.get('label_audit_scope',''):caution.append('Labels individuels du corpus brut V4 non vérifiés sémantiquement.')
    if int(p.get('paired_test_count',0))<200:caution.append('Échantillon apparié limité (128 couples).')
    fusion=m.get('fusion') or {}
    if fusion:
        if fusion.get('overlap_url_domain_groups',0)>0:caution.append('Groupes domaines appariés recouvrent ceux du corpus URL.')
        if fusion['fusion']['macro_f1']<=fusion['text_only']['macro_f1']:
            caution.append('Aucun gain de Macro-F1 de la fusion sur texte seul.')
    audit_file=BASE/'docs'/'AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json'
    supplementary=(json.loads(audit_file.read_text(encoding='utf-8')).get('iscx') if audit_file.exists() else {})
    return {'matrices_and_metrics_consistent':not checks,'checks_failed':checks,
            'iscx_label_coherence_verified':supplementary.get('source_taxonomy_consistency'),
            'iscx_conflicting_duplicate_feature_vectors':supplementary.get('feature_vectors_with_conflicting_labels'),
            'iscx_domain_split_possible':False,
            'methodological_limits':caution,
            'note':'PR-AUC déclarée ; requiert scores de prédiction par exemple pour vérification indépendante.'}

if __name__=='__main__':
    out=audit(json.loads(M.read_text(encoding='utf-8')),json.loads(P.read_text(encoding='utf-8')))
    dest=BASE/'docs'/'CONTROLE_SCIENTIFIQUE.json'
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
