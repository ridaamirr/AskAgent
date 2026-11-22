from . import config

ANSWER_RULES = (
    "Answer ONLY from the numbered context chunks and/or the tool result below. "
    "Cite every factual claim with its chunk number like [1] or [2]; cite tool output as [T]. "
    f"If the context does not contain the answer, reply exactly: \"{config.NOT_FOUND}\" "
    "Do not use outside knowledge. Be concise."
)

# HyDE (Gao et al., ACL 2023): search with a generated hypothetical answer instead of the bare question.
HYDE_PROMPT = (
    "Write a short passage (3-4 sentences) in the style of an official university handbook or policy "
    "document that would answer the question below. Specific numbers or dates may be guesses: the "
    "passage is only used to find similar real documents, never shown to anyone.\n"
    "Question: {q}\nPassage:"
)
