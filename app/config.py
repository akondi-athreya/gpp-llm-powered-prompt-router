from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env")
    
    openai_api_key: str = "sk-test-key-not-for-production"
    openai_base_url: str | None = None
    openai_model: str = "gpt-4o-mini"
    classifier_model: str = "gpt-4o-mini"
    confidence_threshold: float = 0.7


settings = Settings()