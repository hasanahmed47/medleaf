import json

from db import connect, to_vector_literal
from embedder import embed_texts
from settings import BATCH_SIZE, CHUNKS_FILE

INSERT = """
INSERT INTO chunks
    (chunk_id, medicine, section, chunk_index, text, set_id, source_url, effective_date, embedding)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
ON CONFLICT (chunk_id) DO UPDATE
SET text = EXCLUDED.text, embedding = EXCLUDED.embedding
"""


def read_chunks():
    with open(CHUNKS_FILE, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def batches(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def build_row(chunk, vector):
    return (
        chunk["chunk_id"],
        chunk["medicine"],
        chunk["section"],
        chunk["chunk_index"],
        chunk["text"],
        chunk["set_id"],
        chunk["source_url"],
        chunk["effective_date"],
        to_vector_literal(vector),
    )


def main():
    chunks = read_chunks()
    print(f"Loaded {len(chunks)} chunks")

    with connect() as connection:
        cursor = connection.cursor()
        done = 0
        for batch in batches(chunks, BATCH_SIZE):
            vectors = embed_texts([chunk["embed_text"] for chunk in batch])
            rows = [build_row(chunk, vector) for chunk, vector in zip(batch, vectors)]
            cursor.executemany(INSERT, rows)
            done += len(batch)
            print(f"  stored {done}/{len(chunks)}")

    print("Done")


if __name__ == "__main__":
    main()