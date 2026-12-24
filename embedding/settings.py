import os
from pathlib import Path

CHUNKS_FILE = Path(__file__).parent.parent / "chunking" / "output" / "chunks.jsonl"

DB_CONFIG = {
    "user": os.getenv("DB_USER", "medleaf"),
    "password": os.getenv("DB_PASSWORD", "medleaf"),
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "5433")),
    "database": os.getenv("DB_NAME", "medleaf"),
}

DB_USE_SSL = os.getenv("DB_SSL", "0") == "1"
DB_CONNECT_TIMEOUT = int(os.getenv("DB_CONNECT_TIMEOUT", "30"))

MODEL_NAME = "BAAI/bge-small-en-v1.5"
MODEL_CACHE_DIR = os.getenv("MODEL_CACHE_DIR", "/models")
EMBEDDING_DIM = 384
BATCH_SIZE = 32
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "