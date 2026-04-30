import os
from dotenv import load_dotenv

#load environment variables from .env file
load_dotenv()

#data paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "hr_dataset.csv")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
SYSTEM_PROMPT_PATH = os.path.join(BASE_DIR, "prompts", "system_prompt.txt")

#llm provider selection
#set this in your .env file to switch between 'groq' and 'ollama'
ACTIVE_PROVIDER = os.getenv("ACTIVE_PROVIDER", "ollama").lower()

#groq settings
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
#groq uses an openai-compatible endpoint
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
GROQ_MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "llama-3.1-8b-instant")

#ollama settings
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "gemma:2b")

#anomaly detection settings
#z-score threshold for outlier detection
ANOMALY_THRESHOLD = float(os.getenv("ANOMALY_THRESHOLD", "2.5"))