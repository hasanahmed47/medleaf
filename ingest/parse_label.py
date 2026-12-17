from config import SECTIONS


def pick_best_label(labels):
    if not labels:
        return None

    return max(labels, key=count_sections)


def count_sections(label):
    return sum(1 for name in SECTIONS if name in label)


def parse_label(medicine, label):
    identifiers = label.get("openfda", {})
    set_id = label["set_id"]
    sections = {}

    for name in SECTIONS:
        if name in label:
            sections[name] = "\n".join(label[name])

    return {
        "medicine": medicine,
        "brand_names": identifiers.get("brand_name", []),
        "manufacturer": identifiers.get("manufacturer_name", []),
        "product_type": identifiers.get("product_type", []),
        "set_id": set_id,
        "effective_date": label.get("effective_time"),
        "source_url": f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={set_id}",
        "sections": sections,
    }
