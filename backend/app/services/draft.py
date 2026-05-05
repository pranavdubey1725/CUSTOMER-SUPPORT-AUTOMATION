import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def draft_reply(ticket_subject: str, ticket_body: str, intent: str, urgency: float) -> str:
    urgency_context = ""
    if urgency >= 4:
        urgency_context = "The customer is very upset. Be extra empathetic and apologetic."
    elif urgency >= 3:
        urgency_context = "The customer is frustrated. Be warm and reassuring."
    else:
        urgency_context = "The customer is calm. Be friendly and helpful."

    prompt = f"""You are a customer support agent. Write a professional, empathetic reply to this support ticket.

Ticket subject: {ticket_subject}
Customer message: {ticket_body}
Issue type: {intent}
Tone guidance: {urgency_context}

Rules:
- Keep it under 100 words
- Be human, not robotic
- Do not promise specific timelines you cannot guarantee
- End with a clear next step for the customer

Write only the reply, nothing else."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=200
    )

    return response.choices[0].message.content.strip()
