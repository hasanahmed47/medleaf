import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .config import DISCLAIMER, MIN_SCORE, TOP_K
from .llm_client import ask_llm
from .prompts import NOT_FOUND_MARKER, SYSTEM_PROMPT, build_user_message
from .query_analyzer import understand
from .retrieval import retrieve

REFUSAL = "I could not find this in the FDA label text I have, so I can't answer it."

LANGUAGE_RULE = (
    "\nAnswer in the same language as the user's question. If the question is in "
    "Roman Urdu (Urdu written in English letters), answer in simple Roman Urdu. "
    "Keep medicine names, section names and the [medicine - section] citations in English. "
    "If the excerpts do not contain the answer, still reply exactly NOT_IN_LABEL."
)

app = FastAPI(title="MedLeaf")


class AskRequest(BaseModel):
    question: str


def unknown_medicine_message(name):
    return f"I don't have {name} in my database yet, so I can't answer questions about it."


def build_sources(chunks):
    sources = []
    for chunk in chunks:
        sources.append(
            {
                "medicine": chunk["medicine"],
                "section": chunk["section"],
                "score": round(chunk["score"], 3),
                "url": chunk["source_url"],
            }
        )
    return sources


def respond(answer, sources, refused, started):
    return {
        "answer": answer,
        "refused": refused,
        "sources": sources,
        "seconds": round(time.perf_counter() - started, 2),
        "disclaimer": DISCLAIMER,
    }


@app.post("/ask")
def ask(request: AskRequest):
    started = time.perf_counter()
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is empty")

    english_question, medicines, unknown = understand(question)
    if unknown:
        return respond(unknown_medicine_message(unknown), [], True, started)

    chunks = retrieve(english_question, TOP_K, medicines)
    if not chunks or chunks[0]["score"] < MIN_SCORE:
        return respond(REFUSAL, [], True, started)

    note = ""
    if medicines:
        note = (
            f"\n(The medicine in the question matches these labels: {', '.join(medicines)}. "
            "Brand names refer to the same medicine.)"
        )

    try:
        answer = ask_llm(
            SYSTEM_PROMPT + LANGUAGE_RULE,
            build_user_message(question, chunks) + note,
        )
    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error))

    if NOT_FOUND_MARKER in answer:
        return respond(REFUSAL, [], True, started)

    return respond(answer, build_sources(chunks), False, started)