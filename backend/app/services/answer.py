import json
import logging
import google.generativeai as genai
from ..config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def generate_mock_answer(query: str, intent: str, ranked_sources: list) -> dict:
    """Generates a structured mock answer if the Gemini API key is missing."""
    source_names = [s.get("title", "Unknown Source") for s in ranked_sources[:3]]
    sources_str = ", ".join([f"'{name}'" for name in source_names]) if source_names else "web searches"
    
    answer = f"""### Summary
This is a demonstration response matching the query: **"{query}"**. 

### Key Insights
- **Web Discovery**: We crawled and processed {len(ranked_sources)} sources related to your question.
- **Top Sources**: Information was referenced from top sources including: {sources_str}.
- **Intent Classified**: This query was identified as a **{intent}** query.

### Recommended Next Steps
- For job opportunities or products, check the Action Cards on the right panel.
- Save this search or ask a follow-up question (e.g. "show jobs from startup companies").
"""
    sources_list = []
    for s in ranked_sources[:5]:
        sources_list.append({
            "title": s.get("title", "Untitled Page"),
            "url": s.get("url", ""),
            "relevance": int(s.get("total_score", 0.5) * 100)
        })
        
    return {
        "answer": answer,
        "sources": sources_list
    }

def generate_answer(query: str, intent: str, ranked_sources: list, chat_history: list = None) -> dict:
    """Synthesizes the final answer using Gemini, referencing ranked crawled sources with inline citations."""
    if not ranked_sources:
        return {
            "answer": "No sources were found to answer this query. Please try reframing your question.",
            "sources": []
        }

    if not GEMINI_API_KEY:
        return generate_mock_answer(query, intent, ranked_sources)

    # Prepare sources context
    sources_context = ""
    for idx, src in enumerate(ranked_sources[:6]):
        sources_context += f"Source [{idx+1}]:\n"
        sources_context += f"Title: {src.get('title')}\n"
        sources_context += f"URL: {src.get('url')}\n"
        sources_context += f"Content: {src.get('summary') or src.get('page_content')[:1200]}\n\n"

    history_context = ""
    if chat_history:
        history_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history[-3:]])

    prompt = f"""
    You are an expert AI Search Assistant. You synthesize clear, professional, and helpful responses to user queries by analyzing web sources.
    
    User Query:
    "{query}"

    Intent Type: {intent}

    Conversation History:
    {history_context}

    Crawled Source Data (ranked by relevance):
    {sources_context}

    Instructions:
    1. Answer the query concisely using the crawled source data.
    2. Add inline citations like "[1]" or "[2]" referencing the source index (e.g. "[1]" for Source [1]).
    3. Break down the answer into structured Markdown: a Summary, Key Insights (with bullet-points), and any relevant background.
    4. Focus heavily on details provided in the sources (salary, specifications, locations, facts).
    5. Maintain a professional, objective tone.

    Return ONLY a JSON object matching this schema:
    {{
        "answer": "The complete markdown formatted answer text here...",
        "sources": [
            {{
                "title": "Title of Source 1",
                "url": "URL of Source 1",
                "relevance": 95 (relevance percentage score 0-100)
            }}
        ]
    }}
    """

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text.strip())
    except Exception as e:
        logger.error(f"Failed to generate answer with Gemini: {e}. Falling back to mock generator.")
        return generate_mock_answer(query, intent, ranked_sources)
