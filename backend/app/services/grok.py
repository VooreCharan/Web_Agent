import os
import requests
import logging
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load keys
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../../.env"), override=True)
GROK_API_KEY = os.getenv("GROK_API_KEY", "")

def call_grok_chat(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    """Queries xAI Grok API or Groq Cloud API (OpenAI-compatible) depending on the key format."""
    if not GROK_API_KEY or GROK_API_KEY.startswith("your_"):
        raise ValueError("GROK_API_KEY is not configured or is the default placeholder in the .env file.")
        
    headers = {
        "Authorization": f"Bearer {GROK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    # Check if this is a Groq Cloud key
    is_groq = GROK_API_KEY.startswith("gsk_")
    if is_groq:
        url = "https://api.groq.com/openai/v1/chat/completions"
        model = "llama-3.3-70b-versatile"
        logger.info("Routing LLM query to Groq Cloud endpoint")
    else:
        url = "https://api.xai.com/v1/chat/completions"
        model = "grok-beta"
        logger.info("Routing LLM query to xAI Grok endpoint")
        
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.2 if not json_mode else 0.0
    }
    
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
        
    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=25
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        logger.error(f"LLM API call failed (Groq={is_groq}): {e}")
        raise e
