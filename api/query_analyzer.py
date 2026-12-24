import json
import logging
import os
import re
import threading
from collections import OrderedDict, namedtuple
from pathlib import Path

from .aliases import find_medicines
from .llm_client import ask_llm

logger = logging.getLogger("medleaf")

WORD = re.compile(r"[a-z0-9]+")
JSON_BLOCK = re.compile(r"\{.*\}", re.DOTALL)
CACHE_FILE = Path(__file__).parent / "analysis_cache.json"
MAX_CACHE = 500
PERSIST = os.environ.get("ANALYSIS_CACHE_PERSIST") == "1"
CACHE_LOCK = threading.Lock()

URDU_WORDS = {
    "kya", "kyun", "kyon", "kaise", "kab", "kitni", "kitna", "kitne", "kis",
    "kaun", "kaunsi", "kaunsa", "hai", "hain", "hota", "hoti", "hote", "nahi",
    "nahin", "mein", "ko", "ke", "ki", "ka", "se", "yeh", "woh", "lena", "leni",
    "lene", "lun", "sakta", "sakti", "sakte", "chahiye", "karna", "karein",
    "aur", "bhi", "agar", "dawai", "dawa", "goli", "doodh", "dard", "bukhar",
    "neend", "dast", "khansi", "bacha", "bachon", "hamal", "ulti", "mujhe",
    "mujye", "kia", "raha", "rahi", "bohat", "bahut", "karun", "krun","batao", "bataiye", "jayegi", "jayega", "milti", "milta", "milegi", "milega",
}

ANALYZER_PROMPT = """You prepare user questions for a medicine-label search system.
The question may be in English, Roman Urdu (Urdu written in English letters) or a mix.
Reply with ONLY a JSON object and no other text, with exactly these keys:
"english_question": the question translated into clear English. Keep medicine and brand names unchanged.
"medicine": the single medicine or brand name the user asks about, or null if the question names no specific medicine. Drug classes such as painkiller, antibiotic or cough syrup are not medicine names, use null for them.
"intent": "symptom" if the user describes a symptom, illness or injury and asks what medicine to take or use. Otherwise "medicine"."""

Understanding = namedtuple(
    "Understanding", ["english_question", "medicines", "unknown", "intent"]
)


def load_cache():
    cache = OrderedDict()
    if not PERSIST:
        return cache
    try:
        with open(CACHE_FILE, encoding="utf-8") as file:
            saved = json.load(file)
    except (OSError, ValueError):
        return cache
    for question, values in list(saved.items())[-MAX_CACHE:]:
        cache[question] = tuple(values)
    return cache


def save_cache():
    if not PERSIST:
        return
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as file:
            json.dump(CACHE, file, ensure_ascii=False, indent=1)
    except OSError as error:
        logger.warning("Could not save the analysis cache (%s)", error)


CACHE = load_cache()


def cache_get(question):
    with CACHE_LOCK:
        if question in CACHE:
            CACHE.move_to_end(question)
            return CACHE[question]
    return None


def cache_put(question, value):
    with CACHE_LOCK:
        CACHE[question] = value
        CACHE.move_to_end(question)
        while len(CACHE) > MAX_CACHE:
            CACHE.popitem(last=False)
        save_cache()


def looks_like_roman_urdu(question):
    return bool(set(WORD.findall(question.lower())) & URDU_WORDS)


def needs_analysis(question, medicines):
    return not medicines or looks_like_roman_urdu(question)


def analyze(question):
    cached = cache_get(question)
    if cached is not None:
        return cached

    try:
        raw = ask_llm(ANALYZER_PROMPT, question)
        data = json.loads(JSON_BLOCK.search(raw).group(0))
    except (RuntimeError, AttributeError, ValueError) as error:
        logger.warning("Query analysis failed (%s). Using the original question.", error)
        return None

    english = str(data.get("english_question") or "").strip() or question
    medicine = data.get("medicine")
    medicine = str(medicine).strip() if medicine else None
    if medicine and medicine.lower() in ("null", "none"):
        medicine = None
    intent = "symptom" if data.get("intent") == "symptom" else "medicine"

    result = (english, medicine, intent)
    cache_put(question, result)
    return result


def understand_full(question):
    medicines = find_medicines(question)
    if not needs_analysis(question, medicines):
        return Understanding(question, medicines, None, "medicine")

    result = analyze(question)
    if result is None:
        return Understanding(question, medicines, None, "medicine")

    english, named, intent = result
    if named:
        found = find_medicines(named)
        if found:
            return Understanding(english, found, None, "medicine")
        if not medicines:
            return Understanding(english, [], named, "medicine")

    medicines = medicines or find_medicines(english)
    if medicines:
        intent = "medicine"
    return Understanding(english, medicines, None, intent)


def understand(question):
    result = understand_full(question)
    return result.english_question, result.medicines, result.unknown