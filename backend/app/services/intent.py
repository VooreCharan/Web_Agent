import json
import logging
from ..config import GEMINI_API_KEY, HF_TOKEN
from .llm import call_llm

logger = logging.getLogger(__name__)

def rule_based_fallback(query: str) -> dict:
    """Keyword-based classification fallback if Gemini API is unavailable."""
    query_lower = query.lower()
    intent = "general_information"
    actionable = False
    entities = {}

    if any(k in query_lower for k in ["job", "vacancy", "hiring", "developer", "designer", "engineer"]):
        intent = "job_search"
        actionable = True
        entities = {
            "role": "Python Developer" if "python" in query_lower else "Developer",
            "location": "Remote" if "remote" in query_lower else "Hyderabad",
            "timeframe": "Last 7 days"
        }
    elif any(k in query_lower for k in ["buy", "price", "laptop", "keyboard", "under", "affordable", "cost"]):
        intent = "product_search"
        actionable = True
        entities = {
            "product": "keyboard" if "keyboard" in query_lower else "laptop",
            "budget": "under 50000" if "50" in query_lower or "50,000" in query_lower else ""
        }
    elif any(k in query_lower for k in ["conference", "event", "meetup", "hackathon", "summit"]):
        intent = "event_search"
        actionable = True
        entities = {
            "event_type": "AI Conference",
            "timeframe": "This month"
        }
    elif any(k in query_lower for k in ["coworking", "service", "plumber", "cleaner", "near me"]):
        intent = "service_search"
        actionable = True
        entities = {
            "service_type": "coworking space",
            "location": "Bangalore" if "bangalore" in query_lower else "near me"
        }
    elif "compare" in query_lower or "vs" in query_lower:
        intent = "comparison"
        actionable = False
    elif "research" in query_lower or "explain" in query_lower:
        intent = "research"
        actionable = False

    return {
        "intent": intent,
        "actionable": actionable,
        "needs_new_search": True,
        "search_queries": [query],
        "entities": entities
    }

def detect_intent(query: str, chat_history: list = None) -> dict:
    """Classifies user queries into standard intents and extracts entities."""
    if not GEMINI_API_KEY and not HF_TOKEN:
        logger.warning("No LLM credentials found. Using rule-based intent fallback.")
        return rule_based_fallback(query)

    history_context = ""
    if chat_history:
        history_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history[-3:]])

    prompt = f"""
    Analyze the user's message and determine the classification intent.
    Supported Intents:
    - job_search (looking for job opportunities, roles, vacancies)
    - product_search (looking to buy, find reviews, price comparison, keyboards, laptops, etc.)
    - event_search (conferences, hackathons, meetups)
    - service_search (coworking spaces, local services, providers)
    - comparison (comparing frameworks, technologies, or tools)
    - research (detailed synthesis, explainers, tutorials)
    - general_information (any other general informational question)

    Classify the query into one of the intents. Set 'actionable' to true if the intent is job_search, product_search, event_search, or service_search.
    Extract key search entities such as role, location, timeframe, budget, product, event_type, etc.

    Instructions for search routing & query rewriting:
    1. Determine if this request requires executing a NEW Google search (e.g. the user is introducing a new topic, a new job search, a new product search, or asking for new information not covered in previous search results in the history). If so, set 'needs_new_search' to true.
    2. If the user is asking to filter, narrow down, sort, compare, list, or ask questions about the products/jobs/information that were ALREADY discovered and discussed in previous turns of this conversation history, set 'needs_new_search' to false.
    3. Generate an array of up to 2 distinct search queries ('search_queries') that can be sent to Google to search in parallel if a new search is needed, resolving pronouns and incorporating context from history if it is a follow-up query. If 'needs_new_search' is false, this can contain the user's original query.

    Context/History:
    {history_context}

    Current Query:
    "{query}"

    Return ONLY a JSON object with this structure:
    {{
        "intent": "intent_name",
        "actionable": true/false,
        "needs_new_search": true/false,
        "search_queries": ["query1", "query2"],
        "entities": {{
            "role": "string or null",
            "location": "string or null",
            "timeframe": "string or null",
            "budget": "string or null",
            "product": "string or null",
            "skills": ["string"]
        }}
    }}
    """

    try:
        res_text = call_llm(prompt, json_response=True)
        return json.loads(res_text)
    except Exception as e:
        logger.error(f"LLM Intent Detection failed: {e}. Falling back to rules.")
        return rule_based_fallback(query)
