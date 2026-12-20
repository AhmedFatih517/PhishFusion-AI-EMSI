"""Fine-tune DistilBERT for PhishFusion AI on the supplied email corpus.

The script uses a stratified train/validation/test split (70/15/15), selects the
best epoch on validation Macro-F1, and reports final metrics on the untouched
15% test split. It never opens or resolves URLs contained in emails.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

ROOT = Path(__file__).resolve().parents[1]


def sanitize_training_text(value: str) -> str:
    """Mask obvious credentials and email addresses before model fine-tuning."""
    text = str(value)
    text = re.sub(r"(?i)\b(user\s*id|username|login)\s*[:=]\s*[^\s]+", r"\1: [REDACTED]", text)
    text = re.sub(r"(?i)\b(password|passwd|pwd|pw|passcode)\s*[:=]\s*[^\s]+", r"\1: [REDACTED]", text)
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[EMAIL]", text, flags=re.I)
    return text


def load_email_corpus(path: Path, max_samples: int = 0) -> pd.DataFrame:
    """Load labels 0=legitimate, 1=phishing and remove normalized conflicts."""
    if not path.exists():
        raise FileNotFoundError(f"Corpus absent : {path}")
    data = pd.read_csv(path)
    if not {"text", "label"}.issubset(data.columns):
        raise ValueError("Le CSV doit contenir les colonnes text et label")
    data = data[["text", "label"]].copy()
    data["text"] = data["text"].fillna("").astype(str).map(sanitize_training_text).str.strip()
    data["label"] = pd.to_numeric(data["label"], errors="coerce")
    data = data.dropna(subset=["label"])
    data = data[data["label"].isin([0, 1])]
    data = data[data["text"].str.len() >= 5].copy()
    data["label"] = data["label"].astype(int)
    data["_normalized"] = (
        data["text"].str.replace(r"\s+", " ", regex=True).str.casefold().str.strip()
    )

    label_counts = data.groupby("_normalized")["label"].nunique()
    conflicts = set(label_counts[label_counts > 1].index)
    if conflicts:
        data = data[~data["_normalized"].isin(conflicts)].copy()
    data = data.drop_duplicates(subset=["_normalized"]).drop(columns=["_normalized"])

    if data["label"].nunique() != 2:
        raise ValueError("Deux classes explicites sont nécessaires : 0 et 1")
    if max_samples and len(data) > max_samples:
        # Stratified subsampling; preserve the original class proportions.
        data, _ = train_test_split(
            data,
            train_size=max_samples,
            random_state=42,
            stratify=data["label"],
        )
    return data.reset_index(drop=True)


class TokenizedEmails:
    def __init__(self, texts, labels, tokenizer, max_length: int):
        import torch

        self.payload = tokenizer(
            [str(value)[:12000] for value in texts],
            truncation=True,
            padding="max_length",
            max_length=max_length,
            return_tensors="pt",
        )
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):
        return {key: value[index] for key, value in self.payload.items()} | {
            "labels": self.labels[index]
        }


def evaluate(model, loader, device):
    import torch

    model.eval()
    probabilities, truth = [], []
    with torch.no_grad():
        for batch in loader:
            labels = batch.pop("labels")
            inputs = {key: value.to(device) for key, value in batch.items()}
            logits = model(**inputs).logits
            probabilities.extend(torch.softmax(logits, dim=-1)[:, 1].cpu().numpy().tolist())
            truth.extend(labels.numpy().tolist())
    y_true = np.asarray(truth, dtype=int)
    y_score = np.asarray(probabilities, dtype=float)
    y_pred = (y_score >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "n_test": int(len(y_true)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "recall_phishing": float(recall_score(y_true, y_pred, zero_division=0)),
        "precision_phishing": float(precision_score(y_true, y_pred, zero_division=0)),
        "fpr": float(fp / (fp + tn)) if (fp + tn) else None,
        "pr_auc": float(average_precision_score(y_true, y_score)),
        "confusion_matrix": [[int(tn), int(fp)], [int(fn), int(tp)]],
    }, y_true, y_score, y_pred


def run(args):
    import torch
    from torch.utils.data import DataLoader
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)
    torch.set_num_threads(max(1, min(4, os.cpu_count() or 1)))

    source = ROOT / "data" / "emails_reels.csv"
    data = load_email_corpus(source, args.max_samples)
    texts = data["text"].tolist()
    labels = data["label"].to_numpy(dtype=int)

    # 70% train, 15% validation, 15% final test; all splits stratified.
    x_train_val, x_test, y_train_val, y_test = train_test_split(
        texts, labels, test_size=0.15, random_state=args.seed, stratify=labels
    )
    x_train, x_val, y_train, y_val = train_test_split(
        x_train_val,
        y_train_val,
        test_size=(0.15 / 0.85),
        random_state=args.seed,
        stratify=y_train_val,
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("ATTENTION: CPU détecté; l'entraînement peut être long. GPU Colab recommandé.")
    print(
        f"Corpus={len(data)} | train={len(x_train)} | validation={len(x_val)} | test={len(x_test)}"
    )
    print("Labels: 0=legitimate, 1=phishing. Aucun lien des emails ne sera visité.")

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model_name,
        num_labels=2,
        id2label={0: "legitimate", 1: "phishing"},
        label2id={"legitimate": 0, "phishing": 1},
    ).to(device)

    pin = device.type == "cuda"
    train_loader = DataLoader(
        TokenizedEmails(x_train, y_train, tokenizer, args.max_length),
        batch_size=args.batch_size,
        shuffle=True,
        pin_memory=pin,
    )
    val_loader = DataLoader(
        TokenizedEmails(x_val, y_val, tokenizer, args.max_length),
        batch_size=args.batch_size,
        shuffle=False,
        pin_memory=pin,
    )
    test_loader = DataLoader(
        TokenizedEmails(x_test, y_test, tokenizer, args.max_length),
        batch_size=args.batch_size,
        shuffle=False,
        pin_memory=pin,
    )

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    output = ROOT / "models" / "distilbert_model"
    output.mkdir(parents=True, exist_ok=True)
    history = []
    best_f1 = -1.0
    best_epoch = 0
    stale_epochs = 0

    for epoch in range(args.epochs):
        model.train()
        total_loss = 0.0
        for step, batch in enumerate(train_loader, start=1):
            labels_batch = batch.pop("labels").to(device)
            inputs = {key: value.to(device) for key, value in batch.items()}
            optimizer.zero_grad(set_to_none=True)
            loss = model(**inputs, labels=labels_batch).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += float(loss.item())
            if step % 25 == 0:
                print(
                    f"epoch={epoch + 1} step={step}/{len(train_loader)} "
                    f"loss={total_loss / step:.4f}",
                    flush=True,
                )

        val_metrics, _, _, _ = evaluate(model, val_loader, device)
        epoch_record = {
            "epoch": epoch + 1,
            "train_loss": total_loss / max(1, len(train_loader)),
            "validation_macro_f1": val_metrics["macro_f1"],
            "validation_accuracy": val_metrics["accuracy"],
            "validation_recall_phishing": val_metrics["recall_phishing"],
        }
        history.append(epoch_record)
        print(json.dumps(epoch_record, ensure_ascii=False), flush=True)

        if val_metrics["macro_f1"] > best_f1:
            best_f1 = val_metrics["macro_f1"]
            best_epoch = epoch + 1
            stale_epochs = 0
            model.save_pretrained(output, safe_serialization=True)
            tokenizer.save_pretrained(output)
        else:
            stale_epochs += 1
            if stale_epochs >= args.patience:
                print("Early stopping: la Macro-F1 validation ne progresse plus.")
                break

    # Final test is evaluated once, using the checkpoint selected on validation.
    best_model = AutoModelForSequenceClassification.from_pretrained(output).to(device)
    test_metrics, y_true, y_score, y_pred = evaluate(best_model, test_loader, device)
    meta = {
        "model": "DistilBERT fine-tuned for phishing email classification",
        "model_source": args.model_name,
        "model_license": "Apache-2.0 (base checkpoint; see Hugging Face model card)",
        "experiment_date_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": "data/emails_reels.csv",
        "dataset_sha256": __import__("hashlib").sha256(source.read_bytes()).hexdigest(),
        "label_mapping": {"0": "legitimate", "1": "phishing"},
        "privacy_preprocessing": "Credentials, user IDs and email addresses masked in-memory before tokenization; source CSV unchanged.",
        "random_seed": args.seed,
        "split": "stratified 70/15/15 train/validation/test",
        "n_total": int(len(data)),
        "n_train": int(len(x_train)),
        "n_validation": int(len(x_val)),
        "n_test": int(len(x_test)),
        "class_counts_total": {
            "legitimate": int((labels == 0).sum()),
            "phishing": int((labels == 1).sum()),
        },
        "epochs_requested": args.epochs,
        "best_epoch": best_epoch,
        "batch_size": args.batch_size,
        "max_length": args.max_length,
        "learning_rate": args.lr,
        "device": str(device),
        **test_metrics,
        "limits": (
            "Corpus email anglais et relativement réduit; split aléatoire stratifié, sans séparation par campagne/date. "
            "Les résultats ne prouvent pas la généralisation à d'autres langues ou à de nouvelles campagnes. "
            "Le jeu de test final n'est pas utilisé pour choisir l'époque."
        ),
    }
    (ROOT / "models" / "distilbert_metrics.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (ROOT / "models" / "distilbert_training_history.json").write_text(
        json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    pd.DataFrame(
        {"y_true": y_true, "phishing_probability": y_score, "y_pred": y_pred}
    ).to_csv(ROOT / "models" / "distilbert_test_predictions.csv", index=False)
    print("=== DISTILBERT TEST METRICS ===")
    print(json.dumps(meta, indent=2, ensure_ascii=False))
    print(f"Modèle sauvegardé: {output}")
    return meta


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-name", default="distilbert/distilbert-base-uncased")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-length", type=int, default=192)
    parser.add_argument("--max-samples", type=int, default=0, help="0 = utiliser toutes les lignes valides")
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--patience", type=int, default=1)
    args = parser.parse_args()
    run(args)
