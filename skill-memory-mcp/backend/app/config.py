import os
from pathlib import Path
from pydantic import BaseModel

# Base project directory
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data"
SKILLS_DIR = BASE_DIR / "skills"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
SKILLS_DIR.mkdir(parents=True, exist_ok=True)

class Settings(BaseModel):
    # Database configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR}/database.sqlite")

    # Vector store configuration
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", str(DATA_DIR / "vector_store"))

    # Skills configuration
    SKILLS_DIR: str = str(SKILLS_DIR)

    # Auto-deactivation settings
    MIN_USES_FOR_DEACTIVATION: int = 20
    MIN_SUCCESS_RATE_THRESHOLD: float = 0.50

settings = Settings()
