from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json').read_text(encoding='utf-8'))['iscx']
OUT=ROOT/'docs/ANNEXE_AUDIT_LABELS_ET_DOMAINES.pdf'
pdfmetrics.registerFont(TTFont('DejaVu','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuBold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
W,H=A4;m=50
c=canvas.Canvas(str(OUT),pagesize=A4)
navy=HexColor('#18374e');blue=HexColor('#2c6b83');gray=HexColor('#475569')
c.setFillColor(navy);c.rect(0,H-80,W,80,fill=1,stroke=0)
c.setFillColor(HexColor('#ffffff'));c.setFont('DejaVuBold',16);c.drawString(m,H-48,'ANNEXE — VALIDATION SCIENTIFIQUE')
c.setFont('DejaVu',8);c.drawString(m,H-66,'PhishFusion AI | EMSI 2026-2027 | Ahmed FATIH & Yahya NORRI')
style=ParagraphStyle('p',fontName='DejaVu',fontSize=9.2,leading=16,textColor=navy)

def text(t,y,x=m,w=W-2*m):
 p=Paragraph(t,style);_,h=p.wrap(w,1000);p.drawOn(c,x,y-h);return y-h-12

def h(t,y):
 c.setFont('DejaVuBold',12);c.setFillColor(blue);c.drawString(m,y,t);return y-25

y=H-108;y=h('A. Audit vérifié des labels et doublons du corpus ISCX',y)
for s in [
'All.csv : <b>36 707 enregistrements</b>, 79 features numériques et une étiquette.',
'Classes : <b>benign 7 781 ; phishing 7 586 ; defacement 7 930 ; malware 6 712 ; spam 6 698.</b>',
'Phishing.csv : <b>15 367 lignes</b>, toutes retrouvées dans All.csv, même structure, aucune autre classe.',
'Sous-ensemble phishing/benign : <b>544 doublons numériques exacts, 0 valeur identique ayant deux labels opposés</b>.',
'All.csv (5 classes) : <b>9 754 répétitions de vecteurs, 0 contradiction exacte de labels</b>.',
'Filtre : spam, malware et defacement sont exclus du classifieur binaire phishing/benign.'
]:y=text('• '+s,y)
y-=6;y=h('B. Domaines : preuve possible et limite de données',y)
for s in [
'Le modèle URL brut V4 contient un split par groupes de domaines approximatifs dans src/quality.py. Le corpus brut de V4 n’est pas présent dans cette archive ; ses métriques ne sont pas recalculées par cet audit.',
'Le benchmark ISCX reçoit 79 features statistiques sans URL, nom de domaine ni date. <b>Un split par domaine sur ce benchmark est impossible à attester</b>, même avec un modèle entraîné.',
'Le script VALIDER_DOMAINES_WINDOWS.bat permet une nouvelle évaluation réelle sur les URL brutes conservées sur le PC ; il échoue explicitement si le fichier manque.'
]:y=text('• '+s,y)
y-=8;y=h('C. Conclusion scientifique',y)
y=text('Les vérifications de <b>cohérence des catégories, doublons et exclusions</b> sont terminées et reproductibles. Il serait inexact de parler d’une annotation humaine exhaustive des URL originales : elles ne sont pas livrées dans ISCX numérique. La limitation est déclarée dans le rapport, conformément au principe de reproductibilité.',y)
y=text('Preuves : docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json ; scripts/valider_labels_et_domaines.py ; docs/VALIDATION_SCIENTIFIQUE_EXPLICATIVE_FR.md.',y)
c.setStrokeColor(HexColor('#d1dce4'));c.line(m,65,W-m,65)
c.setFont('DejaVu',8);c.setFillColor(gray);c.drawString(m,50,'Document technique de contrôle automatisé ; pas une attestation signée par les fournisseurs.');c.save()
print(OUT)
