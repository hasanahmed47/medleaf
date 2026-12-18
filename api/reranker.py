import logging

from settings import MODEL_CACHE_DIR

logger = logging.getLogger("medleaf")

RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"

_model = None


def load_model():
    global _model
    if _model is None:
        from fastembed.rerank.cross_encoder import TextCrossEncoder

        _model = TextCrossEncoder(model_name=RERANK_MODEL, cache_dir=MODEL_CACHE_DIR)
    return _model


def rerank(question, chunks, limit):
    if len(chunks) <= 1:
        return chunks[:limit]

    try:
        texts = [chunk["text"] for chunk in chunks]
        scores = list(load_model().rerank(question, texts))
    except Exception as error:
        logger.warning("Reranking failed (%s). Keeping the vector order.", error)
        return chunks[:limit]

    ranked = sorted(zip(scores, chunks), key=lambda pair: pair[0], reverse=True)

    result = []
    for score, chunk in ranked[:limit]:
        chunk["rerank_score"] = float(score)
        result.append(chunk)
    return result