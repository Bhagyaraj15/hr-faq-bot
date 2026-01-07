# PrivateBlok HR FAQ Chatbot

AI-powered HR helpdesk chatbot using RAG (Retrieval-Augmented Generation).

## Features
- Knowledge base search with TF-IDF
- Google Gemini AI for answer enhancement
- Conversation context retention
- Ticket escalation for unanswered questions
- Regional context (Karnataka, India)

## Tech Stack
- **Frontend**: React (CDN) + Tailwind CSS
- **Backend**: Python FastAPI
- **AI**: Google Gemini 2.5 Flash
- **Database**: SQLite

## Local Development

```bash
# Backend
cd backend
pip install -r requirements.txt
cd ..
python run_backend.py

# Frontend (separate terminal)
cd frontend
python -m http.server 3001
```

Visit: http://localhost:3001

## Environment Variables

Create `backend/.env`:
```
GEMINI_API_KEY=your_api_key_here
```

## Deployment
- Frontend: Cloudflare Pages
- Backend: Render.com

## License
Proprietary - PrivateBlok
