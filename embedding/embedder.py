from fastembed import TextEmbedding
from settings import MODEL_CACHE_DIR, MODEL_NAME, QUERY_PREFIX

_model = None

def get_model():
    global _model
    if _model is None:
        _model = TextEmbedding(model_name=MODEL_NAME, cache_dir=MODEL_CACHE_DIR)
    return _model




def embed_texts(texts):
    model = get_model()
    return list(model.embed(texts))


def embed_query(question):
    return embed_texts([QUERY_PREFIX + question])[0]