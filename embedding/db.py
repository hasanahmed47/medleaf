from contextlib import contextmanager

import pg8000.dbapi

from settings import DB_CONFIG, DB_CONNECT_TIMEOUT, DB_USE_SSL


@contextmanager
def connect():
    options = dict(DB_CONFIG, timeout=DB_CONNECT_TIMEOUT)
    if DB_USE_SSL:
        options["ssl_context"] = True

    connection = pg8000.dbapi.connect(**options)
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def to_vector_literal(vector):
    numbers = ",".join(f"{value:.6f}" for value in vector)
    return f"[{numbers}]"