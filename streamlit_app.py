"""Interface Streamlit locale PhishFusion AI — Projet EMSI 03.

Aucun fetch/resolve des URL analysées. Charge exclusivement le bundle local
fourni par l'étudiant. Une interface HTML/CSS/JS alternative reste disponible.
"""
from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

import pandas as pd
import streamlit as st
import numpy as np

from src.analysis import (
    BASE, extract_urls, load_bundle, parse_eml, score_message,
    defang, detect_signals, url_matrix,
)
from src.reporting import make_report

st.set_page_config(page_title='PhishFusion AI | EMSI',page_icon=str(BASE/'web/static/logo_phishing.png'),layout='wide',initial_sidebar_state='expanded')

# CSS local et autonome: aucune police, image, icône ou feuille externe.
st.markdown('''<style>
:root {--pf-blue:#2168a4; --pf-ink:#263747; --pf-muted:#62717e; --pf-border:#d9e1e8; --pf-bg:#f7f9fc;}
.stApp, [data-testid="stAppViewContainer"] {background:var(--pf-bg); color:var(--pf-ink);}
[data-testid="stSidebar"] {background:#fff; border-right:1px solid var(--pf-border);}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {line-height:1.5;}
.block-container {padding-top:1.55rem; max-width:1200px;}
h1 {font-size:1.75rem!important; color:#193d5d!important; font-weight:680!important;}
h2, h3 {color:#1b425e!important;}
[data-testid="stMetric"] {background:white; border:1px solid var(--pf-border); border-radius:10px; padding:16px;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:var(--pf-border); border-radius:11px; background:white;}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {background:var(--pf-blue); border:1px solid var(--pf-blue); color:white; border-radius:7px;}
.stButton button, .stFormSubmitButton button {border-radius:7px;}
[data-testid="stAlert"] {border-radius:8px;}
.pf-head{padding:18px 22px; border:1px solid var(--pf-border); border-radius:12px;background:white;margin-bottom:20px;}
.pf-head strong{font-size:22px;color:#1b425e;}
.pf-head small{display:block;color:#617180;margin-top:6px;font-size:13px;}
.pf-caption{font-size:13px;color:#657483;margin-bottom:18px;}
.pf-result{background:#f1f7fc;border-left:4px solid #367ba7;padding:14px 19px;border-radius:6px;}
.pf-bad{border-color:#b85b45;background:#fcf3f1;}
.pf-good{border-color:#367a63;background:#eff8f3;}
</style>''',unsafe_allow_html=True)

@st.cache_resource(show_spinner=False)
def get_bundle():
    return load_bundle()  # trusted application artifact only

@st.cache_resource(show_spinner=False)
def get_iscx():
    from xgboost import XGBClassifier
    metadata=json.loads((BASE/'models/iscx_feature_benchmark/benchmark_metrics.json').read_text(encoding='utf8'))
    model=XGBClassifier()
    model.load_model(str(BASE/'models/iscx_feature_benchmark/iscx_xgboost_features.json'))
    return model,metadata


def read_json(p:Path):
    try:return json.loads(p.read_text(encoding='utf8'))
    except (OSError,ValueError):return {}


def normalized_urls(value:str):
    value=(value or '').strip()
    if not value:return []
    matches=extract_urls(value)
    if matches:return matches
    if len(value)<=2048 and not any(c.isspace() for c in value):
        return extract_urls('https://'+value)
    return []


def analyze(text:str='', url:str='', eml:bytes|None=None)->dict:
    b=get_bundle(); urls=normalized_urls(url); sender='';head=[]
    if eml is not None:
        if len(eml)>2_000_000:raise ValueError('.eml : taille maximale 2 Mo')
        parsed=parse_eml(eml)
        text=(f"Subject: {parsed['subject']}\n{parsed['text']}").strip()
        sender=parsed.get('sender','')
        head=parsed.get('header_signals',[])
        urls+=parsed['urls']
    text=(text or '').strip()
    if len(text)>60_000:raise ValueError('Texte trop long : 60 000 caractères maximum')
    urls=list(dict.fromkeys(extract_urls(text)+urls))[:30]
    if len(text)>=5:return score_message(b,text,urls,sender,extra_signals=head)
    if urls:
        p=b['url_xgb'].predict_proba(url_matrix(urls))[:,1]
        score=float(max(p))
        return {
            'verdict':'Phishing suspect' if score>=.5 else 'Aucun phishing détecté',
            'risk_score':round(score,5),'text_score':None,'baseline_score':None,'url_score':round(score,5),
            'urls':[{'url':defang(u),'score':float(v)} for u,v in zip(urls,p)],
            'signals':detect_signals('',urls),'advice':['Ne pas ouvrir le lien sans vérification indépendante.',
            'Score indicatif : un score bas ne certifie pas la sécurité.'],
            'url_count':len(urls),'mode':'URL uniquement','data_origin':b.get('origin','demo')}
    raise ValueError('Entrez un message (au moins 5 caractères), une URL, ou un .eml.')


def status_block():
    m=read_json(BASE/'models/metrics.json')
    real=get_bundle().get('origin')=='real' and m.get('mode')=='real'
    st.caption('Modèle actif : '+('Corpus publics — entraînement antérieur vérifié' if real else 'Démonstration — non validé'))
    st.caption('Analyse passive : aucune visite des URL, aucune requête réseau sur les adresses analysées.')


with st.sidebar:
    st.image(str(BASE/'web/static/logo_phishing.png'),width=66)
    st.markdown('### PhishFusion AI')
    st.caption('Projet 03 · EMSI · 5CIRA-G1')
    section=st.radio('Navigation',['Analyse e-mail / URL','Analyse CSV','Comparaison des modèles','Benchmark ISCX','Méthodologie'],label_visibility='collapsed')
    st.divider()
    st.caption('Ahmed FATIH · Yahya NORRI')
    st.caption('Encadrant : Moumen Idrissi')

st.markdown('<div class="pf-head"><strong>PhishFusion AI</strong><small>Détection hybride du phishing · Intelligence artificielle pour la cybersécurité</small></div>',unsafe_allow_html=True)
status_block()

if section=='Analyse e-mail / URL':
    st.title('Analyse d’un message')
    st.markdown('<div class="pf-caption">Saisissez un texte ou une URL, ou importez un email fictif au format .eml.</div>',unsafe_allow_html=True)
    a,b=st.columns([1.15,1],gap='large')
    with a:
        with st.form('analyse_form',clear_on_submit=False):
            text=st.text_area('Sujet et contenu du message',height=220,placeholder='Bonjour, votre compte doit être vérifié…')
            url=st.text_input('URL à analyser (facultatif)',placeholder='https://exemple.test/login')
            uploaded=st.file_uploader('Importer un fichier .eml (max. 2 Mo)',type=['eml'])
            submitted=st.form_submit_button('Lancer l’analyse',type='primary',use_container_width=True)
        if submitted:
            try:st.session_state['pf_result']=analyze(text,url,uploaded.getvalue() if uploaded is not None else None)
            except Exception as e:st.error(f'Entrée non exploitable : {e}')
    with b:
        st.subheader('Résultat de l’analyse')
        result=st.session_state.get('pf_result')
        if result is None:
            st.info('Lancez une analyse pour afficher le verdict, les signaux et les recommandations.')
        else:
            bad='suspect' in result['verdict'].lower()
            st.markdown(f'<div class="pf-result {"pf-bad" if bad else "pf-good"}"><strong>{result["verdict"]}</strong><p>Score de risque indicatif : {result["risk_score"]*100:.1f} %</p></div>',unsafe_allow_html=True)
            st.write('**Comparaison des scores**')
            labels=[('Baseline TF-IDF',result['baseline_score']),('Texte LSA',result['text_score']),('URL XGBoost',result['url_score']),('Fusion',result['risk_score'])]
            if result.get('distilbert_score') is not None:
                labels.append(('DistilBERT',result['distilbert_score']))
            st.dataframe(pd.DataFrame([{'Méthode':n,'Score (%)':round(v*100,2)} for n,v in labels if v is not None]),hide_index=True,use_container_width=True)
            if result.get('distilbert_score') is None:
                st.caption('DistilBERT non chargé : ajoutez le modèle entraîné dans models/distilbert_model et installez requirements_transformers.txt pour activer son score.')
            st.write('**Signaux détectés**')
            if result['signals']:
                for s in result['signals']:st.write('– '+s)
            else:st.write('Aucun signal lexical fort détecté.')
            st.write('**Conseils de vérification**')
            for s in result['advice']:st.write('– '+s)
            if result['urls']:
                st.write('**URL identifiées (neutralisées)**')
                st.dataframe(pd.DataFrame(result['urls']),hide_index=True,use_container_width=True)
            try:
                pdf=Path(make_report(result)); content=pdf.read_bytes();pdf.unlink(missing_ok=True)
                st.download_button('Exporter le rapport PDF',content,file_name='Rapport_Analyse_PhishFusion.pdf',mime='application/pdf',use_container_width=True)
            except Exception as e:st.warning('PDF non généré : '+str(e))
            st.caption('Les scores ne sont pas calibrés; absence de détection ne signifie pas absence de risque.')

elif section=='Analyse CSV':
    st.title('Analyse d’un lot CSV')
    st.write('CSV UTF-8 avec colonne `text` et éventuellement colonne `url`, maximum 250 lignes et 5 Mo.')
    up=st.file_uploader('Charger un CSV',type=['csv'])
    if st.button('Analyser le fichier',type='primary'):
        if not up:st.warning('Choisissez un fichier CSV.')
        elif up.size>5_000_000:st.error('Fichier trop volumineux.')
        else:
            try:
                data=pd.read_csv(BytesIO(up.getvalue()),encoding='utf-8-sig',nrows=251,dtype=str).fillna('')
                if 'text' not in data:raise ValueError('Colonne text manquante.')
                if not 1<=len(data)<=250:raise ValueError('Le CSV doit contenir entre 1 et 250 lignes.')
                out=[]
                for i,row in data.iterrows():
                    try:
                        r=analyze(str(row['text']),str(row.get('url','')))
                        out.append({'Ligne':int(i)+1,'Verdict':r['verdict'],'Risque (%)':round(r['risk_score']*100,2)})
                    except ValueError:
                        out.append({'Ligne':int(i)+1,'Verdict':'Entrée invalide','Risque (%)':None})
                st.session_state['pf_batch']=pd.DataFrame(out)
            except Exception as e:st.error('CSV invalide : '+str(e))
    if 'pf_batch' in st.session_state:
        st.dataframe(st.session_state['pf_batch'],use_container_width=True,hide_index=True)
        st.download_button('Exporter les résultats CSV',st.session_state['pf_batch'].to_csv(index=False).encode('utf8'),file_name='analyse_phishfusion.csv',mime='text/csv')

elif section=='Comparaison des modèles':
    st.title('Résultats et comparaison')
    m=read_json(BASE/'models/metrics.json')
    st.caption('Mesures importées du protocole V4. Les tests texte et URL sont sur des populations différentes.')
    labels=[('TF-IDF + LR','text_baseline'),('Embeddings LSA + LR','text_embeddings_lsa'),('URL XGBoost','url_xgboost')]
    rows=[]
    for name,key in labels:
        v=m.get(key,{})
        if v:rows.append({'Modèle':name,'N test':v.get('n_test'), 'Accuracy (%)':round(v.get('accuracy',0)*100,2),'Macro-F1 (%)':round(v.get('macro_f1',0)*100,2),'Recall phishing (%)':round(v.get('recall_phishing',0)*100,2),'FPR (%)':round(v.get('fpr',0)*100,2),'PR-AUC (%)':round(v.get('pr_auc',0)*100,2)})
    if rows:
        st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
        st.bar_chart(pd.DataFrame(rows).set_index('Modèle')[['Accuracy (%)','Macro-F1 (%)']],horizontal=True)
    st.subheader('Étude d’ablation : texte seul / URL seule / fusion')
    abl=[]
    for key,label in [('text_only','Texte seul'),('url_only','URL seule'),('fusion','Fusion')]:
        v=m.get('fusion',{}).get(key,{})
        if v:abl.append({'Méthode':label,'N test':v.get('n_test'),'Macro-F1 (%)':round(v.get('macro_f1',0)*100,2),'Recall phishing (%)':round(v.get('recall_phishing',0)*100,2),'FPR (%)':round(v.get('fpr',0)*100,2)})
    if abl:st.dataframe(pd.DataFrame(abl),hide_index=True,use_container_width=True)
    st.info('Dans cette cohorte, la fusion ne démontre pas de gain Macro-F1 par rapport au texte seul. Ceci doit rester indiqué dans le rapport.')
    cv=read_json(BASE/'models/fusion_cv_metrics.json')
    if cv:
        st.subheader('Validation croisée de la fusion')
        cv_rows=[]
        for key,label in [('text_only','Texte seul'),('url_only','URL seule'),('fusion','Fusion')]:
            values=cv.get('metrics_mean_std',{}).get(key,{})
            f1=values.get('macro_f1',{})
            acc=values.get('accuracy',{})
            rec=values.get('recall_phishing',{})
            if f1:
                cv_rows.append({'Méthode':label,'Macro-F1 moyenne (%)':round(f1.get('mean',0)*100,2),'Écart-type F1 (%)':round(f1.get('std',0)*100,2),'Accuracy moyenne (%)':round(acc.get('mean',0)*100,2),'Recall moyen (%)':round(rec.get('mean',0)*100,2)})
        if cv_rows:
            st.dataframe(pd.DataFrame(cv_rows),hide_index=True,use_container_width=True)
        st.caption('Validation répétée stratifiée 4 plis × 10 répétitions sur 128 couples. Résultat exploratoire : labels URL non indépendants et recouvrement de domaines documenté.')
    transformer=read_json(BASE/'models/distilbert_metrics.json')
    if transformer:
        st.subheader('DistilBERT fine-tuné — test indépendant')
        st.write(f"Meilleure époque : {transformer.get('best_epoch','—')} · Train : {transformer.get('n_train','—')} · Validation : {transformer.get('n_validation','—')} · Test : {transformer.get('n_test','—')}")
        st.dataframe(pd.DataFrame([{'Accuracy (%)':round(transformer.get('accuracy',0)*100,2),'Macro-F1 (%)':round(transformer.get('macro_f1',0)*100,2),'Recall phishing (%)':round(transformer.get('recall_phishing',0)*100,2),'FPR (%)':round(transformer.get('fpr',0)*100,2),'PR-AUC (%)':round(transformer.get('pr_auc',0)*100,2)}]),hide_index=True,use_container_width=True)
        if not (BASE/'models/distilbert_model'/'config.json').exists():
            st.warning('Métriques DistilBERT présentes, mais poids du modèle absents : le score en analyse ne sera pas affiché.')
    else:
        st.caption('DistilBERT : notebook Colab livré pour entraîner le modèle; aucune métrique ne sera affichée avant un entraînement réel.')

elif section=='Benchmark ISCX':
    st.title('Benchmark ISCX-URL2016')
    st.caption('Modèle XGBoost sur les 79 features numériques fournies par CIC/UNB. Ne remplace pas le modèle lexical d’une URL brute.')
    try:
        model,m=get_iscx()
        baseline=m.get('baseline_logreg',{})
        xgb=m.get('iscx_xgboost_features',{})
        def metric_value(d,k):return f'{d[k]*100:.2f} %' if k in d else '—'
        c1,c2=st.columns(2)
        with c1:st.metric('Accuracy XGBoost',metric_value(xgb,'accuracy'))
        with c2:st.metric('Macro-F1 XGBoost',metric_value(xgb,'macro_f1'))
        st.write('Le modèle utilise uniquement les caractéristiques numériques déjà extraites dans les CSV originaux.')
        example=BASE/'models/iscx_feature_benchmark/examples_test_features.csv'
        if example.exists():st.download_button('Télécharger le CSV de test',example.read_bytes(),file_name=example.name,mime='text/csv')
        f=st.file_uploader('CSV des 79 caractéristiques (max 50 lignes, 2 Mo)',type=['csv'])
        if st.button('Tester les caractéristiques',type='primary'):
            if f is None:st.warning('Sélectionnez un CSV.')
            elif f.size>2_000_000:st.error('Fichier trop volumineux.')
            else:
                cols=m['features']
                try:
                    data=pd.read_csv(BytesIO(f.getvalue()),nrows=51,encoding='utf-8-sig')
                    if not 1<=len(data)<=50:raise ValueError('Maximum 50 lignes.')
                    if not all(c in data for c in cols):raise ValueError('Colonnes manquantes : fichier ISCX non conforme.')
                    mat=data[cols].apply(pd.to_numeric,errors='coerce').to_numpy(dtype=np.float32)
                    scores=model.predict_proba(mat)[:,1]
                    st.dataframe(pd.DataFrame({'Ligne':np.arange(1,len(scores)+1),'Classe estimée':['phishing' if x>=.5 else 'benign' for x in scores],'Score phishing (%)':np.round(scores*100,2)}),hide_index=True,use_container_width=True)
                except Exception as e:st.error('Impossible d’évaluer : '+str(e))
    except Exception as e:st.error('Benchmark ISCX indisponible : '+str(e))

else:
    st.title('Méthodologie et projet')
    st.markdown('''**Étudiants :** Ahmed FATIH · Yahya NORRI  
**Encadrant :** Moumen Idrissi  
**Classe :** 5CIRA-G1 · EMSI

**Chaîne de traitement :** Parsing `.eml` → extraction passive des URL → TF-IDF/LR + embeddings LSA/LR → XGBoost URL → fusion → score, indices et rapport. DistilBERT peut être activé comme modèle texte complémentaire après fine-tuning.

**Technologies :** Python, scikit-learn, XGBoost, BeautifulSoup, tldextract (groupement de domaines), FastAPI, Streamlit et HTML/CSS/JavaScript.

**Modèles NLP :** LSA + Logistic Regression est le modèle texte principal déjà évalué. Le notebook livré permet d'entraîner DistilBERT sur le corpus e-mail et de comparer ses métriques sur un test séparé. DistilBERT n'est pas utilisé dans le score fusionné tant que ses performances ne sont pas vérifiées.

**Prudence :** ISCX original fourni sous forme de 79 caractéristiques numériques. L’absence d’URL brute empêche un split par domaines de ce seul benchmark; un autre corpus d’URL brutes a fait l’objet d’une validation séparée. Spam ≠ phishing, et URLhaus malware ≠ phishing.

**Sécurité :** aucune URL analysée n’est visitée ; aucun contenu soumis n’est envoyé à une API externe.
''')
    st.caption('Les détails expérimentaux, sources et limitations figurent dans docs/Rapport_PhishFusion_AI_EMSI_FINAL.pdf.')
