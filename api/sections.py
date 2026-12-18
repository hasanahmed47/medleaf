ENABLED = True
MAX_SECTIONS = 3

SECTION_RULES = [
    (
        ["should not take", "who should not", "cannot take", "cant take", "must not",
         "contraindicat", "not be used", "do not use"],
        ["contraindications", "do_not_use"],
    ),
    (
        ["side effect", "adverse", "reaction"],
        ["adverse_reactions", "when_using"],
    ),
    (
        ["dose", "dosage", "how much", "how many", "how often", "how to take",
         "how should i take", "directions"],
        ["dosage_and_administration"],
    ),
    (
        ["pregnan", "breastfeed", "breast-feed", "breast feed", "nursing"],
        ["pregnancy", "pregnancy_or_breast_feeding"],
    ),
    (
        ["used for", "uses of", "indicated", "treat", "purpose"],
        ["indications_and_usage", "purpose"],
    ),
    (
        ["interact", "together with", "with other medicine", "take with", "combine",
         "alcohol"],
        ["drug_interactions", "ask_doctor_or_pharmacist"],
    ),
    (
        ["stop using", "stop taking", "when to stop", "discontinue"],
        ["stop_use"],
    ),
    (
        ["ask a doctor", "talk to a doctor", "see a doctor", "consult"],
        ["ask_doctor"],
    ),
    (
        ["warning"],
        ["warnings", "warnings_and_cautions"],
    ),
    (
        ["drowsy", "drowsiness", "sleepy"],
        ["when_using", "warnings"],
    ),
]


def guess_sections(question):
    text = question.lower().replace("'", "")
    found = []
    for phrases, sections in SECTION_RULES:
        if any(phrase in text for phrase in phrases):
            for section in sections:
                if section not in found:
                    found.append(section)
    return found[:MAX_SECTIONS]


def section_hint(question):
    if not ENABLED:
        return ""
    sections = guess_sections(question)
    if not sections:
        return ""
    return " Section: " + ", ".join(sections)