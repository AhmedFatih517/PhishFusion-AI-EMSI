"""Create the final 12-page academic report and 11-slide defence deck.
Metrics and provenance are imported from the user's measured run, not invented.
"""
from pathlib import Path
import json,math
from xml.sax.saxutils import escape

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE=Path(__file__).resolve().parents[1]
DOCS=BASE/'docs'; DOCS.mkdir(exist_ok=True)
metric=json.loads((BASE/'models/metrics_V4_observed.json').read_text(encoding='utf-8'))
provenance=json.loads((BASE/'data/provenance_V4_observed.json').read_text(encoding='utf-8'))
iscx=json.loads((BASE/'models/iscx_feature_benchmark/benchmark_metrics.json').read_text(encoding='utf-8'))
PDF=DOCS/'Rapport_PhishFusion_AI_EMSI_FINAL.pdf'
PPTX=DOCS/'Presentation_PhishFusion_AI_EMSI_FINAL.pptx'
SCREEN=BASE/'docs'/'Interface_V5_HTML_CSS.png'
SCREEN_SLIDE=BASE/'docs'/'Interface_V5_Slide.png'
NAVY='#17375c'; BLUE='#255c8a'; GRAY='#5c6b7c'; BG='#f4f7fa'; LIGHT='#dbe3ed'; DARK='#273747'; RED='#a34847'; GREEN='#3f8067'
fonts=[('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','PFRegular'),('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','PFBold')]
for path,name in fonts:
    if Path(path).exists():pdfmetrics.registerFont(TTFont(name,path))
REG='PFRegular' if 'PFRegular' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
BOLD='PFBold' if 'PFBold' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold'
W,H=A4; M=47
styles={
 'p':ParagraphStyle('p',fontName=REG,fontSize=9.5,leading=15.8,textColor=HexColor(DARK),spaceAfter=7,wordWrap='CJK'),
 'small':ParagraphStyle('small',fontName=REG,fontSize=8.2,leading=13,textColor=HexColor(GRAY),spaceAfter=4,wordWrap='CJK'),
 'bullet':ParagraphStyle('bullet',fontName=REG,fontSize=9.3,leading=15.3,textColor=HexColor(DARK),leftIndent=10,firstLineIndent=-9,wordWrap='CJK'),
}

def para(c, text,y,style='p',x=M,width=W-2*M,gap=7):
    p=Paragraph(escape(str(text)).replace('\n','<br/>'),styles[style]); _,h=p.wrap(width,1000)
    p.drawOn(c,x,y-h)
    return y-h-gap

def bullet(c,text,y):
    p=Paragraph('&#8226;  '+escape(text),styles['bullet']);_,h=p.wrap(W-2*M,1000);p.drawOn(c,M,y-h);return y-h-8

def h(c,text,y):
    c.setFont(BOLD,12.8);c.setFillColor(HexColor(NAVY));c.drawString(M,y,text);return y-23

def top(c,n,title):
    c.setFillColor(HexColor(NAVY));c.rect(0,H-9,W,9,fill=1,stroke=0)
    c.setFillColor(HexColor(BLUE));c.setFont(BOLD,8);c.drawString(M,H-42,f'{n:02d} / PHISHFUSION AI - EMSI')
    c.setFillColor(HexColor(NAVY));c.setFont(BOLD,18);c.drawString(M,H-72,title)
    c.setStrokeColor(HexColor(LIGHT));c.line(M,H-85,W-M,H-85)
    c.setFillColor(HexColor(GRAY));c.setFont(REG,8);c.drawString(M,27,'PhishFusion AI - EMSI - Ahmed FATIH / Yahya NORRI')
    c.drawRightString(W-M,27,f'{n} / 12')
    return H-111

def table(c,data,y,widths=None,fontsize=8.6):
    if widths is None:widths=[(W-2*M)/len(data[0])]*len(data[0])
    t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),HexColor('#edf2f6')),
        ('TEXTCOLOR',(0,0),(-1,0),HexColor(NAVY)),
        ('FONTNAME',(0,0),(-1,0),BOLD),
        ('FONTNAME',(0,1),(-1,-1),REG),
        ('FONTSIZE',(0,0),(-1,-1),fontsize),('LEADING',(0,0),(-1,-1),13),
        ('BOTTOMPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),9),
        ('LINEBELOW',(0,0),(-1,-1),.4,HexColor(LIGHT)),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
    ]))
    _,hh=t.wrap(W-2*M,1000);t.drawOn(c,M,y-hh);return y-hh-17

def bar(c,y,label,value,max_width=270):
    c.setFont(REG,9);c.setFillColor(HexColor(DARK));c.drawString(M,y,label)
    c.setFillColor(HexColor('#e5ebf0'));c.roundRect(M+176,y-2,max_width,9,3,fill=1,stroke=0)
    c.setFillColor(HexColor(BLUE));c.roundRect(M+176,y-2,max_width*min(1,max(0,value)),9,3,fill=1,stroke=0)
    c.setFont(BOLD,9);c.drawRightString(W-M,y,f'{value*100:.2f} %')
    return y-29

c=canvas.Canvas(str(PDF),pagesize=A4)
c.setTitle('PhishFusion AI - Rapport experimental EMSI - HTML CSS')

# 1 / Cover
c.setFillColor(HexColor(NAVY));c.rect(0,H-193,W,193,fill=1,stroke=0)
c.setFillColor(HexColor('#b9d1e5'));c.setFont(BOLD,10);c.drawString(M,H-68,'EMSI  /  PROJET 03  /  2026-2027')
c.setFillColor(HexColor('#ffffff'));c.setFont(BOLD,29);c.drawString(M,H-118,'PhishFusion AI')
c.setFont(REG,15);c.drawString(M,H-147,'Système hybride de détection des e-mails de phishing')
y=H-233;y=h(c,'Rapport expérimental et livraison technique',y)
y=para(c,'Version EMSI avec interface Streamlit, interface HTML/CSS/JS alternative, service FastAPI, NLP et analyse lexicale des URL.',y)
y-=15
y=h(c,'Périmètre',y)
for s in ['Texte, URL, fichiers .eml et analyse CSV en lot.','Baseline TF-IDF/LR, embeddings LSA/LR, XGBoost URL et fusion pondérée.','Score, indices vérifiables, recommandations, PDF par analyse et tableaux de mesures.']:
    y=bullet(c,s,y)
y-=14;y=h(c,'Statut du rapport',y)
y=para(c,'Le rapport distingue deux protocoles : les modèles texte/URL actifs de V4, et le nouveau benchmark numérique sur les 79 features des CSV ISCX transmis par les étudiants. Ce second benchmark ne remplace pas le modèle URL en direct et ne prouve pas un test par domaine indépendant.',y)
y=para(c,'Étudiants : Ahmed FATIH et Yahya NORRI. Encadrant : Moumen Idrissi.',y)
c.setFillColor(HexColor(GRAY));c.setFont(REG,8);c.drawString(M,50,'Document de travail pour la soutenance - validation scientifique complémentaire indiquée page 10')
c.showPage()

# 2
n=2;y=top(c,n,'Cahier des charges et couverture')
y=para(c,'Le cahier des charges EMSI vise une application qui fusionne des indices de phishing, produit un verdict explicable et compare plusieurs méthodes d’IA sur des données de test séparées.',y)
rows=[['Exigence','Implémentation'],['Entrée texte / URL / .eml','Streamlit / HTML, extraction passive, parseur MIME'],['Baseline texte','TF-IDF (1-2 grammes) + régression logistique'],['Modèle NLP amélioré','TF-IDF + SVD/LSA (embeddings) + classificateur LR'],['Modèle URL','Attributs lexicaux + XGBoost'],['Fusion / explications','Score combiné + signaux et recommandations'],['Rapport / API / interface','PDF, FastAPI, Streamlit, HTML/CSS/JS, CSV'],['Mesures / ablation','Macro-F1, recall, FPR, PR-AUC, 3 modalités']]
y=table(c,rows,y,[164,W-2*M-164],8.3)
y=h(c,'Couverture scientifique',y)
y=bullet(c,'Les méthodes et fonctionnalités demandées sont implémentées et testables en local.',y)
y=bullet(c,'Les fichiers ISCX à 79 caractéristiques sont évalués séparément ; page de téléchargement CIC attestée par capture ; indépendance par domaines encore invérifiable.',y)
y=bullet(c,'Audit de cohérence des labels ISCX exécuté : 15 367 lignes binaires, 544 doublons exacts, 0 vecteur identique de label contradictoire ; validation sémantique impossible sans URL brutes.',y)
c.showPage()

#3
n=3;y=top(c,n,'Données, provenance et labels')
y=para(c,'Sources déclarées pour les métriques importées : Nazario_5 (Zenodo 8339691) pour les emails ; Malicious URLs de Kaggle pour les URL. Les CSV ISCX à variables numériques sont testés séparément. Une capture du répertoire CIC/UNB fournie le 17/11/2026 permet de documenter la source de téléchargement, sans authentification par checksum du fournisseur.',y)
rows=[['Données','Total analysé','Phishing','Légitime'],['E-mails',str(metric['audit_email']['rows_retained']),str(metric['audit_email']['phishing']),str(metric['audit_email']['legitimate'])],['URL',str(metric['audit_url']['rows_retained']),str(metric['audit_url']['phishing']),str(metric['audit_url']['legitimate'])],['ISCX numérique',str(sum(iscx['retained_classes'].values())),str(iscx['retained_classes']['phishing']),str(iscx['retained_classes']['benign'])]]
y=table(c,rows,y,[130,125,124, W-2*M-379],9)
y=h(c,'Politique des étiquettes',y)
for s in ['Seules les classes explicitement annotées « phishing » et « legitimate / benign » sont retenues.', 'Les classes « spam », « malware » et « defacement » ne sont pas renommées en phishing.', 'Audit de cohérence : 15 367 lignes binaires, 544 doublons de vecteurs numériques et 0 collision de label contradictoire (voir AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json). Les URL originales restent absentes.', 'Les hash SHA256 des fichiers préparés et les références de source figurent dans data/ et models/.']:
    y=bullet(c,s,y)
y-=7;y=h(c,'Réserve sur ISCX-URL2016',y)
y=para(c,'ISCX_2016_original_used = false dans le pipeline V4 actif sur URL brutes. Dans V5, un benchmark distinct a été réalisé à partir du fichier All.csv à 79 variables : précision détaillée page 11. Capture du portail CIC fournie en annexe page 12.',y)
y=para(c,'Références : https://zenodo.org/records/8339691 ; https://www.unb.ca/cic/datasets/url-2016.html',y,'small')
c.showPage()

# 4
n=4;y=top(c,n,'Architecture de la solution')
y=para(c,'Deux interfaces locales sont livrées : Streamlit sur 127.0.0.1:8501 et HTML/CSS/JS avec FastAPI sur 127.0.0.1:7860. Les deux utilisent le même bundle local. Aucune URL examinée ne fait l’objet de requêtes réseau.',y)
steps=['Entrée utilisateur : texte / URL / .eml / CSV','Extraction du texte, des en-têtes et des URL sans visite','Modèle texte baseline / embeddings LSA et modèle URL XGBoost','Fusion pondérée des scores (0,65 texte + 0,35 URL)','Verdict + explications + résultats CSV + PDF téléchargeable']
for i,s in enumerate(steps):
    c.setFillColor(HexColor('#f1f5f8'));c.roundRect(M,y-49,W-2*M,48,5,stroke=0,fill=1)
    c.setFillColor(HexColor(NAVY));c.setFont(BOLD,10);c.drawString(M+15,y-22,f'{i+1:02d}')
    c.setFont(REG,9.5);c.drawString(M+50,y-22,s[:90]);y-=62
y-=11;y=h(c,'Sécurité et confidentialité',y)
y=bullet(c,'L’analyse de liens est lexicale : ni DNS, ni navigation, ni téléchargement, ni résolution de redirections.',y)
y=bullet(c,'Limites de fichiers : 2 Mo pour .eml ; 5 Mo et 250 lignes pour CSV.',y)
y=bullet(c,'L’application n’analyse pas les pièces jointes ni les authentifications SPF/DKIM/DMARC.',y)
c.showPage()

# 5
n=5;y=top(c,n,'Modèles et protocole expérimental')
y=h(c,'Texte',y)
y=bullet(c,'Baseline : TF-IDF unigrammes / bigrammes et régression logistique.',y)
y=bullet(c,'NLP amélioré : projection SVD (LSA / embeddings latents), normalisation, LR.',y)
y=h(c,'URL',y)
y=bullet(c,'Caractéristiques lexicales : longueur, domaine IP, séparateurs, chiffres, HTTPS, punycode, sous-domaines, entropie et jetons sensibles.',y)
y=bullet(c,'XGBoost classe les URL uniquement à partir du texte de l’adresse.',y)
y=h(c,'Partitionnement observé',y)
s=metric['splits']
y=table(c,[['Ensemble','Train','Test'],['Emails',str(s['train_email']),str(s['test_email'])],['URL',str(s['train_url']),str(s['test_url'])]],y,[165,150,W-2*M-315])
y=para(c,'Split e-mail : aléatoire stratifié. Split URL : groupes de domaines approximés eTLD+1. Graine : 42. Risques résiduels : campagnes proches, période des données et dépendances inter-domaines.',y)
y=para(c,'Pondération de fusion fixée a priori : 0,65 pour le texte et 0,35 pour l’URL maximale. Cette pondération est heuristique, non calibrée.',y)
c.showPage()

# 6
n=6;y=top(c,n,'Résultats des modèles')
y=para(c,'Les métriques ci-dessous proviennent de metrics_V4_observed.json, fichier généré par la procédure locale. Les comparaisons texte vs URL portent sur des jeux d’essai différents : elles ne démontrent pas la supériorité globale d’une modalité.',y)
rows=[['Modèle','N test','Accuracy','Macro-F1','Recall','FPR','PR-AUC']]
for key,label in [('text_baseline','TF-IDF + LR'),('text_embeddings_lsa','LSA + LR'),('url_xgboost','XGBoost URL')]:
    m=metric[key];rows.append([label,str(m['n_test'])]+[f"{100*m[x]:.2f} %" for x in ('accuracy','macro_f1','recall_phishing','fpr','pr_auc')])
y=table(c,rows,y,[96,55,77,78,75,73,W-2*M-454],8.1)
y=h(c,'Accuracy mesurée',y)
for key,label in [('text_baseline','TF-IDF + LR'),('text_embeddings_lsa','LSA + LR'),('url_xgboost','URL XGBoost')]:
    y=bar(c,y,label,metric[key]['accuracy'])
y-=6;y=h(c,'Interprétation',y)
y=para(c,'Le classificateur de texte LSA atteint 99,32 % d’accuracy sur 730 e-mails test. Le modèle URL atteint 78,32 % sur 9 933 URL et un taux de faux positifs de 25,66 %, trop élevé pour un usage opérationnel sans amélioration.',y)
c.showPage()

# 7
n=7;y=top(c,n,'Erreurs et matrices de confusion')
y=para(c,'Conventions : lignes = classe réelle, colonnes = classe prédite ; TN = vrai négatif, FP = faux positif, FN = faux négatif, TP = vrai positif.',y)
rows=[['Modèle','TN','FP','FN','TP']]
for key,label in [('text_baseline','TF-IDF + LR'),('text_embeddings_lsa','LSA + LR'),('url_xgboost','XGBoost URL')]:
    m=metric[key]['confusion_matrix'];rows.append([label,str(m[0][0]),str(m[0][1]),str(m[1][0]),str(m[1][1])])
y=table(c,rows,y,[160,86,86,86,W-2*M-418],9)
y=h(c,'Erreurs à étudier',y)
for s in ['Faux négatifs : e-mails de phishing considérés comme bénins ; risque de messages non signalés.', 'Faux positifs : e-mails ou URL légitimes signalés à tort ; fatigue d’alertes et perte de confiance.', 'Biais possibles : langue, format du corpus, campagnes similaires, raccourcisseurs d’URL, HTML trompeur.', 'Le modèle URL a produit 1 269 faux positifs sur 4 946 URL bénignes de son test déclaré.']:
    y=bullet(c,s,y)
y-=13;y=para(c,'Aucun score ne doit être présenté comme une preuve de sûreté. Les performances externes sur de nouvelles campagnes et dates restent à mesurer.',y)
c.showPage()

# 8
n=8;y=top(c,n,'Étude d’ablation et fusion')
y=para(c,'La comparaison texte seul / URL seule / fusion porte sur 128 couples déclarés, distincts de l’échantillon d’apprentissage. Des dépendances de campagnes et 33 groupes de domaines communs avec le corpus URL restent possibles.',y)
rows=[['Modalité','N','Accuracy','Macro-F1','Recall','FPR','PR-AUC']]
for key,label in [('text_only','Texte seul'),('url_only','URL seule'),('fusion','Fusion')]:
    m=metric['fusion'][key]
    rows.append([label,str(m['n_test'])]+[f"{100*m[x]:.2f} %" for x in ('accuracy','macro_f1','recall_phishing','fpr','pr_auc')])
y=table(c,rows,y,[97,41,83,79,78,69,W-2*M-447],8.1)
y=h(c,'Observation principale',y)
y=para(c,'La fusion n’améliore ni Accuracy, ni Macro-F1, ni Recall par rapport au texte seul dans cette expérience. La PR-AUC passe de 99,29 % à 99,88 % sur les couples, mais cet écart nécessite une validation indépendante. Le modèle URL seul a une FPR de 78 % sur les 128 couples.',y)
y-=10;y=h(c,'Pourquoi le résultat reste limité',y)
for s in ['Un e-mail de phishing peut inclure une URL légitime ; son label ne s’applique pas à tous ses liens.', 'La fusion maximale des URL est volontairement conservatrice et peut amplifier les faux positifs.', 'Il faut reconstruire un jeu de test apparié avec labels URL indépendants et contrôles anti-fuite.']:
    y=bullet(c,s,y)
c.showPage()

# 9
n=9;y=top(c,n,'Interface, API et démonstration')
y=para(c,'Interfaces livrées : Streamlit sur 127.0.0.1:8501 et HTML/CSS/JS sur FastAPI 127.0.0.1:7860. Les deux permettent de tester un message, un .eml, une URL, un CSV, la fusion et l’export PDF. DistilBERT est fourni comme script optionnel, sans modèle entraîné ni mesure annoncée.',y)
if SCREEN.exists():
    from PIL import Image
    im=Image.open(SCREEN); w,h0=im.size
    dw=W-2*M; dh=dw*h0/w
    if dh>400:dh=400;dw=dh*w/h0
    c.drawImage(str(SCREEN),M+(W-2*M-dw)/2,y-dh, width=dw,height=dh,mask='auto')
    y=y-dh-17
    y=para(c,'Aperçu de la version HTML/CSS, alternative à Streamlit (modèle chargé au lancement).',y,'small')
y-=14
y=h(c,'Déroulé prévu pour 7 minutes',y)
y=bullet(c,'Lancer le serveur ; vérifier le statut du modèle et afficher un e-mail légitime.',y)
y=bullet(c,'Analyser un scénario de phishing fictif avec URL et expliquer les signaux.',y)
y=bullet(c,'Montrer l’ablation et télécharger un rapport PDF de l’analyse.',y)
c.showPage()

# 10
n=10;y=top(c,n,'Conclusion, limites et références')
y=para(c,'La solution livre une analyse web texte/URL explicable et un benchmark supplémentaire à 79 caractéristiques ISCX. La validation scientifique de la fusion reste partielle ; la provenance est documentée par un lien et une capture utilisateur, mais non certifiée par hash du fournisseur.',y)
y=h(c,'Contrôles réalisés et limites scientifiques',y)
for s in ['Conserver la capture du portail officiel CIC/UNB et vérifier les conditions de réutilisation des fichiers ; aucune empreinte officielle signée n’a été fournie.', 'Audit ISCX exécuté : cohérence des classes et sous-ensemble Phishing.csv vérifiée ; les vérités sémantiques des URL individuelles ne sont pas contrôlables sans URL brutes.', 'Le modèle URL brut V4 applique une séparation par groupes de domaines ; sur les 79 features ISCX, une validation par domaine reste impossible. Un script de revalidation est fourni pour les URL brutes V4.', 'Conserver les checksums SHA256 des CSV reçus et le protocole de collecte affiché en annexe.']:
    y=bullet(c,s,y)
y-=10;y=h(c,'Reproductibilité et livrables',y)
y=para(c,'Démarrage Windows : LANCER_WINDOWS.bat. Tests : TESTER_WINDOWS.bat. Acquisition et entraînement : TOUT_COMPLETER_WINDOWS.bat. Audit labels : GENERER_AUDIT_LABELS_WINDOWS.bat. Les preuves de métriques et de provenance se trouvent dans models/ et data/.',y)
y=h(c,'Références',y)
for s in ['EMSI, Cahier des charges Projet 03 PhishFusion AI, 2026-2027, pages 5-6.', 'Champa, Rabbi, Zibran, Phishing Email Curated Datasets, Zenodo 8339691 (2023).', 'UNB CIC, ISCX-URL2016, www.unb.ca/cic/datasets/url-2016.html.', 'Kaggle, Malicious URLs Dataset ; scikit-learn et XGBoost, documentation officielle.']:
    y=bullet(c,s,y)
c.showPage()

# 11 / Additional ISCX feature benchmark, not the live URL classifier
n=11;y=top(c,n,'Benchmark ISCX : 79 caractéristiques')
y=para(c,'Expérience distincte sur All.csv fourni par les étudiants : 36 707 lignes, cinq classes. Seules 7 781 benign et 7 586 phishing sont admissibles. Après élimination de 544 doublons de caractéristiques, 14 823 vecteurs restent disponibles.',y)
y=para(c,'Les étudiants ont transmis une capture de la page CICResearch / ISCX-URL-2016 et les CSV aux colonnes attendues. La provenance est documentée par capture et empreintes locales, sans hash publié par le fournisseur. Les URL brutes, domaines et dates sont absents.',y)
y-=19
y=h(c,'Protocole et résultats calculés',y)
y=para(c,'Split 80/20 stratifié aléatoire après déduplication, seed=42 ; 11 858 train et 2 965 test. Aucune garantie d’absence de chevauchement de domaines/campagnes.',y)
rows=[['Modèle','Accuracy','Macro-F1','Recall','FPR','PR-AUC']]
for key,label in [('baseline_logreg','Régression logistique'),('iscx_xgboost_features','XGBoost 79 features')]:
    mm=iscx[key];rows.append([label]+[f'{mm[k]*100:.2f} %' for k in ['accuracy','macro_f1','recall_phishing','fpr','pr_auc']])
y=table(c,rows,y,[140,76,81,77,72,W-2*M-446],7.9)
y=para(c,'Matrice XGBoost (TN, FP, FN, TP) : 1470, 23, 19, 1453 ; 2 965 lignes de test. Les scores proviennent de models/iscx_feature_benchmark/benchmark_metrics.json.',y)
y-=18
y=h(c,'Différence avec le pipeline en direct',y)
for s1 in ['Le modèle ISCX reçoit 79 variables numériques déjà calculées ; il ne peut pas analyser directement une nouvelle URL brute.', 'Le modèle URL du formulaire conserve son jeu de features lexicales propre, et les scores Kaggle/V4 sont séparés du benchmark ISCX.', 'Contrôles des classes et doublons ISCX réalisés (544 doublons binaires, 0 contradiction). Les URL et dates absentes empêchent la vérification sémantique des labels et le split par domaine ISCX.']:
    y=bullet(c,s1,y)
y=para(c,'Empreinte SHA256 All.csv : '+iscx['input_sha256'],y,'small')
c.showPage()

# 12 / Screenshot provenance and reproducibility record
n=12;y=top(c,n,'Annexe - preuve de provenance ISCX')
y=para(c,'Les étudiants ont transmis une capture du navigateur sur la page du portail CICResearch indiquant ISCX-URL-2016, ainsi que All.csv, Phishing.csv et All_BestFirst.csv. La page de référence UNB est www.unb.ca/cic/datasets/url-2016.html.',y)
y=h(c,'Lien observé par les étudiants',y)
y=para(c,'https://cicresearch.ca/CICDataset/ISCX-URL-2016/browse.php?t=1794908586758',y,'small')
from reportlab.lib.utils import ImageReader
proof=BASE/'docs'/'preuves'/'Capture_portail_CIC_ISCX_2026-11-17.png'
if proof.exists():
    from PIL import Image
    im=Image.open(proof)
    iw,ih=im.size
    display_w=W-2*M
    display_h=min(395,display_w*(ih/iw))
    c.drawImage(ImageReader(im),M,y-display_h,width=display_w,height=display_h,mask='auto')
    y-=display_h+14
y=h(c,'Intégrité des fichiers fournis',y)
record=json.loads((BASE/'docs'/'preuves'/'PROVENANCE_ISCX_2026-11-17.json').read_text(encoding='utf-8'))
for name in ('All.csv','Phishing.csv','All_BestFirst.csv'):
    hashval=record['sha256_local_files'][name]
    y=para(c,name+'  SHA256 : '+hashval,y,'small',gap=5)
y-=6
y=para(c,'Limite : une capture atteste l’accès déclaré au portail CIC, mais ne remplace ni hash d’origine signé ni réévaluation indépendante par domaine. Les tests concernent uniquement des variables numériques pré-extraites.',y,'small')
c.showPage();c.save()

# POWERPOINT
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
BLANK=prs.slide_layouts[6]

def rgb(code):return RGBColor(*[int(code[i:i+2],16) for i in (1,3,5)])
def box(sl,x,y,w,h,fill='#ffffff',line=None,radius=False):
    sh=sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill)
    sh.line.fill.background() if not line else None
    if line:sh.line.color.rgb=rgb(line)
    if radius:
        try:sh.adjustments[0]=.08
        except Exception:pass
    return sh

def txt(sl,s,x,y,w,h,size=16,color=DARK,bold=False):
    tb=sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h));tf=tb.text_frame;tf.word_wrap=True
    p=tf.paragraphs[0];p.text=str(s);p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color)
    return tb

def slide(title,kicker='PROJET 03 / EMSI'):
    sl=prs.slides.add_slide(BLANK)
    box(sl,0,0,13.333,.10,NAVY)
    txt(sl,kicker.upper(),.62,.32,10,.22,10,BLUE,True)
    txt(sl,title,.62,.65,12,.58,27,NAVY,True)
    box(sl,.62,1.39,12.05,.015,LIGHT)
    txt(sl,'PhishFusion AI | Ahmed FATIH · Yahya NORRI | Moumen Idrissi',.62,7.16,11,.14,8,GRAY)
    txt(sl,str(len(prs.slides)).zfill(2),12.3,7.16,.5,.14,8,GRAY)
    return sl

def card(sl,title,body,x,y,w,h):
    box(sl,x,y,w,h,'#f4f7fa',LIGHT,True)
    txt(sl,title,x+.21,y+.19,w-.42,.35,16,NAVY,True)
    txt(sl,body,x+.21,y+.68,w-.42,h-.85,13,GRAY)

sl=prs.slides.add_slide(BLANK)
box(sl,0,0,13.333,7.5,'#f7f9fb')
box(sl,0,0,.18,7.5,NAVY)
txt(sl,'EMSI / PROJET 03',.82,.85,8,.3,14,BLUE,True)
txt(sl,'PhishFusion AI',.82,1.65,11,.8,36,NAVY,True)
txt(sl,'Analyse hybride de phishing par e-mail et URL',.82,2.56,11,.5,23,DARK)
txt(sl,'Streamlit · HTML/CSS/JS · FastAPI · NLP · XGBoost · PDF',.82,3.5,11,.45,16,GRAY)
box(sl,.82,4.55,11.55,.014,LIGHT)
txt(sl,'Projet académique EMSI 2026–2027',.82,4.91,8,.32,15,NAVY,True)
txt(sl,'Ahmed FATIH  ·  Yahya NORRI  |  Encadrant : Moumen Idrissi',.82,5.36,10,.34,13,GRAY)

sl=slide('Problématique et objectif')
card(sl,'Problème','Les messages de phishing mêlent pression psychologique, liens trompeurs et techniques de masquage. Un seul signal peut être insuffisant.',.65,1.85,5.75,3.75)
card(sl,'Objectif','Combiner analyse NLP du message et analyse lexicale des URL, expliquer les alertes, comparer les modèles et fournir un rapport vérifiable.',6.85,1.85,5.75,3.75)

sl=slide('Fonctionnalités attendues et réalisées')
items=[('Entrée','Texte, URL seule, fichier .eml, CSV'),('IA texte','Baseline TF-IDF/LR et embeddings LSA/LR'),('IA URL','XGBoost et indicateurs lexicaux passifs'),('Fusion','Score combiné et ablation'),('Explications','Indices, conseils, liens neutralisés'),('Livrables','Streamlit + Web UI, API, PDF et tests')]
for i,(a,b) in enumerate(items):
    col=i%2;row=i//2
    card(sl,a,b,.65+col*6.2,1.76+row*1.63,5.77,1.38)

sl=slide('Architecture de PhishFusion AI')
for i,(title,detail) in enumerate([('Entrée','Texte · URL · .eml · CSV'),('Parsing','En-têtes · corps · extraction des liens'),('NLP','TF-IDF / LSA + classification'),('URL','Attributs lexicaux + XGBoost'),('Fusion','65 % texte / 35 % URL'),('Sortie','Verdict · preuves · PDF')]):
    y=1.64+i*.78
    box(sl,.82,y,11.7,.62,'#eef3f7',LIGHT,True)
    txt(sl,title,1.04,y+.14,1.65,.27,15,NAVY,True)
    txt(sl,detail,3.0,y+.15,9,.25,14,GRAY)

sl=slide('Données et traçabilité')
card(sl,'E-mails','Nazario_5, Zenodo 8339691\n2 918 messages conservés : 1 522 phishing et 1 396 légitimes.',.72,1.8,5.76,2.6)
card(sl,'URL','Kaggle Malicious URLs\n35 998 URL : 17 999 phishing et 17 999 bénignes.',6.8,1.8,5.76,2.6)
box(sl,.72,4.78,11.8,1.25,'#fff6e8','#e6cfaa',True)
txt(sl,'ISCX numérique évalué ; labels source et doublons vérifiés. Split par domaine ISCX impossible sans URL brutes. Modèle URL en direct distinct et source CIC documentée.',.99,5.07,11.2,.65,14,'#7a5a2b',True)

sl=slide('Résultats des trois classificateurs')
items=[('TF-IDF + LR',metric['text_baseline']),('Embeddings LSA + LR',metric['text_embeddings_lsa']),('URL XGBoost',metric['url_xgboost'])]
for i,(name,m) in enumerate(items):
    y=1.78+i*1.42
    txt(sl,name,.76,y,3.3,.42,16,NAVY,True)
    box(sl,4.23,y+.08,5.65,.20,'#e3eaf0',None,True)
    box(sl,4.23,y+.08,5.65*m['accuracy'],.20,BLUE,None,True)
    txt(sl,f"{m['accuracy']*100:.2f} %",10.34,y-.02,1.8,.36,17,NAVY,True)
    txt(sl,f"Macro-F1 {100*m['macro_f1']:.2f} %  ·  Recall {100*m['recall_phishing']:.2f} %  ·  FPR {100*m['fpr']:.2f} %",.76,y+.48,10,.35,13,GRAY)
txt(sl,'Attention : les modèles texte et URL sont évalués sur des populations de test différentes.',.75,6.5,11.8,.3,12,RED)

sl=slide('Étude d’ablation de la fusion')
for i,(k,name) in enumerate([('text_only','Texte seul'),('url_only','URL seule'),('fusion','Fusion')]):
    m=metric['fusion'][k];card(sl,name,f"Accuracy : {100*m['accuracy']:.2f} %\nMacro-F1 : {100*m['macro_f1']:.2f} %\nFPR : {100*m['fpr']:.2f} %\nPR-AUC : {100*m['pr_auc']:.2f} %",.6+i*4.26,1.8,3.91,3.58)
box(sl,.65,5.76,11.9,.64,'#fff7ed',None,True)
txt(sl,'La fusion n’améliore pas Accuracy ni Macro-F1 dans cette expérience sur 128 couples.',.87,5.91,11.5,.37,13,'#845d2a',True)

sl=slide('Interfaces Streamlit et HTML/CSS')
if SCREEN_SLIDE.exists():
    sl.shapes.add_picture(str(SCREEN_SLIDE), Inches(.76), Inches(1.73), width=Inches(8.14))
txt(sl,'Navigation simple',9.5,1.95,3.3,.42,17,NAVY,True)
txt(sl,'• Analyse de message\n• Analyse CSV\n• Résultats et comparaison\n• Méthode et limites\n• Rapport PDF exportable',9.49,2.53,3.33,3.15,14,GRAY)
txt(sl,'Deux interfaces locales : Streamlit (8501) et HTML/CSS (7860)',.85,6.38,10,.34,13,BLUE,True)

sl=slide('Démonstration - 7 minutes')
for i,(a,b) in enumerate([('01','Lancer l’application et vérifier le modèle actif'),('02','Analyser un e-mail légitime et un phishing fictif'),('03','Comparer texte, URL et score hybride'),('04','Afficher les signaux et exporter le rapport PDF'),('05','Présenter les métriques et les limites scientifiques')]):
    y=1.76+i*.9
    txt(sl,a,.84,y,.65,.38,19,BLUE,True)
    txt(sl,b,1.59,y+.035,10.55,.35,16,DARK)

sl=slide('Conclusion et limites vérifiables')
card(sl,'Livré et testé','Streamlit + HTML/CSS/JS, API locale, modèles, parseurs, CSV, PDF, comparaison et tests automatisés.',.65,1.79,5.81,3.6)
card(sl,'Validation scientifique à compléter','Provenance CIC documentée ; audit de cohérence des labels réalisé (0 contradiction). Split par domaine impossible sur ISCX 79 features ; fusion externe à renforcer.',6.85,1.79,5.81,3.6)
txt(sl,'La solution est un prototype pédagogique et non un filtre de sécurité de production.',.8,6.20,11.8,.36,14,RED)

# Additional slide: scientific benchmark distinct from live URLs
sl=slide('Benchmark ISCX - caractéristiques numériques')
for i,(key,name) in enumerate([('baseline_logreg','Régression logistique'),('iscx_xgboost_features','XGBoost - 79 features')]):
    mm=iscx[key]
    card(sl,name,f"Accuracy {mm['accuracy']*100:.2f} %\nMacro-F1 {mm['macro_f1']*100:.2f} %\nRecall {mm['recall_phishing']*100:.2f} %\nFPR {mm['fpr']*100:.2f} %",.70+i*6.20,1.87,5.75,3.2)
box(sl,.73,5.39,11.90,.9,'#fff7ed',None,True)
txt(sl,'2 965 tests ; 79 features déjà extraites. Données sans URL brutes, sans split par domaine : ne pas confondre avec le modèle URL en direct.',.96,5.59,11.34,.58,13,'#845d2a',True)
prs.save(PPTX)
print(PDF, PPTX, 'pages=12', 'slides=',len(prs.slides))
