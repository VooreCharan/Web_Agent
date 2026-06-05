import re
import logging
from collections import Counter
import google.generativeai as genai
from ..config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> list:
    """Splits text into overlapping character chunks."""
    if not text:
        return []
    
    # Clean whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += (chunk_size - overlap)
        
    return chunks

def heuristic_summarization(text: str) -> dict:
    """Heuristic rule-based summary & keywords fallback."""
    if not text:
        return {"summary": "", "keywords": []}
        
    # Get first 3 sentences for summary
    sentences = re.split(r'(?<=[.!?]) +', text)
    summary = " ".join(sentences[:3])
    
    # Word frequency for keywords (excluding common stop words)
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    stop_words = {
        "this", "that", "with", "from", "they", "their", "them", "about", "would",
        "should", "could", "have", "there", "what", "where", "when", "which",
        "here", "some", "other", "than", "then", "into", "over", "also", "more"
    }
    filtered_words = [w for w in words if w not in stop_words]
    common = Counter(filtered_words).most_common(5)
    keywords = [word for word, count in common]
    
    return {
        "summary": summary,
        "keywords": keywords
    }

def process_and_summarize(text: str, title: str) -> dict:
    """Generates a brief summary and extracts keywords from crawled content."""
    if not text:
        return {"summary": "Empty page", "keywords": []}

    if not GEMINI_API_KEY:
        return heuristic_summarization(text)

    # Limit context size sent for summary to first 6000 characters
    sample_text = text[:6000]

    prompt = f"""
    You are an AI data processor. Extract a concise summary and 5 keywords from the following text of page "{title}".
    
    Text:
    {sample_text}

    Return ONLY a JSON object with this structure:
    {{
        "summary": "Brief 2-3 sentence overview of the contents",
        "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"]
    }}
    """
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        import json
        return json.loads(response.text.strip())
    except Exception as e:
        logger.error(f"Gemini process_and_summarize failed: {e}. Using fallback.")
        return heuristic_summarization(text)
