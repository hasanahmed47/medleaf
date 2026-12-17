NOT_FOUND_MARKER = "NOT_IN_LABEL"

SYSTEM_PROMPT = f"""You answer questions about medicines using ONLY the label excerpts provided.
Rules:
- Use only facts stated in the excerpts. Do not use outside knowledge.
- After each fact, name its source in brackets, like [ibuprofen - warnings].
- If the excerpts do not contain the answer, reply with exactly {NOT_FOUND_MARKER} and nothing else.
- Keep the answer short and in plain language."""


def build_context(chunks):
    blocks = []
    for chunk in chunks:
        section = chunk["section"].replace("_", " ")
        blocks.append(f"[{chunk['medicine']} - {section}]\n{chunk['text']}")
    return "\n\n".join(blocks)


def build_user_message(question, chunks):
    return f"Label excerpts:\n\n{build_context(chunks)}\n\nQuestion: {question}"
