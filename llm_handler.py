import google.generativeai as genai
import logging
from config import Config

logger = logging.getLogger(__name__)

class LLMHandler:
    def __init__(self):
        if not Config.GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY not found. LLM features will be disabled or fail.")
            return

        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)

    def generate_commentary(self, title, link, persona, content=None):
        """
        Generates a short social media post based on the article title and link,
        adopting the specified persona.
        """
        try:
            content_context = ""
            if content:
                content_context = f"\nArticle Content (excerpt):\n{content}\n"

            prompt = f"""
You are a social media bot with the following persona:
"{persona}"

Your task is to write a short, engaging post about the following news article.
Title: {title}
Link: {link}
{content_context}
Rules:
1. Adopt the persona completely.
2. Keep it under 250 characters (to leave room for the link).
3. Do NOT include the link in your generated text (it will be attached separately).
4. Do NOT use hashtags unless they are extremely relevant and part of the persona.
5. Be opinionated based on your persona.

Post text:
"""
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            # Fallback to just the title if LLM fails
            return title

    def generate_reply(self, incoming_text, author, persona):
        """
        Generates a reply to a user's post.
        """
        try:
            prompt = f"""
You are a social media bot with the following persona:
"{persona}"

A user named @{author} replied to you with:
"{incoming_text}"

Your task is to write a short, engaging reply.

Rules:
1. Adopt the persona completely.
2. Keep it under 250 characters.
3. Be relevant to what they said.
4. Do NOT use hashtags unless they are extremely relevant.

Reply text:
"""
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"LLM reply generation failed: {e}")
            return None
