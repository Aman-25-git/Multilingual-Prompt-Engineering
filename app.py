import os
from flask import Flask, render_template
from config import Config
from database.models import init_db
from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.dataset_routes import dataset_bp
from routes.preprocessing_routes import preprocessing_bp
from routes.experiment_routes import experiment_bp
from routes.evaluation_routes import evaluation_bp
from routes.prompt_routes import prompt_bp
from routes.prediction_routes import prediction_bp
from routes.history_routes import history_bp
from routes.api_routes import api_bp


def create_app() -> Flask:
    app = Flask(__name__)
    for folder in ("uploads/datasets", "uploads/reports", "datasets/uploaded", "datasets/processed", "datasets/train", "datasets/test", "experiments/results", "experiments/logs", "models/classifiers", "static/charts"):
        os.makedirs(os.path.join(app.root_path, folder), exist_ok=True)
    app.config.from_object(Config)

    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)
    init_db(Config.DB_PATH)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(dataset_bp)
    app.register_blueprint(preprocessing_bp)
    app.register_blueprint(experiment_bp)
    app.register_blueprint(evaluation_bp)
    app.register_blueprint(prompt_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(api_bp)

    @app.errorhandler(403)
    def err_403(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def err_404(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def err_500(e):
        return render_template("errors/500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
