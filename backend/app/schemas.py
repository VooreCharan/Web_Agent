from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

# --- Chat Schema ---
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class SourceResponse(BaseModel):
    url: str
    title: Optional[str] = None
    domain: str
    relevance: int  # 0 to 100 score

class ActionResponse(BaseModel):
    id: str
    action_type: str  # 'job', 'product', 'event', 'service'
    action_data: Dict[str, Any]
    status: str

class ChatResponse(BaseModel):
    conversation_id: str
    intent: str
    actionable: bool
    answer: str
    sources: List[SourceResponse]
    actions: List[ActionResponse]

# --- Document Generation Schema ---
class DocRequest(BaseModel):
    action_id: str
    doc_type: str  # 'resume' or 'cover_letter'
    user_details: Optional[str] = None

class DocResponse(BaseModel):
    doc_content: str
    file_url: Optional[str] = None

# --- History Schema ---
class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    intent: Optional[str] = None
    entities: Optional[Dict[str, Any]] = None
    actionable: bool
    action_type: Optional[str] = None
    created_at: datetime
    actions: List[ActionResponse] = []

    class Config:
        from_attributes = True

class ConversationSummary(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ConversationDetail(BaseModel):
    id: str
    title: str
    messages: List[MessageResponse]
