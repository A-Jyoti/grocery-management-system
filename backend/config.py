import os
from dotenv import load_dotenv

# Load environment variables from a .env file if present
load_dotenv()

class Config:
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyBcejJancFJVvv143pW3R4IsB227LwHwBU")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "your_elevenlabs_key_here")
    
    # Amazon Credentials
    AMAZON_EMAIL = os.getenv("AMAZON_EMAIL", "your_email@example.com")
    AMAZON_PASSWORD = os.getenv("AMAZON_PASSWORD", "your_password")
    
    # Firebase
    # Ensure this file is placed in the backend directory
    FIREBASE_CRED_PATH = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")

config = Config()
