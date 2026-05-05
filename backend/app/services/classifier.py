INTENT_KEYWORDS = {
    "billing": [
        "charged", "charge", "billing", "invoice", "payment", "refund",
        "billed", "subscription", "price", "fee", "overcharged", "receipt"
    ],
    "bug": [
        "error", "bug", "crash", "broken", "not working", "issue", "problem",
        "glitch", "failing", "exception", "down", "slow", "freeze"
    ],
    "cancellation": [
        "cancel", "cancellation", "unsubscribe", "terminate", "end my",
        "close my account", "stop my", "quit", "leave"
    ],
    "general": []
}

def classify_intent(text: str) -> dict:
    text_lower = text.lower()
    scores = {intent: 0 for intent in INTENT_KEYWORDS}

    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                scores[intent] += 1

    best_intent = max(
        ["billing", "bug", "cancellation"],
        key=lambda i: scores[i]
    )

    if scores[best_intent] == 0:
        best_intent = "general"

    return {
        "intent": best_intent,
        "scores": scores
    }
