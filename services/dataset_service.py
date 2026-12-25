import os
import shutil
import pandas as pd
from config import Config
from database.db import get_connection
from mpe_project_utils.file_validator import validate_dataset_file
from mpe_project_utils.helpers import utc_now_str


def register_dataset(filepath: str, filename: str, task: str, uploaded_by: int) -> dict:
    ok, msg, df = validate_dataset_file(filepath)
    if not ok:
        raise ValueError(msg)

    langs = sorted(df["language"].dropna().astype(str).unique().tolist()) if "language" in df.columns else ["en"]
    lang_scope = ",".join(langs)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO datasets (filename, filepath, task, language_scope, rows, columns, status, uploaded_by, created_at)
           VALUES (?, ?, ?, ?, ?, ?, 'uploaded', ?, ?)""",
        (filename, filepath, task, lang_scope, int(len(df)), int(len(df.columns)), uploaded_by, utc_now_str()),
    )
    dataset_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"dataset_id": dataset_id, "filename": filename, "rows": len(df), "columns": len(df.columns), "languages": lang_scope}


def load_built_in_sample(admin_id: int) -> dict:
    src = os.path.join(Config.DATASETS_DIR, "samples", "multilingual_sentiment_sample.csv")
    dst = os.path.join(Config.DATASETS_DIR, "uploaded", "multilingual_sentiment_sample.csv")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    return register_dataset(dst, "multilingual_sentiment_sample.csv", "Sentiment Analysis", admin_id)


def load_benchmark_dataset(admin_id: int) -> dict:
    src = os.path.join(Config.DATASETS_DIR, "samples", "multilingual_sentiment_benchmark.csv")
    dst = os.path.join(Config.DATASETS_DIR, "uploaded", "multilingual_sentiment_benchmark.csv")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    return register_dataset(dst, "multilingual_sentiment_benchmark.csv", "Sentiment Analysis", admin_id)


def get_all_datasets() -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM datasets ORDER BY dataset_id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_dataset_by_id(dataset_id: int) -> dict | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM datasets WHERE dataset_id = ?", (dataset_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None
