import json
import sys
import time
from pathlib import Path
from api import llm_client

from fastapi import HTTPException

from api.config import MIN_SCORE, TOP_K
from api.main import AskRequest, ask
from api.query_analyzer import understand
from api.retrieval import retrieve

QUESTIONS_FILE = Path(__file__).parent / "questions.json"
PAUSE_SECONDS = 2


def load_questions():
    name = "questions.json"
    if "--file" in sys.argv:
        name = sys.argv[sys.argv.index("--file") + 1]
    with open(QUESTIONS_FILE.parent / name, encoding="utf-8") as file:
        return json.load(file)


def is_hit(chunk, item):
    right_medicine = chunk["medicine"] == item["medicine"]
    right_section = chunk["section"] in item["expected_sections"]
    return right_medicine and right_section


def percent(count, total):
    if total == 0:
        return "n/a"
    return f"{count}/{total} ({100 * count / total:.0f}%)"


def print_miss(item, chunks):
    print(f"  MISS #{item['id']}: {item['question']}")
    print(f"    expected: {item['medicine']} / {item['expected_sections']}")
    for chunk in chunks[:3]:
        print(f"    got: {chunk['medicine']} / {chunk['section']} ({chunk['score']:.2f})")


def search(question):
    english_question, medicines, unknown = understand(question)
    if unknown:
        return []
    return retrieve(english_question, TOP_K, medicines)


def check_retrieval(questions):
    print("\n--- Retrieval check ---")
    answerable = [item for item in questions if item["answerable"]]
    unanswerable = [item for item in questions if not item["answerable"]]

    hits_at_5 = 0
    hits_at_1 = 0
    for item in answerable:
        chunks = search(item["question"])
        flags = [is_hit(chunk, item) for chunk in chunks]
        if any(flags):
            hits_at_5 += 1
        else:
            print_miss(item, chunks)
        if flags and flags[0]:
            hits_at_1 += 1

    blocked = 0
    for item in unanswerable:
        chunks = search(item["question"])
        if not chunks or chunks[0]["score"] < MIN_SCORE:
            blocked += 1
        else:
            print(f"  PASSED score check ({chunks[0]['score']:.2f}): {item['question']}")

    print(f"Top-5 hit rate: {percent(hits_at_5, len(answerable))}")
    print(f"Top-1 hit rate: {percent(hits_at_1, len(answerable))}")
    print(f"Unanswerable blocked (unknown medicine or low score): {percent(blocked, len(unanswerable))}")


def check_end_to_end(questions):
    print("\n--- End-to-end check (calls the LLM) ---")
    correct = 0
    errors = 0
    answer_times = []

    for item in questions:
        try:
            result = ask(AskRequest(question=item["question"]))
        except HTTPException as error:
            errors += 1
            print(f"  ERROR #{item['id']}: {error.detail}")
            continue

        expected_refusal = not item["answerable"]
        if result["refused"] == expected_refusal:
            correct += 1
        else:
            print(f"  WRONG #{item['id']}: refused={result['refused']} for: {item['question']}")

        if not result["refused"]:
            answer_times.append(result["seconds"])
        time.sleep(PAUSE_SECONDS)

    completed = len(questions) - errors
    print(f"Answered or refused correctly: {percent(correct, completed)}")
    if answer_times:
        average = sum(answer_times) / len(answer_times)
        print(f"Average time for answered questions: {average:.1f}s")
    if errors:
        print(f"Errors (not counted): {errors}")


def main():
    llm_client.MIN_INTERVAL_SECONDS = 4.5
    questions = load_questions()
    print(f"{len(questions)} questions loaded")
    check_retrieval(questions)
    if "--full" in sys.argv:
        check_end_to_end(questions)


if __name__ == "__main__":
    main()
