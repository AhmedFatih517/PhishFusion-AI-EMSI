from pathlib import Path
from scripts.train_distilbert import load_email_corpus, sanitize_training_text

ROOT = Path(__file__).resolve().parents[1]


def test_distilbert_corpus_labels_and_sizes():
    data = load_email_corpus(ROOT / 'data' / 'emails_reels.csv')
    assert len(data) == 2918
    assert set(data.label.unique()) == {0, 1}


def test_distilbert_masks_credentials_and_emails():
    text = sanitize_training_text('User ID: ahmed\nPW: mysecret\nContact me at a@b.com')
    assert 'mysecret' not in text
    assert 'ahmed' not in text
    assert 'a@b.com' not in text
    assert '[REDACTED]' in text and '[EMAIL]' in text
