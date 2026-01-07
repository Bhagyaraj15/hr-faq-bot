from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.services.search import search_engine
from app.services.email_service import send_email
from app.models import FAQEntry, Interaction, Ticket, Feedback
import os

router = APIRouter()

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    employeeEmail: str
    employeeName: Optional[str] = None
    message: str
    history: Optional[list[ChatMessage]] = []  # Conversation history

class FeedbackRequest(BaseModel):
    interactionId: int
    helpful: bool

from app.services.llm import gemini_service

@router.post("/ask")
def ask_question(req: ChatRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # 0. Handle Greetings
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "greetings"]
    if req.message.lower().strip() in greetings:
        greeting_msg = gemini_service.generate_greeting(req.employeeName)
        return {
            "type": "answer",
            "answer": greeting_msg,
            "confidence": 1.0,
            "matchedQuestion": "Greeting",
            "sources": "System",
            "interactionId": 0 
        }

    # 1. Search
    matches = search_engine.search(req.message)
    best_match = matches[0] if matches else None
    
    response_type = "unsure"
    response_data = {}
    
    # 2. Logic
    if not best_match:
        score = 0
    else:
        score = best_match['score']

    faq_entry = None
    if best_match:
        faq_entry = db.query(FAQEntry).filter(FAQEntry.id == best_match['faq_id']).first()

    if score >= 0.65 and faq_entry:
        # Convert history to dict format for LLM
        history_dicts = [{"role": h.role, "content": h.content} for h in req.history] if req.history else []
        # Use Gemini to refine the answer using the Context and History
        refined_answer = gemini_service.generate_answer(faq_entry.answer, req.message, history_dicts)
        
        response_type = "answer"
        response_data = {
            "type": "answer",
            "answer": refined_answer,
            "confidence": score,
            "matchedQuestion": faq_entry.question,
            "sources": "FAQ"
        }
    elif 0.45 <= score < 0.65 and faq_entry:
        # For clarifications, we might still want to refine, but let's be careful.
        # Let's keep raw answer for clarity if we are "unsure"
        response_type = "clarify"
        response_data = {
            "type": "clarify",
            "answer": faq_entry.answer, 
            "confidence": score,
            "matchedQuestion": faq_entry.question,
            "sources": "FAQ" 
        }
    else:
        # KB doesn't have a good match
        history_dicts = [{"role": h.role, "content": h.content} for h in req.history] if req.history else []
        
        # DEBUG: Log history
        print(f"DEBUG: Message='{req.message}', History length={len(history_dicts)}")
        print(f"DEBUG: History={history_dicts}")
        
        # Check if this is a follow-up question (short query with existing history)
        follow_up_phrases = ["give me an example", "example", "tell me more", "explain", "elaborate", 
                            "more details", "what else", "continue", "and?", "how?", "why?", "can you explain"]
        is_follow_up = (len(req.message.split()) <= 6 and 
                       len(history_dicts) > 0 and 
                       any(phrase in req.message.lower() for phrase in follow_up_phrases))
        
        print(f"DEBUG: is_follow_up={is_follow_up}, word_count={len(req.message.split())}")
        
        if is_follow_up:
            # This is a follow-up question - use context from history, not web search
            # Find the last assistant response to use as context
            last_assistant_msg = next((h['content'] for h in reversed(history_dicts) if h['role'] == 'assistant'), "")
            refined_answer = gemini_service.generate_answer(last_assistant_msg, req.message, history_dicts)
            response_type = "answer"
            response_data = {
                "type": "answer",
                "answer": refined_answer,
                "confidence": 0.8,  # High confidence for follow-up
                "matchedQuestion": "Follow-up question",
                "sources": "Conversation Context"
            }
        else:
            # Not a follow-up - use web/general knowledge with disclaimer
            web_answer = gemini_service.generate_web_answer(req.message, history_dicts)
            response_type = "web_answer"
            response_data = {
                "type": "web_answer",
                "answer": web_answer,
                "confidence": score,
                "matchedQuestion": None,
                "sources": "Web Search"
            }
            
            # Create a ticket for HR to review (only for true web searches, not follow-ups)
            ticket = Ticket(
                employee_email=req.employeeEmail,
                employee_name=req.employeeName,
                question=req.message,
                status="open"
            )
            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            response_data["ticketId"] = ticket.id
            
            # Email Admin
            admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
            background_tasks.add_task(
                send_email,
                admin_email,
                "[HR Bot] Question answered from web - needs KB update",
                f"User: {req.employeeName} ({req.employeeEmail})\nQuestion: {req.message}\n\nThis was answered using web search because KB didn't have a match.\nPlease consider adding this to the knowledge base."
            )

    # 3. Log Interaction
    interaction = Interaction(
        employee_email=req.employeeEmail,
        question=req.message,
        faq_id=faq_entry.id if faq_entry else None,
        similarity=score,
        result_type=response_type
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    
    # Add interactionId to response
    response_data["interactionId"] = interaction.id
    
    return response_data

@router.post("/feedback")
def submit_feedback(req: FeedbackRequest, db: Session = Depends(get_db)):
    feedback = Feedback(interaction_id=req.interactionId, helpful=req.helpful)
    db.add(feedback)
    db.commit()
    return {"status": "success"}

@router.get("/suggestions")
def get_suggestions(db: Session = Depends(get_db)):
    import random
    # Get all IDs first to be efficient? Or just grab random 4. 
    # For SQLite/small DB, func.random() is fine.
    from sqlalchemy.sql.expression import func
    
    # SQLite-specific random function is RANDOM(), Postgres is RANDOM()
    # But SQLAlchemy func.random() usually abstracts this.
    # Let's try standard SQLAlchemy way.
    
    questions = db.query(FAQEntry.question).order_by(func.random()).limit(4).all()
    # questions is list of Row objects (tuples)
    return [q.question for q in questions]
