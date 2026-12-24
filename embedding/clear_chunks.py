from db import connect


def main():
    with connect() as connection:
        connection.cursor().execute("TRUNCATE chunks")
    print("chunks table cleared")


if __name__ == "__main__":
    main()