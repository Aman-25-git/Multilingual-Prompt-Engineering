import os
import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from config import Config
from mpe_project_utils.security import admin_required
from mpe_project_utils.file_validator import allowed_file
from mpe_project_utils.constants import SUPPORTED_TASKS
from services.dataset_service import register_dataset, load_built_in_sample, load_benchmark_dataset, get_all_datasets, get_dataset_by_id

dataset_bp = Blueprint("dataset", __name__, url_prefix="/admin")


@dataset_bp.route("/upload", methods=["GET", "POST"])
@admin_required
def upload_dataset():
    if request.method == "POST":
        if request.form.get("load_benchmark") == "1":
            try:
                info = load_benchmark_dataset(session["user_id"])
                flash(f"Loaded 240-record multilingual benchmark dataset ({info['rows']} rows across {info['languages']}).", "success")
                return redirect(url_for("dataset.view_dataset", dataset_id=info["dataset_id"]))
            except Exception as exc:
                flash(str(exc), "danger")
                return redirect(url_for("dataset.upload_dataset"))

        if request.form.get("load_sample") == "1":
            try:
                info = load_built_in_sample(session["user_id"])
                flash(f"Loaded built-in multilingual dataset ({info['rows']} rows across {info['languages']}).", "success")
                return redirect(url_for("dataset.view_dataset", dataset_id=info["dataset_id"]))
            except Exception as exc:
                flash(str(exc), "danger")
                return redirect(url_for("dataset.upload_dataset"))

        file = request.files.get("dataset_file")
        task = request.form.get("task", "Sentiment Analysis")
        if not file or file.filename == "":
            flash("Please select a CSV, XLSX, or JSON dataset file.", "danger")
            return redirect(url_for("dataset.upload_dataset"))

        if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            flash("Unsupported file type. Allowed: CSV, XLSX, XLS, JSON.", "danger")
            return redirect(url_for("dataset.upload_dataset"))

        fname = secure_filename(file.filename)
        save_path = os.path.join(Config.DATASETS_DIR, "uploaded", fname)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        file.save(save_path)
        try:
            info = register_dataset(save_path, fname, task, session["user_id"])
            flash(f"Dataset '{fname}' uploaded ({info['rows']} rows).", "success")
            return redirect(url_for("dataset.view_dataset", dataset_id=info["dataset_id"]))
        except Exception as exc:
            flash(str(exc), "danger")
    return render_template("admin/upload_dataset.html", tasks=SUPPORTED_TASKS)


@dataset_bp.route("/view-dataset")
@admin_required
def view_dataset():
    datasets = get_all_datasets()
    ds_id = request.args.get("dataset_id", type=int)
    selected = get_dataset_by_id(ds_id) if ds_id else (datasets[0] if datasets else None)
    preview_rows = []
    columns = []
    if selected:
        path = selected["processed_path"] if selected["processed_path"] and os.path.exists(selected["processed_path"]) else selected["filepath"]
        if os.path.exists(path):
            df = pd.read_csv(path) if path.endswith(".csv") else pd.read_excel(path)
            columns = df.columns.tolist()
            preview_rows = df.head(50).fillna("").to_dict(orient="records")
    return render_template("admin/view_dataset.html", datasets=datasets, selected=selected, columns=columns, rows=preview_rows)
