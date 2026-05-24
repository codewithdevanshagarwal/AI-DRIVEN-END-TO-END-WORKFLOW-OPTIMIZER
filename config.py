from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    All environment variables are loaded here via pydantic-settings.
    Set them in a .env file locally, or in your cloud provider's secrets manager.
    """

    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME:    str = "FlowPilot API"
    APP_VERSION: str = "1.0.0"
    DEBUG:       bool = False

    # ── MongoDB ───────────────────────────────────────────────────────────────
    MONGO_URI:  str = "mongodb://localhost:27017"
    MONGO_DB:   str = "flowpilot"

    # ── JWT ───────────────────────────────────────────────────────────────────
    JWT_SECRET:          str = "change_this_to_a_strong_secret_in_production"
    JWT_ALGORITHM:       str = "HS256"
    JWT_EXPIRE_MINUTES:  int = 60 * 24   # 24 hours

    # ── CORS — list of allowed frontend origins ───────────────────────────────
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:5173",   # Vite default
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
    ]

    # Load from .env file automatically
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Singleton — import this everywhere instead of re-creating Settings()
settings = Settings()
