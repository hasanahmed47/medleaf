ENABLED = True
MAX_SECTIONS = 3

SECTION_RULES = [
    (
        ["should not", "shouldnt", "who should not", "not take", "dont take",
         "cannot take", "cant take", "cannot use", "cant use", "must not",
         "not be taken", "not be used", "contraindicat", "do not use", "avoid",
         "when not"],
        ["contraindications", "do_not_use"],
    ),
    (
        ["side effect", "adverse", "reaction"],
        ["adverse_reactions", "when_using"],
    ),
    (
        ["allerg"],
        ["contraindications", "warnings_and_cautions", "do_not_use"],
    ),
    (
        ["dose", "dosage", "how much", "how many", "how often", "how to take",
         "how should i take", "directions", "when to take", "what time",
         "with food", "with meals", "after meals", "before meals", "how long",
         "how many days"],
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
         "alcohol", "together"],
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
    (
        ["child", "kid", "baby", "infant", "pediatric", "toddler"],
        ["pediatric_use"],
    ),
    (
        ["store", "storage", "refrigerat", "keep it", "expire"],
        ["storage_and_handling"],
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