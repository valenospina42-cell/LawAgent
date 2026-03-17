from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    BASE_DIR: Path = Path(__file__).resolve().parents[1]
    DATA_DIR: Path = BASE_DIR / "data"
    CHROMA_DIR: Path = DATA_DIR / "chroma"

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    LLM_MODEL: str = "ollama/llama3"
    OLLAMA_BASE_URL: str = "http://ollama:11434"

    TOP_K: int = 8
    MIN_RELEVANCE_SCORE: float = 0.28

    class Config:
        env_file = "../.env"

settings = Settings()