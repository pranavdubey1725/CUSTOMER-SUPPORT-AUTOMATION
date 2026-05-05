from fastapi import APIRouter, HTTPException
from app.models.ticket import TicketCreate, TicketResponse, AgentAction
from app.services.classifier import classify_intent
from app.services.sentiment import score_urgency
from app.services.router import route_ticket
from app.services.draft import draft_reply
from app.core.database import get_connection

router = APIRouter()

@router.post("/tickets", response_model=TicketResponse)
def create_ticket(ticket: TicketCreate):
    full_text = ticket.subject + " " + ticket.body
    intent = classify_intent(full_text)["intent"]
    urgency = score_urgency(full_text)
    queue = route_ticket(intent, urgency)
    draft = draft_reply(ticket.subject, ticket.body, intent, urgency)

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tickets (subject, body, intent, urgency, queue, draft_reply) VALUES (?, ?, ?, ?, ?, ?)",
        (ticket.subject, ticket.body, intent, urgency, queue, draft)
    )
    conn.commit()
    ticket_id = cursor.lastrowid
    conn.close()

    return {
        "id": ticket_id,
        "subject": ticket.subject,
        "body": ticket.body,
        "status": "open",
        "intent": intent,
        "urgency": urgency,
        "queue": queue,
        "draft_reply": draft
    }

@router.get("/tickets", response_model=list[TicketResponse])
def get_tickets():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return dict(row)

@router.post("/tickets/{ticket_id}/respond")
def respond_to_ticket(ticket_id: int, payload: AgentAction):
    conn = get_connection()
    row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Ticket not found")

    conn.execute(
        "UPDATE tickets SET agent_action = ?, final_reply = ?, status = ? WHERE id = ?",
        (payload.action, payload.final_reply, "resolved", ticket_id)
    )
    conn.commit()
    conn.close()
    return {"message": f"Ticket {ticket_id} marked as {payload.action}"}
