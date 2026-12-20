"""Build 9-page EMSI report and 9-slide defense from measured REAL metrics only.
Never invent, hardcode or interpolate experimental values.
"""
from __future__ import annotations
import json, html, hashlib, csv
from datetime import datetime
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether,HRFlowable
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor

ROOT=Path(__file__).resolve().parents[1]
METRICS=ROOT/'models'/'metrics.json'; OUT=ROOT/'docs';OUT.mkdir(exist_ok=True)
meta=json.loads(METRICS.read_text(encoding='utf-8'))
if meta.get('mode')!='real' or not meta.get('provenance') or not meta.get('files_sha256'):
 raise SystemExit('AUCUN RAPPORT SCIENTIFIQUE GENERE: mode reel et provenance requis.')
prov=meta['provenance']
NAVY='#193451';BLUE='#0D72B7';TURQ='#159D99';LIGHT='#EFF5F8';GRAY='#53667A'
FONT='Helvetica'
for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','C:/Windows/Fonts/arial.ttf']:
 if Path(f).exists():
  pdfmetrics.registerFont(TTFont('PF_Font',f));FONT='PF_Font';break

def pct(v):return f"{v*100:.2f} %"
def metric_line(m):
 return [str(m.get('n_test','-')),pct(m.get('accuracy',0)),pct(m.get('macro_f1',0)),pct(m.get('recall_phishing',0)),pct(m.get('fpr',0)),pct(m.get('pr_auc',0))]
styles={
 'title':ParagraphStyle('pftitle',fontName=FONT,fontSize=19,leading=27,textColor=colors.HexColor(NAVY),spaceAfter=13),
 'h':ParagraphStyle('pfh',fontName=FONT,fontSize=12.5,leading=18,textColor=colors.HexColor(BLUE),spaceAfter=8,spaceBefore=10),
 'p':ParagraphStyle('pfp',fontName=FONT,fontSize=9.55,leading=15.8,textColor=colors.HexColor(NAVY),spaceAfter=9),
 'small':ParagraphStyle('pfsmall',fontName=FONT,fontSize=8.7,leading=13.2,textColor=colors.HexColor(GRAY),spaceAfter=5)
}
def pp(t,kind='p'):return Paragraph(html.escape(str(t)).replace('\n','<br/>'),styles[kind])
def heading(t):return pp(t,'h')
def bullet(t):return pp('• '+str(t))
def tab(rows,widths=None):
 cells=[[pp(x,'small') for x in row] for row in rows]
 t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(LIGHT)),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#D9E5EB')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
 return t

report=OUT/'Rapport_PFA_PhishFusion_AI_RESULTATS_REELS.pdf'
story=[]
def page(title,content):
 if story:story.append(PageBreak())
 story.append(pp(title,'title'));story.append(HRFlowable(width='100%',thickness=1.2,color=colors.HexColor(TURQ),spaceAfter=13))
 story.extend(content)

def base_notes():return [
 bullet('Les probabilités sont des scores non calibrés, pas une certification de sécurité.'),
 bullet('Les liens dans les emails et URL échantillons n’ont jamais été ouverts, scannés ou résolus.'),
 bullet('Les performances concernent les corpus de test; elles ne garantissent pas une généralisation aux attaques récentes.')]

runid=meta.get('created_utc','non indique')
email_count=meta.get('audit_email',{});url_count=meta.get('audit_url',{})
spl=meta.get('splits',{})
fusion=meta.get('fusion')
page('01 / Rapport expérimental - PhishFusion AI',[pp('Projet 03 - EMSI, contrôle continu 2026-2027'),
 heading('Système hybride pour la détection de phishing email et URL'),
 pp('Rapport généré automatiquement à partir des métriques réellement calculées sur les données chargées par le système.'),
 tab([['Exécution UTC','Version protocole','Nature des essais'],[runid,'V4 - seed 42','Données externes, étiquettes de corpus']],[195,90,225]),
 heading('Question de recherche'),pp('La fusion de signaux NLP issus du corps de l’email et de variables lexicales d’URL améliore-t-elle le signalement de phishing par rapport aux modalités seules ?'),
 heading('Livrables'),bullet('Gradio/Streamlit, API locale FastAPI, rapport PDF, test .eml, code source et protocole reproductible.'),
 bullet('Modèles baseline TF-IDF/LR, embeddings LSA/LR et XGBoost URL, résultat d’ablation si couples indépendants suffisants.'),
 pp('Auteur et encadrant : à renseigner par les étudiants. Le document n’affirme pas une validation manuelle de chaque label.','small')])
page('02 / Cahier des charges et périmètre',[heading('Critères démontrés par le système'),
 tab([['Exigence EMSI','Implémentation'],['Texte / URL / .eml','MIME parser, URLs HTML et texte, entrée locale'],['Baseline et IA NLP','TF-IDF + LR ; LSA embeddings + LR'],['IA URL','XGBoost, caractéristiques lexicales passives'],['Fusion et explications','Score pondéré, indices précis, conseils vérifiables'],['Rapport / API / UI','Export PDF, interface Gradio / Streamlit, FastAPI'],['Évaluation','Macro-F1, Recall phishing, FPR, PR-AUC, matrices, ablation si corpus apparié']],[185,325]),
 heading('Fonctionnalités hors périmètre'),pp('Pas de DNS, WHOIS, crawl web, pièces jointes ou filtre de boîte mail. L’application est un outil éducatif d’assistance à la vérification.'),
 heading('Spécification scientifique'),pp('Les jeux d’essai train/test sont séparés après déduplication des messages et URL. Les labels phishing, benign/legitimate restent distincts de spam, malware et defacement.')])
page('03 / Datasets, provenance et licences',[heading('Sources réellement déclarées pour cette exécution'),
 tab([['Donnée','Source'],['Emails',prov.get('email_source','inconnue')],['URL',prov.get('url_source','inconnue')],['ISCX-URL2016 officiel utilisé ?',str(prov.get('ISCX_2016_original_used','indéterminé'))],['Revue de labels',prov.get('label_audit_scope','inconnue')],['Corpus apparié',f"{prov.get('paired_test_count',0)} couples prélevés (le cas échéant)"]],[165,345]),
 heading('Composition après contrôles'),
 tab([['Corpus','Total retenu','Phishing','Légitime'],['Email',str(email_count.get('rows_retained','-')),str(email_count.get('phishing','-')),str(email_count.get('legitimate','-'))],['URL',str(url_count.get('rows_retained','-')),str(url_count.get('phishing','-')),str(url_count.get('legitimate','-'))]],[110,110,145,145]),
 heading('Éléments de traçabilité'),pp('SHA256 CSV email : '+meta['files_sha256'].get('email','absent'),'small'),pp('SHA256 CSV URL : '+meta['files_sha256'].get('url','absent'),'small'),
 pp('Une validation de schéma et une sélection de catégories ont été réalisées automatiquement. Les corpus peuvent encore comporter des erreurs d’annotation, des biais de collecte et des messages non représentatifs.')])
page('04 / Prétraitement et partitionnement',[heading('Procédure'),
 bullet('Les email sont formés à partir du sujet et du corps. Les lignes vides sont éliminées. Normalisation et déduplication avant partition.'),
 bullet('Les URL sont analysées sous forme de caractères uniquement, sans requête réseau. Seules les classes explicites benign et phishing sont conservées.'),
 bullet('Les URL exactes avec labels contradictoires sont exclues, tout comme les textes contradictoires.'),
 heading('Tailles observées du partitionnement'),
 tab([['Partition','N observé'],['Train email',str(spl.get('train_email','-'))],['Test email',str(spl.get('test_email','-'))],['Train URL',str(spl.get('train_url','-'))],['Test URL',str(spl.get('test_url','-'))],['Graine',str(spl.get('seed','-'))]],[255,255]),
 pp('Méthode de split email : '+str(spl.get('email','voir métriques.json')),'small'),
 pp('Méthode de split URL : '+str(spl.get('url','voir métriques.json')),'small'),
 heading('Risques persistants'),pp('Des campagnes ou domaines communs peuvent subsister entre partitions même quand les doublons exacts sont exclus. Les performances sont dépendantes de cette stratégie de séparation.')])
page('05 / Architecture et modèles',[heading('Chaîne de traitement'),
 tab([['Composant','Approche'],['Parsing','Python email.BytesParser ; BeautifulSoup, liens HTML sans visite'],['Baseline texte','TF-IDF (uni/bi-grammes) + régression logistique'],['Texte amélioré','TF-IDF + TruncatedSVD / LSA + normalisation + LR'],['URL','Features lexicales numériques + XGBoost'],['Fusion','0,65 x score NLP + 0,35 x score URL maximum si URL présente'],['Explication','Signaux vérifiables, URLs défanguées, recommandations']],[125,385]),
 heading('Remarque de méthode'),pp('LSA constitue une méthode d’embeddings latents autorisée comme alternative légère dans le cahier EMSI ; ce n’est pas DistilBERT. Les poids de fusion sont une heuristique non calibrée et n’ont pas été optimisés sur le jeu de test.'),
 heading('Reproductibilité'),pp('Modèle sérialisé par joblib (uniquement pour exécutions de confiance), paramètres conservés dans train.py, graines explicites. API locale sur 127.0.0.1.')])
ms=[('TF-IDF + LR',meta['text_baseline']),('LSA + LR',meta['text_embeddings_lsa']),('XGBoost URL',meta['url_xgboost'])]
page('06 / Résultats du test indépendant',[heading('Comparaison sur ensembles de test dédiés'),
 tab([['Modèle','N test','Accuracy','Macro-F1','Recall phish','FPR','PR-AUC']]+[[name,*metric_line(v)] for name,v in ms],[99,51,69,72,80,64,75]),
 heading('Interprétation'),pp('Les modèles texte sont comparables entre eux sur le même partitionnement email. Le modèle URL est évalué sur une population d’URL différente : les chiffres texte et URL ne constituent pas un classement direct sur une seule cohorte.'),
 pp('FPR = FP / (FP + TN). PR-AUC reportée sous la forme Average Precision de scikit-learn, sensible à la prévalence de phishing.'),
 heading('Limites'),*base_notes()])
page('07 / Matrices de confusion et erreurs',[heading('Conventions : lignes = classes vraies ; colonnes = prédictions'),
 tab([['Modèle','TN','FP','FN','TP']]+[[name,*[str(x) for row in v['confusion_matrix'] for x in row]] for name,v in ms],[160,88,88,88,86]),
 heading('Lecture des résultats'),pp('FN : attaques phishing non signalées. FP : messages légitimes classés phishing ; les deux doivent être étudiés avant tout déploiement opérationnel.'),
 heading('Erreurs possibles'),bullet('Langue différente de l’anglais, campagne future, HTML trompeur ou URL raccourcie.'),bullet('Surapprentissage des artefacts de format de la collecte, en particulier des schémas http(s) et de la longueur du texte.'),
 bullet('URL réellement légitime présente dans un email de phishing, ou à l’inverse URL malveillante dans un email qui semble bénin.'),
 pp('Le classifieur n’effectue aucune ouverture de lien et ne prouve pas l’innocuité d’un domaine.')])
if fusion:
 frows=[['Modalité','N','Accuracy','Macro-F1','Recall','FPR','PR-AUC']]+[[lab,*metric_line(fusion[key])] for key,lab in [('text_only','Texte seul'),('url_only','URL seule'),('fusion','Fusion')]]
 f_content=[heading('Ablation sur couples email + URL retenus hors entraînement'),tab(frows,[99,51,69,72,80,64,75]),
  pp('Évaluation : '+str(fusion.get('evaluation_kind','non précisée'))),
  pp('Nombre de domaines recouvrants avec corpus URL: '+str(fusion.get('overlap_url_domain_groups','?'))),
  pp('La classe du couple provient de l’annotation email ; elle ne signifie pas que chaque URL d’un email phishing soit elle-même malveillante.'),
  pp('Une comparaison de modalités sur ces couples renseigne sur l’utilité opérationnelle de la fusion, mais les labels et les variations de campagnes peuvent limiter la portée scientifique.')]
else:
 f_content=[heading('Résultat de fusion NON DISPONIBLE'),
 pp('Le jeu de données public utilisé ne contenait pas suffisamment de couples indépendants, correctement étiquetés, après exclusion des doublons avec l’entraînement.'),
 pp('Le logiciel calcule bien une fusion en inférence, mais aucune métrique expérimentale de fusion n’est annoncée pour éviter la fabrication de résultats.'),
 pp('Pour obtenir une ablation valide : rassembler des emails avec URL et labels explicites, réserver une partie sans recouvrement, puis relancer l’entraînement avec --paired-csv.')]
page('08 / Ablation de la fusion',f_content+[heading('Architecture prête pour la soutenance'),pp('Présenter dans la même interface un email légitime et un email phishing fictif avec URL, le score texte, le score URL, puis le score hybride.')])
page('09 / Synthèse, limites et bibliographie',[heading('Résultats certifiés par le pipeline'),pp('Les valeurs des tableaux proviennent du fichier models/metrics.json créé par train.py, sans ressaisie. Les hashes des données préparées permettent de vérifier la reproductibilité de cette exécution.'),
 heading('Points qui exigent encore une décision scientifique'),
 bullet('Vérifier manuellement un échantillon de labels et documenter les désaccords.'),
 bullet('Évaluer sur d’autres campagnes et années pour mesurer la généralisation.'),
 bullet('Si la fiche exige le dataset ISCX-URL2016 originel : le télécharger via UNB ; un corpus alternatif ne doit pas être présenté comme identique.'),
 heading('Références'),pp('EMSI (2026-2027), cahier des charges Projet 03 PhishFusion AI, pages 5-6.'),
 pp('Champa, Rabbi, Zibran, Phishing Email Curated Datasets, Zenodo 8339691 (2023).'),
 pp('UNB CIC, ISCX-URL2016 : https://www.unb.ca/cic/datasets/url-2016.html'),
 pp('Kaggle Malicious URLs dataset : https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset'),
 pp('Scikit-learn metrics docs; XGBoost documentation; versionning et scripts dans le ZIP.'),
 pp('Ces résultats ne constituent pas une certification de sûreté : le jugement humain reste indispensable.','small')])


def footer(canvas,doc):
 canvas.saveState();w,h=A4;canvas.setFont(FONT,7.6);canvas.setFillColor(colors.HexColor(GRAY));canvas.drawString(40,30,'EMSI | PhishFusion AI V4 | Rapport généré à partir de données réelles');canvas.drawRightString(w-40,30,str(doc.page));canvas.restoreState()
SimpleDocTemplate(str(report),pagesize=A4,rightMargin=40,leftMargin=40,topMargin=44,bottomMargin=48,title='PhishFusion AI - Resultats reels').build(story,onFirstPage=footer,onLaterPages=footer)

# Machine-readable evidence alongside the PDF/PPTX. These values come only from the fitted models.
rows=[]
for lab,values in ms:
 rows.append({'evaluation':'held_out','model':lab,**{k:values[k] for k in ('n_test','accuracy','macro_f1','recall_phishing','precision_phishing','fpr','pr_auc')}})
if fusion:
 for key,label in [('text_only','Paired text only'),('url_only','Paired URL only'),('fusion','Paired fusion')]:
  values=fusion[key]
  rows.append({'evaluation':'paired_external','model':label,**{k:values[k] for k in ('n_test','accuracy','macro_f1','recall_phishing','precision_phishing','fpr','pr_auc')}})
with (OUT/'RESULTATS_MESURES.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['evaluation','model','n_test','accuracy','macro_f1','recall_phishing','precision_phishing','fpr','pr_auc'])
 writer.writeheader();writer.writerows(rows)
(OUT/'PROVENANCE_EXECUTION.json').write_text(json.dumps({'version':'4.0','created_utc':runid,'source_metrics':'models/metrics.json','source_provenance':'data/provenance.json','provenance':prov,'metrics_csv':'docs/RESULTATS_MESURES.csv'},ensure_ascii=False,indent=2),encoding='utf-8')

# Slide deck with same measured values, no synthetic placeholder numbers.
prs=Presentation();prs.slide_width=Inches(13.33);prs.slide_height=Inches(7.5)
P=RGBColor(25,52,81);B=RGBColor(13,114,183);T=RGBColor(21,157,153);G=RGBColor(83,102,122)

def slide(title,lines,footer='EMSI • PhishFusion AI V4 • mesures réelles'):
 s=prs.slides.add_slide(prs.slide_layouts[6]);bg=s.background.fill;bg.solid();bg.fore_color.rgb=RGBColor(250,252,254)
 sh=s.shapes.add_textbox(Inches(.6),Inches(.45),Inches(12.15),Inches(.65));p=sh.text_frame.paragraphs[0];p.text=title;p.font.name='Aptos Display';p.font.bold=True;p.font.size=Pt(29);p.font.color.rgb=P
 bar=s.shapes.add_shape(1,Inches(.65),Inches(1.25),Inches(11.95),Inches(.035));bar.fill.solid();bar.fill.fore_color.rgb=T
 y=1.62
 for item in lines:
  item=str(item)
  h=min(1.0,max(.46,.32+len(item)//68*.25))
  t=s.shapes.add_textbox(Inches(.8),Inches(y),Inches(11.8),Inches(h));tf=t.text_frame;tf.word_wrap=True
  p=tf.paragraphs[0];p.text=item;p.font.size=Pt(18 if len(item)<120 else 15);p.font.name='Aptos';p.font.color.rgb=G
  y+=h+.11
  if y>6.7:break
 f=s.shapes.add_textbox(Inches(.68),Inches(7.06),Inches(11.8),Inches(.25));p=f.text_frame.paragraphs[0];p.text=footer;p.font.size=Pt(10);p.font.color.rgb=G
 return s
slide('01 | PhishFusion AI - EMSI',['Détection du phishing par fusion email + URL','Prototype exécutable • NLP + XGBoost • explications vérifiables','Expérience mesurée : '+runid])
slide('02 | Problématique & objectif',['Attaques par email : textes persuasifs, adresses trompeuses et URLs piégées','Analyser sans visiter les liens et montrer un verdict explicable','Entrée : .eml ou texte + URL ; sortie : scores, indices et PDF'])
slide('03 | Datasets & contrôle qualité',['Emails : '+prov.get('email_source','-'),f"Emails retenus {email_count.get('rows_retained','?')} ; URL retenus {url_count.get('rows_retained','?')}",'URL : '+prov.get('url_source','-'), 'Spam, malware et defacement exclus du label phishing'])
slide('04 | Architecture hybride',['Parsing MIME/HTML → Extraction des liens sans connexion réseau','TF-IDF + régression logistique (baseline texte)','Embeddings LSA + classificateur (NLP amélioré)','XGBoost sur features lexicales URL','Fusion : 65 % texte + 35 % URL, score non calibré'])
slide('05 | Résultats texte',[
 'Baseline TF-IDF : Accuracy '+pct(ms[0][1]['accuracy'])+' ; Macro-F1 '+pct(ms[0][1]['macro_f1']),
 'Embeddings LSA : Accuracy '+pct(ms[1][1]['accuracy'])+' ; Macro-F1 '+pct(ms[1][1]['macro_f1']),
 'Recall phishing (baseline vs LSA) : '+pct(ms[0][1]['recall_phishing'])+' / '+pct(ms[1][1]['recall_phishing']),
 'Holdout texte N = '+str(ms[0][1]['n_test'])])
slide('06 | Résultats URLs',[
 'XGBoost : Accuracy '+pct(ms[2][1]['accuracy'])+' ; Macro-F1 '+pct(ms[2][1]['macro_f1']),
 'Recall phishing '+pct(ms[2][1]['recall_phishing'])+' ; FPR '+pct(ms[2][1]['fpr']),
 'PR-AUC (Average Precision) '+pct(ms[2][1]['pr_auc']),
 'Holdout URL N = '+str(ms[2][1]['n_test'])])
if fusion:
 slide('07 | Ablation réelle email + URL',[
  f"Texte seul : F1 {pct(fusion['text_only']['macro_f1'])}, rappel {pct(fusion['text_only']['recall_phishing'])}",
  f"URL seule : F1 {pct(fusion['url_only']['macro_f1'])}, rappel {pct(fusion['url_only']['recall_phishing'])}",
  f"Fusion : F1 {pct(fusion['fusion']['macro_f1'])}, rappel {pct(fusion['fusion']['recall_phishing'])}",
  'Couples retenus : '+str(fusion['fusion']['n_test'])+' ; annotations héritées des emails'])
else:
 slide('07 | Ablation : non mesurée',['Aucun corpus apparié suffisamment fiable et distinct du train n’a pu être constitué.','Les trois méthodes d’inférence sont implémentées ; absence de métrique de fusion réelle.','Ne pas confondre simulation de fusion et validation expérimentale.'])
slide('08 | Démonstration de 7 minutes',['1. Ouvrir interface Gradio locale et importer exemple_legitime.eml','2. Importer exemple_phishing.eml, afficher score texte/URL/fusion','3. Montrer indices, URL défanguées et rapport PDF','4. Afficher matrices, FPR/Recall et limite des labels'])
slide('09 | Limites, sécurité et conclusion',['URL jamais ouvertes ; aucune requête DNS / HTTP sur des cibles tierces','Données historiques + labels d’origine : généralisation non garantie',
 'ISCX-URL2016 original utilisé : '+str(prov.get('ISCX_2016_original_used','non vérifié')),
 'Utiliser PhishFusion AI comme aide à la décision, pas filtre certifié.'])
ppt=OUT/'Presentation_PFA_PhishFusion_AI_RESULTATS_REELS.pptx';prs.save(ppt)
print('RAPPORT GENERE',report,'size',report.stat().st_size)
print('PRESENTATION GENEREE',ppt,'size',ppt.stat().st_size)
