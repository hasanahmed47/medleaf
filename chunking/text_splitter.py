import re

SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")
BULLET_SYMBOLS = re.compile("[\u25a0\u25cf\u25aa\u25e6\u2022]")


def clean_text(text):
    text = BULLET_SYMBOLS.sub("-", text)
    return re.sub(r"\s+", " ", text).strip()


def split_into_pieces(text, max_chars):
    pieces = []

    for sentence in SENTENCE_BREAK.split(text):
        if len(sentence) <= max_chars:
            pieces.append(sentence)
            continue

        for start in range(0, len(sentence), max_chars):
            pieces.append(sentence[start:start + max_chars])

    return pieces


def joined_length(pieces):
    return len(" ".join(pieces))


def overlap_tail(pieces, overlap_chars):
    tail = []
    length = 0

    for piece in reversed(pieces):
        if length + len(piece) > overlap_chars:
            break
        tail.insert(0, piece)
        length += len(piece) + 1

    return tail


def split_text(text, max_chars, overlap_chars):
    text = clean_text(text)
    if not text:
        return []

    chunks = []
    current = []

    for piece in split_into_pieces(text, max_chars):
        if current and joined_length(current + [piece]) > max_chars:
            chunks.append(" ".join(current))
            current = overlap_tail(current, overlap_chars)

            if current and joined_length(current + [piece]) > max_chars:
                current = []

        current.append(piece)

    chunks.append(" ".join(current))
    return chunks
