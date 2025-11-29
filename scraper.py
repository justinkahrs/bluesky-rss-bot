import requests
from bs4 import BeautifulSoup
import logging
from config import Config

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def scrape_text(self, url):
        """
        Fetches the URL and extracts the main text content.
        Returns a truncated string of the content.
        """
        try:
            logger.info(f"Scraping content from {url}")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Simple heuristic: extract all paragraphs
            paragraphs = soup.find_all('p')
            text_content = "\n".join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
            
            # Truncate to avoid hitting token limits
            if len(text_content) > Config.MAX_ARTICLE_LENGTH:
                text_content = text_content[:Config.MAX_ARTICLE_LENGTH] + "... (truncated)"
                
            return text_content
            
        except Exception as e:
            logger.error(f"Failed to scrape {url}: {e}")
            return None
