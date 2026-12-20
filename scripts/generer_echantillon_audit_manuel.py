"""Create a small redacted sample for human review of dataset labels.
URLs are defanged; the script never visits or resolves them.
"""
from __future__ import annotations
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def defang(value: str) -> str:
    value = str(value)
    value = re.sub(r"(?i)https://", "hxxps[:]//", value)
    value = re.sub(r"(?i)http://", "hxxp[:]//", value)
    return value.replace(".", "[.]")


def redact_email(value: str) -> str:
    value = str(value)
    value = re.sub(r"(?i)(password|passwd|pwd|pw|passcode)\s*[:=]\s*\S+", r"\1: [REDACTED]", value)
    value = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[EMAIL]", value, flags=re.I)
    value = re.sub(r"(?i)https?://[^\s<>\"']+", lambda m: defang(m.group(0)), value)
    value = re.sub(r"\b\+?\d[\d .()/-]{7,}\d\b", "[NUMBER REDACTED]", value)
    return value[:650].replace("\r", " ").replace("\n", " ")


def main():
    rows = []
    emails = pd.read_csv(ROOT / "data" / "emails_reels.csv")
    for label, name, prefix in [(0, "legitimate", "E-L"), (1, "phishing", "E-P")]:
        sample = emails[emails.label == label].sample(n=min(20, int((emails.label == label).sum())), random_state=42)
        for i, row in enumerate(sample.itertuples(index=False), start=1):
            rows.append({
                "record_id": f"{prefix}-{i:02d}", "source_type": "email",
                "source_label": name, "reviewer_label": "", "confidence": "",
                "evidence_notes": "", "reviewer": "",
                "content_excerpt_redacted": redact_email(row.text),
            })

    urls = pd.read_csv(ROOT / "data" / "urls_reelles.csv")
    for label, name, prefix in [(0, "benign", "U-B"), (1, "phishing", "U-P")]:
        sample = urls[urls.label == label].sample(n=min(20, int((urls.label == label).sum())), random_state=42)
        for i, row in enumerate(sample.itertuples(index=False), start=1):
            rows.append({
                "record_id": f"{prefix}-{i:02d}", "source_type": "url",
                "source_label": name, "reviewer_label": "", "confidence": "",
                "evidence_notes": "", "reviewer": "",
                "content_excerpt_redacted": defang(row.url),
            })

    output = ROOT / "data" / "audit_manuel_echantillon.csv"
    pd.DataFrame(rows).to_csv(output, index=False, encoding="utf-8-sig")
    print(f"Échantillon créé: {output} ({len(rows)} lignes)")
    print("Remplir reviewer_label, confidence, evidence_notes et reviewer; ne jamais ouvrir les URL.")


if __name__ == "__main__":
    main()
