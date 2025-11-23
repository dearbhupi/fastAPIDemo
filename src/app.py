# src/app.py
from fastapi import FastAPI, File, UploadFile, Form, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
import uuid

from src.db import Post, create_db, get_async_session  # renamed function


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()   # create tables on startup
    yield


app = FastAPI(
    title="TechTim FastAPI Upload App",
    lifespan=lifespan
)


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),                              # optional caption
    session: AsyncSession = Depends(get_async_session)
):
    # Simple fake URL (you can replace with real file storage later)
    fake_url = f"https://fakeimg.com/600x400?text={file.filename}&id={uuid.uuid4()}"

    filename = file.filename or "unknown"
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    file_type = "photo" if ext in {"jpg", "jpeg", "png", "pdf", "gif", "webp"} else "video"

    # THIS WAS THE MAIN BUG → caption or None → None violates NOT NULL
    post = Post(
        caption=caption.strip() or "No caption provided",   # ← never None!
        url=fake_url,
        file_type=file_type,
        file_name=filename,
    )

    session.add(post)
    await session.commit()
    await session.refresh(post)

    return {
        "id": str(post.id),
        "caption": post.caption,
        "url": post.url,
        "file_name": post.file_name,
        "file_type": post.file_type,
        "created_at": post.created_at.isoformat()
    }


@app.get("/feed")
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(
        select(Post).order_by(Post.created_at.desc())
    )
    posts = result.scalars().all()   # ← correct way with scalars()

    # Return a clean list of dicts (no weird .data hack)
    return [
        {
            "id": str(post.id),
            "caption": post.caption or "",
            "url": post.url,
            "file_name": post.file_name,
            "file_type": post.file_type,
            "created_at": post.created_at.isoformat(),
        }
        for post in posts
    ]
