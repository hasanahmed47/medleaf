import logging
import time
from contextlib import asynccontextmanager, contextmanager
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from embedder import embed_query
from .config import DISCLAIMER, MIN_SCORE, TOP_K
from .guard import guard
from .llm_client import ask_llm
from .prompts import NOT_FOUND_MARKER, SYSTEM_PROMPT, build_user_message
from .query_analyzer import looks_like_roman_urdu, understand_full
from .reference import verify_sources
from .retrieval import retrieve, retrieve_for_symptom
from .safety import emergency_message, is_emergency
from .symptoms import SYMPTOM_LIMIT, SYMPTOM_MIN_SCORE, SYMPTOM_PROMPT

logger = logging.getLogger("medleaf")

REFUSAL = (
    "I couldn't find the answer to this in the medicine leaflet, so I won't guess. "
    "Please ask your doctor or pharmacist."
)
REFUSAL_ROMAN_URDU = (
    "Is sawal ka jawab mujhe dawai ki leaflet mein nahi mila, is liye main andaza nahi lagaunga. "
    "Meherbani karke apne doctor ya pharmacist se poochh lein."
)
SYMPTOM_REFUSAL = (
    "I couldn't find a medicine leaflet that clearly covers this. "
    "Please ask a doctor or pharmacist."
)
SYMPTOM_REFUSAL_ROMAN_URDU = (
    "Mujhe is takleef ke liye koi dawai ki leaflet nahi mili jo isay saaf taur par cover kare. "
    "kindly doctor ya pharmacist se poochhein."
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

NAME_NOTE = (
    "\n(The medicine in the question matches these labels: {labels}. "
    "Brand names refer to the same medicine. In your answer, call the medicine by the name "
    "the user wrote, corrected if it is misspelled. If that is a brand name, add the label "
    "name in round brackets the first time, like Panadol (acetaminophen). "
    "Keep every [medicine - section] citation tag exactly as the label name.)"
)


@asynccontextmanager
async def lifespan(app):
    embed_query("warm up")
    yield


app = FastAPI(title="MedLeaf", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str


@contextmanager
def timed(timings, name):
    begin = time.perf_counter()
    try:
        yield
    finally:
        timings[name] = round(time.perf_counter() - begin, 2)


def unknown_medicine_message(name, roman_urdu=False):
    name = name[:1].upper() + name[1:]
    if roman_urdu:
        return (
            f"{name} ki leaflet abhi mere paas nahi hai, is liye main iske baare mein jawab nahi de sakta. "
            "Ap doctor ya pharmacist se poochhein."
        )
    return (
        f"I don't have the {name} leaflet yet, so I can't answer questions about it. "
        "Please ask a doctor or pharmacist."
    )

def refusal_for(question, english, roman_urdu):
    if looks_like_roman_urdu(question):
        return roman_urdu
    return english


def build_sources(chunks):
    best = {}
    for chunk in chunks:
        key = (chunk["medicine"], chunk["section"])
        if key not in best or chunk["score"] > best[key]["score"]:
            best[key] = chunk

    ordered = sorted(best.values(), key=lambda chunk: chunk["score"], reverse=True)

    sources = []
    for chunk in ordered:
        sources.append(
            {
                "medicine": chunk["medicine"],
                "section": chunk["section"],
                "score": round(chunk["score"], 3),
                "url": chunk["source_url"],
            }
        )
    return sources


def respond(answer, sources, refused, started, timings, emergency=False):
    return {
        "answer": answer,
        "refused": refused,
        "emergency": emergency,
        "sources": sources,
        "seconds": round(time.perf_counter() - started, 2),
        "timings": timings,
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
        logger.error("LLM call failed: %s", error)
        raise HTTPException(
            status_code=502,
            detail="The answer service is busy right now. Please try again in a moment.",
        )


def emergency_response(question, started, timings):
    message = emergency_message(looks_like_roman_urdu(question))
    return respond(message, [], True, started, timings, emergency=True)


def finish(answer, chunks, refusal, started, timings):
    if NOT_FOUND_MARKER in answer:
        return respond(refusal, [], True, started, timings)

    used = verify_sources(answer, chunks)
    if not used:
        logger.warning("Answer had no verifiable citation, refusing: %s", answer[:120])
        return respond(refusal, [], True, started, timings)

    return respond(answer, build_sources(used), False, started, timings)


def answer_symptom(question, english_question, started, timings):
    refusal = refusal_for(question, SYMPTOM_REFUSAL, SYMPTOM_REFUSAL_ROMAN_URDU)

    with timed(timings, "retrieve"):
        chunks = retrieve_for_symptom(english_question, SYMPTOM_LIMIT)
    if not chunks or chunks[0]["score"] < SYMPTOM_MIN_SCORE:
        return respond(refusal, [], True, started, timings)

    user_message = build_user_message(question, chunks)
    with timed(timings, "answer"):
        answer = generate(SYMPTOM_PROMPT, user_message, question)
    return finish(answer, chunks, refusal, started, timings)


def answer_about_medicine(question, english_question, medicines, started, timings):
    refusal = refusal_for(question, REFUSAL, REFUSAL_ROMAN_URDU)

    with timed(timings, "retrieve"):
        chunks = retrieve(english_question, TOP_K, medicines)
    if not chunks or max(chunk["score"] for chunk in chunks) < MIN_SCORE:
        return respond(refusal, [], True, started, timings)

    note = ""
    if medicines:
        note = NAME_NOTE.format(labels=", ".join(medicines))

    user_message = build_user_message(question, chunks) + note
    with timed(timings, "answer"):
        answer = generate(SYSTEM_PROMPT, user_message, question)
    return finish(answer, chunks, refusal, started, timings)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", dependencies=[Depends(guard)])
def ask(request: AskRequest):
    started = time.perf_counter()
    timings = {}
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is empty")

    if is_emergency(question):
        return emergency_response(question, started, timings)

    with timed(timings, "understand"):
        understood = understand_full(question)

    if understood.unknown:
        message = unknown_medicine_message(
            understood.unknown, looks_like_roman_urdu(question)
        )
        return respond(message, [], True, started, timings)

    if is_emergency(understood.english_question):
        return emergency_response(question, started, timings)

    if understood.intent == "symptom" and not understood.medicines:
        return answer_symptom(question, understood.english_question, started, timings)

    return answer_about_medicine(
        question, understood.english_question, understood.medicines, started, timings
    )