import os
import json
import requests
import sys

#add project root to path for relative imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.config import (
    ACTIVE_PROVIDER, GROQ_API_KEY, GROQ_BASE_URL, GROQ_MODEL_NAME,
    OLLAMA_BASE_URL, OLLAMA_MODEL_NAME, SYSTEM_PROMPT_PATH
)

class LLMEngine:
    def __init__(self):
        self.provider = ACTIVE_PROVIDER
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self):
        #load the system prompt from the text file
        try:
            with open(SYSTEM_PROMPT_PATH, 'r') as f:
                return f.read()
        except FileNotFoundError:
            print("system prompt file not found. using default prompt.")
            return "you are an expert ai data analytics assistant."

    def _call_groq(self, user_prompt):
        #make api call to groq using the configured llama model
        if not GROQ_API_KEY:
            return "error: groq api key is missing."
            
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": GROQ_MODEL_NAME,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.3
        }
        
        try:
            response = requests.post(f"{GROQ_BASE_URL}/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['message']['content']
        except Exception as e:
            return f"error calling groq api: {e}"

    def _call_ollama(self, user_prompt):
        #make api call to local ollama instance
        payload = {
            "model": OLLAMA_MODEL_NAME,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "temperature": 0.3
        }
        
        try:
            #default ollama api endpoint for chat completions
            url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"
            response = requests.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data['message']['content']
        except Exception as e:
            return f"error calling ollama api: {e}"

    def generate_response(self, user_prompt):
        #route the request to the active provider
        if self.provider == 'groq':
            return self._call_groq(user_prompt)
        elif self.provider == 'ollama':
            return self._call_ollama(user_prompt)
        else:
            return "error: invalid provider specified in config."

    def explain_anomaly(self, anomaly_description):
        #generate human readable explanation for a specific anomaly
        prompt = f"explain the following hr data anomaly in simple terms and suggest one potential reason why it might be happening based on standard hr practices:\n\n{anomaly_description}"
        return self.generate_response(prompt)

    def generate_summary_report(self, insights):
        #generate the final summary report with top insights and recommendations
        prompt = (
            "based on the following data insights, generate a final summary report. "
            "include the top insights, flag the risks, and provide 3 actionable recommendations. "
            "format the output clearly.\n\n"
            f"insights data:\n{json.dumps(insights, indent=2)}"
        )
        return self.generate_response(prompt)