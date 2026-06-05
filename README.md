# Intelligent Web Crawler & Action-Oriented Answer Agent

## Overview

The Intelligent Web Crawler & Action-Oriented Answer Agent is a full-stack AI-powered system that searches the web, crawls relevant websites, extracts meaningful content, performs semantic ranking, and generates actionable responses for users.

The platform supports both:

- General Information Queries
- Action-Oriented Queries

Examples:

- What are the latest advancements in AI?
- Compare React and Angular
- Find remote Python developer jobs
- Find AI conferences this month
- Find affordable laptops under ₹50,000

---

## Architecture

![Architecture](./architecture.png)

---

## Key Features

### Intelligent Search

- Natural language query support
- Search query expansion
- Intent-aware URL discovery
- SerpAPI integration

### Intelligent Crawling

- Static website crawling using BeautifulSoup
- Dynamic website rendering using Playwright
- Content cleaning and extraction
- Metadata extraction

### Semantic Search

- Hugging Face Embeddings
- Semantic similarity ranking
- Relevance scoring
- Freshness-aware ranking

### AI-Powered Reasoning

- Intent Detection
- Summarization
- Answer Generation
- Citation Generation

### Action-Oriented Agents

The platform automatically detects actionable requests and guides users toward the next step.

Supported categories:

- Jobs
- Products
- Events
- Services

Example Actions:

- Apply for Job
- Open Product Link
- Register for Event
- Contact Service Provider

---

## System Architecture

```text
User Query
    │
    ▼
React Frontend
    │
    ▼
FastAPI Backend
    │
    ▼
Intent Detection Agent
    │
    ▼
SerpAPI Search Agent
    │
    ▼
Crawler Engine
    │
    ▼
Content Extraction
    │
    ▼
Semantic Search
    │
    ▼
Answer Generation
    │
    ▼
Action Agent
    │
    ▼
Actionable Response
```

---

## Technology Stack

### Frontend

- React.js
- Vite
- Tailwind CSS
- Axios
- React Query

### Backend

- FastAPI
- Python 3.12+

### Search & Crawling

- SerpAPI
- BeautifulSoup4
- Requests
- Playwright

### AI & Semantic Search

- Gemini API
- Hugging Face Embeddings
- FAISS Vector Search

### Optional Persistence Layer

- PostgreSQL
- Supabase

---

## Agent Workflow

### 1. Intent Detection Agent

Determines:

```json
{
  "intent": "job_search",
  "actionable": true
}
```

Supported Intents:

- General Information
- Job Search
- Product Search
- Event Search
- Service Search
- Research
- Comparison

---

### 2. Search Agent

Generates optimized search queries.

Example:

```text
Find remote Python jobs
```

Expanded into:

```text
remote python developer jobs
python backend engineer remote
fastapi developer remote
```

---

### 3. Crawl Agent

Discovers and extracts information from:

- News Websites
- Job Boards
- Product Pages
- Event Pages
- Service Listings

---

### 4. Semantic Ranking Agent

Ranks content using:

```python
score =
0.5 * semantic_similarity +
0.3 * freshness +
0.2 * authority
```

---

### 5. Answer Generation Agent

Produces:

- Concise summaries
- Key insights
- References
- Source citations

---

### 6. Action Agent

Detects next-step actions.

Examples:

#### Job Search

- Apply
- Save Job
- Generate Resume
- Generate Cover Letter

#### Product Search

- Compare Product
- View Product
- Save Product

#### Event Search

- Register
- Save Event
- Add Calendar

---

## API Endpoints

### Chat Endpoint

```http
POST /chat
```

Request:

```json
{
  "message": "Find remote Python jobs"
}
```

Response:

```json
{
  "intent": "job_search",
  "actionable": true,
  "answer": "...",
  "sources": [],
  "actions": []
}
```

---

### Crawl Endpoint

```http
POST /crawl
```

Request:

```json
{
  "url": "https://example.com"
}
```

Response:

```json
{
  "title": "",
  "content": ""
}
```

---

## Project Structure

```text
project/
│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── pages/
│   └── services/
│
├── backend/
│   ├── agents/
│   │   ├── intent.py
│   │   ├── search.py
│   │   ├── crawler.py
│   │   ├── ranker.py
│   │   ├── answer.py
│   │   └── action_agents.py
│   │
│   ├── models/
│   ├── services/
│   └── main.py
│
└── README.md
```

---

## Running the Project

### Frontend

```bash
cd frontend

npm install

npm run dev
```

---

### Backend

```bash
cd backend

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

---

## Future Enhancements

- Multi-Agent Orchestration using LangGraph
- RAG-based Long-Term Memory
- Resume Matching Engine
- Auto Job Application Agent
- Product Recommendation Engine
- Event Registration Automation
- Multi-Source News Intelligence
- Real-Time Streaming Responses

---

## Authors

Developed as part of an AI Agent Hackathon project focused on:

- Web Intelligence
- Autonomous Information Retrieval
- Semantic Search
- Action-Oriented AI Systems
- Agentic Workflows
