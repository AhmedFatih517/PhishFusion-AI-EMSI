"""FastAPI local read-only; parse EML or text+URL without network requests."""
import base64, binascii
from functools import lru_cache
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from src.analysis import extract_urls,parse_eml,score_message,load_bundle

app=FastAPI(title='PhishFusion AI V3',description='API locale: texte + URL + fichier EML en base64, sans requête réseau vers les URL',version='3.0')

class AnalyzeRequest(BaseModel):
    text:str=Field(min_length=5,max_length=60000)
    url:str=Field(default='',max_length=2048)

class EmlRequest(BaseModel):
    raw_base64:str=Field(min_length=5,max_length=3000000,description='Contenu .eml encodé en base64, 2 Mo maximum décodé')

@lru_cache(maxsize=1)
def bundle():return load_bundle()

@app.get('/health')
def health():return {'status':'ok','mode':bundle().get('origin'),'version':'3.0'}

@app.post('/analyze')
def analyze(body:AnalyzeRequest):
    try:return score_message(bundle(),body.text,extract_urls(body.text+'\n'+body.url))
    except ValueError as e:raise HTTPException(status_code=422,detail=str(e)) from e

@app.post('/analyze-eml')
def analyze_eml(body:EmlRequest):
    try:
        raw=base64.b64decode(body.raw_base64,validate=True)
        parsed=parse_eml(raw)
        text=('Subject: '+parsed['subject']+'\n'+parsed['text']).strip()
        return score_message(bundle(),text,parsed['urls'],parsed['sender'],extra_signals=parsed['header_signals'])
    except (ValueError,binascii.Error) as e:raise HTTPException(status_code=422,detail=str(e)) from e
