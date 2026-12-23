"""
Core Application Configuration
==============================
Purpose:
    Manages global configuration parameters, environment variables,
    CORS policies, and external service credentials using Pydantic Settings.

Milestone Notes:
    - Milestone 1: Environment variable loading and API configurations.
    - Future Milestones: Integrate database connection pooling and OAuth2 secret keys.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Centralized settings loaded from environment variables and `.env` file.
    Default values allow the application to start in development mode seamlessly.
    """

    # Application Metadata & Server Configuration
    APP_NAME: str = "AI-Startup-Idea-Validator"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    API_PREFIX: str = "/api/v1"

    # AI Foundation Model APIs (Priority 1: Gemini, Priority 2: OpenAI, Priority 3: Groq)
    GEMINI_API_KEY: str = Field(
        default="",
        description="API key for Google Gemini models",
    )
    OPENAI_API_KEY: str = Field(
        default="",
        description="API key for OpenAI models (GPT-4o/mini)",
    )
    GROQ_API_KEY: str = Field(
        default="",
        description="API key for Groq models (Llama 3.1 / 3.3)",
    )
    GROQ_MODEL: str = Field(
        default="openai/gpt-oss-120b",
        description="Groq model identifier (e.g. 'openai/gpt-oss-120b', 'openai/gpt-oss-20b', 'qwen/qwen3.8-27b')",
    )
    DEFAULT_LLM_PROVIDER: str = Field(
        default="groq",
        description="LLM provider: 'groq', 'gemini', 'openai', or 'auto'",
    )

    # Real-Time Web Search API
    TAVILY_API_KEY: str = Field(
        default="",
        description="API key for Tavily real-time web search service",
    )

    # Frontend URL & CORS Configuration
    FRONTEND_URL: str = Field(
        default="http://localhost:5173",
        description="Origin URL of the frontend application",
    )

    # Structured Logging & Operational Controls
    LOG_LEVEL: str = "INFO"
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PIPELINE_PER_MINUTE: int = 20
    RATE_LIMIT_GENERAL_PER_MINUTE: int = 120

    model_config = SettingsConfigDict(
        env_file=(".env", "backend/.env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def API_V1_PREFIX(self) -> str:
        """Alias for backward compatibility with router prefixing."""
        return self.API_PREFIX

    def get_cors_origins(self) -> list[str]:
        """
        Builds the list of allowed CORS origins including the configured
        FRONTEND_URL, all Vercel deployments, and standard local development ports.
        """
        origins = {
            self.FRONTEND_URL.rstrip("/"),
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "https://ai-startup-idea-validator-zeta.vercel.app",
        }
        return [o for o in origins if o]


# Singleton settings instance
settings = Settings()


if __name__ == "__main__":
    print(f"Loaded Settings: App='{settings.APP_NAME}', Env='{settings.ENVIRONMENT}', Port={settings.PORT}")
