from nlp.text_similarity import rank_similar_examples


def retrieve_few_shot_examples(
    query_text: str,
    pool_records: list[dict],
    k: int = 2,
    semantic: bool = True,
    target_lang: str = None,
) -> list[dict]:
    if not pool_records:
        return []
    filtered = [r for r in pool_records if r["text"].strip() != query_text.strip()]
    if not filtered:
        filtered = pool_records

    if semantic:
        return rank_similar_examples(query_text, filtered, top_k=k)

    if target_lang:
        same_lang = [r for r in filtered if r.get("language") == target_lang]
        if len(same_lang) >= k:
            return same_lang[:k]
    return filtered[:k]
