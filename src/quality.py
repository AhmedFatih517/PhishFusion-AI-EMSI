"""Offline preprocessing, leakage checks and dataset audit for PhishFusion AI V3."""
from __future__ import annotations
import hashlib
import re
from urllib.parse import urlsplit
import numpy as np
from sklearn.model_selection import GroupShuffleSplit, train_test_split


def canonical_text(value: str) -> str:
    return re.sub(r'\s+', ' ', str(value).casefold()).strip()


def hostname(url: str) -> str:
    try:
        x = urlsplit(str(url).strip())
        return (x.hostname or '').lower().rstrip('.')
    except (ValueError, TypeError):
        return ''


def domain_group(url: str) -> str:
    """Conservative grouping, offline only; bundled PSL when tldextract installed."""
    host = hostname(url)
    if not host:
        return hashlib.sha256(str(url).encode()).hexdigest()[:14]
    # tldextract uses its packaged suffix snapshot in strict offline mode.
    # No download or DNS lookup occurs; fallback covers installations without it.
    try:
        import tldextract
        ext = tldextract.TLDExtract(suffix_list_urls=())(host)
        if ext.domain and ext.suffix:
            return f'{ext.domain}.{ext.suffix}'.lower()
    except ImportError:
        pass
    parts = host.split('.')
    # This intentionally errs toward over-grouping common domains without online PSL.
    if len(parts) <= 2: return host
    return '.'.join(parts[-3:]) if parts[-2:] in (['co', 'uk'],['com','au'],['co','ma']) else '.'.join(parts[-2:])


def holdout(values, labels, modality, test_size=.25, seed=42):
    """URL holdout attempts domain separation; emails use stratified split."""
    y = np.asarray(labels).astype(int)
    indices = np.arange(len(y))
    note = 'Stratifié aléatoire; risque de proximité entre campagnes et sources à auditer.'
    if modality == 'url':
        groups = [domain_group(x) for x in values]
        try:
            a,b = next(GroupShuffleSplit(n_splits=1,test_size=test_size,random_state=seed).split(indices,y,groups))
            if len(set(y[a]))==2 and len(set(y[b]))==2 and set(np.array(groups)[a]).isdisjoint(set(np.array(groups)[b])):
                return a,b,'Domain-group split (approx. eTLD+1), URL du même groupe exclues des deux ensembles.'
        except ValueError:
            pass
        note = 'FALLBACK stratifié URL : séparation par domaine impossible avec corpus fourni, fuite potentielle.'
    a,b=train_test_split(indices,stratify=y,test_size=test_size,random_state=seed)
    return a,b,note
