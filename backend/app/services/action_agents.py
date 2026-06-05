import json
import logging
from .grok import GROK_API_KEY, call_grok_chat

logger = logging.getLogger(__name__)

def extract_actions(intent: str, source_contents: list) -> list:
    """Uses Grok to parse and extract structured actions (jobs, products, events, services) from crawled source contents."""
    if not source_contents:
        return []

    # Combine text from top sources to parse
    combined_sources = ""
    for idx, src in enumerate(source_contents[:5]):
        combined_sources += f"\n--- Source [{idx+1}]: {src.get('title')} ({src.get('url')}) ---\n"
        combined_sources += f"Content Summary: {src.get('summary')}\n"
        combined_sources += f"Page Excerpt: {src.get('page_content', '')[:1000]}\n"

    # Define prompts based on intent
    if intent == "job_search":
        prompt = f"""
        Extract a list of job postings from these web sources.
        For each job found, return a JSON object with:
        - job_title: str
        - company: str
        - location: str (e.g. Remote, City Name)
        - salary: str (e.g. $120k-$150k, or "Not specified")
        - job_url: str (the matching source url or specific application page if found)
        - posted_date: str (e.g. "Posted 3 days ago", "2026-06-01")
        - skills: array of strings (required technologies, tools)

        Sources:
        {combined_sources}

        Return ONLY a JSON list of objects matching the schema. Example:
        [
          {{
            "job_title": "Python Developer",
            "company": "Acme",
            "location": "Remote",
            "salary": "$120k",
            "job_url": "https://example.com/apply",
            "posted_date": "2026-06-02",
            "skills": ["Python", "FastAPI"]
          }}
        ]
        """
    elif intent == "product_search":
        prompt = f"""
        Extract a list of products mentioned or reviewed in these web sources.
        For each product found, return:
        - product_name: str
        - price: str (e.g. $99, ₹4,500)
        - rating: str (e.g. 4.5/5, or "Not rated")
        - source: str (domain name)
        - buy_url: str (the source url to purchase/view)
        - pros: array of strings (top positive points)
        - cons: array of strings (top negative points)

        Sources:
        {combined_sources}

        Return ONLY a JSON list of objects matching the schema.
        """
    elif intent == "event_search":
        prompt = f"""
        Extract a list of events/conferences/meetups from these web sources.
        For each event, return:
        - event_name: str
        - location: str (e.g. Hybrid, Online, City Name)
        - date: str (date/time of the event)
        - registration_url: str (matching source registration URL)
        - details: str (short details/agenda)

        Sources:
        {combined_sources}

        Return ONLY a JSON list of objects matching the schema.
        """
    elif intent == "service_search":
        prompt = f"""
        Extract a list of services/providers (e.g., coworking spaces, repair services) from these web sources.
        For each service, return:
        - provider_name: str
        - location: str
        - price: str (price description or rates)
        - contact_url: str (website link)
        - rating: str

        Sources:
        {combined_sources}

        Return ONLY a JSON list of objects matching the schema.
        """
    else:
        return []

    if not GROK_API_KEY:
        logger.warning(f"No GROK_API_KEY. Generating mock actions for {intent}.")
        return get_mock_actions(intent, source_contents)

    try:
        response_text = call_grok_chat(prompt, json_mode=True)
        res = json.loads(response_text)
        if isinstance(res, dict):
            # If the LLM wrapped the list in a dictionary (e.g. {"jobs": [...]}), find the list
            for val in res.values():
                if isinstance(val, list):
                    return val
            # If no list is found, wrap the dictionary itself in a list
            return [res]
        elif isinstance(res, list):
            return res
        else:
            return []
    except Exception as e:
        logger.error(f"Failed to extract actions using Grok: {e}. Falling back to mock actions.")
        return get_mock_actions(intent, source_contents)

def get_mock_actions(intent: str, source_contents: list) -> list:
    """Fallback mock action objects tailored to the source page titles/domains."""
    actions = []
    
    # Generate action data based on sources or default structure
    if intent == "job_search":
        for idx, src in enumerate(source_contents[:3]):
            title = src.get("title", "")
            company = "Acme Corp" if "Acme" in title else "StartupHub" if "Startup" in title else "TechCorp"
            skills = ["Python", "FastAPI", "SQL"]
            if "junior" in title.lower():
                role = "Junior Python Developer"
                salary = "$60k - $80k"
            else:
                role = "Senior Python Developer"
                salary = "$120k - $150k"
                
            actions.append({
                "job_title": role,
                "company": company,
                "location": "Remote",
                "salary": salary,
                "job_url": src.get("url"),
                "posted_date": "Recently",
                "skills": skills
            })
    elif intent == "product_search":
        actions = [
            {
                "product_name": "Keychron V3 mechanical keyboard",
                "price": "$89.00",
                "rating": "4.8/5",
                "source": "KeyboardReviewer",
                "buy_url": source_contents[0].get("url") if source_contents else "https://keychron.com",
                "pros": ["Excellent build quality", "Hot-swappable switches", "Sleek RGB lighting"],
                "cons": ["Plastic case can feel light", "Keycaps are non-shine-through"]
            },
            {
                "product_name": "Epomaker TH80 Pro",
                "price": "$79.00",
                "rating": "4.6/5",
                "source": "KeyChat",
                "buy_url": source_contents[-1].get("url") if len(source_contents) > 1 else "https://epomaker.com",
                "pros": ["Wireless connectivity", "Thick case", "Very smooth stock switches"],
                "cons": ["Software is hard to configure", "Plate-mounted stabilizers require tuning"]
            }
        ]
    elif intent == "event_search":
        actions = [
            {
                "event_name": "Global AI Summit 2026",
                "location": "Bangalore / Hybrid",
                "date": "June 24-26, 2026",
                "registration_url": source_contents[0].get("url") if source_contents else "https://aisummit.org",
                "details": "Three-day summit showcasing advancements in AI Agents, LLMs, and neuromorphic engineering."
            }
        ]
    elif intent == "service_search":
        actions = [
            {
                "provider_name": "WeWork Galaxy",
                "location": "MG Road, Bangalore",
                "price": "₹12,000 / month hot desk",
                "contact_url": source_contents[0].get("url") if source_contents else "https://wework.co.in",
                "rating": "4.5/5"
            }
        ]
        
    return actions

def generate_document(doc_type: str, action_data: dict, user_details: str = None) -> str:
    """Generates a cover letter or resume tailored to a job action using Grok."""
    job_title = action_data.get("job_title", "Software Developer")
    company = action_data.get("company", "Target Company")
    location = action_data.get("location", "Remote")
    skills = ", ".join(action_data.get("skills", ["Python", "APIs"]))
    
    user_info = user_details or "An experienced full-stack developer with 3 years of FastAPI, PostgreSQL, and React knowledge."
    
    if not GROK_API_KEY:
        if doc_type == "cover_letter":
            return f"""[Your Name]
[Your Contact Details]
[Current Date]

Hiring Team
{company}
{location}

RE: Application for {job_title} role

Dear Hiring Team,

I am writing to express my strong interest in the {job_title} position at {company}. With skills in {skills}, I am confident I would be a great fit for your team.

My background includes:
- Writing highly performant backend APIs in Python and FastAPI.
- Integrating database systems using PostgreSQL.
- Building beautiful, responsive frontends in React.

Thank you for considering my application. I look forward to discussing how my experience aligns with the needs of {company}.

Sincerely,
[Your Name]"""
        else:
            return f"""RESUME
=========================================
Target Role: {job_title} at {company}

SUMMARY
{user_info}

CORE SKILLS
- Backend: Python, FastAPI, Django
- Database: PostgreSQL, SQLite, Supabase
- Frontend: JavaScript, React, Tailwind CSS
- Keywords: {skills}

EXPERIENCE
Software Engineer | Tech Solutions (2023 - Present)
- Designed and maintained Restful APIs.
- Improved database query performance by 40%.
- Integrated third-party search APIs (SerpAPI).

EDUCATION
Bachelor of Science in Computer Science
"""

    prompt = f"""
    You are an expert career advisor and technical writer.
    Generate a professional {doc_type.replace('_', ' ')} based on the details below.
    
    Job Details:
    - Role: {job_title}
    - Company: {company}
    - Required Skills: {skills}
    - Location: {location}
    
    User Profile:
    {user_info}
    
    Write the response in standard text, well-structured and ready to use. Do not include markdown headers inside the document text if you write cover letters. Make it sound professional, confident, and tailored directly to the company's requirements.
    """
    try:
        response_text = call_grok_chat(prompt, json_mode=False)
        return response_text
    except Exception as e:
        logger.error(f"Failed to generate document with Grok: {e}")
        return "Failed to generate document. Please ensure your API credentials are correct."
