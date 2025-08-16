from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os


class Settings(BaseSettings):
	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

	app_name: str = os.getenv("APP_NAME", "Influence OS")
	api_prefix: str = os.getenv("API_PREFIX", "/api")
	environment: str = os.getenv("ENVIRONMENT", "development")

	# CORS
	allowed_origins: List[str] = [origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "*").split(",")]

	# Database
	database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data.db")

	# OpenAI / LLM
	openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
	openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

	# LinkedIn OAuth
	linkedin_client_id: str | None = os.getenv("LINKEDIN_CLIENT_ID")
	linkedin_client_secret: str | None = os.getenv("LINKEDIN_CLIENT_SECRET")
	linkedin_redirect_uri: str | None = os.getenv("LINKEDIN_REDIRECT_URI")
	linkedin_scope: str = os.getenv("LINKEDIN_SCOPE", "r_liteprofile r_emailaddress w_member_social")

	# Scheduler
	scheduler_timezone: str = os.getenv("SCHEDULER_TIMEZONE", "UTC")


settings = Settings()  # type: ignore