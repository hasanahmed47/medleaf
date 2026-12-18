import logging
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .reference import verify_sources
from .config import DISCLAIMER, MIN_SCORE, TOP_K
from .llm_client import ask_llm
from .prompts import NOT_FOUND_MARKER, SYSTEM_PROMPT, build_user_message
from .query_analyzer import looks_like_roman_urdu, understand_full
from .retrieval import retrieve, retrieve_for_symptom
from .safety import emergency_message, is_emergency
from .symptoms import SYMPTOM_LIMIT, SYMPTOM_MIN_SCORE, SYMPTOM_PROMPT

logger = logging.getLogger("medleaf")

REFUSAL = "I could not find this in the FDA label text I have, so I can't answer it."
SYMPTOM_REFUSAL = (
    "I could not find a medicine label that clearly covers this. "
    "Please ask a doctor or pharmacist."
)

ENGLISH_RULE = (
    "\nAnswer in English. Keep the [medicine - section] citations as they are. "
    "If the excerpts do not contain the answer, reply exactly NOT_IN_LABEL."
)

ROMAN_URDU_RULE = (
    "\nAnswer in simple Roman Urdu (Urdu written in English letters). "
    "Keep medicine names, section names and the [medicine - section] citations in English. "
    "If the excerpts do not contain the answer, reply exactly NOT_IN_LABEL."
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


def generate(system_prompt, user_message, question):
    if looks_like_roman_urdu(question):
        rule = ROMAN_URDU_RULE
    else:
        rule = ENGLISH_RULE

    try:
        return ask_llm(system_prompt + rule, user_message)
    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error))


def emergency_response(question, started):
    message = emergency_message(looks_like_roman_urdu(question))
    return respond(message, [], True, started)


def finish(answer, chunks, refusal, started):
    if NOT_FOUND_MARKER in answer:
        return respond(refusal, [], True, started)

    used = verify_sources(answer, chunks)
    if not used:
        logger.warning("Answer had no verifiable citation, refusing: %s", answer[:120])
        return respond(refusal, [], True, started)

    return respond(answer, build_sources(used), False, started)


def answer_symptom(question, english_question, started):
    chunks = retrieve_for_symptom(english_question, SYMPTOM_LIMIT)
    if not chunks or chunks[0]["score"] < SYMPTOM_MIN_SCORE:
        return respond(SYMPTOM_REFUSAL, [], True, started)

    user_message = build_user_message(question, chunks)
    answer = generate(SYMPTOM_PROMPT, user_message, question)
    return finish(answer, chunks, SYMPTOM_REFUSAL, started)


def answer_about_medicine(question, english_question, medicines, started):
    chunks = retrieve(english_question, TOP_K, medicines)
    if not chunks or max(chunk["score"] for chunk in chunks)< MIN_SCORE:
        return respond(REFUSAL, [], True, started)

    note = ""
    if medicines:
        note = (
            f"\n(The medicine in the question matches these labels: {', '.join(medicines)}. "
            "Brand names refer to the same medicine.)"
        )

    user_message = build_user_message(question, chunks) + note
    answer = generate(SYSTEM_PROMPT, user_message, question)
    return finish(answer, chunks, REFUSAL, started)


@app.post("/ask")
def ask(request: AskRequest):
    started = time.perf_counter()
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is empty")

    if is_emergency(question):
        return emergency_response(question, started)

    understood = understand_full(question)
    if understood.unknown:
        return respond(unknown_medicine_message(understood.unknown), [], True, started)

    if is_emergency(understood.english_question):
        return emergency_response(question, started)

    if understood.intent == "symptom" and not understood.medicines:
        return answer_symptom(question, understood.english_question, started)

    return answer_about_medicine(
        question, understood.english_question, understood.medicines, started
    )