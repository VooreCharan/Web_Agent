import requests
import logging
from ..config import SERPAPI_API_KEY

logger = logging.getLogger(__name__)

def get_mock_search_results(query: str) -> list:
    """Mock search results for testing if SerpAPI key is missing."""
    query_lower = query.lower()
    logger.info(f"Generating mock search results for query: '{query}'")

    if "job" in query_lower:
        return [
            {
                "title": "Remote Python Developer - Acme Careers",
                "link": "https://www.google.com/search?q=acme+python+jobs",  # Fallback crawler URL
                "snippet": "Acme Inc is hiring a remote Python Developer. Skills: FastAPI, SQL, Python.",
                "position": 1
            },
            {
                "title": "Python Software Engineer - StartupHub Jobs",
                "link": "https://www.google.com/search?q=startuphub+python+jobs",
                "snippet": "Join our fast-growing startup as a remote Python Software Engineer. $120k-$150k salary range.",
                "position": 2
            },
            {
                "title": "Junior Backend Developer (Python) - TechCorp",
                "link": "https://www.google.com/search?q=techcorp+junior+python",
                "snippet": "TechCorp is looking for a junior backend developer to join the team. Strong knowledge of Django/FastAPI is a plus.",
                "position": 3
            }
        ]
    elif "keyboard" in query_lower:
        return [
            {
                "title": "Best Mechanical Keyboards 2026 - KeyboardReviewer",
                "link": "https://www.google.com/search?q=best+mechanical+keyboards",
                "snippet": "An in-depth review of the best budget mechanical keyboards in 2026. Features Keychron, Epomaker, and Akko.",
                "position": 1
            },
            {
                "title": "Top Mechanical Keyboards Under $100 - KeyChat",
                "link": "https://www.google.com/search?q=keyboards+under+100",
                "snippet": "Compare top-rated budget-friendly mechanical keyboards, switches, and building kits.",
                "position": 2
            }
        ]
    else:
        return [
            {
                "title": "Latest Advancements in Artificial Intelligence - AI Journal",
                "link": "https://www.google.com/search?q=ai+advancements",
                "snippet": "Recent breakthroughs in generative AI, large language models, agentic systems, and neural networks in 2026.",
                "position": 1
            },
            {
                "title": "What is Quantum Computing? - Physics Today",
                "link": "https://www.google.com/search?q=quantum+computing+basics",
                "snippet": "An easy-to-understand guide on qubits, quantum superposition, entanglement, and how quantum computers work.",
                "position": 2
            }
        ]

def search_web(query: str, num_results: int = 15) -> list:
    """Queries SerpAPI for Google search organic results, returning a list of dictionaries with title, link, snippet, position."""
    if not SERPAPI_API_KEY or SERPAPI_API_KEY.startswith("your_"):
        logger.warning("SERPAPI_API_KEY not set or invalid. Falling back to mock search results.")
        return get_mock_search_results(query)

    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "num": num_results
    }

    try:
        response = requests.get("https://serpapi.com/search", params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        organic = data.get("organic_results", [])
        results = []
        for item in organic:
            results.append({
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet"),
                "position": item.get("position", 99)
            })
        return results
    except Exception as e:
        logger.error(f"SerpAPI request failed: {e}. Falling back to mock results.")
        return get_mock_search_results(query)
