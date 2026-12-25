from flask import Blueprint, render_template
from services.visualization_service import get_dashboard_analytics
from services.prompt_service import get_all_db_strategies
from mpe_project_utils.constants import SUPPORTED_LANGUAGES, SUPPORTED_TASKS, AVAILABLE_MODELS

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    analytics = get_dashboard_analytics()
    strategies = get_all_db_strategies(active_only=True)
    return render_template(
        "index.html",
        analytics=analytics,
        strategies=strategies,
        languages=SUPPORTED_LANGUAGES,
        tasks=SUPPORTED_TASKS,
        models=AVAILABLE_MODELS,
    )


@main_bp.route("/about")
def about():
    analytics = get_dashboard_analytics()
    return render_template("about.html", analytics=analytics)


@main_bp.route("/contact")
def contact():
    return render_template("contact.html")
