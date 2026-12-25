from collections import defaultdict


def aggregate_language_metrics(result_rows: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for r in result_rows:
        grouped[r["language"]].append(r)

    summary = []
    for lang, items in sorted(grouped.items()):
        avg_acc = sum(x["accuracy"] for x in items) / len(items)
        avg_f1 = sum(x["f1_score"] for x in items) / len(items)
        best_item = max(items, key=lambda x: x["f1_score"])
        summary.append({
            "language": lang,
            "runs": len(items),
            "avg_accuracy": round(avg_acc, 4),
            "avg_f1": round(avg_f1, 4),
            "best_strategy": best_item["strategy_code"],
            "best_f1": round(best_item["f1_score"], 4),
        })
    return summary
