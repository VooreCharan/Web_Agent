import datetime
import uuid
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Integer, Float, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .database import Base

# Helper function to generate UUID as string (for SQLite compatibility)
def generate_uuid():
    return str(uuid.uuid4())

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    searches = relationship("Search", back_populates="conversation", cascade="all, delete-orphan")
    actions = relationship("Action", back_populates="conversation", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(50), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    intent = Column(String(100), nullable=True)  # 'job_search', 'product_search', 'general_information', etc.
    entities = Column(JSON, nullable=True)  # Extracted query entities (location, role, etc.)
    actionable = Column(Boolean, default=False)
    action_type = Column(String(100), nullable=True)  # 'job', 'product', 'event', 'service'
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")
    actions = relationship("Action", back_populates="message", cascade="all, delete-orphan")

class Search(Base):
    __tablename__ = "searches"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="SET NULL"), nullable=True)
    query = Column(String(500), nullable=False)
    results = Column(JSON, nullable=False)  # List of discovered urls and ranks
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    conversation = relationship("Conversation", back_populates="searches")

class CrawledSource(Base):
    __tablename__ = "crawled_sources"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    url = Column(Text, unique=True, nullable=False)
    domain = Column(String(255), nullable=False)
    title = Column(Text, nullable=True)
    page_content = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    keywords = Column(JSON, nullable=True)  # List of string keywords
    search_rank = Column(Integer, nullable=True)
    semantic_score = Column(Float, nullable=True)
    freshness_score = Column(Float, nullable=True)
    authority_score = Column(Float, nullable=True)
    total_score = Column(Float, nullable=True)
    crawl_time = Column(DateTime, default=datetime.datetime.utcnow)
    publication_date = Column(DateTime, nullable=True)

class Action(Base):
    __tablename__ = "actions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    message_id = Column(String(36), ForeignKey("messages.id", ondelete="CASCADE"), nullable=True)
    action_type = Column(String(100), nullable=False)  # 'job', 'product', 'event', 'service'
    action_data = Column(JSON, nullable=False)  # Parsed listing details
    status = Column(String(50), default="discovered")  # 'discovered', 'saved', 'applied', etc.
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    conversation = relationship("Conversation", back_populates="actions")
    message = relationship("Message", back_populates="actions")
