import os
import pandas as pd
from sklearn.model_selection import train_test_split
from config import Config
from database.db import get_connection
from mpe_project_utils.file_validator import validate_dataset_file
from nlp.text_cleaner import clean_multilingual_text
from nlp.language_detector import detect_language
from nlp.label_encoder import normalize_label


def preprocess_dataset(dataset_id: int, test_size: float = 0.3) -> dict:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM datasets WHERE dataset_id = ?", (dataset_id,))
    ds = cur.fetchone()
    if not ds:
        conn.close()
        raise ValueError("Dataset not found.")

    ok, msg, df = validate_dataset_file(ds["filepath"])
    if not ok:
        conn.close()
        raise ValueError(msg)

    initial_rows = len(df)
    text_col = "text" if "text" in df.columns else "source_text"
    df = df.dropna(subset=[text_col]).copy()
    df[text_col] = df[text_col].astype(str).apply(clean_multilingual_text)
    df = df[df[text_col] != ""].drop_duplicates(subset=[text_col]).reset_index(drop=True)

    if "language" not in df.columns:
        df["language"] = df[text_col].apply(detect_language)
    else:
        df["language"] = df["language"].fillna("").astype(str).str.strip().str.lower()
        mask_empty = df["language"] == ""
        df.loc[mask_empty, "language"] = df.loc[mask_empty, text_col].apply(detect_language)

    if "label" in df.columns:
        df["label"] = df["label"].fillna("neutral").astype(str).apply(normalize_label)

    # Stratified Train/Test split (preserving language & label balance when feasible)
    if len(df) >= 4:
        stratify_col = None
        if "label" in df.columns and "language" in df.columns:
            combo = df["language"].astype(str) + "_" + df["label"].astype(str)
            if combo.value_counts().min() >= 2 and int(len(df) * test_size) >= combo.nunique():
                stratify_col = combo
            elif df["label"].value_counts().min() >= 2 and int(len(df) * test_size) >= df["label"].nunique():
                stratify_col = df["label"]
        elif "label" in df.columns and df["label"].value_counts().min() >= 2:
            stratify_col = df["label"]

        train_df, test_df = train_test_split(df, test_size=test_size, random_state=42, stratify=stratify_col)
    else:
        train_df, test_df = df.copy(), df.copy()

    df["split"] = "train"
    df.loc[test_df.index, "split"] = "test"

    proc_path = os.path.join(Config.DATASETS_DIR, "processed", f"dataset_{dataset_id}_processed.csv")
    train_path = os.path.join(Config.DATASETS_DIR, "train", f"dataset_{dataset_id}_train.csv")
    test_path = os.path.join(Config.DATASETS_DIR, "test", f"dataset_{dataset_id}_test.csv")

    os.makedirs(os.path.dirname(proc_path), exist_ok=True)
    os.makedirs(os.path.dirname(train_path), exist_ok=True)
    os.makedirs(os.path.dirname(test_path), exist_ok=True)

    df.to_csv(proc_path, index=False, encoding="utf-8")
    train_df.to_csv(train_path, index=False, encoding="utf-8")
    test_df.to_csv(test_path, index=False, encoding="utf-8")

    lang_scope = ",".join(sorted(df["language"].unique().tolist()))
    cur.execute(
        "UPDATE datasets SET processed_path = ?, rows = ?, language_scope = ?, status = 'preprocessed' WHERE dataset_id = ?",
        (proc_path, int(len(df)), lang_scope, dataset_id),
    )
    conn.commit()
    conn.close()

    return {
        "dataset_id": dataset_id,
        "initial_rows": initial_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": initial_rows - len(df),
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "languages": lang_scope,
        "processed_path": proc_path,
    }
