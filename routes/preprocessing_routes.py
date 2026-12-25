from flask import Blueprint, render_template, request, redirect, url_for, flash
from mpe_project_utils.security import admin_required
from services.dataset_service import get_all_datasets
from services.preprocessing_service import preprocess_dataset

preprocessing_bp = Blueprint("preprocessing", __name__, url_prefix="/admin")


@preprocessing_bp.route("/preprocess", methods=["GET", "POST"])
@admin_required
def preprocess():
    datasets = get_all_datasets()
    summary = None
    if request.method == "POST":
        ds_id = request.form.get("dataset_id", type=int)
        split_ratio = request.form.get("test_split", type=float) or 0.3
        if not ds_id:
            flash("Please select a dataset.", "danger")
        else:
            try:
                summary = preprocess_dataset(ds_id, test_size=split_ratio)
                flash(f"Dataset #{ds_id} preprocessed: {summary['cleaned_rows']} clean records ready.", "success")
                datasets = get_all_datasets()
            except Exception as exc:
                flash(str(exc), "danger")
    return render_template("admin/preprocess.html", datasets=datasets, summary=summary)
