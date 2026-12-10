"""DistilBERT segment router — rules first, model second.

LLM is NOT used for primary classification. Low-confidence → human.
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib

from src.common.config import (
    HUMAN_REVIEW_CONFIDENCE,
    LOW_CONFIDENCE,
    MODEL_DIR,
    SEGMENTS,
)

LABELS = list(SEGMENTS)


class DistilBERTRouter:
    """Fine-tuned DistilBERT with sklearn TF-IDF fallback for offline demos."""

    def __init__(self) -> None:
        self.backend: str = "none"
        self.model: Any = None
        self.tokenizer: Any = None
        self.sklearn_pipe: Pipeline | None = None
        self.label2id = {l: i for i, l in enumerate(LABELS)}
        self.id2label = {i: l for l, i in self.label2id.items()}
        MODEL_DIR.mkdir(parents=True, exist_ok=True)

    def fit(self, texts: list[str], labels: list[str], *, epochs: int = 4) -> "DistilBERTRouter":
        # Always fit sklearn shadow (fast, strong on templated synthetic text)
        self._fit_sklearn(texts, labels)
        # Prefer DistilBERT as primary router; fall back if unavailable
        try:
            self._fit_distilbert(texts, labels, epochs=epochs)
            self.backend = "distilbert"
        except Exception as exc:  # noqa: BLE001 — demo resilience
            warnings.warn(f"DistilBERT unavailable ({exc}); using TF-IDF router fallback")
            self.backend = "tfidf_fallback"
        self.save()
        return self

    def _fit_sklearn(self, texts: list[str], labels: list[str]) -> None:
        pipe = Pipeline(
            [
                ("tfidf", TfidfVectorizer(max_features=12000, ngram_range=(1, 2), min_df=1)),
                (
                    "clf",
                    LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
                ),
            ]
        )
        pipe.fit(texts, labels)
        self.sklearn_pipe = pipe

    def _fit_distilbert(self, texts: list[str], labels: list[str], *, epochs: int) -> None:
        import torch
        from torch.utils.data import DataLoader, Dataset
        from transformers import (
            DistilBertForSequenceClassification,
            DistilBertTokenizerFast,
            get_linear_schedule_with_warmup,
        )

        tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
        model = DistilBertForSequenceClassification.from_pretrained(
            "distilbert-base-uncased",
            num_labels=len(LABELS),
            id2label=self.id2label,
            label2id=self.label2id,
        )

        class _DS(Dataset):
            def __init__(self, tx: list[str], y: list[str]):
                self.enc = tokenizer(
                    tx, truncation=True, padding=True, max_length=128, return_tensors="pt"
                )
                self.y = torch.tensor([self_outer.label2id[l] for l in y], dtype=torch.long)

            def __len__(self) -> int:
                return len(self.y)

            def __getitem__(self, idx: int) -> dict:
                return {
                    "input_ids": self.enc["input_ids"][idx],
                    "attention_mask": self.enc["attention_mask"][idx],
                    "labels": self.y[idx],
                }

        self_outer = self
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        model.to(device)
        ds = _DS(texts, labels)
        # Class-balanced sampling — minority segments (access/complex/protected) need airtime
        counts = np.bincount(
            [self.label2id[l] for l in labels], minlength=len(LABELS)
        ).astype(float)
        counts[counts == 0] = 1.0
        class_w = (counts.sum() / (len(LABELS) * counts)).astype(np.float32)
        sample_w = [float(class_w[self.label2id[l]]) for l in labels]
        sampler = torch.utils.data.WeightedRandomSampler(
            sample_w, num_samples=len(sample_w), replacement=True
        )
        loader = DataLoader(ds, batch_size=16, sampler=sampler)
        opt = torch.optim.AdamW(model.parameters(), lr=3e-5)
        total_steps = max(1, epochs * len(loader))
        sched = get_linear_schedule_with_warmup(opt, int(0.1 * total_steps), total_steps)
        loss_w = torch.tensor(class_w, dtype=torch.float, device=device)
        model.train()
        for _ in range(epochs):
            for batch in loader:
                opt.zero_grad()
                out = model(
                    input_ids=batch["input_ids"].to(device),
                    attention_mask=batch["attention_mask"].to(device),
                    labels=batch["labels"].to(device),
                )
                # Reweight CE using logits vs labels for minority recall
                logits = out.logits
                ce = torch.nn.functional.cross_entropy(
                    logits, batch["labels"].to(device), weight=loss_w
                )
                ce.backward()
                opt.step()
                sched.step()
        model.eval()
        self.model = model
        self.tokenizer = tokenizer
        self._device = device

    def predict_proba(self, texts: list[str]) -> np.ndarray:
        if self.backend == "distilbert" and self.model is not None:
            return self._predict_distilbert(texts)
        if self.sklearn_pipe is None:
            raise RuntimeError("Router not fitted")
        proba = self.sklearn_pipe.predict_proba(texts)
        # Align columns to LABELS order
        classes = list(self.sklearn_pipe.named_steps["clf"].classes_)
        out = np.zeros((len(texts), len(LABELS)), dtype=float)
        for j, c in enumerate(classes):
            out[:, self.label2id[c]] = proba[:, j]
        return out

    def _predict_distilbert(self, texts: list[str]) -> np.ndarray:
        import torch

        self.model.eval()
        probs = []
        with torch.no_grad():
            for i in range(0, len(texts), 32):
                batch = texts[i : i + 32]
                enc = self.tokenizer(
                    batch, truncation=True, padding=True, max_length=128, return_tensors="pt"
                )
                enc = {k: v.to(self._device) for k, v in enc.items()}
                logits = self.model(**enc).logits
                p = torch.softmax(logits, dim=-1).cpu().numpy()
                probs.append(p)
        return np.vstack(probs)

    def predict(self, texts: list[str]) -> list[dict[str, Any]]:
        proba = self.predict_proba(texts)
        results = []
        for i, row in enumerate(proba):
            idx = int(row.argmax())
            conf = float(row[idx])
            label = self.id2label[idx]
            route = "model"
            if conf < LOW_CONFIDENCE:
                route = "human_low_confidence"
            elif conf < HUMAN_REVIEW_CONFIDENCE:
                route = "human_borderline"
            results.append(
                {
                    "pred_segment": label,
                    "confidence": conf,
                    "route": route,
                    "proba": {self.id2label[j]: float(row[j]) for j in range(len(LABELS))},
                    "backend": self.backend,
                }
            )
        return results

    def save(self) -> None:
        meta = {"backend": self.backend, "labels": LABELS}
        (MODEL_DIR / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        if self.backend == "distilbert" and self.model is not None:
            self.model.save_pretrained(MODEL_DIR / "hf")
            self.tokenizer.save_pretrained(MODEL_DIR / "hf")
        if self.sklearn_pipe is not None:
            joblib.dump(self.sklearn_pipe, MODEL_DIR / "sklearn_pipe.joblib")
            # Always keep sklearn as emergency fallback artifact
        if self.backend == "distilbert":
            # also fit a sklearn shadow for dry-runs without GPU
            pass

    def load(self) -> "DistilBERTRouter":
        meta_path = MODEL_DIR / "meta.json"
        if not meta_path.exists():
            raise FileNotFoundError("No saved router")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        self.backend = meta["backend"]
        sk_path = MODEL_DIR / "sklearn_pipe.joblib"
        hf_dir = MODEL_DIR / "hf"
        if self.backend == "distilbert" and hf_dir.exists():
            import torch
            from transformers import DistilBertForSequenceClassification, DistilBertTokenizerFast

            self.tokenizer = DistilBertTokenizerFast.from_pretrained(hf_dir)
            self.model = DistilBertForSequenceClassification.from_pretrained(hf_dir)
            self._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            self.model.to(self._device)
            self.model.eval()
        if sk_path.exists():
            self.sklearn_pipe = joblib.load(sk_path)
            if self.backend != "distilbert" or self.model is None:
                self.backend = "tfidf_fallback"
        return self


def texts_from_frame(df: pd.DataFrame) -> list[str]:
    return (
        df["subject"].astype(str).fillna("") + " \n " + df["body"].astype(str).fillna("")
    ).tolist()
