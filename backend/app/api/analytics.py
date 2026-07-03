from fastapi import APIRouter
from app.core.database import get_connection

router = APIRouter()

@router.get("/analytics/overview")
def get_overview():
    conn = get_connection()

    total = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    resolved = conn.execute("SELECT COUNT(*) FROM tickets WHERE status = 'resolved'").fetchone()[0]
    open_tickets = conn.execute("SELECT COUNT(*) FROM tickets WHERE status = 'open'").fetchone()[0]

    approved = conn.execute("SELECT COUNT(*) FROM tickets WHERE agent_action = 'approved'").fetchone()[0]
    edited = conn.execute("SELECT COUNT(*) FROM tickets WHERE agent_action = 'edited'").fetchone()[0]
    rejected = conn.execute("SELECT COUNT(*) FROM tickets WHERE agent_action = 'rejected'").fetchone()[0]

    intent_rows = conn.execute(
        "SELECT intent, COUNT(*) as count FROM tickets GROUP BY intent"
    ).fetchall()

    urgency_rows = conn.execute(
        "SELECT urgency, COUNT(*) as count FROM tickets GROUP BY urgency ORDER BY urgency"
    ).fetchall()

    queue_rows = conn.execute(
        "SELECT queue, COUNT(*) as count FROM tickets GROUP BY queue ORDER BY count DESC"
    ).fetchall()

    conn.close()

    deflection_rate = round((approved / resolved * 100), 1) if resolved > 0 else 0

    return {
        "total": total,
        "resolved": resolved,
        "open": open_tickets,
        "approved": approved,
        "edited": edited,
        "rejected": rejected,
        "deflection_rate": deflection_rate,
        "intent_breakdown": {row[0]: row[1] for row in intent_rows},
        "urgency_breakdown": {str(row[0]): row[1] for row in urgency_rows},
        "queue_breakdown": {row[0]: row[1] for row in queue_rows}
    }
