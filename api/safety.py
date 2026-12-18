EMERGENCY_PHRASES = [
    "chest pain", "cant breathe", "cannot breathe", "difficulty breathing",
    "trouble breathing", "shortness of breath", "second degree", "2nd degree",
    "third degree", "3rd degree", "severe burn", "vomiting blood", "vomit blood",
    "blood in vomit", "blood in stool", "bloody stool", "black stool",
    "coughing blood", "unconscious", "passed out", "fainted", "seizure",
    "convulsion", "overdose", "poisoned", "suicid", "kill myself", "end my life",
    "stroke", "heart attack", "severe bleeding", "swelling of face",
    "swollen lips", "swollen tongue", "allergic reaction", "anaphylaxis",
    "seene mein dard", "seene me dard", "saans nahi", "sans nahi",
    "saans lene mein", "dum ghut", "behosh", "mirgi", "dil ka daura",
    "khoon ki ulti", "ulti mein khoon", "pakhane mein khoon", "kala pakhana",
    "khudkushi", "zehar", "chehre par soojan", "zubaan par soojan",
]

EMERGENCY_ENGLISH = (
    "This could be serious and needs urgent medical attention. Please go to the "
    "nearest hospital or call emergency services right now, and tell someone near you. "
    "I can't suggest a medicine for this."
)

EMERGENCY_ROMAN_URDU = (
    "Yeh masla serious ho sakta hai aur foran doctor ki zaroorat hai. Meherbani karke "
    "abhi kisi qareeb hospital jayen ya emergency (ambulance) ko call karein, aur apne "
    "qareeb kisi ko batayein. Is ke liye main koi dawai suggest nahi kar sakta."
)


def normalize(text):
    return text.lower().replace("'", "").replace("\u2019", "")


def is_emergency(*texts):
    combined = " ".join(normalize(text) for text in texts)
    return any(phrase in combined for phrase in EMERGENCY_PHRASES)


def emergency_message(roman_urdu):
    if roman_urdu:
        return EMERGENCY_ROMAN_URDU
    return EMERGENCY_ENGLISH