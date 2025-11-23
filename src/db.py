# db.py
from collections.abc import AsyncGenerator
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

# ──────────────────────────────────────────────────────────────
# Database URL (you can change to PostgreSQL later if you want)
# ──────────────────────────────────────────────────────────────
DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Engine & SessionMaker
engine = create_async_engine(DATABASE_URL, echo=False)
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ──────────────────────────────────────────────────────────────
# Base class for models
# ──────────────────────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ──────────────────────────────────────────────────────────────
# Your model
# ──────────────────────────────────────────────────────────────
class Post(Base):
    __tablename__ = "posts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    caption = Column(Text, nullable=False)
    url = Column(Text, nullable=False)
    file_type = Column(Text, nullable=False)
    file_name = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


# ──────────────────────────────────────────────────────────────
# Create tables (call this once on startup)
# ──────────────────────────────────────────────────────────────
async def create_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ──────────────────────────────────────────────────────────────
# Correct dependency – this is what you MUST use in your routes
# ──────────────────────────────────────────────────────────────
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:   # ← THIS IS THE FIX
        yield session