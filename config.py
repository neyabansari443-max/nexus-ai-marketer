import os
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Configure production logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class DatabaseConfig:
    def __init__(self):
        self.mongo_uri = os.getenv("MONGO_URI")
        self.client = None
        self.db = None
        self.collection = None
        self._connect()

    def _connect(self):
        """Establish connection to MongoDB Atlas."""
        if not self.mongo_uri:
            logger.error("MONGO_URI not found in .env. Database functionality will be disabled.")
            return

        try:
            self.client = MongoClient(self.mongo_uri, serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')
            
            # Database: 'nexus_manual_bot'
            self.db = self.client.get_database("nexus_manual_bot")
            self.collection = self.db.get_collection("post_memory")
            
            # Ensure index for memory lookup
            self.collection.create_index([("platform", 1), ("timestamp", -1)])
            logger.info("Successfully connected to MongoDB Atlas.")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB Atlas: {e}")
            self.client = None

    def save_manual_post(self, tweet_text, reddit_title, category):
        """Save a manually posted entry to memory."""
        if self.collection is None:
            return False
        try:
            self.collection.insert_one({
                "x_tweet": tweet_text,
                "reddit_title": reddit_title,
                "category": category,
                "timestamp": datetime.utcnow()
            })
            return True
        except Exception as e:
            logger.error(f"Error saving to memory: {e}")
            return False

    def get_recent_history(self, limit=15):
        """Retrieve recent post history for AI context."""
        if self.collection is None:
            return []
        try:
            cursor = self.collection.find().sort("timestamp", -1).limit(limit)
            return [f"X: {doc['x_tweet']} | Reddit: {doc['reddit_title']}" for doc in cursor]
        except Exception as e:
            logger.error(f"Error fetching history: {e}")
            return []

# Singleton instance
db_config = DatabaseConfig()

# Export common variables
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
