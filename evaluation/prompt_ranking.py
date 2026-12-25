from collections import defaultdict


def rank_prompt_strategies(result_rows: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for r in result_rows:
        grouped[r["strategy_code"]].append(r)

    ranked = []
    for code, items in grouped.items():
        avg_acc = sum(x["accuracy"] for x in items) / len(items)
        avg_prec = sum(x["precision"] for x in items) / len(items)
        avg_rec = sum(x["recall"] for x in items) / len(items)
        avg_f1 = sum(x["f1_score"] for x in items) / len(items)
        avg_time = sum(x["execution_time"] for x in items) / len(items)
        ranked.append({
            "strategy_code": code,
            "evaluations": len(items),
            "avg_accuracy": round(avg_acc, 4),
            "avg_precision": round(avg_prec, 4),
            "avg_recall": round(avg_rec, 4),
            "avg_f1": round(avg_f1, 4),
            "avg_time_ms": round(avg_time * 1000, 2),
        })
    ranked.sort(key=lambda x: (x["avg_f1"], x["avg_accuracy"]), reverse=True)
    return ranked
