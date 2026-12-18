from db import connect, to_vector_literal
from embedder import embed_query

from .aliases import expand_question, find_medicines

SEARCH = """
SELECT medicine, section, text, source_url, 1 - (embedding <=> %s::vector) AS score
FROM chunks
ORDER BY embedding <=> %s::vector
LIMIT %s
"""

SEARCH_FILTERED = """
SELECT medicine, section, text, source_url, 1 - (embedding <=> %s::vector) AS score
FROM chunks
WHERE medicine = ANY(%s)
ORDER BY embedding <=> %s::vector
LIMIT %s
"""

SYMPTOM_SECTIONS = ["purpose", "indications_and_usage"]

SEARCH_SYMPTOM = """
SELECT medicine, section, text, source_url, score FROM (
    SELECT DISTINCT ON (medicine)
        medicine, section, text, source_url,
        1 - (embedding <=> %s::vector) AS score
    FROM chunks
    WHERE section = ANY(%s)
    ORDER BY medicine, embedding <=> %s::vector
) best
ORDER BY score DESC
LIMIT %s
"""


def rows_to_chunks(rows):
    chunks = []
    for medicine, section, text, source_url, score in rows:
        chunks.append(
            {
                "medicine": medicine,
                "section": section,
                "text": text,
                "source_url": source_url,
                "score": float(score),
            }
        )
    return chunks


def retrieve(question, limit, medicines=None):
    if medicines is None:
        medicines = find_medicines(question)
    literal = to_vector_literal(embed_query(expand_question(question, medicines)))

    with connect() as connection:
        cursor = connection.cursor()
        if medicines:
            cursor.execute(SEARCH_FILTERED, (literal, medicines, literal, limit))
        else:
            cursor.execute(SEARCH, (literal, literal, limit))
        rows = cursor.fetchall()

    return rows_to_chunks(rows)


def retrieve_for_symptom(question, limit):
    literal = to_vector_literal(embed_query(question))

    with connect() as connection:
        cursor = connection.cursor()
        cursor.execute(SEARCH_SYMPTOM, (literal, SYMPTOM_SECTIONS, literal, limit))
        rows = cursor.fetchall()

    return rows_to_chunks(rows)