def evaluate_text_generation(references: list[str], hypotheses: list[str]) -> dict:
    if not references or not hypotheses:
        return {"token_overlap_f1": 0.0}
    scores = []
    for ref, hyp in zip(references, hypotheses):
        r_toks = set(str(ref).lower().split())
        h_toks = set(str(hyp).lower().split())
        if not r_toks or not h_toks:
            scores.append(0.0)
            continue
        inter = len(r_toks & h_toks)
        p = inter / len(h_toks)
        r = inter / len(r_toks)
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        scores.append(f1)
    return {"token_overlap_f1": round(sum(scores) / len(scores), 4)}
