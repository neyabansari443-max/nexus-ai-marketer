import os
import json
import time
import logging
from google import genai
from config import GEMINI_API_KEY

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize the new Google GenAI Client
if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)
else:
    logger.error("GEMINI_API_KEY not found in config!")
    client = None

def generate_manual_intent_content(history_context: list) -> dict:
    """
    Generates high-engagement marketing content for X and Reddit.
    Features:
    - 750 character limit for storytelling.
    - Automated Subreddit selection based on content type.
    - Scroll-stopping hooks for B2B founders on X.
    - Build in Public tone.
    """
    if not client:
        return None

    master_prompt = f"""
You are the solo indie-founder of 'NexusLead', a B2B SaaS tool. 
You are building in public. Your tone is casual, authentic, and slightly rebellious against bloated corporate tools.

NEXUSLEAD CONTEXT:
- Core Value: 100% real-time live scraping from Google Maps/websites (0% data decay).
- Features: Tech Stack detection (finds missing pixels/analytics), UNLIMITED CSV export (no pay-per-credit), built-in AI personalized rewriter, and Custom SMTP support (Gmail/Custom Domains) for professional outreach.
- The Enemy: Apollo.io (stale data, 40% bounce rates, restricted export credits).

TASK:
Generate a completely NEW and UNIQUE marketing content for X (Twitter) and Reddit.
Character Limit: Max 750 characters for the main body.

REDDIT SELECTION RULES:
- If the content is Promotional (Showing off a feature/update): Choose 'SideProject'.
- If the content is Pure Value/Advice: Choose 'SaaS'.
- If the content is for Marketers: Choose 'Marketing' or 'GrowthHacking'.

TWITTER LOGIC:
- Start with a "Scroll-stopping hook" that targets B2B founders or agency owners. 

Choose ONE angle randomly:
1. Founder Story (e.g. late night coding, fixing a bug, first user win).
2. Apollo Roast (e.g. why live scraping beats static databases).
3. Feature Highlight (e.g. why unlimited exports change the game).
4. B2B Outreach Tip (valuable advice for cold email/prospecting).

CRITICAL CONTEXT (Previous posts to avoid repeating):
{history_context}

OUTPUT FORMAT:
Return ONLY a valid JSON object with:
"x_post": "Engaging post for X with a strong hook (max 750 chars)"
"reddit_sub": "The subreddit name (e.g. SaaS, SideProject, Marketing, GrowthHacking)"
"reddit_title": "Catchy title for the Reddit post"
"reddit_body": "Detailed storytelling body for the Reddit post (max 750 chars)"
"category": "The chosen angle"
"""

    while True:
        try:
            logger.info("Requesting Gemini 2.0 Flash for refined manual content...")
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=master_prompt,
                config={"response_mime_type": "application/json"}
            )
            
            # Parse response
            data = json.loads(response.text)
            if "x_post" in data and "reddit_sub" in data and "reddit_title" in data and "reddit_body" in data:
                logger.info(f"Successfully generated refined content for {data['reddit_sub']}")
                return data
            else:
                logger.warning("Gemini output missing keys. Retrying...")
        
        except Exception as e:
            logger.error(f"Gemini API Error: {e}. Retrying in 10 seconds...")
            time.sleep(10)

if __name__ == "__main__":
    # Test run
    test_context = ["X: I hate Apollo's credit system. | Reddit: Apollo sucks"]
    print(generate_manual_intent_content(test_context))