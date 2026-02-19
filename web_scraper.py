import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict

class WebScraper:
    def __init__(self):
        self.headers = {'User-Agent': 'Mozilla/5.0'}

    def scrape_vocab(self, url: str) -> List[str]:
        """
        Extracts main text from a URL and identifies potential vocabulary words.
        Returns a list of unique words longer than 4 chars.
        """
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code != 200:
                print(f"Failed to fetch URL: {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove scripts and styles
            for script in soup(["script", "style"]):
                script.extract()
            
            text = soup.get_text()
            
            # Simple tokenization
            words = re.findall(r'\b[a-zA-Z]{5,}\b', text)
            return list(set([w.lower() for w in words]))[:50] # Limit to 50 words
            
        except Exception as e:
            print(f"Scraping error: {e}")
            return []

    def search_image_url(self, query: str) -> str:
        """
        Placeholder for image search. 
        Without API keys, we can't reliably search images legally/stably.
        User can integrate Pexels/Unsplash later.
        For now, returns a placeholder or empty string to signal "not found". 
        """
        # Future: Implement Pexels API
        return "" 

# Global instance
scraper = WebScraper()
