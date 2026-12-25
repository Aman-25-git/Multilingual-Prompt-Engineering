from evaluation.classification_metrics import evaluate_classification
from evaluation.translation_metrics import evaluate_translation
from evaluation.generation_metrics import evaluate_text_generation


def evaluate_predictions_for_task(task: str, y_true: list[str], y_pred: list[str]) -> dict:
    if task in {"Sentiment Analysis", "Text Classification", "Toxicity Detection"}:
        return evaluate_classification(y_true, y_pred)
    if task == "Machine Translation":
        m = evaluate_translation(y_true, y_pred)
        return {"accuracy": m["bleu_proxy_score"], "precision": m["bleu_proxy_score"], "recall": m["bleu_proxy_score"], "f1_score": m["bleu_proxy_score"], "labels": [], "confusion_matrix": [], "report": m}
    m = evaluate_text_generation(y_true, y_pred)
    return {"accuracy": m["token_overlap_f1"], "precision": m["token_overlap_f1"], "recall": m["token_overlap_f1"], "f1_score": m["token_overlap_f1"], "labels": [], "confusion_matrix": [], "report": m}
