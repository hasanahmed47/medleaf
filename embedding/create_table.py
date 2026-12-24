from db import connect
from settings import EMBEDDING_DIM

CREATE_EXTENSION = "CREATE EXTENSION IF NOT EXISTS vector"

CREATE_TABLE = f"""
CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,
    medicine TEXT NOT NULL,
    section TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    text TEXT NOT NULL,
    set_id TEXT,
    source_url TEXT,
    effective_date TEXT,
    embedding vector({EMBEDDING_DIM}) NOT NULL
)
"""

CREATE_INDEX = """
CREATE INDEX IF NOT EXISTS chunks_embedding_idx
ON chunks USING hnsw (embedding vector_cosine_ops)
"""


def main():
    with connect() as connection:
        cursor = connection.cursor()
        cursor.execute(CREATE_EXTENSION)
        cursor.execute(CREATE_TABLE)
        cursor.execute(CREATE_INDEX)
    print("Table and index ready")


if __name__ == "__main__":
    main()