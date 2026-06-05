import math
import datetime
import logging
import urllib.parse
import google.generativeai as genai
from ..config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Simple TF-IDF / keyword overlap fallback helper
def get_keyword_overlap_score(query: str, text: str) -> float:
    """Calculates a fallback semantic similarity score using keyword matching."""
    if not text or not query:
        return 0.0
    
    query_words = set(re_split(query.lower()))
    text_words = set(re_split(text.lower()))
    
    if not query_words:
        return 0.0
        
    overlap = query_words.intersection(text_words)
    # Return Jaccard-like score scaled to 0-1
    return len(overlap) / len(query_words)

def re_split(text: str) -> list:
    return [w for w in math_words(text) if len(w) > 2]

def math_words(text: str) -> list:
    import re
    return re.findall(r'\b\w+\b', text)

# Helper function for dot product and magnitude
def cosine_similarity(v1, v2) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    mag1 = math.sqrt(sum(a * a for a in v1))
    mag2 = math.sqrt(sum(b * b for b in v2))
    if mag1 * mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)

def get_tf_cosine_similarity(query: str, text: str) -> float:
    """Calculates term frequency cosine similarity between query and text in pure Python."""
    if not text or not query:
        return 0.0
        
    import re
    query_words = re.findall(r'\b\w+\b', query.lower())
    text_words = re.findall(r'\b\w+\b', text.lower())
    
    # Filter out very short tokens to reduce noise
    query_words = [w for w in query_words if len(w) > 2]
    text_words = [w for w in text_words if len(w) > 2]
    
    if not query_words or not text_words:
        return 0.0
        
    from collections import Counter
    q_counts = Counter(query_words)
    t_counts = Counter(text_words)
    
    all_words = set(q_counts.keys()).union(set(t_counts.keys()))
    
    dot = 0.0
    mag_q = 0.0
    mag_t = 0.0
    
    for word in all_words:
        q_val = q_counts.get(word, 0)
        t_val = t_counts.get(word, 0)
        dot += q_val * t_val
        mag_q += q_val * q_val
        mag_t += t_val * t_val
        
    if mag_q * mag_t == 0:
        return 0.0
        
    return dot / (math.sqrt(mag_q) * math.sqrt(mag_t))

def calculate_freshness(pub_date_str: str) -> float:
    """Calculates freshness score (0.0 to 1.0) using exponential decay."""
    if not pub_date_str:
        return 0.5  # Neutral score if date is unknown
        
    try:
        # Try to parse ISO date formats
        import dateutil.parser
        pub_date = dateutil.parser.parse(pub_date_str).replace(tzinfo=None)
    except Exception:
        try:
            # Simple format attempts
            pub_date = datetime.datetime.strptime(pub_date_str[:10], "%Y-%m-%d")
        except Exception:
            return 0.5
            
    days_old = (datetime.datetime.utcnow() - pub_date).days
    if days_old < 0:
        days_old = 0
        
    # Decay factor: decays to ~0.37 after 1 year (365 days)
    decay = math.exp(-days_old / 365.0)
    return decay

def calculate_authority(url: str) -> float:
    """Calculates domain authority score (0.0 to 1.0) based on domain type."""
    try:
        domain = urllib.parse.urlparse(url).netloc.lower()
    except Exception:
        return 0.1

    # High authority sites
    authority_domains = {
        # General informational / news
        "wikipedia.org": 0.95, "github.com": 0.95, "stackoverflow.com": 0.9,
        "medium.com": 0.75, "techcrunch.com": 0.85, "reddit.com": 0.8,
        # Job boards
        "linkedin.com": 0.95, "indeed.com": 0.9, "wellfound.com": 0.85, 
        "greenhouse.io": 0.9, "lever.co": 0.9, "glassdoor.com": 0.85,
        # Product/Services
        "amazon.com": 0.9, "bestbuy.com": 0.85, "wirecutter.com": 0.9, "nytimes.com": 0.9
    }

    # Match domain or parent domain
    for d, score in authority_domains.items():
        if domain == d or domain.endswith("." + d):
            return score

    # General extensions
    if any(domain.endswith(ext) for ext in [".edu", ".gov", ".org"]):
        return 0.75
    if any(domain.endswith(ext) for ext in [".com", ".co", ".io", ".net"]):
        return 0.5
        
    return 0.3

def rank_sources(query: str, sources: list) -> list:
    """Ranks a list of sources using the formula: 0.5*semantic + 0.3*freshness + 0.2*authority.
    
    Each source is a dict containing: url, title, page_content, summary, publication_date, search_rank.
    """
    logger.info(f"Ranking {len(sources)} sources for query '{query}'")
    ranked_results = []
    
    for src in sources:
        # 1. Semantic Similarity using pure-Python TF Cosine Similarity
        semantic_score = 0.0
        text_for_embed = src.get("summary", "") or src.get("page_content", "") or ""
        
        semantic_score = get_tf_cosine_similarity(query, text_for_embed)
            
        # Keep semantic score between 0.0 and 1.0
        semantic_score = max(0.0, min(1.0, semantic_score))
        
        # 2. Freshness Score
        freshness_score = calculate_freshness(src.get("publication_date"))
        
        # 3. Authority Score
        authority_score = calculate_authority(src.get("url"))
        
        # Apply ranking formula
        total_score = (0.5 * semantic_score) + (0.3 * freshness_score) + (0.2 * authority_score)
        
        # Apply light penalty/bonus based on SerpAPI search rank
        # Standard rank bonus: higher search rank has slightly positive impact
        search_rank = src.get("search_rank", 10)
        rank_mod = max(-0.1, 0.1 - (search_rank * 0.01))
        total_score += rank_mod
        
        # Ensure score is strictly within 0-1 range
        total_score = max(0.0, min(1.0, total_score))
        
        src_copy = src.copy()
        src_copy["semantic_score"] = semantic_score
        src_copy["freshness_score"] = freshness_score
        src_copy["authority_score"] = authority_score
        src_copy["total_score"] = total_score
        
        ranked_results.append(src_copy)
        
    # Sort descending by total score
    ranked_results.sort(key=lambda x: x["total_score"], reverse=True)
    return ranked_results
