import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ["SECRET_KEY"]
    DB_PATH = os.path.join(BASE_DIR, "instance", "multilingual_prompt.db")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "datasets")
    REPORTS_FOLDER = os.path.join(BASE_DIR, "uploads", "reports")
    DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
    EXPERIMENTS_DIR = os.path.join(BASE_DIR, "experiments")
    CHARTS_DIR = os.path.join(BASE_DIR, "static", "charts")

    MAX_CONTENT_LENGTH = 32 * 1024 * 1024  # 32 MB
    ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls", "json"}

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "hybrid_local_api")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_API_BASE_URL = os.getenv("LLM_API_BASE_URL", "https://api.openai.com/v1")
    LLM_DEFAULT_MODEL = os.getenv("LLM_DEFAULT_MODEL", "multilingual-adaptive-llm-v1")

    ADMIN_EMAIL = os.environ["ADMIN_EMAIL"].strip().lower()
    ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]
