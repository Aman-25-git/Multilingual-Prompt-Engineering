import numpy as np
from nlp.multilingual_embeddings import MultilingualSemanticEncoder


def rank_similar_examples(query_text: str, candidate_records: list[dict], top_k: int = 3) -> list[dict]:
    if not candidate_records:
        return []
    corpus = [r["text"] for r in candidate_records] + [query_text]
    encoder = MultilingualSemanticEncoder()
    vecs = encoder.encode(corpus)
    q_vec = vecs[-1]
    c_vecs = vecs[:-1]

    q_norm = np.linalg.norm(q_vec) + 1e-9
    sims = []
    for idx, c_vec in enumerate(c_vecs):
        score = float(np.dot(q_vec, c_vec) / (q_norm * (np.linalg.norm(c_vec) + 1e-9)))
        sims.append((score, candidate_records[idx]))

    sims.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in sims[:top_k]]
