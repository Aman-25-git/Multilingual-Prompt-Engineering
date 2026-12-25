import os
import pandas as pd
import json


def allowed_file(filename: str, allowed_exts: set) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_exts


def validate_dataset_file(filepath: str) -> tuple[bool, str, pd.DataFrame | None]:
    ext = os.path.splitext(filepath)[1].lower()
    try:
        if ext == ".csv":
            df = pd.read_csv(filepath)
        elif ext in {".xlsx", ".xls"}:
            df = pd.read_excel(filepath)
        elif ext == ".json":
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            df = pd.DataFrame(data)
        else:
            return False, f"Unsupported file format: {ext}", None
    except Exception as exc:
        return False, f"Failed to parse dataset: {exc}", None

    if df.empty:
        return False, "Uploaded dataset contains 0 rows.", None

    cols = {c.strip().lower(): c for c in df.columns}
    if "text" not in cols and "source_text" not in cols:
        return False, "Dataset must include a 'text' or 'source_text' column.", None

    return True, "Valid dataset", df
