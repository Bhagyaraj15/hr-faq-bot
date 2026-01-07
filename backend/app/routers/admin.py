from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from datetime import datetime
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app.services.kb_ingest import ingest_excel, ingest_docx
from app.services.search import search_engine
from app.services.email_service import send_email
from app.models import Ticket, FAQEntry

router = APIRouter()

@router.post("/upload-kb")
async def upload_kb(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    count = 0
    if file.filename.endswith('.xlsx'):
        count = ingest_excel(content, db)
    elif file.filename.endswith('.docx'):
        count = ingest_docx(content, db)
    else:
        raise HTTPException(status_code=400, detail="Invalid file format")
    
    # Rebuild index
    total_indexed = search_engine.rebuild_index(db)
    
    return {"status": "success", "entries_added": count, "total_indexed": total_indexed}

@router.get("/tickets")
def get_tickets(status: str = "open", db: Session = Depends(get_db)):
    return db.query(Ticket).filter(Ticket.status == status).all()

class ResolveTicketRequest(BaseModel):
    question: str
    answer: str
    notifyEmployee: bool = True

@router.post("/tickets/{id}/resolve")
def resolve_ticket(id: int, req: ResolveTicketRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    # 1. Update Ticket
    ticket.status = "resolved"
    ticket.resolved_answer = req.answer
    ticket.resolved_at = datetime.utcnow() # Fixed import issue by not importing datetime here, assumed available or used datetime.utcnow in models
    
    # 2. Add to KB
    new_faq = FAQEntry(question=req.question, answer=req.answer, category="Ticket Resolved")
    db.add(new_faq)
    db.commit()
    
    # 3. Rebuild Index (Lightweight update? For now full rebuild is safer)
    search_engine.rebuild_index(db)
    
    # 4. Notify
    if req.notifyEmployee:
        background_tasks.add_task(
            send_email,
            ticket.employee_email,
            "[HR Bot] Update on your question",
            f"The info you asked about has been updated.\n\nQ: {req.question}\nA: {req.answer}"
        )
        
    return {"status": "resolved"}

