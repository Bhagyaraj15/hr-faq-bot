import google.generativeai as genai
import os
import logging

# Configure logging
logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            try:
                for m in genai.list_models():
                    logger.info(f"Available Model: {m.name}")
            except Exception as e:
                logger.error(f"Error listing models: {e}")
            self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        else:
            logger.warning("GEMINI_API_KEY not found. Gemini features will be disabled.")
            self.model = None

    def generate_greeting(self, user_name: str = None) -> str:
        """Generates a natural, friendly greeting."""
        if not self.model:
            return "Hello! How can I help you regarding HR policies today?"
        
        try:
            prompt = f"Generate a short, friendly, professional greeting for an HR helpdesk chat. The user's name is '{user_name}' (if Name is None, ignore it). Do not ask a question, just say hello and offer help."
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini Greeting Error: {e}")
            return "Hello! How can I help you regarding HR policies today?"

    def generate_answer(self, context: str, question: str, history: list = None) -> str:
        """
        Generates an answer using Gemini based on the provided context from the knowledge base.
        Includes conversation history for context retention.
        """
        if not self.model:
            return context # Fallback to raw DB answer
        
        # Format conversation history
        history_text = ""
        if history:
            for msg in history[-6:]:  # Keep last 6 messages for context
                role = "User" if msg.get('role') == 'user' else "Assistant"
                history_text += f"{role}: {msg.get('content', '')}\n"
        
        try:
            prompt = f"""You are a helpful HR Assistant for PrivateBlok, a company based in Karnataka, India.

CONVERSATION HISTORY:
{history_text if history_text else "(This is the start of the conversation)"}

KNOWLEDGE BASE CONTEXT:
{context}

CURRENT USER MESSAGE:
{question}

INSTRUCTIONS:
1. MAINTAIN CONTEXT from the conversation history.
2. If the user asks follow-up questions like "give me an example", "tell me more", "explain", refer to the PREVIOUS topic in the conversation.
3. Use the KNOWLEDGE BASE CONTEXT as your PRIMARY source.
4. Keep your answer BRIEF and CRISP (3-5 sentences max).
5. NEVER contradict the knowledge base content.
6. For policy questions, ensure answers are relevant to Karnataka, India.

Answer concisely:
"""
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini Answer Error: {e}")
            return context

    def generate_web_answer(self, question: str, history: list = None) -> str:
        """
        Generates an answer using general knowledge (web-based) when KB doesn't have the answer.
        Includes a disclaimer and conversation history for context.
        """
        disclaimer = "**Note:** The requested information is not available in our internal Knowledgebase. The following response is based on general knowledge. For a more accurate and official answer, please consult the HR team.\n\n---\n\n"
        
        if not self.model:
            return disclaimer + "I apologize, but I couldn't find this information in my knowledge base. Please contact the HR team for assistance."
        
        # Format conversation history
        history_text = ""
        if history:
            for msg in history[-6:]:  # Keep last 6 messages for context
                role = "User" if msg.get('role') == 'user' else "Assistant"
                history_text += f"{role}: {msg.get('content', '')}\n"
        
        try:
            prompt = f"""You are a helpful HR Assistant for PrivateBlok, a company based in Karnataka, India.

CONVERSATION HISTORY:
{history_text if history_text else "(This is the start of the conversation)"}

CURRENT USER MESSAGE:
{question}

INSTRUCTIONS:
1. MAINTAIN CONTEXT from the conversation history.
2. If the user asks follow-up questions like "give me an example", "tell me more", refer to the PREVIOUS topic.
3. Provide a BRIEF, CRISP answer (2-4 sentences max).
4. Focus on Indian labor laws and Karnataka regulations where applicable.
5. Be professional but concise.

Answer concisely:
"""
            response = self.model.generate_content(prompt)
            return disclaimer + response.text.strip()
        except Exception as e:
            logger.error(f"Gemini Web Answer Error: {e}")
            return disclaimer + "I apologize, but I couldn't generate a response at this time. Please contact the HR team for assistance."

gemini_service = GeminiService()
