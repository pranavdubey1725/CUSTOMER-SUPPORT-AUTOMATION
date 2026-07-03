from fastapi import FastAPI
from app.api.tickets import router as tickets_router
from app.api.analytics import router as analytics_router
from app.core.database import init_db

app = FastAPI(title="Customer Support AI")

init_db()

app.include_router(tickets_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Customer Support AI is running"}

@app.get("/health")
def health():
    return {"status": "ok"}
