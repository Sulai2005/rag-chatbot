import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    DB_PATH = "chatbot.db"

    @staticmethod
    def validate():
        if not Config.GEMINI_API_KEY and not Config.OPENROUTER_API_KEY and not Config.GROQ_API_KEY:
            raise ValueError("No API keys found. Please set at least one (GEMINI_API_KEY, OPENROUTER_API_KEY, GROQ_API_KEY) in .env file.")
