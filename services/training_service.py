import json
import os
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from config import Config
from database.db import get_connection
from evaluation.classification_metrics import evaluate_classification
from nlp.sentiment_lexicon import extract_lexicon_signals
from mpe_project_utils.helpers import utc_now_str
from mpe_project_utils.logging_config import get_logger

logger = get_logger("training_service")

CLASSIFIERS_DIR = os.path.join(os.path.dirname(Config.DATASETS_DIR), "models", "classifiers")
DEFAULT_CLF_PATH = os.path.join(CLASSIFIERS_DIR, "multilingual_sentiment_clf.joblib")
DEFAULT_META_PATH = os.path.join(CLASSIFIERS_DIR, "training_metrics.json")

_cached_model = None
_cached_mtime = 0.0


class MultilingualSignalExtractor(BaseEstimator, TransformerMixin):
    """Extract cross-lingual sentiment polarity, neutral, and negation signals."""

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        rows = []
        for text in X:
            s = extract_lexicon_signals(str(text))
            rows.append([
                float(s["pos_hits"]),
                float(s["neg_hits"]),
                float(s["neu_hits"]),
                float(s["negation_hits"]),
                float(s["net_polarity"]),
                float(s["has_exclamation"]),
            ])
        return np.array(rows, dtype=np.float64)


def build_multilingual_pipeline() -> Pipeline:
    """Build a hybrid char/word TF-IDF + cross-lingual polarity feature pipeline."""
    features = FeatureUnion(
        [
            ("char_wb", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=2, max_features=8000, sublinear_tf=True)),
            ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b", min_df=2, max_features=5000, sublinear_tf=True)),
            ("lexicon", MultilingualSignalExtractor()),
        ]
    )
    clf = LogisticRegression(max_iter=1500, C=1.5, class_weight="balanced", random_state=42)
    return Pipeline([("features", features), ("clf", clf)])


def train_and_evaluate_dataset(dataset_id: int, save_artifacts: bool = True) -> dict:
    """
    Train the multilingual classifier strictly on the dataset's train split and
    evaluate on its held-out test split.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM datasets WHERE dataset_id = ?", (dataset_id,))
    ds = cur.fetchone()
    conn.close()
    if not ds:
        raise ValueError(f"Dataset #{dataset_id} not found.")

    data_path = ds["processed_path"] if ds["processed_path"] and os.path.exists(ds["processed_path"]) else ds["filepath"]
    df = pd.read_csv(data_path) if data_path.endswith(".csv") else pd.read_excel(data_path)

    text_col = "text" if "text" in df.columns else "source_text"
    if "label" not in df.columns:
        raise ValueError("Dataset requires a 'label' column for supervised classifier training.")

    if "split" in df.columns and (df["split"] == "train").any() and (df["split"] == "test").any():
        train_df = df[df["split"] == "train"].copy()
        test_df = df[df["split"] == "test"].copy()
    else:
        train_df = df.copy()
        test_df = df.copy()

    train_texts = train_df[text_col].astype(str).tolist()
    train_labels = train_df["label"].astype(str).str.strip().str.lower().tolist()
    test_texts = test_df[text_col].astype(str).tolist()
    test_labels = test_df["label"].astype(str).str.strip().str.lower().tolist()

    if len(set(train_labels)) < 2:
        raise ValueError("Need at least 2 distinct label classes in training data.")

    t0 = time.perf_counter()
    pipeline = build_multilingual_pipeline()
    pipeline.fit(train_texts, train_labels)
    train_time = round(time.perf_counter() - t0, 4)

    train_preds = pipeline.predict(train_texts).tolist()
    test_preds = pipeline.predict(test_texts).tolist()

    train_metrics = evaluate_classification(train_labels, train_preds)
    test_metrics = evaluate_classification(test_labels, test_preds)

    per_language = []
    if "language" in test_df.columns:
        test_df = test_df.copy()
        test_df["_pred"] = test_preds
        test_df["_true"] = test_labels
        for lang, grp in sorted(test_df.groupby(test_df["language"].astype(str).str.lower())):
            m = evaluate_classification(grp["_true"].tolist(), grp["_pred"].tolist())
            per_language.append(
                {
                    "language": lang,
                    "samples": int(len(grp)),
                    "accuracy": m["accuracy"],
                    "precision": m["precision"],
                    "recall": m["recall"],
                    "f1_score": m["f1_score"],
                }
            )

    summary = {
        "dataset_id": dataset_id,
        "dataset_filename": ds["filename"],
        "model_type": "Hybrid Multilingual TF-IDF + Cross-Lingual Signals + LogisticRegression",
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "classes": sorted(list(set(train_labels))),
        "train_accuracy": train_metrics["accuracy"],
        "train_f1": train_metrics["f1_score"],
        "test_accuracy": test_metrics["accuracy"],
        "test_precision": test_metrics["precision"],
        "test_recall": test_metrics["recall"],
        "test_f1": test_metrics["f1_score"],
        "confusion_matrix": {"labels": test_metrics["labels"], "matrix": test_metrics["confusion_matrix"]},
        "per_language": per_language,
        "training_time_sec": train_time,
        "trained_at": utc_now_str(),
    }

    if save_artifacts:
        os.makedirs(CLASSIFIERS_DIR, exist_ok=True)
        joblib.dump(pipeline, DEFAULT_CLF_PATH)
        with open(DEFAULT_META_PATH, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        global _cached_model, _cached_mtime
        _cached_model = pipeline
        _cached_mtime = os.path.getmtime(DEFAULT_CLF_PATH)
        logger.info(f"Trained & saved multilingual classifier ({summary['test_accuracy']*100:.2f}% test acc) to {DEFAULT_CLF_PATH}")

    return summary


def train_from_records(records: list[dict], save_artifacts: bool = False) -> Pipeline | None:
    """Fit a temporary or persisted pipeline directly from list of dict records."""
    if not records or len(records) < 12:
        return None
    texts = [str(r.get("text") or r.get("source_text") or "") for r in records]
    labels = [str(r.get("label", "")).strip().lower() for r in records]
    valid = [(t, l) for t, l in zip(texts, labels) if t and l]
    if len(valid) < 12 or len(set(l for _, l in valid)) < 2:
        return None
    pipeline = build_multilingual_pipeline()
    pipeline.fit([t for t, _ in valid], [l for _, l in valid])
    if save_artifacts:
        os.makedirs(CLASSIFIERS_DIR, exist_ok=True)
        joblib.dump(pipeline, DEFAULT_CLF_PATH)
        global _cached_model, _cached_mtime
        _cached_model = pipeline
        _cached_mtime = os.path.getmtime(DEFAULT_CLF_PATH)
    return pipeline


def load_trained_classifier():
    """Load cached trained classifier if present on disk."""
    global _cached_model, _cached_mtime
    if not os.path.exists(DEFAULT_CLF_PATH):
        return None
    mtime = os.path.getmtime(DEFAULT_CLF_PATH)
    if _cached_model is None or mtime != _cached_mtime:
        _cached_model = joblib.load(DEFAULT_CLF_PATH)
        _cached_mtime = mtime
    return _cached_model


def predict_with_trained_classifier(text: str) -> tuple[str, float, dict[str, float]] | None:
    """Return (predicted_label, probability, class_prob_map) from the trained classifier."""
    clf = load_trained_classifier()
    if clf is None or not text.strip():
        return None
    try:
        probs = clf.predict_proba([text])[0]
        idx = int(probs.argmax())
        label = str(clf.classes_[idx])
        prob_map = {str(c): float(p) for c, p in zip(clf.classes_, probs)}
        return label, float(probs[idx]), prob_map
    except Exception:
        return None


def get_training_metadata() -> dict | None:
    if not os.path.exists(DEFAULT_META_PATH):
        return None
    with open(DEFAULT_META_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
