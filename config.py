import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    BLUESKY_HANDLE = os.getenv("BLUESKY_HANDLE")
    BLUESKY_PASSWORD = os.getenv("BLUESKY_PASSWORD")
    RSS_FEED_URL = os.getenv("RSS_FEED_URL")
    CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "15"))
    DB_PATH = os.getenv("DB_PATH", "bot_state.json")
    DRY_RUN = os.getenv("DRY_RUN", "False").lower() == "true"
    # Reply Policy: NONE, ALL, MENTIONS
    REPLY_POLICY = os.getenv("REPLY_POLICY", "NONE").upper()
    REPLY_TEXT = os.getenv("REPLY_TEXT", "Thanks for the reply! This is an automated bot.")

    # LLM Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    BOT_PERSONA = os.getenv("BOT_PERSONA", "You are a helpful news bot.")
    # Optional: Allow selecting model, default to flash for speed/cost
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    # Scraping Configuration
    SCRAPE_ARTICLE_CONTENT = os.getenv("SCRAPE_ARTICLE_CONTENT", "False").lower() == "true"
    MAX_ARTICLE_LENGTH = int(os.getenv("MAX_ARTICLE_LENGTH", "5000"))

    @staticmethod
    def validate():
        missing = []
        if not Config.BLUESKY_HANDLE:
            missing.append("BLUESKY_HANDLE")
        if not Config.BLUESKY_PASSWORD:
            missing.append("BLUESKY_PASSWORD")
        if not Config.RSS_FEED_URL:
            missing.append("RSS_FEED_URL")
        if not Config.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY")
        
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
