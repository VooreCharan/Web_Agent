import json
import logging
from .grok import GROK_API_KEY, call_grok_chat

logger = logging.getLogger(__name__)

def generate_mock_answer(query: str, intent: str, ranked_sources: list) -> dict:
    """Generates a structured mock answer if the Grok API key is missing."""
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
    """Synthesizes the final answer using Grok, referencing ranked crawled sources with inline citations."""
    if not ranked_sources:
        return {
            "answer": "No sources were found to answer this query. Please try reframing your question.",
            "sources": []
        }

    if not GROK_API_KEY:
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
        response_text = call_grok_chat(prompt, json_mode=True)
        return json.loads(response_text)
    except Exception as e:
        logger.error(f"Failed to generate answer with Grok: {e}. Falling back to mock generator.")
        return generate_mock_answer(query, intent, ranked_sources)

def get_mock_direct_answer(query: str) -> str:
    """Provides a smart local Markdown response if the Grok API returns an error or is unconfigured."""
    query_lower = query.lower()
    if any(g in query_lower for g in ["hi", "hello", "hey", "greet"]):
        return """### Welcome to CrawlAgent! 👋

I am your Intelligent Web Crawler & Response Agent. I can help you search the web, scrape structured details, and answer questions.

### What I can do:
- 💼 **Job Search**: Find active listings, extract salary ranges, and generate custom resumes or cover letters.
- 🛒 **Product Search**: Scrape and compare tech gear, keyboards, prices, and pros/cons.
- 📅 **Event Search**: Search for conferences, dates, and build calendar reservation templates.
- 💬 **Conversational Memory**: I remember previous context in the same thread.

*Note: Your GROK_API_KEY is currently missing or invalid. I am running in local fallback mode. Try asking: **"Find remote Python jobs"** or **"Find mechanical keyboards under $100"** to test search crawling!*"""
    elif "quantum" in query_lower:
        return """### Quantum Computing Overview

Quantum computing is a rapidly-emerging technology that harnesses the laws of quantum mechanics to solve problems too complex for classical computers.

### Key Concepts:
1. ⚛️ **Qubits (Quantum Bits)**: Unlike classical bits which are strictly 0 or 1, qubits can exist in a superposition of both states simultaneously.
2. 🌀 **Superposition**: Allows the computer to evaluate millions of computations at the same time.
3. 🔗 **Entanglement**: Links qubits together so that the state of one instantly influences another, enabling exponential scaling of processing power.

*Note: This is a fallback explainer response.*"""
    else:
        return f"""### Conversational Response

I received your prompt: **"{query}"**

However, your `GROK_API_KEY` is currently missing, unconfigured, or invalid in your `.env` file.

### How to fix:
1. Open your `.env` file in the project root.
2. Add a new line: `GROK_API_KEY=your_xai_grok_api_key_here` (replacing with your actual active xAI key).
3. Save the `.env` file.
4. Restart your Uvicorn backend server so it reads the new environment variables."""

def generate_direct_conversational_answer(query: str, chat_history: list = None) -> dict:
    """Answers conversational or general questions directly using Grok without web crawling."""
    if not GROK_API_KEY:
        return {
            "answer": get_mock_direct_answer(query),
            "sources": []
        }
        
    history_context = ""
    if chat_history:
        history_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history[-4:]])
        
    prompt = f"""
    You are an intelligent, helpful, and conversational AI Assistant.
    Engage in a friendly and professional dialogue with the user.
    If the user greets you (e.g. 'hi', 'hello', 'hey'), greet them back warmly and explain what you can do (search the web, scrape jobs, compare products, find events).
    If the user asks a general question, explain it clearly using your own knowledge. Use structured markdown formatting (bolding, headers, list bullets) to present your answer beautifully.
    Maintain the context of the conversation.

    Conversation History:
    {history_context}

    User Query:
    "{query}"

    Return ONLY a JSON object matching this schema:
    {{
        "answer": "Your detailed conversational or general knowledge answer text here..."
    }}
    """
    try:
        response_text = call_grok_chat(prompt, json_mode=True)
        data = json.loads(response_text)
        return {
            "answer": data.get("answer", ""),
            "sources": []
        }
    except Exception as e:
        logger.error(f"Failed to generate direct conversational answer: {e}")
        return {
            "answer": get_mock_direct_answer(query),
            "sources": []
        }
