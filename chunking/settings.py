from pathlib import Path

BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR.parent / "ingest" / "data"
OUTPUT_FILE = BASE_DIR / "output" / "chunks.jsonl"

MAX_CHARS = 1200
OVERLAP_CHARS = 150
