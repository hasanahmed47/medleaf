import json

from settings import INPUT_DIR, MAX_CHARS, OUTPUT_FILE, OVERLAP_CHARS
from text_splitter import split_text


def load_records():
    for path in sorted(INPUT_DIR.glob("*.json")):
        yield json.loads(path.read_text(encoding="utf-8"))


def build_header(medicine, section):
    readable_section = section.replace("_", " ")
    return f"Medicine: {medicine} | Section: {readable_section}"


def chunks_for_record(record):
    for section, text in record["sections"].items():
        header = build_header(record["medicine"], section)
        parts = split_text(text, MAX_CHARS, OVERLAP_CHARS)

        for index, part in enumerate(parts):
            yield {
                "chunk_id": f"{record['set_id']}:{section}:{index}",
                "medicine": record["medicine"],
                "section": section,
                "chunk_index": index,
                "text": part,
                "embed_text": f"{header}\n{part}",
                "set_id": record["set_id"],
                "source_url": record["source_url"],
                "effective_date": record["effective_date"],
            }


def main():
    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    total = 0
    lengths = []

    with OUTPUT_FILE.open("w", encoding="utf-8") as output:
        for record in load_records():
            count = 0

            for chunk in chunks_for_record(record):
                output.write(json.dumps(chunk) + "\n")
                lengths.append(len(chunk["text"]))
                count += 1

            total += count
            print(f"{record['medicine']:<28} {count} chunks")

    if not lengths:
        print("No input files found. Run ingest/run.py first.")
        return

    print(f"\nTotal chunks: {total}")
    print(f"Average length: {sum(lengths) // len(lengths)} chars, longest: {max(lengths)}")


if __name__ == "__main__":
    main()
