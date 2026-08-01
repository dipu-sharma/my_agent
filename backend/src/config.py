import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "MultiChannelAgent"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database & Redis Settings
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "agent_db"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # LLM / AI Configuration
    OPENAI_API_KEY: str = ""

    # WhatsApp Cloud API Credentials
    WHATSAPP_API_TOKEN: Optional[str] = ""
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = ""
    WHATSAPP_VERIFY_TOKEN: Optional[str] = "my_agent_secret_token"

    # Telegram Credentials (Bot & Userbot)
    TELEGRAM_BOT_TOKEN: Optional[str] = ""
    TELEGRAM_API_ID: Optional[str] = ""
    TELEGRAM_API_HASH: Optional[str] = ""

    # Gmail / Google API Credentials
    GOOGLE_CLIENT_ID: Optional[str] = ""
    GOOGLE_CLIENT_SECRET: Optional[str] = ""
    GOOGLE_REFRESH_TOKEN: Optional[str] = ""

    # Outlook / Azure MS Graph API Credentials
    AZURE_CLIENT_ID: Optional[str] = ""
    AZURE_TENANT_ID: Optional[str] = ""
    AZURE_CLIENT_SECRET: Optional[str] = ""

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
