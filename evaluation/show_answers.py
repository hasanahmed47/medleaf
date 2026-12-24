import json
import sys
from pathlib import Path

from fastapi import HTTPException

from api import llm_client
from api.main import AskRequest, ask
from embedder import embed_query

MIN_INTERVAL = 4.5


def load_questions(name):
    with open(Path(__file__).parent / name, encoding="utf-8") as file:
        return json.load(file)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "questions_own.json"
    llm_client.MIN_INTERVAL_SECONDS = MIN_INTERVAL
    embed_query("warm up")
    questions = load_questions(name)

    correct = 0
    errors = 0
    for item in questions:
        try:
            result = ask(AskRequest(question=item["question"]))
        except HTTPException as error:
            errors += 1
            print(f"#{item['id']} ERROR: {error.detail[:150]}\n")
            continue

        expected_refusal = not item["answerable"]
        if result["refused"] == expected_refusal:
            verdict = "OK"
            correct += 1
        else:
            verdict = "WRONG"

        expected = "refuse" if expected_refusal else "answer"
        got = "refused" if result["refused"] else "answered"
        print(f"#{item['id']} [{verdict}] {item['question']}")
        print(f"  expected: {expected} | got: {got} | {result['seconds']}s")
        print(f"  answer: {result['answer']}")
        for source in result["sources"]:
            print(f"  source: {source['medicine']} / {source['section']} ({source['score']})")
        print()

    completed = len(questions) - errors
    print(f"Answered or refused correctly: {correct}/{completed}")
    if errors:
        print(f"Errors (not counted): {errors}")


if __name__ == "__main__":
    main()