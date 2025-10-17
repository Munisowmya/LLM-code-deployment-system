import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # GitHub Configuration
    github_token: str = "placeholder_token"
    github_username: str = "placeholder_username"
    
    # OpenAI Configuration
    openai_api_key: str = "placeholder_openai_key"
    
    # Database Configuration
    database_url: str = "sqlite:///./llm_deployment.db"
    
    # Evaluation Configuration
    evaluation_api_url: str = "http://localhost:8000/evaluate"
    
    # Application Configuration
    secret_key: str = "your-secret-key-here"
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Student secrets (in production, this would be in a database)
    student_secrets: dict = {}
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
