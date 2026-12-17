import json
import time

from config import MEDICINES, OUTPUT_DIR
from openfda_client import fetch_labels
from parse_label import parse_label, pick_best_label


def save(record):
    file_name = record["medicine"].replace(" ", "_") + ".json"
    path = OUTPUT_DIR / file_name
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    missing = []
    failed = []

    for medicine in MEDICINES:
        try:
            label = pick_best_label(fetch_labels(medicine))
        except RuntimeError:
            failed.append(medicine)
            print(f"FAILED     {medicine}")
            continue

        if label is None:
            missing.append(medicine)
            print(f"NOT FOUND  {medicine}")
            continue

        record = parse_label(medicine, label)
        save(record)
        print(f"SAVED      {medicine} ({len(record['sections'])} sections)")
        time.sleep(0.5)

    print(f"\nDone. Missing: {missing if missing else 'none'}")
    print(f"Failed (network): {failed if failed else 'none'}")

if __name__ == "__main__":
    main()
