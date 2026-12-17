from contextlib import contextmanager

import pg8000.dbapi

from settings import DB_CONFIG


@contextmanager
def connect():
    connection = pg8000.dbapi.connect(**DB_CONFIG)
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def to_vector_literal(vector):
    numbers = ",".join(f"{value:.6f}" for value in vector)
    return f"[{numbers}]"