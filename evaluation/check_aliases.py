from api.aliases import ALIASES
from db import connect


def stored_medicines():
    with connect() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT medicine, COUNT(*) FROM chunks GROUP BY medicine")
        return dict(cursor.fetchall())


def main():
    stored = stored_medicines()
    known = set(ALIASES)

    missing_alias = sorted(set(stored) - known)
    missing_data = sorted(known - set(stored))

    print(f"Medicines in the database: {len(stored)}")
    print(f"Medicines in aliases.py:   {len(known)}")
    print(f"In database but no alias:  {missing_alias if missing_alias else 'none'}")
    print(f"Alias but no data loaded:  {missing_data if missing_data else 'none'}")


if __name__ == "__main__":
    main()