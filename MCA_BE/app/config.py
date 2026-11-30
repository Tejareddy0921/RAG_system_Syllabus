from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> parents[1] is the backend/ folder (where .env lives)
BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    # --- Groq LLM ---
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # --- MongoDB ---
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "syllabus_rag"

    # --- Login ---
    FACULTY_CODE: str = "MCA-FACULTY"   # change this in .env for production

    # --- CORS (frontend addresses allowed to call the API, comma separated) ---
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # Read values from backend/.env; ignore any extra variables in the file
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()