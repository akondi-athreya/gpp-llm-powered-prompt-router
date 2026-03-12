from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    classifier_model: str = "gpt-4o-mini"
    confidence_threshold: float = 0.7
    
    class Config:
        env_file = ".env"
        
settings = Settings()