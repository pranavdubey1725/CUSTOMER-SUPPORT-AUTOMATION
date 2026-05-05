from pydantic import BaseModel
from typing import Optional

class TicketCreate(BaseModel):
    subject: str
    body: str

class TicketResponse(BaseModel):
    id: int
    subject: str
    body: str
    status: str
    intent: str
    urgency: float
    queue: Optional[str] = None
    draft_reply: Optional[str] = None
    final_reply: Optional[str] = None
    agent_action: Optional[str] = None

class AgentAction(BaseModel):
    action: str
    final_reply: str
