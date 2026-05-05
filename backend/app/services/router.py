ROUTING_TABLE = {
    ("billing", True):       "billing-urgent",
    ("billing", False):      "billing-general",
    ("bug", True):           "engineering-urgent",
    ("bug", False):          "engineering-general",
    ("cancellation", True):  "retention-urgent",
    ("cancellation", False): "retention-general",
    ("general", True):       "support-urgent",
    ("general", False):      "support-general",
}

def route_ticket(intent: str, urgency: float) -> str:
    is_urgent = urgency >= 4.0
    return ROUTING_TABLE.get((intent, is_urgent), "support-general")
