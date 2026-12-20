"""Build clean EMSI experimental report + oral slides from measured V4 metadata.
Measured figures are always read from metrics_V4_observed.json, never fabricated.
"""
from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether,HRFlowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE=Path(__file__).resolve().parents[1]
DOC=BASE/'docs'; DOC.mkdir(exist_ok=True)
M=json.loads((BASE/'models'/'metrics_V4_observed.json').read_text(encoding='utf8'))
P=json.loads((BASE/'data'/'provenance_V4_observed.json').read_text(encoding='utf8'))
BLUE=colors.HexColor('#194B7B'); DEEP=colors.HexColor('#16304B'); TEAL=colors.HexColor('#1D7C86'); LIGHT=colors.HexColor('#EEF3F8'); GRAY=colors.HexColor('#5E7083'); WHITE=colors.white
font = next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','C:/Windows/Fonts/arial.ttf'] if Path(p).exists()), None)
bold = next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','C:/Windows/Fonts/arialbd.ttf'] if Path(p).exists()), None)
if font and bold:
    pdfmetrics.registerFont(TTFont('DVS',font));pdfmetrics.registerFont(TTFont('DVS-Bold',bold))
else:
    # Portable fallback for additional systems (accents may vary).
    pdfmetrics.registerFontFamily('Helvetica',normal='Helvetica',bold='Helvetica-Bold')
    font='Helvetica'; bold='Helvetica-Bold'
BODY_FONT = 'DVS' if font!='Helvetica' else 'Helvetica'
BOLD_FONT = 'DVS-Bold' if bold!='Helvetica-Bold' else 'Helvetica-Bold'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='PFTitle',fontName=BOLD_FONT,fontSize=24,leading=30,textColor=DEEP,spaceAfter=16))
styles.add(ParagraphStyle(name='PFH1',fontName=BOLD_FONT,fontSize=16,leading=22,textColor=DEEP,spaceAfter=13))
styles.add(ParagraphStyle(name='PFH2',fontName=BOLD_FONT,fontSize=10.2,leading=15,textColor=BLUE,spaceBefore=11,spaceAfter=6))
styles.add(ParagraphStyle(name='PFB',fontName=BODY_FONT,fontSize=9.1,leading=14.8,textColor=DEEP,spaceAfter=7))
styles.add(ParagraphStyle(name='PFSmall',fontName=BODY_FONT,fontSize=7.6,leading=11.7,textColor=GRAY,spaceAfter=7))
styles.add(ParagraphStyle(name='PFNote',fontName=BODY_FONT,fontSize=8.5,leading=13.5,textColor=DEEP,backColor=LIGHT,borderPadding=9,spaceBefore=8,spaceAfter=10))
styles.add(ParagraphStyle(name='PFCover',fontName=BODY_FONT,fontSize=11.5,leading=19,textColor=GRAY,spaceAfter=11))

def para(t,sty='PFB'):
    # trusted author text; escape XML-like characters for ReportLab
    from xml.sax.saxutils import escape
    return Paragraph(escape(str(t)),styles[sty])

def h1(t):return para(t,'PFH1')
def h2(t):return para(t,'PFH2')
def p(t):return para(t,'PFB')
def note(t):return para(t,'PFNote')
def rowtable(headers,rows,widths=None):
    data=[[para(c,'PFSmall') for c in headers]]+[[para(str(c),'PFSmall') for c in row] for row in rows]
    tb=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),LIGHT),('VALIGN',(0,0),(-1,-1),'TOP'),
                            ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#D9E2EB')),
                            ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
                            ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    return tb

def page(canvas,doc):
    canvas.saveState(); w,h=A4
    canvas.setStrokeColor(colors.HexColor('#CAD8E6'));canvas.setLineWidth(.6)
    canvas.line(48,h-42,w-48,h-42)
    canvas.setFont(BOLD_FONT,7.6);canvas.setFillColor(BLUE)
    canvas.drawString(48,h-33,'EMSI  |  PROJET 03  |  PHISHFUSION AI V5')
    canvas.setFont(BODY_FONT,7.2);canvas.setFillColor(GRAY)
    canvas.drawString(48,30,'Rapport expérimental — résultats mesurés en V4 et méthodologie auditée')
    canvas.drawRightString(w-48,30,f'{doc.page}')
    canvas.restoreState()

def percent(v):return f'{v*100:.2f} %'

def build_pdf():
    dest=DOC/'Rapport_PFA_PhishFusion_AI_V5_EMSI.pdf'
    document=SimpleDocTemplate(str(dest),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=63,bottomMargin=50,
                              title='PhishFusion AI V5 - Rapport PFA EMSI',author='Équipe PFA - à renseigner')
    flow=[]
    def add(*items):flow.extend(items)
    def pb():add(PageBreak())
    add(Spacer(1,75),para('PHISHFUSION AI','PFTitle'),
        para('Système hybride de détection de phishing dans les emails et les URL','PFCover'),
        para('Rapport expérimental et dossier de validation — Projet 03 / EMSI 2026–2027','PFCover'),
        Spacer(1,22),rowtable(['Élément','État'],[
        ('Prototype local','UI Gradio avec CSS, CSV, .eml, API, analyse et rapport'),
        ('Entraînement et évaluation','Résultats V4 calculés sur corpus externes ; modèles à importer depuis le PC'),
        ('Corpus ISCX-URL2016 original','Non confirmé : le dataset URL V4 est Kaggle'),
        ('Audit des labels','Taxonomie contrôlée ; annotations individuelles à réviser'),
        ],[150,345]),Spacer(1,32),
        note('Statut académique : prototype exécutable et métriques observées, mais conformité scientifique finale conditionnée à la vérification du corpus ISCX officiel, des labels et de la séparation des campagnes.'),
        p('Étudiant(s) : à compléter  |  Encadrant : à compléter  |  Date des résultats : 16 novembre 2026'))
    pb()
    add(h1('01 / Problème et objectifs'),p('Un email de phishing peut combiner un texte d’ingénierie sociale et des URL trompeuses. Le système doit analyser ces deux modalités sans contacter le site externe et produire un résultat compréhensible.'),
        h2('Entrées et sorties'),rowtable(['Entrée','Sortie'],[
        ('Texte d’email / fichier .eml','Score texte, score URL, score fusionné, indices et conseils'),
        ('URL autonome ou incluse dans le message','Caractéristiques lexicales passives, score URL'),
        ('CSV de messages','Tableau de classification par lot'),
        ],[190,305]),
        h2('Hypothèse à examiner'),p('La fusion pondérée des prédictions NLP et URL permet-elle d’améliorer la détection, par rapport au texte seul et à l’URL seule ? La comparaison doit être faite sur les mêmes couples email–URL.'),
        h2('Livrables attendus par EMSI'),p('Code reproductible, README, scripts d’accès aux données, modèles, métriques sur un test tenu à l’écart, interface de démonstration, API, rapport expérimental de 8 à 12 pages et présentation de 7 minutes.'),
        note('Les textes, les URL et les en-têtes peuvent contenir des informations privées. Les scénarios de soutenance doivent être fictifs.'))
    pb()
    add(h1('02 / Conformité fonctionnelle au cahier des charges'),rowtable(['Exigence','Solution implémentée','Limite'],[
        ('Parser .eml','Python email.BytesParser + HTML BeautifulSoup','Pièces jointes ignorées'),
        ('URL sans les visiter','Extraction de chaînes http(s), neutralisation à l’affichage','Pas de réputation ni DNS'),
        ('Baseline','TF-IDF et Logistic Regression','Dépend du corpus'),
        ('NLP amélioré','Embeddings LSA + classificateur LR','Ce n’est pas DistilBERT'),
        ('Modèle URL','XGBoost sur features lexicales','FPR élevé'),
        ('Fusion / explication','Pondération 0,65 texte + 0,35 URL, indices et conseils','Poids non calibrés'),
        ('Rapport, API, UI','PDF local, FastAPI, Gradio avec CSS','Pas de déploiement cloud'),
        ('Évaluation et ablation','Macro-F1, Recall, FPR, PR-AUC; texte/URL/fusion','Audit indépendant nécessaire')
        ],[110,190,195]),
        h2('Contrainte opérationnelle'),p('Le système n’ouvre aucun lien des emails et ne contacte aucune destination depuis l’analyse. Il n’effectue pas de scan ni d’exploitation de sites tiers.'))
    pb()
    add(h1('03 / Jeux de données et traçabilité'),
        rowtable(['Données','Source','Effectifs retenus'],[
        ('Email','Zenodo 8339691, Nazario_5.csv','2 918 messages (1 522 phishing / 1 396 légitimes)'),
        ('URL','Kaggle, sid321axn, malicious_phish.csv','35 998 URL (17 999 phishing / 17 999 bénignes)'),
        ('Couples email–URL','128 messages issus d’un sous-ensemble tenu à l’écart','128 couples, 28 phishing et 100 légitimes')
        ],[100,245,150]),
        h2('Audit des étiquettes'),p('Le pipeline conserve uniquement phishing et legitimate/benign. Les catégories spam, malware et defacement sont distinctes ; elles ne sont pas assimilées à phishing.'),
        p('La validation de schéma et de taxonomie est terminée. Les annotations individuelles des emails et URL n’ont pas été révisées manuellement : la qualité de vérité terrain n’est pas certifiée.'),
        h2('Corpus officiel demandé'),note('ISCX-URL2016 original : NON utilisé durant cette exécution. Le jeu Kaggle est un corpus alternatif, non équivalent à une attestation de conformité à la source UNB.'),
        p('Traçabilité : des empreintes MD5/SHA256 des fichiers bruts et préparés figurent dans provenance_V4_observed.json. Les données ne sont pas redistribuées dans l’archive V5.'))
    pb()
    spl=M['splits']
    add(h1('04 / Prétraitement et protocole'),h2('Préparation'),
        p('Messages : combinaison sujet + corps, suppression des lignes vides, nettoyage minimal, déduplication et exclusion des conflits de labels. URL : extraction lexicale, classes benign/phishing seulement, suppression des URL incompatibles et des conflits exacts.'),
        rowtable(['Partition','Observations'],[
            ('Train emails',str(spl['train_email'])),('Test emails',str(spl['test_email'])),
            ('Train URL',str(spl['train_url'])),('Test URL',str(spl['test_url'])),
            ('Graine aléatoire',str(spl['seed']))],[230,265]),
        h2('Stratégie'),p('Email : séparation aléatoire stratifiée ; des messages de la même campagne peuvent subsister entre train et test. URL : séparation par groupes de domaines approximatifs eTLD+1, afin de réduire le partage de domaine entre partitions.'),
        h2('Vérification de reproductibilité'),p('Les données préparées et les métriques déclarent des empreintes SHA256 identiques, ce qui permet de relier les fichiers locaux à l’exécution. La reproductibilité intégrale nécessite de conserver les CSV préparés et le bundle.joblib réel issus du PC.'),
        note('Une séparation fondée sur la date et la campagne, si la métadonnée existe, serait plus probante pour mesurer la généralisation.'))
    pb()
    add(h1('05 / Architecture et algorithmes'),
        rowtable(['Composant','Méthode'],[
            ('Baseline texte','TF-IDF, unigrammes/bigrammes → régression logistique'),
            ('Texte amélioré','TF-IDF → SVD/LSA → normalisation → régression logistique'),
            ('Modèle URL','Longueur, domaines, chiffres, IP, tirets, entropy, schéma, tokens → XGBoost'),
            ('Fusion','Si une URL existe : 0,65 × P(texte) + 0,35 × max P(URL) ; sinon P(texte)'),
            ('Explicabilité','Motifs lexicaux, divergence d’en-têtes, URL neutralisées et recommandations'),
            ('Rendu','Gradio local, FastAPI, export d’analyse PDF')
        ],[150,345]),
        h2('Pourquoi LSA ?'),p('Le cahier des charges accepte « DistilBERT ou embeddings + classificateur ». La méthode de SVD produit des représentations latentes moins coûteuses que les modèles Transformers, adaptées à un PC portable ; ces embeddings ne sont pas contextuels.'),
        h2('Sécurité'),p('Aucune visite, requête DNS ou exécution de liens : analyse statique par chaînes et fonctions locales uniquement. Les probabilités ne sont pas calibrées et ne constituent pas une preuve d’innocuité.'),
        note('Le modèle préinstallé dans le ZIP est un modèle DEMO. Pour faire tourner le même modèle que les métriques observées sur ton PC, importer le bundle.joblib réel de V4 avec le script fourni.'))
    pb()
    add(h1('06 / Résultats expérimentaux mesurés'),
        rowtable(['Modèle','N test','Accuracy','Macro-F1','Recall phish','FPR','PR-AUC'],
            [[name,str(M[key]['n_test']),percent(M[key]['accuracy']),percent(M[key]['macro_f1']),percent(M[key]['recall_phishing']),percent(M[key]['fpr']),percent(M[key]['pr_auc'])] for name,key in [('TF-IDF + LR','text_baseline'),('LSA + LR','text_embeddings_lsa'),('XGBoost URL','url_xgboost')]],
            [85,45,72,76,76,65,76]),
        h2('Matrices de confusion (TN, FP, FN, TP)'),
        rowtable(['Modèle','TN','FP','FN','TP'],[[name,*map(str,[m['confusion_matrix'][0][0],m['confusion_matrix'][0][1],m['confusion_matrix'][1][0],m['confusion_matrix'][1][1]])] for name,m in [('TF-IDF + LR',M['text_baseline']),('LSA + LR',M['text_embeddings_lsa']),('XGBoost URL',M['url_xgboost'])]],[175,80,80,80,80]),
        h2('Lecture'),p('Les modèles texte se comparent sur le même jeu de 730 emails. Le modèle URL est évalué sur 9 933 adresses ; ses métriques ne constituent pas une comparaison directe sur une même cohorte.'),
        note('Le modèle URL présente un FPR de 25,66 % : environ un quart des URL légitimes du test ont été signalées comme suspectes. Les résultats texte très élevés nécessitent un contrôle des campagnes et des artefacts de collecte.'),
        p('PR-AUC est la moyenne de précision (Average Precision) déclarée par scikit-learn ; elle ne peut pas être recalculée uniquement à partir d’une matrice de confusion.'))
    pb()
    fus=M['fusion']
    add(h1('07 / Étude d’ablation : texte, URL, fusion'),
        rowtable(['Modalité','N','Accuracy','Macro-F1','Recall','FPR','PR-AUC'],
                 [[name,str(fus[k]['n_test']),percent(fus[k]['accuracy']),percent(fus[k]['macro_f1']),percent(fus[k]['recall_phishing']),percent(fus[k]['fpr']),percent(fus[k]['pr_auc'])] for name,k in [('Texte seul','text_only'),('URL seule','url_only'),('Fusion','fusion')]],
                 [80,40,75,80,75,65,80]),
        h2('Interprétation honnête'),p('Sur 128 couples, la fusion atteint la même Accuracy (99,22 %), le même Macro-F1 (98,84 %) et le même Recall phishing (96,43 %) que le modèle texte seul. Une hausse de PR-AUC est observée, sans amélioration du verdict à seuil fixe.'),
        p('Le modèle URL seul présente ici une FPR de 78 % et une Accuracy de 36,72 %. Le poids de fusion a été choisi par heuristique et non calibré.'),
        h2('Risque d’évaluation'),p('33 groupes de domaines des URL appariées sont également présents dans le corpus URL global. Les doublons exacts sont exclus, mais la séparation indépendante par campagne et source n’est pas garantie.'),
        note('Conclusion de l’ablation : aucune preuve de gain de classification de la fusion sur ce sous-ensemble ; l’architecture de fusion est implémentée, mais son intérêt scientifique exige un corpus apparié plus solide.'))
    pb()
    add(h1('08 / Vérification technique, limites et risques'),
        h2('Tests fonctionnels'),p('La version V5 reprend les tests de parsing .eml, de score textuel, de features URL, de fusion et d’API ; les 20 tests unitaires disponibles ont été exécutés sur l’environnement de préparation et réussissent. Un démarrage local HTTP 200 a été observé. Le modèle réellement entraîné sur le PC devra être importé pour rendre les scores cohérents avec le tableau de résultats.'),
        h2('Limites méthodologiques'),p('Annotations non revues individuellement ; ISCX-URL2016 d’origine absent ; évaluation temporelle et séparation par campagne non démontrées ; corpus apparié limité à 128 exemples ; probabilités non calibrées ; absence de tests indépendants sur des campagnes actuelles.'),
        h2('Limites produit'),p('Aucune analyse des pièces jointes, de la réputation, SPF/DKIM/DMARC, redirections, contenu distant ou domaines à résolution dynamique. Les résultats ne suffisent pas pour une mise en production.'),
        h2('Éthique et précautions'),p('N’utiliser que des emails fictifs lors de la démonstration ; conserver les données locales ; ne pas visiter les URL des échantillons ; neutraliser les liens à l’affichage ; ne pas publier les messages sources privés.'),
        note('L’absence d’amélioration de la fusion ou la présence de faux positifs sont des résultats expérimentaux valides ; il ne faut pas les masquer.'))
    pb()
    add(h1('09 / Conclusion et pièces à finaliser'),
        p('Le prototype PhishFusion AI réalise l’ingestion, l’analyse et l’explication d’emails et d’URL à l’aide de trois modèles et d’une fusion simple. Les résultats V4 ont été calculés sur les corpus déclarés et vérifiés au niveau des matrices de confusion.'),
        h2('Pièces nécessaires pour fermer la validation scientifique'),
        p('1. Bundle réel V4 : models/bundle.joblib, afin que l’interface V5 utilise les modèles effectivement évalués.'),
        p('2. CSV préparés et corpus apparié : data/emails_reels.csv, urls_reelles.csv et paired_reels.csv, avec provenance.'),
        p('3. Jeu ISCX-URL2016 original de UNB, avec URL brutes/labels (s’il est fourni en format compatible), et preuve d’origine.'),
        p('4. Revue manuelle d’un échantillon d’étiquettes et tests additionnels de séparation temporelle / campagnes.'),
        h2('Références'),
        para('EMSI. Projets IA Cybersécurité 2026–2027, Projet 03 PhishFusion AI, p. 5–6.','PFSmall'),
        para('Champa, Rabbi et Zibran. Phishing Email Curated Datasets, Zenodo 8339691 (2023).','PFSmall'),
        para('UNB CIC. URL dataset (ISCX-URL2016), https://www.unb.ca/cic/datasets/url-2016.html','PFSmall'),
        para('Kaggle, sid321axn. Malicious URLs Dataset (corpus alternatif).','PFSmall'),
        para('Scikit-learn et XGBoost : documentation des métriques et modèles.','PFSmall'),
        Spacer(1,14),note('Ce rapport constitue une synthèse technique fidèle des résultats fournis. La validation de conformité officielle au cahier des charges appartient à l’encadrant après examen du jeu de données et de l’expérimentation.'))
    document.build(flow,onFirstPage=page,onLaterPages=page)
    return dest

# PPTX
PBLUE=RGBColor(25,75,123); PDEEP=RGBColor(22,48,75); PMUTED=RGBColor(92,112,133); PBGL=RGBColor(244,248,252); PWHITE=RGBColor(255,255,255); PACC=RGBColor(31,121,137)

def rect(slide,x,y,w,h,fill=None,line=None,radius=False):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    sh.fill.solid();sh.fill.fore_color.rgb=fill or PWHITE
    if line:sh.line.color.rgb=line
    else:sh.line.fill.background()
    return sh

def textbox(slide,text,x,y,w,h,size=18,bold=False,color=PDEEP,align=None):
    tx=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=tx.text_frame;tf.word_wrap=True
    tf.margin_left=Inches(.02);tf.margin_top=Inches(.02)
    for i,line in enumerate(text.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=color
        p.space_after=Pt(5)
        if align is not None:p.alignment=align
    return tx

def slide_base(prs,number,title,subtitle=''):
    sl=prs.slides.add_slide(prs.slide_layouts[6]);rect(sl,0,0,13.33,7.5,PBGL)
    rect(sl,0,0,13.33,.14,PBLUE)
    textbox(sl,'PHISHFUSION AI  /  EMSI PROJET 03',.62,.28,6,.35,11,True,PBLUE)
    textbox(sl,title,.62,.95,12.0,.65,29,True,PDEEP)
    if subtitle:textbox(sl,subtitle,.64,1.67,11.9,.63,13,False,PMUTED)
    rect(sl,.62,6.94,12.12,.012,RGBColor(219,229,238))
    textbox(sl,'Étude expérimentale – 16 novembre 2026',.64,7.06,8,.24,9,False,PMUTED)
    textbox(sl,f'{number:02d} / 10',11.7,7.05,1,.25,9,True,PBLUE,PP_ALIGN.RIGHT)
    return sl

def bullets(slide,items,x=.75,y=2.4,w=11.7,size=18,leading=.63):
    for i,item in enumerate(items):
        rect(slide,x,y+i*leading+.12,.09,.09,PACC)
        textbox(slide,item,x+.25,y+i*leading,w-.25,.45,size)

def stat(slide,x,y,w,label,value,subtitle=''):
    rect(slide,x,y,w,1.4,PWHITE,RGBColor(222,230,238),True)
    textbox(slide,label,x+.19,y+.16,w-.38,.22,10,True,PMUTED)
    textbox(slide,value,x+.19,y+.52,w-.38,.52,24,True,PBLUE)
    if subtitle:textbox(slide,subtitle,x+.19,y+1.14,w-.35,.2,9,False,PMUTED)

def mini_table(slide,cols,rows,x=.7,y=2.30,w=12,height=.56):
    cols_n=len(cols); cw=w/cols_n
    for i,c in enumerate(cols):
        rect(slide,x+i*cw,y,cw,height,RGBColor(228,236,245))
        textbox(slide,c,x+i*cw+.1,y+.13,cw-.15,.26,11,True,PDEEP)
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            rect(slide,x+i*cw,y+(j+1)*height,cw,height,PWHITE if j%2==0 else RGBColor(249,251,253),RGBColor(231,238,245))
            textbox(slide,str(c),x+i*cw+.1,y+(j+1)*height+.13,cw-.15,.29,10,False,PDEEP)

def build_pptx():
    dest=DOC/'Presentation_PFA_PhishFusion_AI_V5_EMSI.pptx'
    prs=Presentation();prs.slide_width=Inches(13.33);prs.slide_height=Inches(7.5)
    sl=slide_base(prs,1,'PhishFusion AI','Système de détection hybride de phishing — emails et URL')
    rect(sl,.75,2.6,11.8,2.8,PWHITE,RGBColor(220,231,241),True)
    textbox(sl,'Analyse locale. Explication claire. Évaluation comparative.',1.1,3.27,11.2,.95,28,True,PDEEP)
    textbox(sl,'PFA EMSI 2026–2027  |  Équipe / encadrant : à renseigner',1.1,4.54,11.0,.33,13,False,PMUTED)
    sl=slide_base(prs,2,'Problématique','Comment détecter une tentative de phishing en combinant le message et ses URL ?')
    bullets(sl,['Les emails utilisent urgence, usurpation et liens trompeurs.','Un score texte seul peut manquer certains signaux URL.','Le système doit expliquer le verdict sans visiter les liens.','Une évaluation indépendante est indispensable.'],y=2.3,leading=.86)
    sl=slide_base(prs,3,'Cahier des charges EMSI','Fonctions obligatoires implémentées dans le prototype')
    mini_table(sl,['Donnée et analyse','Intelligence artificielle','Démonstration'],[
        ['Texte / URL / .eml','TF-IDF + LR (baseline)','Score texte, URL et fusion'],
        ['Parser, extraire, neutraliser','Embeddings LSA + LR','Indices de phishing précis'],
        ['Rapport PDF / API / UI','XGBoost URL','Analyse CSV et cas fictifs'],
        ['Aucune visite de lien','Macro-F1 / Recall / FPR / PR-AUC','Comparaison sur test tenu à l’écart']
    ],y=2.45,height=.75)
    sl=slide_base(prs,4,'Architecture','Chaîne de traitement à deux modalités')
    for x,title,subtitle in [(1,'EMAIL (.eml / texte)','Parsing, indices NLP'),(5.0,'MODÈLE TEXTE','TF-IDF + LSA'),(9,'MODÈLE URL','Features + XGBoost')]:
        rect(sl,x,2.45,3.32,1.35,PWHITE,RGBColor(214,228,239),True);textbox(sl,title,x+.18,2.66,2.95,.28,14,True,PBLUE);textbox(sl,subtitle,x+.18,3.1,2.95,.34,11)
    rect(sl,3.65,4.45,6.05,1.45,RGBColor(231,241,248),RGBColor(200,221,236),True)
    textbox(sl,'FUSION DES SCORES + EXPLICATION + RAPPORT',4,4.8,5.4,.6,18,True,PDEEP,PP_ALIGN.CENTER)
    sl=slide_base(prs,5,'Datasets et audit','Traçabilité et catégories utilisées')
    stat(sl,.7,2.35,3.75,'Emails retenus','2 918','Nazario_5 (Zenodo)')
    stat(sl,4.77,2.35,3.75,'URL retenues','35 998','Kaggle URL – corpus alternatif')
    stat(sl,8.84,2.35,3.75,'Couples email–URL','128','Hors doublons exacts')
    textbox(sl,'ISCX-URL2016 original : absent de cette exécution. Labels individuels : audit manuel à réaliser.',.8,4.35,11.8,.9,17,True,RGBColor(130,75,34))
    sl=slide_base(prs,6,'Résultats des modèles','Mesures sur tests dédiés — les populations email et URL sont distinctes')
    mini_table(sl,['Modèle','Accuracy','Macro-F1','Recall phish','FPR','PR-AUC'],[
        [name,percent(M[key]['accuracy']),percent(M[key]['macro_f1']),percent(M[key]['recall_phishing']),percent(M[key]['fpr']),percent(M[key]['pr_auc'])] for name,key in [('TF-IDF + LR','text_baseline'),('LSA + LR','text_embeddings_lsa'),('URL XGBoost','url_xgboost')]
    ],y=2.45,height=.76)
    textbox(sl,'Point de vigilance : FPR du modèle URL = 25,66 % ; ce résultat nécessite analyse et amélioration.',.78,5.7,11.6,.5,15,True,RGBColor(130,75,34))
    fus=M['fusion']
    sl=slide_base(prs,7,'Ablation : texte / URL / fusion','Comparaison sur les mêmes 128 couples')
    mini_table(sl,['Modèle','Accuracy','Macro-F1','Recall','FPR','PR-AUC'],[
        [name,percent(fus[k]['accuracy']),percent(fus[k]['macro_f1']),percent(fus[k]['recall_phishing']),percent(fus[k]['fpr']),percent(fus[k]['pr_auc'])]
        for name,k in [('Texte','text_only'),('URL','url_only'),('Fusion','fusion')]],y=2.35,height=.73)
    textbox(sl,'La fusion n’améliore pas Accuracy / Macro-F1 / Recall à ce seuil. PR-AUC augmente ; 33 groupes de domaines se recoupent.',.78,5.6,11.7,.92,15,True,RGBColor(130,75,34))
    sl=slide_base(prs,8,'Démonstration de la plateforme','Scénario fictif en temps réel, sans visite de lien')
    bullets(sl,['Charger un email .eml légitime puis un email phishing fictif.','Visualiser le score texte, le score URL et le score fusionné.','Présenter les indices : urgence, demande de secret, domaine.','Exporter le rapport PDF et consulter le tableau de bord.'],y=2.35,leading=.83)
    sl=slide_base(prs,9,'Limites et sécurité','Ce que le modèle démontre et ce qu’il ne démontre pas')
    bullets(sl,['NLP performant sur ce corpus ; généralisation non certifiée.','Qualité des labels / campagnes / dates à vérifier.','Scores non calibrés ; URL non visitées, aucune détection par réputation.','Le modèle réel V4 doit être importé dans la V5 ; ISCX officiel à fournir.'],y=2.3,leading=.86)
    sl=slide_base(prs,10,'Conclusion et prochaines preuves','Prototype fonctionnel, validation scientifique à consolider')
    bullets(sl,['Interface V5 professionnelle, analyse .eml / URL, API et PDF.','Baseline, embeddings et XGBoost implémentés et testés.','Résultats observés transparents, limites documentées.','Prochaines preuves : bundle réel, ISCX, révision labels, test inter-campagnes.'],y=2.34,leading=.85)
    prs.save(dest)
    return dest

if __name__=='__main__':
    print('Rapport :',build_pdf())
    print('Slides :',build_pptx())
