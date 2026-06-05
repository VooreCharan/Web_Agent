import os
import json
import logging
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import urllib.parse

from .database import engine, Base, get_db
from .models import Conversation, Message, Search, CrawledSource, Action
from .schemas import ChatRequest, ChatResponse, DocRequest, DocResponse, ConversationSummary, ConversationDetail, SourceResponse, ActionResponse, MessageResponse
from .services.intent import detect_intent
from .services.search import search_web
from .services.crawler import crawl_url
from .services.processor import process_and_summarize
from .services.ranker import rank_sources
from .services.answer import generate_answer
from .services.action_agents import extract_actions, generate_document

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Auto-create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Intelligent Web Crawler & AI Answer Agent API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Service is healthy"}

def get_conversation_sources(db: Session, conv_id: str) -> list:
    """Retrieves unique CrawledSource records previously discovered in searches for this conversation."""
    if not conv_id:
        return []
        
    searches = db.query(Search).filter(Search.conversation_id == conv_id).all()
    urls = []
    for s in searches:
        if isinstance(s.results, list):
            for res in s.results:
                link = res.get("link")
                if link:
                    urls.append(link)
                    
    if not urls:
        return []
        
    unique_urls = list(set(urls))
    cached_sources = db.query(CrawledSource).filter(CrawledSource.url.in_(unique_urls)).all()
    
    crawled_docs = []
    for rank, cached in enumerate(cached_sources):
        crawled_docs.append({
            "url": cached.url,
            "domain": cached.domain,
            "title": cached.title,
            "page_content": cached.page_content,
            "summary": cached.summary,
            "publication_date": cached.publication_date.isoformat() if cached.publication_date else None,
            "search_rank": rank + 1
        })
    return crawled_docs

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """Standard POST /chat endpoint executing the full AI Crawler and Answer pipeline."""
    try:
        # 1. Thread setup
        conv_id = request.conversation_id
        if not conv_id:
            # Create new thread
            conv = Conversation(title=request.message[:40] + "...")
            db.add(conv)
            db.commit()
            db.refresh(conv)
            conv_id = conv.id
        else:
            conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
            if not conv:
                raise HTTPException(status_code=404, detail="Conversation thread not found")

        # Get historical messages for context
        history = db.query(Message).filter(Message.conversation_id == conv_id).order_by(Message.created_at.asc()).all()
        history_list = [{"role": msg.role, "content": msg.content} for msg in history]

        # Save User Message
        user_msg = Message(
            conversation_id=conv_id,
            role="user",
            content=request.message
        )
        db.add(user_msg)
        db.commit()

        # 2. Intent Detection
        intent_data = detect_intent(request.message, history_list)
        intent = intent_data.get("intent", "general_information")
        actionable = intent_data.get("actionable", False)
        entities = intent_data.get("entities", {})

        # Update user message details
        user_msg.intent = intent
        user_msg.entities = entities
        db.commit()

        # Check if we can reuse the conversation cache (bypass SerpAPI search and crawling)
        needs_new_search = intent_data.get("needs_new_search", True)
        crawled_docs = []
        
        if not needs_new_search and request.conversation_id:
            logger.info(f"Reusing conversation cache for conversation {request.conversation_id}")
            crawled_docs = get_conversation_sources(db, request.conversation_id)
            
        if not crawled_docs:
            needs_new_search = True  # Force new search if no cached docs exist
            
            # 3. SerpAPI Web Search (Multi-Query Search Expansion)
            search_queries = intent_data.get("search_queries")
            if not search_queries:
                search_queries = [intent_data.get("search_query", request.message)]
                
            all_search_urls = []
            seen_links = set()
            for sq in search_queries[:2]:  # Limit to top 2 queries for speed
                logger.info(f"Searching web for: {sq}")
                urls = search_web(sq)
                for item in urls:
                    link = item.get("link")
                    if link and link not in seen_links:
                        seen_links.add(link)
                        all_search_urls.append(item)

            # Save Search to DB
            search_record = Search(
                conversation_id=conv_id,
                query=", ".join(search_queries),
                results=all_search_urls
            )
            db.add(search_record)
            db.commit()

            # 4. Crawl discovered websites (crawl top 8 unique URLs)
            for rank, item in enumerate(all_search_urls[:8]):
                url = item.get("link")
                if not url:
                    continue
                    
                # Check cache in DB first
                cached = db.query(CrawledSource).filter(CrawledSource.url == url).first()
                if cached:
                    logger.info(f"Retrieved cached site: {url}")
                    crawled_docs.append({
                        "url": cached.url,
                        "domain": cached.domain,
                        "title": cached.title,
                        "page_content": cached.page_content,
                        "summary": cached.summary,
                        "publication_date": cached.publication_date.isoformat() if cached.publication_date else None,
                        "search_rank": rank + 1
                    })
                else:
                    # Crawl page
                    crawl_data = await crawl_url(url)
                    
                    # Process summary
                    processed = process_and_summarize(crawl_data["body_text"], crawl_data["title"])
                    domain = urllib.parse.urlparse(url).netloc
                    
                    # Save to cache table
                    new_source = CrawledSource(
                        url=url,
                        domain=domain,
                        title=crawl_data["title"],
                        page_content=crawl_data["body_text"],
                        summary=processed.get("summary", ""),
                        keywords=processed.get("keywords", []),
                        search_rank=rank + 1,
                        publication_date=None
                    )
                    db.add(new_source)
                    try:
                        db.commit()
                    except Exception:
                        db.rollback()
                        
                    crawled_docs.append({
                        "url": url,
                        "domain": domain,
                        "title": crawl_data["title"],
                        "page_content": crawl_data["body_text"],
                        "summary": processed.get("summary", ""),
                        "publication_date": None,
                        "search_rank": rank + 1
                    })

        # 5. Relevance Ranking
        ranked_docs = rank_sources(request.message, crawled_docs)

        # 6. Answer Formulation
        answer_data = generate_answer(request.message, intent, ranked_docs, history_list)

        # Save Assistant Message
        assistant_msg = Message(
            conversation_id=conv_id,
            role="assistant",
            content=answer_data["answer"],
            intent=intent,
            actionable=actionable,
            action_type=intent.replace("_search", "") if actionable else None
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        # 7. Action Extraction (Jobs, Products, Events, Services)
        actions_list = []
        if actionable:
            extracted_listings = extract_actions(intent, ranked_docs)
            for item in extracted_listings:
                act = Action(
                    conversation_id=conv_id,
                    message_id=assistant_msg.id,
                    action_type=intent.replace("_search", ""),
                    action_data=item,
                    status="discovered"
                )
                db.add(act)
                db.commit()
                db.refresh(act)
                actions_list.append(ActionResponse(
                    id=act.id,
                    action_type=act.action_type,
                    action_data=act.action_data,
                    status=act.status
                ))

        # Format output sources list
        sources_res = []
        for src in answer_data.get("sources", []):
            domain = urllib.parse.urlparse(src["url"]).netloc
            sources_res.append(SourceResponse(
                url=src["url"],
                title=src.get("title", ""),
                domain=domain,
                relevance=src.get("relevance", 70)
            ))

        return ChatResponse(
            conversation_id=conv_id,
            intent=intent,
            actionable=actionable,
            answer=answer_data["answer"],
            sources=sources_res,
            actions=actions_list
        )

    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/stream")
async def chat_stream_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """Streaming endpoint utilizing Server-Sent Events (SSE) to report agent step progression."""
    async def event_generator():
        try:
            # Step 1: Thread setup
            yield f"data: {json.dumps({'event': 'progress', 'message': 'Setting up thread...'})}\n\n"
            conv_id = request.conversation_id
            if not conv_id:
                conv = Conversation(title=request.message[:40] + "...")
                db.add(conv)
                db.commit()
                db.refresh(conv)
                conv_id = conv.id
            else:
                conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
                if not conv:
                    yield f"data: {json.dumps({'event': 'error', 'message': 'Conversation not found'})}\n\n"
                    return

            history = db.query(Message).filter(Message.conversation_id == conv_id).order_by(Message.created_at.asc()).all()
            history_list = [{"role": msg.role, "content": msg.content} for msg in history]

            user_msg = Message(conversation_id=conv_id, role="user", content=request.message)
            db.add(user_msg)
            db.commit()

            # Step 2: Intent
            yield f"data: {json.dumps({'event': 'progress', 'message': 'Analyzing message intent and entities...'})}\n\n"
            intent_data = detect_intent(request.message, history_list)
            intent = intent_data.get("intent", "general_information")
            actionable = intent_data.get("actionable", False)
            entities = intent_data.get("entities", {})

            user_msg.intent = intent
            user_msg.entities = entities
            db.commit()

            # Check if we can reuse the conversation cache (bypass SerpAPI search and crawling)
            needs_new_search = intent_data.get("needs_new_search", True)
            crawled_docs = []

            if not needs_new_search and request.conversation_id:
                yield f"data: {json.dumps({'event': 'progress', 'message': 'Loading previously crawled sources from cache...'})}\n\n"
                crawled_docs = get_conversation_sources(db, request.conversation_id)

            if not crawled_docs:
                needs_new_search = True  # Force new search if no cached docs exist
                
                # Step 3: Web Search (Multi-Query Search Expansion)
                search_msg = f"Executing Google search for {intent.replace('_', ' ')}..."
                yield f"data: {json.dumps({'event': 'progress', 'message': search_msg})}\n\n"
                
                search_queries = intent_data.get("search_queries")
                if not search_queries:
                    search_queries = [intent_data.get("search_query", request.message)]
                    
                all_search_urls = []
                seen_links = set()
                for sq in search_queries[:2]:  # Limit to top 2 queries for speed
                    yield f"data: {json.dumps({'event': 'progress', 'message': f'Expanding search: {sq}'})}\n\n"
                    urls = search_web(sq)
                    for item in urls:
                        link = item.get("link")
                        if link and link not in seen_links:
                            seen_links.add(link)
                            all_search_urls.append(item)

                search_record = Search(conversation_id=conv_id, query=", ".join(search_queries), results=all_search_urls)
                db.add(search_record)
                db.commit()

                yield f"data: {json.dumps({'event': 'progress', 'message': f'Discovered {len(all_search_urls)} unique URLs. Crawling top websites...'})}\n\n"

                # Step 4: Crawl
                for rank, item in enumerate(all_search_urls[:8]):
                    url = item.get("link")
                    if not url:
                        continue
                    yield f"data: {json.dumps({'event': 'progress', 'message': f'Crawling and summarizing: {urllib.parse.urlparse(url).netloc}...'})}\n\n"
                    
                    cached = db.query(CrawledSource).filter(CrawledSource.url == url).first()
                    if cached:
                        crawled_docs.append({
                            "url": cached.url,
                            "domain": cached.domain,
                            "title": cached.title,
                            "page_content": cached.page_content,
                            "summary": cached.summary,
                            "publication_date": cached.publication_date.isoformat() if cached.publication_date else None,
                            "search_rank": rank + 1
                        })
                    else:
                        crawl_data = await crawl_url(url)
                        processed = process_and_summarize(crawl_data["body_text"], crawl_data["title"])
                        domain = urllib.parse.urlparse(url).netloc
                        
                        new_source = CrawledSource(
                            url=url,
                            domain=domain,
                            title=crawl_data["title"],
                            page_content=crawl_data["body_text"],
                            summary=processed.get("summary", ""),
                            keywords=processed.get("keywords", []),
                            search_rank=rank + 1
                        )
                        db.add(new_source)
                        try:
                            db.commit()
                        except Exception:
                            db.rollback()

                        crawled_docs.append({
                            "url": url,
                            "domain": domain,
                            "title": crawl_data["title"],
                            "page_content": crawl_data["body_text"],
                            "summary": processed.get("summary", ""),
                            "publication_date": None,
                            "search_rank": rank + 1
                        })

            # Step 5: Ranking
            yield f"data: {json.dumps({'event': 'progress', 'message': 'Ranking source relevance (Semantic Similarity + Freshness + Authority)...'})}\n\n"
            ranked_docs = rank_sources(request.message, crawled_docs)

            # Step 6: Answer
            yield f"data: {json.dumps({'event': 'progress', 'message': 'Generating comprehensive citation response...'})}\n\n"
            answer_data = generate_answer(request.message, intent, ranked_docs, history_list)

            assistant_msg = Message(
                conversation_id=conv_id,
                role="assistant",
                content=answer_data["answer"],
                intent=intent,
                actionable=actionable,
                action_type=intent.replace("_search", "") if actionable else None
            )
            db.add(assistant_msg)
            db.commit()
            db.refresh(assistant_msg)

            # Step 7: Action Extraction
            actions_list = []
            if actionable:
                action_msg = f"Parsing actionable {intent.replace('_search', 's')}..."
                yield f"data: {json.dumps({'event': 'progress', 'message': action_msg})}\n\n"
                extracted_listings = extract_actions(intent, ranked_docs)
                for item in extracted_listings:
                    act = Action(
                        conversation_id=conv_id,
                        message_id=assistant_msg.id,
                        action_type=intent.replace("_search", ""),
                        action_data=item,
                        status="discovered"
                    )
                    db.add(act)
                    db.commit()
                    db.refresh(act)
                    actions_list.append({
                        "id": act.id,
                        "action_type": act.action_type,
                        "action_data": act.action_data,
                        "status": act.status
                    })

            sources_res = []
            for src in answer_data.get("sources", []):
                sources_res.append({
                    "url": src["url"],
                    "title": src.get("title", ""),
                    "domain": urllib.parse.urlparse(src["url"]).netloc,
                    "relevance": src.get("relevance", 70)
                })

            final_payload = {
                "conversation_id": conv_id,
                "intent": intent,
                "actionable": actionable,
                "answer": answer_data["answer"],
                "sources": sources_res,
                "actions": actions_list
            }
            yield f"data: {json.dumps({'event': 'complete', 'data': final_payload})}\n\n"
        except Exception as e:
            logger.error(f"Error in stream: {e}", exc_info=True)
            yield f"data: {json.dumps({'event': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/api/action/generate-doc", response_model=DocResponse)
def generate_doc_endpoint(request: DocRequest, db: Session = Depends(get_db)):
    """Generates a cover letter or resume tailored to a job action item."""
    action = db.query(Action).filter(Action.id == request.action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="Action item not found")

    if action.action_type != "job":
        raise HTTPException(status_code=400, detail="Document generation only supported for job listings")

    # Generate document content
    doc_content = generate_document(request.doc_type, action.action_data, request.user_details)
    
    # Save/update document info in action data if necessary
    action.status = "document_generated"
    db.commit()

    return DocResponse(
        doc_content=doc_content,
        file_url=None  # Standard fallback where we present text directly
    )

@app.post("/api/crawl")
async def crawl_endpoint(request: dict):
    """Crawl arbitrary URL."""
    url = request.get("url")
    if not url:
        raise HTTPException(status_code=400, detail="Missing URL")
    data = await crawl_url(url)
    return {
        "title": data["title"],
        "content": data["body_text"][:3000] # truncate for size
    }

@app.get("/api/history", response_model=List[ConversationSummary])
def get_conversations_endpoint(db: Session = Depends(get_db)):
    """Returns a list of all conversations."""
    conversations = db.query(Conversation).order_by(Conversation.updated_at.desc()).all()
    return conversations

@app.get("/api/history/{conversation_id}", response_model=ConversationDetail)
def get_conversation_endpoint(conversation_id: str, db: Session = Depends(get_db)):
    """Returns details of a conversation including all messages and their action listings."""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at.asc()).all()
    
    message_responses = []
    for msg in messages:
        # Get actions associated with the assistant message
        actions = db.query(Action).filter(Action.message_id == msg.id).all()
        act_res = [
            ActionResponse(
                id=act.id,
                action_type=act.action_type,
                action_data=act.action_data,
                status=act.status
            ) for act in actions
        ]
        
        message_responses.append(MessageResponse(
            id=msg.id,
            role=msg.role,
            content=msg.content,
            intent=msg.intent,
            entities=msg.entities,
            actionable=msg.actionable,
            action_type=msg.action_type,
            created_at=msg.created_at,
            actions=act_res
        ))

    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        messages=message_responses
    )

@app.get("/api/jobs")
def get_jobs_endpoint(db: Session = Depends(get_db)):
    """Get all extracted/discovered jobs across all threads."""
    jobs = db.query(Action).filter(Action.action_type == "job").order_by(Action.created_at.desc()).all()
    return [
        {
            "id": job.id,
            "job_title": job.action_data.get("job_title"),
            "company": job.action_data.get("company"),
            "location": job.action_data.get("location"),
            "salary": job.action_data.get("salary"),
            "skills": job.action_data.get("skills", []),
            "job_url": job.action_data.get("job_url"),
            "posted_date": job.action_data.get("posted_date"),
            "status": job.status,
            "conversation_id": job.conversation_id
        } for job in jobs
    ]
