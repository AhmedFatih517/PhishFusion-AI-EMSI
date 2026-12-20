"""Produce a safe, non-clickable local PDF report without copying email contents."""
import tempfile
from datetime import datetime
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

FONT='Helvetica'
PATHS=['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','C:/Windows/Fonts/arial.ttf']
for name in PATHS:
    if Path(name).exists():
        try: pdfmetrics.registerFont(TTFont('PHISHFONT',name)); FONT='PHISHFONT';break
        except Exception: pass

def make_report(result:dict)->str:
    import copy
    styles=getSampleStyleSheet()
    for s in styles.byName.values(): s.fontName=FONT
    with tempfile.NamedTemporaryFile(prefix='phishfusion_',suffix='.pdf',delete=False) as f: path=f.name
    doc=SimpleDocTemplate(path,pagesize=A4,rightMargin=38,leftMargin=38,topMargin=35,bottomMargin=35)
    story=[Paragraph('PhishFusion AI V5 | Rapport d\'analyse',styles['Title']),Spacer(1,10),
           Paragraph('Analyse locale - ' + datetime.now().strftime('%d/%m/%Y %H:%M'),styles['Normal']),Spacer(1,15),
           Paragraph('Verdict: '+escape(result['verdict']),styles['Heading2'])]
    data=[['Indicateur','Résultat'],['Risque combiné',f"{result['risk_score']:.1%}"],
          ['Modèle texte amélioré (LSA/LR)',f"{result['text_score']:.1%}" if result['text_score'] is not None else "Non applicable"],
          ['Modèle URL',f"{result['url_score']:.1%}" if result['url_score'] is not None else 'Non applicable']]
    if result.get('distilbert_score') is not None:
        data.append(['DistilBERT (score complémentaire)',f"{result['distilbert_score']:.1%}"])
    data += [['Mode',result['mode']],['Origine modèle',result['data_origin']]]
    tbl=Table(data,colWidths=[210,280]);tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eef3fd')),
     ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#dde4ef')),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('FONTNAME',(0,0),(-1,-1),FONT)]))
    story+=[tbl,Spacer(1,16),Paragraph('Signaux détectés',styles['Heading2'])]
    for x in result['signals'] or ['Aucun indice lexical détecté.']:
        story.append(Paragraph('- '+escape(x),styles['Normal']))
    story += [Spacer(1,12),Paragraph('URLs extraites (défanguées, jamais visitées)',styles['Heading2'])]
    for d in result['urls']:
        story.append(Paragraph(escape(d['url'][:115])+f" - score lexical: {d['score']:.1%}",styles['Normal']))
    if not result['urls']: story.append(Paragraph('Aucune URL trouvée.',styles['Normal']))
    story += [Spacer(1,12),Paragraph('Conseils de vérification',styles['Heading2'])]
    for d in result['advice']: story.append(Paragraph('- '+escape(d),styles['Normal']))
    story += [Spacer(1,15),Paragraph('<b>Limites :</b> score hybride indicatif (non calibré), aucun lien visité, aucune vérification SPF/DKIM/DMARC, aucun fichier joint exécuté. Les performances de démonstration ne prouvent pas une efficacité opérationnelle.',styles['Normal'])]
    doc.build(story)
    return path
