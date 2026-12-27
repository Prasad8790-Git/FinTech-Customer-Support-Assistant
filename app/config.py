import os
from pathlib import Path
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
def setting(k, d): return os.getenv(k, d)
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
CHROMA_DIR = Path(setting("CHROMA_DIR", str(DATA_DIR / "chroma")))
EMBEDDING_MODEL = setting("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
COLLECTION_NAME = setting("COLLECTION_NAME", "finbase_knowledge")
TOP_K = int(setting("TOP_K", "5"))
MIN_RELEVANCE = float(setting("MIN_RELEVANCE", "0.22"))
OPENAI_API_KEY = setting("OPENAI_API_KEY", "")
OPENAI_MODEL = setting("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_BASE_URL = setting("OPENAI_BASE_URL", "")
LOG_RETRIEVALS = setting("LOG_RETRIEVALS", "true").lower() == "true"
