import json
import logging
from .grok import GROK_API_KEY, call_grok_chat

logger = logging.getLogger(__name__)

def rule_based_fallback(query: str) -> dict:
    """Keyword-based classification fallback if Grok API is unavailable."""
    query_lower = query.lower()
    intent = "general_information"
    actionable = False
    requires_search = False
    entities = {}

    if any(k in query_lower for k in ["job", "vacancy", "hiring", "developer", "designer", "engineer"]):
        intent = "job_search"
        actionable = True
        requires_search = True
        entities = {
            "role": "Python Developer" if "python" in query_lower else "Developer",
            "location": "Remote" if "remote" in query_lower else "Hyderabad",
            "timeframe": "Last 7 days"
        }
    elif any(k in query_lower for k in ["buy", "price", "laptop", "keyboard", "under", "affordable", "cost"]):
        intent = "product_search"
        actionable = True
        requires_search = True
        entities = {
            "product": "keyboard" if "keyboard" in query_lower else "laptop",
            "budget": "under 50000" if "50" in query_lower or "50,000" in query_lower else ""
        }
    elif any(k in query_lower for k in ["conference", "event", "meetup", "hackathon", "summit"]):
        intent = "event_search"
        actionable = True
        requires_search = True
        entities = {
            "event_type": "AI Conference",
            "timeframe": "This month"
        }
    elif any(k in query_lower for k in ["coworking", "service", "plumber", "cleaner", "near me"]):
        intent = "service_search"
        actionable = True
        requires_search = True
        entities = {
            "service_type": "coworking space",
            "location": "Bangalore" if "bangalore" in query_lower else "near me"
        }
    elif "compare" in query_lower or "vs" in query_lower:
        intent = "comparison"
        actionable = False
        requires_search = True
    elif "research" in query_lower or "explain" in query_lower:
        intent = "research"
        actionable = False
        requires_search = True

    return {
        "intent": intent,
        "actionable": actionable,
        "requires_search": requires_search,
        "contextualized_query": query,
        "entities": entities
    }

def detect_intent(query: str, chat_history: list = None) -> dict:
    """Classifies user queries into standard intents and extracts entities."""
    if not GROK_API_KEY:
        logger.warning("GROK_API_KEY not found. Using rule-based intent fallback.")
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
    - general_information (any other general informational question, greeting, or conversation)

    Determine if this query requires real-time web search (e.g. searching google for current job postings, products, news, events, local spaces). Set 'requires_search' to true if it does. Set it to false for simple definitions, greetings, advice, explanations, code writing, or general math calculations.
    Set 'actionable' to true if the intent is job_search, product_search, event_search, or service_search.
    
    Formulate a 'contextualized_query' (string) which merges the current query with the conversation history. If the current query is a follow-up (e.g., history: 'Find remote Python jobs', current: 'only startups'), the contextualized query must include both constraints (e.g. 'remote Python jobs startups'). If there is no history or the query is conversational, set it to the original query.
    
    Extract key search entities such as role, location, timeframe, budget, product, event_type, etc.

    Context/History:
    {history_context}

    Current Query:
    "{query}"

    Return ONLY a JSON object with this structure:
    {{
        "intent": "intent_name",
        "actionable": true/false,
        "requires_search": true/false,
        "contextualized_query": "contextualized search string",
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
        response_text = call_grok_chat(prompt, json_mode=True)
        return json.loads(response_text)
    except Exception as e:
        logger.error(f"Grok Intent Detection failed: {e}. Falling back to rules.")
        return rule_based_fallback(query)
