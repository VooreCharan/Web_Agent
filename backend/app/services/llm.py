import os
import json
import logging
import requests
import google.generativeai as genai
from ..config import GEMINI_API_KEY, HF_TOKEN, HF_MODEL

logger = logging.getLogger(__name__)

def clean_json_text(text: str) -> str:
    """Strip markdown code block wrap if returned by the LLM."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def call_llm(prompt: str, json_response: bool = False, model_tier: str = "flash") -> str:
    """Unified LLM call routing to either Hugging Face serverless Inference API or Gemini API."""
    
    # 1. Hugging Face if HF_TOKEN is configured
    if HF_TOKEN and not HF_TOKEN.startswith("your_"):
        logger.info(f"Routing LLM query to Hugging Face Model: {HF_MODEL}")
        headers = {
            "Authorization": f"Bearer {HF_TOKEN}",
            "Content-Type": "application/json"
        }
        
        messages = [{"role": "user", "content": prompt}]
        
        payload = {
            "model": HF_MODEL,
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 2048
        }
        
        # Qwen/Llama follow JSON formatting instructions in prompt; do not send response_format as it is unsupported by the HF router.
        pass
            
        try:
            response = requests.post(
                "https://router.huggingface.co/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=90
            )
            response.raise_for_status()
            res_data = response.json()
            content = res_data["choices"][0]["message"]["content"]
            if json_response:
                content = clean_json_text(content)
            return content
        except Exception as e:
            logger.error(f"Hugging Face Inference call failed: {e}")
            raise e

    # 2. Gemini fallback
    if GEMINI_API_KEY and not GEMINI_API_KEY.startswith("your_"):
        logger.info(f"Routing LLM query to Gemini (tier: {model_tier})")
        model_name = "gemini-2.5-pro" if model_tier == "pro" else "gemini-2.5-flash"
        genai.configure(api_key=GEMINI_API_KEY)
        
        try:
            model = genai.GenerativeModel(model_name)
            gen_config = {}
            if json_response:
                gen_config["response_mime_type"] = "application/json"
                
            response = model.generate_content(prompt, generation_config=gen_config)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            raise e
            
    raise ValueError("No valid Gemini API key or Hugging Face token found in config.")
