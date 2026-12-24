import json
import statistics
import sys
import time
from pathlib import Path

from fastapi import HTTPException

from api.main import AskRequest, ask
from embedder import embed_query

PAUSE_SECONDS = 8


def load_questions(name):
    with open(Path(__file__).parent / name, encoding="utf-8") as file:
        return json.load(file)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "questions.json"
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    embed_query("warm up")
    questions = [item for item in load_questions(name) if item["answerable"]][:count]

    totals = []
    stages = {}
    for item in questions:
        try:
            result = ask(AskRequest(question=item["question"]))
        except HTTPException as error:
            print(f"  ERROR #{item['id']}: {error.detail[:120]}")
            continue

        totals.append(result["seconds"])
        for stage, seconds in result["timings"].items():
            stages.setdefault(stage, []).append(seconds)
        print(f"  #{item['id']}: {result['seconds']}s {result['timings']}")
        time.sleep(PAUSE_SECONDS)

    if not totals:
        print("No successful requests.")
        return

    print(f"\n{len(totals)} requests from {name}")
    print(f"Total   average {statistics.mean(totals):.2f}s  median {statistics.median(totals):.2f}s  max {max(totals):.2f}s")
    for stage, values in stages.items():
        print(f"{stage:<8}average {statistics.mean(values):.2f}s")


if __name__ == "__main__":
    main()