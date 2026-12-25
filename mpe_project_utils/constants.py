SUPPORTED_LANGUAGES = {
    "en": {"name": "English", "family": "Indo-European", "resource": "High-Resource"},
    "hi": {"name": "Hindi", "family": "Indo-European", "resource": "High-Resource"},
    "te": {"name": "Telugu", "family": "Dravidian", "resource": "Low-Resource"},
    "ta": {"name": "Tamil", "family": "Dravidian", "resource": "Low-Resource"},
    "bn": {"name": "Bengali", "family": "Indo-European", "resource": "High-Resource"},
    "es": {"name": "Spanish", "family": "Indo-European", "resource": "High-Resource"},
    "fr": {"name": "French", "family": "Indo-European", "resource": "High-Resource"},
    "ar": {"name": "Arabic", "family": "Afro-Asiatic", "resource": "High-Resource"},
}

SUPPORTED_TASKS = [
    "Sentiment Analysis",
    "Text Classification",
    "Question Answering",
    "Machine Translation",
    "Summarization",
    "Named Entity Recognition",
    "Paraphrasing",
    "Toxicity Detection",
]

AVAILABLE_MODELS = [
    "multilingual-adaptive-llm-v1",
    "gemini-2.5-flash",
    "gpt-4o-mini",
    "llama-3.1-8b-instant",
    "llama3.2:latest",
    "xlm-r-prompt-reasoner",
]
