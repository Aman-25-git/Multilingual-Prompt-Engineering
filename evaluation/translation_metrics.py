from evaluation.generation_metrics import evaluate_text_generation


def evaluate_translation(references: list[str], hypotheses: list[str]) -> dict:
    res = evaluate_text_generation(references, hypotheses)
    return {"bleu_proxy_score": res["token_overlap_f1"]}
