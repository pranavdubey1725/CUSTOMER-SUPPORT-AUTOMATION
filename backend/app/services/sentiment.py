URGENCY_KEYWORDS = {
    5: ["lawsuit", "legal action", "scam", "fraud", "furious", "disgusting", "unacceptable", "demand refund now"],
    4: ["cancel", "refund", "furious", "angry", "terrible", "worst", "never again", "immediately", "ridiculous"],
    3: ["frustrated", "unhappy", "disappointed", "still not fixed", "keep having", "multiple times", "again"],
    2: ["confused", "not sure", "having trouble", "doesn't work", "can you help"],
    1: ["wondering", "question", "curious", "how do i", "just wanted to", "thank you"]
}

def score_urgency(text: str) -> float:
    text_lower = text.lower()

    for score in [5, 4, 3, 2, 1]:
        for keyword in URGENCY_KEYWORDS[score]:
            if keyword in text_lower:
                return float(score)

    return 2.0
