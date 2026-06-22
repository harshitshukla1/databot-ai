import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    GROK_API_KEY       = os.getenv("GROK_API_KEY", "")
    GROK_API_URL       = os.getenv("GROK_API_URL", "https://api.x.ai/v1")
    GROK_MODEL         = os.getenv("GROK_MODEL", "grok-3-mini-fast")
    DATABASE_URL       = os.getenv("DATABASE_URL", "")
    MINIO_ENDPOINT     = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    MINIO_ACCESS_KEY   = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    MINIO_SECRET_KEY   = os.getenv("MINIO_SECRET_KEY", "minioadmin")
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "")

config = Config()
