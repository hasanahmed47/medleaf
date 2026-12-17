import sys

from db import connect, to_vector_literal
from embedder import embed_query

SEARCH = """
SELECT medicine, section, text, 1 - (embedding <=> %s::vector) AS score
FROM chunks
ORDER BY embedding <=> %s::vector
LIMIT %s
"""


def search(question, limit=5):
    literal = to_vector_literal(embed_query(question))
    with connect() as connection:
        cursor = connection.cursor()
        cursor.execute(SEARCH, (literal, literal, limit))
        return cursor.fetchall()


def main():
    question = " ".join(sys.argv[1:]) or "Can I take ibuprofen during pregnancy?"
    print(f"Question: {question}\n")
    for medicine, section, text, score in search(question):
        print(f"{score:.3f} | {medicine} | {section}")
        print(f"    {text[:150]}\n")


if __name__ == "__main__":
    main()