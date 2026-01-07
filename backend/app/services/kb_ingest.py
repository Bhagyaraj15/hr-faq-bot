import pandas as pd
from docx import Document
from sqlalchemy.orm import Session
from app.models import FAQEntry
import io

def clean_text(text):
    if not isinstance(text, str):
        return ""
    return " ".join(text.split())

def ingest_excel(file_content: bytes, db: Session):
    try:
        df = pd.read_excel(io.BytesIO(file_content))
        # Expected columns: question, answer, category, tags
        # Normalize column names
        df.columns = [c.lower() for c in df.columns]
        
        entries = []
        for _, row in df.iterrows():
            question = clean_text(row.get('question', ''))
            answer = clean_text(row.get('answer', ''))
            
            if question and answer:
                entry = FAQEntry(
                    question=question,
                    answer=answer,
                    category=row.get('category'),
                    tags=row.get('tags')
                )
                entries.append(entry)
        
        if entries:
            # Clear existing? Or append? 
            # Requirement says "Admin can upload... Rebuild search index". 
            # Usually implies replace or huge update. Let's append but maybe we should clear db first?
            # User requirement: "Admin can upload" - doesn't explicitly say "Replace All".
            # But "Rebuild search index" implies a full refresh or comprehensive addition.
            # Let's assume Append for MVP, or maybe we should offer a way to clear. 
            # For simplicity, let's keep it additive but efficient.
            db.add_all(entries)
            db.commit()
            return len(entries)
        return 0
    except Exception as e:
        print(f"Error parsing Excel: {e}")
        return 0

def ingest_docx(file_content: bytes, db: Session):
    try:
        doc = Document(io.BytesIO(file_content))
        entries = []
        
        current_q = None
        current_a = []
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
                
            if text.lower().startswith('q:'):
                # Save previous pair if exists
                if current_q and current_a:
                    entries.append(FAQEntry(question=current_q, answer="\n".join(current_a)))
                
                current_q = clean_text(text[2:]) # Remove 'Q:'
                current_a = []
            elif text.lower().startswith('a:') and current_q:
                current_a.append(clean_text(text[2:])) # Remove 'A:'
            elif current_q:
                # Continuation of Answer
                current_a.append(clean_text(text))
        
        # Save last pair
        if current_q and current_a:
            entries.append(FAQEntry(question=current_q, answer="\n".join(current_a)))

        if entries:
            db.add_all(entries)
            db.commit()
            return len(entries)
        return 0
    except Exception as e:
        print(f"Error parsing Docx: {e}")
        return 0
