from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from app.models import FAQEntry
import pandas as pd
import pickle
import os

class TFIDFSearchEngine:
    def __init__(self):
        self.vectorizer = None
        self.tfidf_matrix = None
        self.faq_ids = []
        self.questions = []
    
    def load_index(self):
        # In a real app, we might load from disk if persisted.
        # For now, we will rebuild on startup or on demand.
        pass
    
    def rebuild_index(self, db: Session):
        faqs = db.query(FAQEntry).all()
        if not faqs:
            return 0
            
        self.faq_ids = [f.id for f in faqs]
        self.questions = [f.question for f in faqs]
        
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.vectorizer.fit_transform(self.questions)
        return len(faqs)

    def search(self, query: str, top_k=3):
        if self.vectorizer is None or self.tfidf_matrix is None:
            return []
            
        query_vec = self.vectorizer.transform([query])
        cosine_similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top k indices
        top_indices = cosine_similarities.argsort()[:-top_k-1:-1]
        
        results = []
        for idx in top_indices:
            score = cosine_similarities[idx]
            if score > 0: # Only return relevant results
                results.append({
                    "faq_id": self.faq_ids[idx],
                    "question": self.questions[idx],
                    "score": float(score)
                })
        
        return results

# Singleton instance
search_engine = TFIDFSearchEngine()
