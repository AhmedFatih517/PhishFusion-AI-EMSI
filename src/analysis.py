"""Safe local-only parsers, lexical features and explainable phishing inference."""
from __future__ import annotations

import html
import ipaddress
import math
import re
from functools import lru_cache
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from pathlib import Path
from urllib.parse import urlsplit, unquote

import numpy as np
import joblib
from bs4 import BeautifulSoup


BASE = Path(__file__).resolve().parents[1]

URL_RE = re.compile(r"(?i)\bhttps?://[^\s<>\"'`]+")

KEYWORDS = {
    "urgence": r"\b(urgent|immediately|immediate|asap|24 hours|immediatement|vite|urgence|immédiat)\b",
    "menace de suspension": r"\b(suspended|blocked|disabled|suspendu|bloqué|fermé|account closure)\b",
    "demande d'identifiants": r"\b(password|mot de passe|credential|login|identifiant|code de confirmation|otp|verify your account)\b",
    "pression financière": r"\b(bank account|virement|payment required|facture impayée|paiement urgent)\b",
}


def clean_url(url: str) -> str:
    return str(url).strip().rstrip(".,;:!?)]}\'\"")[:2048]


def extract_urls(text: str, html_body: str = '') -> list[str]:
    """Find URLs using only string parsing; NEVER request/resolve/fetch any URL."""
    matches = [clean_url(m.group(0)) for m in URL_RE.finditer(text or '')]

    if html_body:
        soup = BeautifulSoup(html_body[:200_000], 'html.parser')
        for el in soup.select('a[href]'):
            href = str(el.get('href') or '').strip()
            if href.lower().startswith(('http://', 'https://')):
                matches.append(clean_url(href))

        matches += [
            clean_url(m.group(0))
            for m in URL_RE.finditer(html_body)
        ]

    # Cap input: never analyze more than 30 distinct URLs in one email.
    return list(dict.fromkeys(u for u in matches if u))[:30]


def parse_eml(raw: bytes) -> dict:
    if len(raw) > 2_000_000:
        raise ValueError('Fichier .eml trop volumineux (limite 2 Mo)')

    msg = BytesParser(policy=policy.default).parsebytes(raw)
    text_parts, html_parts = [], []
    parts = msg.walk() if msg.is_multipart() else [msg]

    for part in parts:
        if part.get_content_disposition() == 'attachment':
            continue

        typ = part.get_content_type()
        if typ not in {'text/plain', 'text/html'}:
            continue

        try:
            decoded = part.get_content()
        except (LookupError, UnicodeError):
            decoded = (
                part.get_payload(decode=True) or b''
            ).decode('utf-8', 'replace')

        if not isinstance(decoded, str):
            continue

        (html_parts if typ == 'text/html' else text_parts).append(
            decoded[:100_000]
        )

    html_body = '\n'.join(html_parts)
    text = '\n'.join(text_parts)

    if not text.strip() and html_body:
        text = BeautifulSoup(
            html_body, 'html.parser'
        ).get_text(' ', strip=True)

    subject = str(msg.get('subject', ''))
    from_sender = str(msg.get('from', ''))
    reply_to = str(msg.get('reply-to', ''))

    from_addr = parseaddr(from_sender)[1].lower()
    reply_addr = parseaddr(reply_to)[1].lower()

    signals = []

    if (
        from_addr
        and reply_addr
        and from_addr.split('@')[-1] != reply_addr.split('@')[-1]
    ):
        signals.append(
            'En-tête : domaine Reply-To différent du domaine From '
            '(indice, pas preuve)'
        )

    for a in (
        BeautifulSoup(html_body[:200_000], 'html.parser').select('a[href]')[:25]
        if html_body else []
    ):
        label = a.get_text(' ', strip=True)
        href = str(a.get('href', ''))

        if (
            label.startswith(('http://', 'https://'))
            and href.startswith(('http://', 'https://'))
        ):
            try:
                if urlsplit(label).hostname != urlsplit(href).hostname:
                    signals.append(
                        'Lien HTML : adresse affichée différente '
                        'de la destination réelle'
                    )
            except ValueError:
                pass

    return {
        'subject': subject[:1000],
        'sender': from_sender[:500],
        'reply_to': reply_to[:500],
        'header_signals': list(dict.fromkeys(signals)),
        'text': text[:60_000],
        'html': html_body[:120_000],
        'urls': extract_urls(subject + '\n' + text, html_body),
    }


def entropy(s: str) -> float:
    if not s:
        return 0.0

    return -sum(
        (s.count(c) / len(s)) * math.log2(s.count(c) / len(s))
        for c in set(s)
    )


def url_features(url: str) -> dict[str, float]:
    """Numeric URL features; no network calls or DNS lookups."""
    u = clean_url(url)

    try:
        p = urlsplit(u)
    except ValueError:
        p = urlsplit('')

    host = (p.hostname or '').lower()

    try:
        has_ip = int(bool(ipaddress.ip_address(host)))
    except ValueError:
        has_ip = 0

    path = unquote(p.path or '')[:2000]
    q = p.query or ''
    tokens = (path + '?' + q).lower()

    try:
        port_present = int(p.port is not None) if p.netloc else 0
    except ValueError:
        port_present = 1

    return {
        'length': float(len(u)),
        'hostname_length': float(len(host)),
        'path_length': float(len(path)),
        'query_length': float(len(q)),
        'dots': float(u.count('.')),
        'hyphens': float(u.count('-')),
        'at_symbols': float(u.count('@')),
        'underscores': float(u.count('_')),
        'slashes': float(u.count('/')),
        'digits': float(sum(c.isdigit() for c in u)),
        'subdomain_parts': float(max(0, len(host.split('.')) - 2)),
        'ip_hostname': float(has_ip),
        'https': float(p.scheme.lower() == 'https'),
        'punycode': float('xn--' in host),
        'port': float(port_present),
        'percent_encoded': float(u.count('%')),
        'double_slash_path': float('//' in path),
        'text_tokens': float(sum(
            t in tokens
            for t in (
                'login', 'verify', 'update', 'password', 'bank',
                'signin', 'secure', 'account', 'wallet'
            )
        )),
        'host_entropy': float(entropy(host)),
        'url_entropy': float(entropy(u[:500])),
        'fragment': float(bool(p.fragment)),
    }


def url_matrix(urls: list[str]) -> np.ndarray:
    return np.asarray(
        [list(url_features(url).values()) for url in urls],
        dtype=np.float64
    )


def detect_signals(
    text: str,
    urls: list[str],
    sender: str = ''
) -> list[str]:
    signals = []

    for name, pattern in KEYWORDS.items():
        if re.search(pattern, text, re.IGNORECASE):
            signals.append('Texte : ' + name)

    if urls:
        signals.append(f'URLs extraites sans visite : {len(urls)}')

    for url in urls[:8]:
        feats = url_features(url)

        if feats['ip_hostname']:
            signals.append('URL : adresse IP dans le domaine')

        if feats['at_symbols']:
            signals.append('URL : signe @ détecté')

        if feats['punycode']:
            signals.append('URL : nom de domaine punycode')

        if feats['subdomain_parts'] >= 3:
            signals.append('URL : grand nombre de sous-domaines')

        if feats['text_tokens'] >= 2:
            signals.append('URL : termes de connexion/vérification')

        if not feats['https']:
            signals.append('URL : protocole HTTP (sans chiffrement TLS)')

    if sender and re.search(
        r'(?i)no-?reply|security|support|service',
        sender
    ):
        signals.append(
            "En-tête expéditeur : nom évocateur "
            "(aucune vérification d'authenticité)"
        )

    return list(dict.fromkeys(signals))[:15]


def defang(s: str) -> str:
    """Make detected URLs non-clickable for reports and UI."""
    return (
        s.replace('https://', 'hxxps[:]//')
         .replace('http://', 'hxxp[:]//')
         .replace('.', '[.]')
    )


def load_bundle():
    p = BASE / 'models' / 'bundle.joblib'

    if not p.exists():
        raise FileNotFoundError(
            'Modèle absent: exécuter ENTRAINER_DEMO_WINDOWS.bat'
        )

    return joblib.load(p)


@lru_cache(maxsize=1)
def _load_distilbert_runtime():
    """Load the optional fine-tuned DistilBERT once, strictly from local files."""
    model_dir = BASE / 'models' / 'distilbert_model'

    if not (model_dir / 'config.json').exists():
        return None

    if not any(
        (model_dir / name).exists()
        for name in ('model.safetensors', 'pytorch_model.bin')
    ):
        return None

    try:
        import torch
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
        )
    except ImportError:
        return None

    tokenizer = AutoTokenizer.from_pretrained(
        str(model_dir),
        local_files_only=True
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        str(model_dir),
        local_files_only=True
    )

    device = torch.device(
        'cuda' if torch.cuda.is_available() else 'cpu'
    )

    model.to(device)
    model.eval()

    return tokenizer, model, device


def predict_distilbert_score(text: str) -> float | None:
    """Return the optional DistilBERT phishing probability; no network access."""
    runtime = _load_distilbert_runtime()

    if runtime is None:
        return None

    import torch

    tokenizer, model, device = runtime

    safe_text = str(text)

    safe_text = re.sub(
        r"(?i)\b(user\s*id|username|login)\s*[:=]\s*[^\s]+",
        r"\1: [REDACTED]",
        safe_text
    )

    safe_text = re.sub(
        r"(?i)\b(password|passwd|pwd|pw|passcode)\s*[:=]\s*[^\s]+",
        r"\1: [REDACTED]",
        safe_text
    )

    safe_text = re.sub(
        r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}",
        "[EMAIL]",
        safe_text,
        flags=re.I
    )

    encoded = tokenizer(
        safe_text[:12000],
        truncation=True,
        padding='max_length',
        max_length=192,
        return_tensors='pt'
    )

    # DistilBERT does not use token_type_ids; remove it for compatibility.
    encoded.pop('token_type_ids', None)

    with torch.inference_mode():
        logits = model(
            **{
                key: value.to(device)
                for key, value in encoded.items()
            }
        ).logits

        return float(
            torch.softmax(logits, dim=-1)[0, 1].cpu().item()
        )


def score_message(
    bundle: dict,
    text: str,
    urls: list[str] | None = None,
    sender: str = '',
    comparison=True,
    extra_signals: list[str] | None = None
) -> dict:
    text = (text or '').strip()

    if not 5 <= len(text) <= 60000:
        raise ValueError(
            'Le texte doit contenir entre 5 et 60 000 caractères.'
        )

    urls = list(dict.fromkeys(
        clean_url(x)
        for x in (urls or extract_urls(text))
        if x
    ))[:30]

    # 1. Scores des modèles texte.
    model_text = bundle['text_advanced']

    p_text = float(
        model_text.predict_proba([text[:25000]])[0, 1]
    )

    p_base = float(
        bundle['text_baseline'].predict_proba([text[:25000]])[0, 1]
    )

    # 2. Analyse des URLs sans aucune visite réseau.
    url_details = []
    p_url = None

    if urls:
        scores = bundle['url_xgb'].predict_proba(
            url_matrix(urls)
        )[:, 1]

        for url, score in zip(urls, scores):
            url_details.append({
                'url': defang(url),
                'score': float(score)
            })

        # Choix conservateur : retenir le score de l'URL la plus risquée.
        p_url = float(max(scores))

    # 3. Fusion texte + URL.
    weights = bundle.get(
        'weights',
        {'text': 0.65, 'url': 0.35}
    )

    w_text = float(weights.get('text', 0.65))
    w_url = float(weights.get('url', 0.35))

    weight_total = w_text + w_url

    if weight_total <= 0:
        w_text, w_url = 0.65, 0.35
        weight_total = 1.0

    w_text /= weight_total
    w_url /= weight_total

    if p_url is not None:
        p_fused = w_text * p_text + w_url * p_url
    else:
        p_fused = p_text

    # 4. DistilBERT : score complémentaire indépendant.
    p_distilbert = predict_distilbert_score(text)

    # 5. Signaux explicables.
    detected = list(dict.fromkeys(
        detect_signals(text, urls, sender)
        + (extra_signals or [])
    ))[:20]

    # 6. Décision à trois niveaux.
    # Les probabilités ne sont pas calibrées.
    # Le verdict tient compte du score et des indices observables.
    strong_signals = any(
        signal.startswith('Texte :')
        or signal.startswith('URL :')
        or signal.startswith('Lien HTML :')
        or signal.startswith('En-tête :')
        for signal in detected
    )

    has_url = bool(urls)

    if p_fused >= 0.90 and (strong_signals or has_url):
        verdict = 'Phishing suspect'
    elif p_fused >= 0.50:
        verdict = 'À vérifier'
    else:
        verdict = 'Aucun phishing détecté'

    # 7. Conseils de vérification.
    recommendations = [
        "Ne cliquez sur aucun lien sans vérifier le domaine par un autre canal.",
        "Ne partagez jamais mot de passe ni code d'authentification par email.",
        "Si l'email prétend venir d'une organisation, ouvrez son site officiel manuellement.",
        "Le score est indicatif, non calibré, et ne constitue pas une preuve.",
    ]

    if verdict == 'À vérifier':
        recommendations.insert(
            0,
            "Le modèle détecte un risque potentiel, mais les indices disponibles ne suffisent pas à confirmer un phishing."
        )

    # 8. Résultat.
    return {
        'verdict': verdict,
        'risk_score': round(p_fused, 5),
        'text_score': round(p_text, 5),
        'baseline_score': round(p_base, 5),
        'url_score': (
            None if p_url is None else round(p_url, 5)
        ),
        'distilbert_score': (
            None if p_distilbert is None
            else round(p_distilbert, 5)
        ),
        'urls': url_details,
        'signals': detected,
        'advice': recommendations,
        'url_count': len(urls),
        'mode': (
            'fusion texte + URL'
            if urls else 'texte uniquement'
        ),
        'data_origin': bundle.get('origin', 'demo')
    }
