from database.db import get_connection
from mpe_project_utils.security import hash_pwd
from mpe_project_utils.helpers import utc_now_str
from config import Config

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS datasets (
    dataset_id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    processed_path TEXT,
    task TEXT NOT NULL DEFAULT 'Sentiment Analysis',
    language_scope TEXT NOT NULL DEFAULT 'en,hi,te,ta,es,fr',
    rows INTEGER NOT NULL DEFAULT 0,
    columns INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'uploaded',
    uploaded_by INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY (uploaded_by) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS experiments (
    experiment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_name TEXT NOT NULL,
    dataset_id INTEGER NOT NULL,
    model_name TEXT NOT NULL,
    task TEXT NOT NULL,
    languages TEXT NOT NULL,
    prompt_mode TEXT NOT NULL DEFAULT 'zero-shot',
    num_examples INTEGER NOT NULL DEFAULT 2,
    temperature REAL NOT NULL DEFAULT 0.2,
    max_tokens INTEGER NOT NULL DEFAULT 128,
    split_ratio REAL NOT NULL DEFAULT 0.3,
    status TEXT NOT NULL DEFAULT 'configured',
    created_at TEXT NOT NULL,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
);

CREATE TABLE IF NOT EXISTS prompt_strategies (
    strategy_id INTEGER PRIMARY KEY AUTOINCREMENT,
    strategy_code TEXT UNIQUE NOT NULL,
    strategy_name TEXT NOT NULL,
    strategy_type TEXT NOT NULL,
    template TEXT NOT NULL,
    description TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS experiment_results (
    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id INTEGER NOT NULL,
    strategy_id INTEGER NOT NULL,
    strategy_code TEXT NOT NULL,
    language TEXT NOT NULL,
    accuracy REAL NOT NULL DEFAULT 0.0,
    precision REAL NOT NULL DEFAULT 0.0,
    recall REAL NOT NULL DEFAULT 0.0,
    f1_score REAL NOT NULL DEFAULT 0.0,
    generation_score REAL NOT NULL DEFAULT 0.0,
    confusion_matrix_json TEXT,
    classification_report_json TEXT,
    execution_time REAL NOT NULL DEFAULT 0.0,
    sample_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id),
    FOREIGN KEY (strategy_id) REFERENCES prompt_strategies(strategy_id)
);

CREATE TABLE IF NOT EXISTS predictions (
    prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    input_text TEXT NOT NULL,
    language TEXT NOT NULL,
    task TEXT NOT NULL,
    prompt_strategy TEXT NOT NULL,
    model_name TEXT NOT NULL,
    prompt_rendered TEXT,
    output_text TEXT NOT NULL,
    predicted_label TEXT,
    confidence REAL,
    execution_time REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS user_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    activity TEXT NOT NULL,
    route TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS prompt_experiment_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id INTEGER NOT NULL,
    prompt_version TEXT NOT NULL,
    response_status TEXT NOT NULL,
    error_message TEXT,
    execution_time REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
);

CREATE TABLE IF NOT EXISTS system_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL
);
"""

DEFAULT_STRATEGIES = [
    ("en_basic", "En-Basic (English Direct)", "Baseline", "Task: {task}\nInput ({language}): {text}\nProvide the exact output.", "Standard direct English task instruction baseline."),
    ("native_basic", "Native-Basic (Native Language)", "Monolingual", "[Native Instruction in {language}]\nTask: {task}\nText: {text}", "Constructs task instructions in the same native language as the input."),
    ("english_prompt", "English Role-Structured Prompt", "Baseline", "You are an expert multilingual NLP system. Task: {task}. Language: {language}. Analyze: {text}", "Structured English system prompt with explicit role and format constraints."),
    ("translate_en", "Translate-En Prompting", "Translation-Assisted", "Translate '{text}' ({language}) to English, then perform {task}.", "Two-stage pipeline: translates input to English before solving the NLP task."),
    ("zero_shot", "Zero-Shot Task Prompting", "Zero-Shot", "Perform {task} on the following {language} text without prior examples:\n{text}", "Pure zero-shot instruction leveraging pre-trained cross-lingual representations."),
    ("few_shot", "Few-Shot In-Context Prompting", "In-Context", "{examples}\nNow solve {task} for ({language}): {text}", "Provides curated labeled demonstrations prior to the target query."),
    ("cot_prompt", "Chain-of-Thought (En-CoT / Native-CoT)", "Reasoning", "Solve {task} step-by-step for ({language}): {text}\n1. Identify linguistic cues. 2. Map semantics. 3. Conclude label.", "Elicits structured step-by-step intermediate reasoning before final output."),
    ("cross_lingual", "Cross-Lingual Prompting (XLT / CLP)", "Cross-Lingual", "Step 1: Bridge {language} semantics into English representation.\nStep 2: Solve {task} for: {text}", "Cross-lingual alignment prompt bridging source language to English reasoning."),
    ("semantic_alignment", "Semantic Alignment (X-InSTA)", "Retrieval-Augmented", "Aligned Cross-Lingual Exemplars:\n{examples}\nTarget ({language}) [{task}]: {text}", "Retrieves semantically similar cross-lingual exemplars via cosine similarity."),
    ("dictionary_prompt", "Dictionary-Based Prompting (CoD / DIPMT)", "Lexical-Guided", "Lexical Glosses: {glossary}\nTask: {task} ({language}) -> {text}", "Injects bilingual dictionary word mappings to assist low-resource terms."),
    ("decomposed_prompt", "Decomposed Prompting (DecoMT / Sub-tasks)", "Decomposition", "Subtask 1: Segment clauses.\nSubtask 2: Extract features.\nSubtask 3: Final {task} for: {text}", "Breaks complex multilingual inference into sequential sub-problems."),
    ("post_edit_prompt", "Translation Post-Editing Prompt", "Refinement", "Draft Analysis: {draft}\nRefine fluency and accuracy for {task} ({language}): {text}", "Two-stage draft generation followed by quality-focused post-editing."),
]


def init_db(db_path: str = None):
    conn = get_connection(db_path, ensure_schema=False)
    cur = conn.cursor()
    cur.executescript(SCHEMA_SQL)

    # Seed Admin & Default Demo User
    cur.execute("SELECT user_id FROM users WHERE email = ?", (Config.ADMIN_EMAIL,))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (name, email, username, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("System Administrator", Config.ADMIN_EMAIL, "admin", hash_pwd(Config.ADMIN_PASSWORD), "admin", utc_now_str()),
        )

    # Seed Prompt Strategies
    for code, name, stype, tmpl, desc in DEFAULT_STRATEGIES:
        cur.execute(
            "INSERT OR IGNORE INTO prompt_strategies (strategy_code, strategy_name, strategy_type, template, description) VALUES (?, ?, ?, ?, ?)",
            (code, name, stype, tmpl, desc),
        )

    # Seed Default LLM Settings
    defaults = {
        "llm_provider": Config.LLM_PROVIDER,
        "llm_model": Config.LLM_DEFAULT_MODEL,
        "llm_api_base": Config.LLM_API_BASE_URL,
        "llm_api_key": Config.LLM_API_KEY,
        "default_temperature": "0.2",
        "default_max_tokens": "128",
    }
    for k, v in defaults.items():
        cur.execute("INSERT OR IGNORE INTO system_settings (setting_key, setting_value) VALUES (?, ?)", (k, v))

    conn.commit()
    conn.close()
