"""Regenerate concise 10-page academic PDF and 10-slide presentation for EMSI V3.
Requires reportlab and python-pptx; no files fetched from internet.
"""
from __future__ import annotations
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,PageBreak,Paragraph,Spacer,Table,TableStyle,HRFlowable,KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs';OUT.mkdir(exist_ok=True)
NAVY='#102F50'; BLUE='#1771BD'; TEAL='#08A6A3'; GREY='#526379';LIGHT='#EEF4F9'; AMBER='#AE6814'
FONT='Helvetica'
for path in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','C:/Windows/Fonts/arial.ttf']:
    if Path(path).exists():
        pdfmetrics.registerFont(TTFont('V3Font',path));FONT='V3Font';break

s_title=ParagraphStyle('tit',fontName=FONT,fontSize=20,leading=25,textColor=colors.HexColor(NAVY),spaceAfter=14)
s_h=ParagraphStyle('heading',fontName=FONT,fontSize=14.5,leading=20,textColor=colors.HexColor(BLUE),spaceBefore=14,spaceAfter=8)
s_body=ParagraphStyle('body',fontName=FONT,fontSize=10.65,leading=17.2,textColor=colors.HexColor(NAVY),spaceAfter=7)
s_small=ParagraphStyle('small',fontName=FONT,fontSize=9.35,leading=14.4,textColor=colors.HexColor(GREY),spaceAfter=5)
s_label=ParagraphStyle('label',fontName=FONT,fontSize=9.4,leading=15,textColor=colors.HexColor(BLUE),spaceAfter=6)

def p(x,small=False):return Paragraph(x,s_small if small else s_body)
def h(x):return Paragraph(x,s_h)
def bullet(x):return p('&#8226;  '+x)

def table(rows,widths=None,head=True):
    converted=[[Paragraph(str(cell),s_small) for cell in row] for row in rows]
    t=Table(converted,colWidths=widths,repeatRows=1 if head else 0,hAlign='LEFT')
    styles=[('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,-1),(-1,-1),.7,colors.HexColor('#DCE6F0')),('INNERGRID',(0,0),(-1,-1),.3,colors.HexColor('#E4EBF3')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]
    if head:styles += [('BACKGROUND',(0,0),(-1,0),colors.HexColor(LIGHT))]
    t.setStyle(TableStyle(styles));return t

story=[]
def page(title,paras):
    if story:story.append(PageBreak())
    story.append(Paragraph(title,s_title));story.append(HRFlowable(width='100%',thickness=1.1,color=colors.HexColor(TEAL),spaceAfter=15))
    story.extend(paras)

def footer(c,doc):
    c.saveState();w,h=A4
    c.setStrokeColor(colors.HexColor('#DDE6EF'));c.line(42,39,w-42,39)
    c.setFont(FONT,7.4);c.setFillColor(colors.HexColor(GREY))
    c.drawString(42,28,'EMSI | PhishFusion AI V3 | Rapport expérimental préparatoire')
    c.drawRightString(w-42,28,f'{doc.page}')
    c.restoreState()

page('01  |  PhishFusion AI V3',[
    Spacer(1,6),h('Analyseur hybride de phishing : email + URL + explication'),
    p('<b>Projet 03 — Cahier des charges EMSI, contrôle continu 2026–2027.</b>'),
    p('<b>Objectif :</b> concevoir un analyseur qui combine des signaux de phishing dans le texte et les URL, fournit un score indicatif et justifie le verdict sans visiter les liens.'),
    table([['Entrée','Traitement','Sortie'],['Email .eml / texte + URL','Parser, NLP, analyse URL, fusion','Verdict, score, indices et rapport PDF']],widths=[150,181,180]),
    h('Livrables remis'),
    bullet('Application Gradio et interface Streamlit optionnelle, API FastAPI locale, modèle de démonstration et scripts d’apprentissage.'),
    bullet('Code source, README reproductible, exemples .eml/CSV, tests automatisés et support de soutenance.'),
    bullet('Rapport préparatoire de 10 pages et slides de démonstration pour 7 minutes.'),
    h('Statut scientifique au moment de la livraison'),
    p('<b>Important :</b> la démo utilise un corpus <b>synthétique</b> et un modèle local. Les résultats sur données publiques réelles, l’audit des labels et l’évaluation d’ablation externe sont à réaliser. Aucun score de démo ne doit être présenté comme une performance opérationnelle.'),
    p('Auteur / groupe : à compléter. Encadrant : à compléter. Établissement : EMSI.',small=True)
])
page('02  |  Spécifications et périmètre',[
    h('Exigences obligatoires vérifiées dans le code'),
    table([['Exigence du cahier','Module / vérification'],
    ['Lire .eml, texte et URL','parse_eml, extract_urls, UI et API'],
    ['Calculer score texte et URL','TF-IDF/LR ; LSA/LR ; XGBoost lexical'],
    ['Fusionner et expliquer','Score pondéré, signaux, conseils, PDF'],
    ['Produire un rapport','src/reporting.py'],
    ['Mesurer et comparer','src/metrics.py, train.py, dashboard'],
    ['Démontrer sans scan tiers','Exemples fictifs, hôtes réservés à la documentation']],widths=[205,306]),
    h('Périmètre explicite'),
    bullet('Pas de navigation vers les URL extraites, pas de DNS ou de visite des pages. Les adresses apparaissent sous forme défanguée dans les rapports.'),
    bullet('Pas d’analyse de fichiers joints, de réputation ni de vérification cryptographique SPF/DKIM/DMARC.'),
    bullet('GenAI pour reformuler les explications : <b>facultative</b> selon la fiche, non utilisée pour garantir que les signaux restent vérifiables.'),
    p('Les technologies indiquées dans le cahier sont une stack possible ; deux interfaces sont proposées : Streamlit et Gradio. Les deux exécutent le même moteur Python.')
])
page('03  |  Architecture technique',[
    h('Chaîne de traitement'),
    table([['Étape','Fonction'],
    ['1. Acquisition','Texte, URL additionnelle, fichier MIME .eml ou CSV'],
    ['2. Parsing sûr','Email standard, body texte/HTML, extraction href (sans connexion réseau)'],
    ['3. Modèles texte','Baseline TF-IDF+LR ; embeddings latents LSA+LR'],
    ['4. Modèle URL','Caractéristiques lexicales numériques + XGBoost'],
    ['5. Fusion','0,65 × score texte + 0,35 × score URL maximum'],
    ['6. Interprétation','Indices observables, recommandations et verdict non définitif'],
    ['7. Sortie','Interface, CSV résultat, rapport PDF et API']],widths=[150,361]),
    h('Modules et dépendances'),
    p('`src/analysis.py` réalise l’analyse passive et les signaux. `train.py` entraîne et évalue trois modèles. `src/datasets.py` valide les labels. `src/quality.py` examine les groupes de domaine et la fuite potentielle. `api.py` offre les endpoints locaux et `app.py`/`streamlit_app.py` gèrent les interfaces.'),
    p('Les modèles sont chargés depuis un bundle joblib généré dans le projet. Un fichier joblib d’origine inconnue ne doit jamais être importé.'),
    h('Compromis environnement'),
    p('L’approche NLP LSA évite le téléchargement d’un Transformer lourd et reste adaptée à un ordinateur Windows à ressources limitées. LSA est une représentation latente ; elle ne prétend pas être DistilBERT.')
])
page('04  |  Données et traçabilité',[
    h('Sources prévues'),
    table([['Modalité','Jeu proposé','Précaution'],
    ['URLs','ISCX-URL2016 (UNB CIC)','Classes benign et phishing seulement ; demande officielle de téléchargement'],
    ['Emails','Corpus public étiqueté + scénarios fictifs','Vérifier les droits, les erreurs de labels et la distinction spam / phishing'],
    ['Couples pour fusion','Corpus indépendant email+URL','Étiquettes cohérentes et absence de doublons avec données d’entraînement']],widths=[82,153,276]),
    h('Garde-fous de labellisation'),
    bullet('Un email « spam » n’est pas automatiquement du phishing ; les labels ambigus sont exclus.'),
    bullet('Un URL malware ou defacement n’est pas automatiquement un URL de phishing ; seules les classes explicitement désignées entrent dans le modèle binaire.'),
    bullet('Le script élimine les doublons normalisés et les textes identiques avec labels contradictoires.'),
    bullet('Une provenance JSON documente source, licence, date et vérification avant mode réel.'),
    h('Accès et disponibilité'),
    p('ISCX-URL2016 est accessible depuis la page officielle UNB via formulaire. Le projet contient un convertisseur de listes brutes, mais <b>pas le jeu officiel</b>. Un script peut télécharger un corpus email public candidat de 52 Mo depuis HuggingFace, sans en approuver automatiquement les étiquettes.'),
    p('Références : unb.ca/cic/datasets/url-2016.html ; huggingface.co/datasets/zefang-liu/phishing-email-dataset',small=True)
])
page('05  |  Méthodes de Machine Learning',[
    h('Texte : baseline et embeddings'),
    bullet('<b>Baseline :</b> vectorisation TF-IDF 1–2 grammes, régression logistique avec équilibrage des classes.'),
    bullet('<b>Modèle amélioré :</b> TF-IDF, réduction de dimension TruncatedSVD (embeddings latents LSA), normalisation, régression logistique.'),
    bullet('Comparaison sur le même ensemble de test texte, après apprentissage sur train uniquement.'),
    h('URL : XGBoost sur variables lexicales'),
    p('Variables calculées sans trafic réseau : longueur du lien/domaine/chemin, nombre de points, tirets, chiffres, sous-domaines, présence d’IP, @, encodage %, HTTPS, punycode, entropy du hostname/URL et mots de connexion.'),
    h('Scores de décision'),
    p('Les trois modèles produisent des estimations de type `predict_proba`. Elles sont exploitées comme <b>scores indicatifs</b>, pas comme probabilités parfaitement calibrées.'),
    h('Pourquoi l’analyse passive ?'),
    p('Visiter une URL peut déclencher un chargement ou un suivi : le logiciel se limite à lire les caractères du lien. Il ne peut donc pas découvrir les redirections effectives, le contenu de la page ou la réputation du domaine.'),
    h('Extensions possibles'),
    p('Tester DistilBERT sur une machine adaptée, puis comparer coût, latence et Macro-F1 ; effectuer un calibrage du score et sélectionner des poids de fusion sur validation, jamais sur test.')
])
page('06  |  Fusion et explicabilité',[
    h('Règle de décision implémentée'),
    p('Avec URL : <b>S = 0,65 × S_texte + 0,35 × max(S_URL_i)</b>. Sans URL détectée : <b>S = S_texte</b>. Au seuil pédagogique 0,50, l’application affiche « Phishing suspect » ; sinon « Aucun phishing détecté ».'),
    p('Les poids sont une <b>heuristique pédagogique</b>, non optimisée sur un jeu de validation réel. L’absence d’URL ne prouve pas l’absence de phishing.'),
    h('Explication vérifiable'),
    bullet('Texte pressant l’utilisateur : urgence, suspension, mot de passe, demande bancaire.'),
    bullet('URL utilisant adresse IP brute, @, punycode, HTTP ou mots ressemblant à une page de connexion.'),
    bullet('En-tête de courriel : domaine Reply-To différent de From (indice et non authentification).'),
    bullet('HTML : texte d’une adresse affichée différent du lien effectif href.'),
    h('Rapport produit'),
    p('Le PDF détaille les scores, le mode de fusion, les signaux identifiés, les URL défanguées et les conseils. Pour réduire la fuite de données, il ne copie pas le texte intégral de l’email.'),
    h('Conseils contextualisés'),
    p('Ne pas cliquer ; ouvrir soi-même le site officiel ; vérifier l’expéditeur par un canal indépendant ; ne pas transmettre de mot de passe ni de code OTP ; solliciter un analyste si le doute persiste.')
])
page('07  |  Protocole expérimental',[
    h('Découpage de données et fuite possible'),
    bullet('Train/test : 75 % / 25 %, seed 42. Dédoublonnage avant séparation.'),
    bullet('URL : tenter un découpage par domaines regroupés ; si impossible, avertir que le split aléatoire est moins strict.'),
    bullet('Texte : split stratifié, mais prudence avec doublons de campagnes et fuites de source.'),
    bullet('Ablation : jeu apparié externe (texte + URL + label), sans chevauchement textuel ni URL exact avec les jeux de formation.'),
    h('Mesures de performance'),
    table([['Métrique','Interprétation'],
    ['Macro-F1','Moyenne du F1 des deux classes ; attention au déséquilibre'],
    ['Recall phishing','TP/(TP+FN) : part des phishing détectés'],
    ['FPR','FP/(FP+TN) : faux positifs parmi les légitimes'],
    ['PR-AUC','Average Precision pour la classe phishing'],
    ['Confusion matrix','TN, FP, FN, TP et types d’erreurs']],widths=[105,406]),
    h('Ablation attendue'),
    p('Comparer <b>texte seul</b>, <b>URL seule</b>, <b>fusion texte + URL</b> sur les <b>mêmes emails appariés</b>. La comparaison de métriques calculées sur des corpus différents n’est pas une ablation valide.')
])
page('08  |  Résultats et limites actuels',[
    h('Disponibilité des résultats'),
    table([['Expérience','Disponible ?','Interprétation'],
    ['Baseline texte sur synthétique','Oui','Valide seulement comme test de fonctionnement'],
    ['LSA texte sur synthétique','Oui','Même limite, distributions artificielles'],
    ['URL XGBoost sur synthétique','Oui','Pas généralisable au web réel'],
    ['Courriels publics audités','Non','Obtenir/valider le corpus avant publication de chiffres'],
    ['ISCX-URL2016 officiel','Non','Télécharger via l’UNB et entraîner'],
    ['Ablation paired réelle','Non','Préparer un corpus externe et indépendant']],widths=[185,77,249]),
    h('Table à compléter après entraînement réel'),
    table([['Méthode','Macro-F1','Recall','FPR','PR-AUC'],
    ['TF-IDF + LR','à mesurer','à mesurer','à mesurer','à mesurer'],
    ['Embeddings LSA + LR','à mesurer','à mesurer','à mesurer','à mesurer'],
    ['URL XGBoost','à mesurer','à mesurer','à mesurer','à mesurer'],
    ['Fusion (externe)','à mesurer','à mesurer','à mesurer','à mesurer']],widths=[170,85,85,85,86]),
    h('Menaces à la validité'),
    p('Variations des campagnes, distributions historiques, labels imparfaits, classes non équilibrées, messages multilingues, ressemblances entre domaines et seuil de fusion non calibré. Un bon résultat sur des emails synthétiques ne suffit pas à conclure.')
])
page('09  |  Validation logicielle et sécurité',[
    h('Tests exécutés localement'),
    p('<b>20 tests automatisés réussis</b> au moment de la génération de ce rapport. Vérifications : parsing texte/HTML, `.eml` multipart, extraction de liens, absence de labels spam-phishing, signaux d’en-têtes, API texte et `.eml`, limite de taille, fusion, métriques, création du rapport PDF.'),
    table([['Composant','Test / preuve'],
    ['Parseur .eml','Sujet, From, Reply-To, contenu HTML, liens href'],
    ['URL passif','Caractéristiques purement lexicales ; aucun HTTP pendant inférence'],
    ['FastAPI','/health, /analyze, /analyze-eml et erreurs 422'],
    ['Données','Labels non ambigus, déduplication, corpus externe optionnel'],
    ['Rapport PDF','Génération locale sans contenu brut de message']],widths=[135,376]),
    h('Cas limites à démontrer'),
    bullet('Email légitime sans URL : le modèle URL reste « non applicable ».'),
    bullet('Email phishing fictif avec lien IP : extraction et signal IP.'),
    bullet('HTML avec texte de lien trompeur : le mismatch affiché / href remonte comme indice.'),
    bullet('Fichier trop volumineux ou base64 invalide : rejet contrôlé.'),
    h('Sécurité du poste'),
    p('Pas de `share=True`, service lié à 127.0.0.1, aucune requête vers les URL proposées, pas d’analyse de pièces jointes actives. Ne pas exécuter de fichiers joblib inconnus.')
])
page('10  |  Feuille de route et soutenance',[
    h('Plan du professeur : 9 semaines'),
    table([['Semaine','Activité'],['S1','Spécifier les formats et labels'],['S2','Assembler et auditer les corpus, vérifier licences'],['S3','Entraîner baseline texte + modèle URL'],['S4','Développer modèle NLP amélioré et comparer'],['S5','Fusion, comparaison et validation externe'],['S6','Parser .eml, endpoints API'],['S7','Explications et sûreté URL'],['S8','Tests cas limites et interface'],['S9','Démonstration comparative, rapport final']],widths=[82,429]),
    h('Démonstration de 7 minutes'),
    p('<b>0:00–1:00</b> contexte et architecture ; <b>1:00–3:00</b> `.eml` phishing + indices et rapport ; <b>3:00–4:00</b> email légitime ; <b>4:00–5:00</b> lot CSV / API ; <b>5:00–6:00</b> méthodologie et ablation ; <b>6:00–7:00</b> limites et questions.'),
    h('Travaux réellement restants'),
    p('Acquisition des sources officielles, audit des labels, entraînement réel, corpus apparié indépendant, métriques validées, expérimentation multi-langue et insertion des vrais résultats dans ce rapport.'),
    p('Références : EMSI Projet 03 pp. 5–6 ; UNB ISCX-URL2016 ; documentation scikit-learn/XGBoost ; HuggingFace corpus candidat. Le logiciel n’est pas un outil d’antiphishing de production.',small=True)
])

class PDF(BaseDocTemplate):pass
path=OUT/'Rapport_PFA_PhishFusion_AI_V3.pdf'
doc=PDF(str(path),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=48,bottomMargin=48)
frame=Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='main',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
doc.addPageTemplates(PageTemplate(id='withFooter',frames=frame,onPage=footer))
doc.build(story)

# PPTX slides
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
C_NAVY=RGBColor(16,47,80);C_BLUE=RGBColor(23,113,189);C_TEAL=RGBColor(8,166,163);C_WHITE=RGBColor(255,255,255);C_GREY=RGBColor(101,119,138);C_LIGHT=RGBColor(238,244,249);C_AMBER=RGBColor(174,104,20)

def box(sl,x,y,w,h,fill=C_LIGHT,round=True):
    a=sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if round else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid();a.fill.fore_color.rgb=fill;a.line.fill.background();return a

def txt(sl,text,x,y,w,h,size=18,color=C_NAVY,bold=False,center=False):
    sh=sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf=sh.text_frame;tf.clear();tf.word_wrap=True
    tf.margin_left=Inches(.08);tf.margin_top=Inches(.02);tf.margin_right=Inches(.07)
    for j,line in enumerate(text.split('\n')):
        par=tf.paragraphs[0] if j==0 else tf.add_paragraph();par.text=line;par.alignment=PP_ALIGN.CENTER if center else PP_ALIGN.LEFT;par.space_after=Pt(10)
        for run in par.runs:run.font.size=Pt(size);run.font.bold=bold;run.font.name='Aptos';run.font.color.rgb=color
    return sh

def slide(title,subtitle=None):
    sl=prs.slides.add_slide(prs.slide_layouts[6]);box(sl,0,0,13.333,.18,C_TEAL,False)
    txt(sl,title,.56,.35,12.2,.65,size=28,color=C_NAVY,bold=True)
    if subtitle:txt(sl,subtitle,.59,1.05,12.1,.45,size=13,color=C_GREY)
    txt(sl,f'EMSI  •  PHISHFUSION AI V3                                      {len(prs.slides):02d}/10',.58,7.16,12.3,.22,size=9,color=C_GREY)
    return sl

def chip(sl,title,details,x,y,w,h,accent=C_BLUE):
    box(sl,x,y,w,h)
    box(sl,x,y,.07,h,accent,False)
    txt(sl,title,x+.16,y+.12,w-.35,.45,size=17,bold=True)
    txt(sl,details,x+.16,y+.67,w-.4,h-.77,size=14,color=C_GREY)

sl=prs.slides.add_slide(prs.slide_layouts[6]);box(sl,0,0,13.333,7.5,C_NAVY,False);box(sl,.8,1.25,.13,4.2,C_TEAL,False)
txt(sl,'PHISHFUSION AI  V3',1.2,1.45,11.5,.95,size=42,color=C_WHITE,bold=True)
txt(sl,'Détection intelligente des emails de phishing\nFusion Texte + URL · Explication · Rapport',1.22,2.7,10.9,1.7,size=23,color=C_WHITE)
txt(sl,'Projet 03 • PFA EMSI • Démonstration 7 minutes',1.22,6.1,10.8,.4,size=14,color=C_WHITE)

sl=slide('01  |  Problème & objectif','Comprendre le phishing sans ouvrir les liens suspects')
chip(sl,'Problème','Emails trompeurs combinent urgence, usurpation apparente et URL déguisées.',.65,1.75,5.8,3.4)
chip(sl,'Objectif','À partir du texte ou d’un .eml, produire un score indicatif, des indices concrets et un rapport.',6.8,1.75,5.8,3.4,C_TEAL)
txt(sl,'Pas de visite des URL   •   Pas de données privées dans la démo',1.3,6.1,10.7,.5,size=17,color=C_AMBER,center=True)

sl=slide('02  |  Pipeline de traitement','Une entrée; deux modalités; un verdict explicable')
for i,(a,b) in enumerate([('1. INPUT','Texte / .eml / URL'),('2. PARSE','MIME & HTML sûrs'),('3. IA TEXTE','TF-IDF / LSA + LR'),('4. IA URL','XGBoost lexical'),('5. FUSION','65 % + 35 %'),('6. OUTPUT','Verdict / signaux / PDF')]):
    x=.65+(i%3)*4.27;y=1.72+(i//3)*2.22
    chip(sl,a,b,x,y,3.95,1.9,C_TEAL if i in (4,5) else C_BLUE)

sl=slide('03  |  Données & éthique','Labels audités et sources non mélangées')
chip(sl,'Emails','Classes explicites : phishing vs légitime. Spam reste une catégorie distincte.',.65,1.65,5.9,3.2)
chip(sl,'ISCX-URL2016','URL benign vs phishing uniquement. Malware / defacement / spam exclus.',6.8,1.65,5.9,3.2,C_TEAL)
txt(sl,'Corpus réels officiels non inclus : acquisition + licences + audit à terminer.',.82,5.55,11.9,.75,size=18,color=C_AMBER,center=True)

sl=slide('04  |  Deux méthodes NLP','Comparaison sur un jeu de test identique')
chip(sl,'Baseline','TF-IDF mots 1–2 grammes\nRégression logistique\nRapide et interprétable',.65,1.7,5.9,3.5)
chip(sl,'Amélioré','TF-IDF → embeddings LSA\nTruncatedSVD + normalisation\nClassificateur logistique',6.8,1.7,5.9,3.5,C_TEAL)
txt(sl,'LSA est une alternative légère à DistilBERT, pas un Transformer.',.9,5.9,11.5,.5,size=17,color=C_AMBER,center=True)

sl=slide('05  |  Détection URL avec XGBoost','Caractéristiques lexicales calculées hors ligne')
chip(sl,'Indicateurs URL','Longueur, IP, @, punycode, sous-domaines, chiffres, entropie, HTTP/HTTPS, mots-clés...',.65,1.65,5.9,3.4)
chip(sl,'Sûreté','Aucun DNS, pas de connexion, pas de téléchargement, aucune visite ni redirection suivie.',6.8,1.65,5.9,3.4,C_TEAL)
txt(sl,'Le modèle ne mesure pas la réputation ni le contenu du site.',1.2,5.82,11,.5,size=16,color=C_AMBER,center=True)

sl=slide('06  |  Fusion & interprétation','Score hybride : pédagogique, non calibré')
box(sl,.8,1.65,11.75,1.2,C_NAVY)
txt(sl,'Risque = 0,65 × Score texte  +  0,35 × max(Score URL)',1.1,2.01,11.2,.48,size=22,color=C_WHITE,center=True,bold=True)
chip(sl,'Indices texte','Urgence, suspension, mot de passe, pression bancaire.',.82,3.5,5.72,2)
chip(sl,'Indices techniques','URL IP, mismatch lien HTML, Reply-To ≠ From, etc.',6.75,3.5,5.72,2,C_TEAL)

sl=slide('07  |  Évaluation attendue','Ablation exclusivement sur un corpus apparié indépendant')
chip(sl,'Mesures','Macro-F1 • Recall phishing\nFPR • PR-AUC\nMatrice de confusion',.66,1.65,5.85,3.4)
chip(sl,'Ablation','1. Texte seul\n2. URL seule\n3. Fusion texte + URL',6.77,1.65,5.85,3.4,C_TEAL)
txt(sl,'Scores synthétiques ≠ performances réelles. Les résultats réels restent à mesurer.',.82,5.84,11.9,.7,size=16,color=C_AMBER,center=True)

sl=slide('08  |  Démonstration technique','Utilisation de cas fictifs en local')
chip(sl,'Entrées','exemple_phishing.eml\nexemple_legitime.eml\ntest_emails.csv',.65,1.6,5.9,3.5)
chip(sl,'Sorties','Scores texte / URL / fusion\nSignaux + conseils\nRapport PDF / API Swagger',6.8,1.6,5.9,3.5,C_TEAL)
txt(sl,'Interface Gradio : 127.0.0.1:7860   •   Streamlit : 127.0.0.1:8501',.95,5.92,11.5,.5,size=16,color=C_GREY,center=True)

sl=slide('09  |  Limites & prochaines étapes','Programme académique ≠ filtre anti-phishing de production')
chip(sl,'Livré et testé','Prototype exécutable, .eml, analyse passive, deux modalités, fusion, API, PDF, tests automatisés.',.65,1.68,5.95,3.8)
chip(sl,'À valider sur le terrain','Datasets audités, split campagnes, ablation externe, calibration, tests multilingues, rapport expérimental final.',6.8,1.68,5.95,3.8,C_TEAL)
txt(sl,'Merci • Questions individuelles',2.0,6.24,9.3,.5,size=23,color=C_NAVY,center=True,bold=True)

pres=OUT/'Presentation_PFA_PhishFusion_AI_V3.pptx';prs.save(pres)
print('Created',path,pres)
