# Intelligent Web Crawler & Action-Oriented Answer Agent

## Overview

An AI-powered web intelligence platform that searches the web, crawls relevant sources, extracts information, ranks results, and generates actionable responses.

The platform supports both informational and action-oriented queries while maintaining conversational memory and source attribution.

Examples:

* What are the latest advancements in AI?
* Explain quantum computing.
* Compare React and Angular.
* Find remote Python developer jobs posted this week.
* Find affordable laptops under ₹50,000.
* Find AI conferences happening this month.

---

# Architecture

---

# System Architecture

```text
USER
 │
 ▼
React Frontend
(Chat Dashboard)
 │
 ▼
FastAPI API Gateway
 │
 ▼
Agent Orchestrator
 │
 ├── Intent Agent (Grok)
 ├── Search Agent (SerpAPI)
 ├── Crawl Agent (BeautifulSoup )
 ├── Processor Agent
 ├── Ranking Agent
 ├── Action Agent
 └── Answer Agent
 │
 ▼
PostgreSQL + SQLAlchemy
 │
 ▼
Conversation Memory
Search History
Source Tracking
Actions
 │
 ▼
Final Answer + Sources + Actions
```

---

# Features

## Conversational AI Assistant

* Chat-based interface
* Multi-turn conversations
* Persistent conversation history
* Context-aware responses

## Intelligent Intent Detection

Supported intents:

* General Information
* Research
* Comparison
* Job Search
* Product Search
* Event Search
* Service Search

Intent detection is powered by Grok with a rule-based fallback system.

---

## Web Search

Uses SerpAPI to discover relevant web pages.

Capabilities:

* Google Search Integration
* Query Expansion
* URL Discovery
* Source Collection

---

## Intelligent Crawling

Extracts information from discovered URLs.

Technologies:

* Requests
* BeautifulSoup4
* Playwright

Extracted Data:

* Title
* Main Content
* Metadata
* Links
* Publication Dates

---

## Content Processing

The processor pipeline performs:

```text
Raw HTML
    ↓
Cleaning
    ↓
Extraction
    ↓
Summarization
    ↓
Storage
```

---

## Ranking Engine

Ranks crawled sources based on:

* Relevance
* Search Position
* Source Quality
* Content Matching

Returns the most useful sources for answer generation.

---

## Action-Oriented Responses

The Action Agent automatically identifies actionable opportunities.

### Jobs

* Apply
* Save Job
* Generate Resume
* Generate Cover Letter

### Products

* View Product
* Compare Products
* Save Product

### Events

* Register
* Save Event
* Add Calendar

### Services

* Contact Provider
* Book Service

---

## Source Attribution

Every answer includes:

* Source references
* URLs
* Crawled content summaries
* Relevance information

---

# Technology Stack

## Frontend

* React.js
* Vite
* JavaScript
* CSS

Frontend Components:

* Chat Interface
* Message Bubble
* Source Cards
* Job Dashboard
* Product Dashboard
* Event Dashboard
* Sidebar Navigation

---

## Backend

* FastAPI
* Python 3.12+
* SQLAlchemy
* Pydantic

---

## AI

* Grok API
* Structured Prompting
* Intent Classification
* Answer Generation

---

## Search

* SerpAPI

---

## Crawling

* Requests
* BeautifulSoup4
* Playwright

---

## Database

* PostgreSQL
* SQLAlchemy ORM

Stores:

* Conversations
* Messages
* Searches
* Crawled Sources
* Actions

---

# API Endpoints

## Health Check

```http
GET /api/health
```

Response:

```json
{
  "status": "ok"
}
```

---

## Chat Endpoint

```http
POST /api/chat
```

Request:

```json
{
  "message": "Find remote Python jobs",
  "conversation_id": 1
}
```

Response:

```json
{
  "conversation_id": 1,
  "intent": "job_search",
  "actionable": true,
  "answer": "...",
  "sources": [],
  "actions": []
}
```

---

# Database Models

The system uses SQLAlchemy models for:

### Conversations

Stores chat threads.

### Messages

Stores user and assistant messages.

### Searches

Stores search activity.

### Crawled Sources

Stores crawled URLs and summaries.

### Actions

Stores generated actions and recommendations.

---

# Project Structure

```text
Web_Agent-main/

├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── config.py
│   │   │
│   │   └── services/
│   │       ├── intent.py
│   │       ├── search.py
│   │       ├── crawler.py
│   │       ├── processor.py
│   │       ├── ranker.py
│   │       ├── answer.py
│   │       ├── action_agents.py
│   │       └── grok.py
│   │
│   └── requirements.txt
│
├── src/
│   ├── components/
│   │   ├── Chat/
│   │   ├── Dashboard/
│   │   └── Shared/
│   │
│   ├── App.jsx
│   ├── main.jsx
│   └── App.css
│
├── public/
├── docker-compose.yml
└── README.md
```

---

# Running the Project

## Backend

```bash
cd backend

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

---

## Frontend

```bash
npm install

npm run dev
```

---

# Future Enhancements

* Semantic Search using Embeddings
* FAISS Vector Database
* Multi-Agent Orchestration
* Autonomous Research Workflows
* Resume Matching Engine
* Automated Job Application Agent
* Real-Time Streaming Responses
* Multi-Source Knowledge Graph

---

# Objective

The goal of this project is to combine:

* Web Search
* Intelligent Crawling
* AI Reasoning
* Action-Oriented Recommendations
* Conversational Memory

into a single platform capable of helping users discover information and take meaningful next actions.
