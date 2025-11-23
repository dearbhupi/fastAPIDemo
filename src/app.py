# src/app.py
from fastapi import FastAPI, File, UploadFile, Form, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
import os
import tempfile
import shutil

from src.db import Post, create_db, get_async_session  # ← fixed name
from src.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()  # ← fixed function name
    yield


app = FastAPI(
    title="TechTim FastAPI Upload App",
    lifespan=lifespan
)


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session)
):
    temp_file_path = None

    try:
        # Fix 1: Remove comma → was creating a tuple!
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name  # ← no comma!
            shutil.copyfileobj(file.file, temp_file)

        # Fix 2: Open file in binary mode correctly
        with open(temp_file_path, "rb") as f:
            upload_result = imagekit.upload_file(
                file=f,  # ← pass file object directly
                file_name=file.filename,
                options=UploadFileRequestOptions(
                    use_unique_file_name=True,
                    tags=["backend_upload"]
                )
            )

        # Fix 3: Check upload success properly
        if upload_result.response_metadata.http_status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to upload to ImageKit")

        # Fix 4: Proper Post creation (missing parentheses and indentation)
        post = Post(
            caption=caption.strip() or "No caption",  # ← safe fallback
            url=upload_result.url,
            file_type="video" if file.content_type and file.content_type.startswith("video/") else "image",
            file_name=upload_result.name or file.filename,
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
            "created_at": post.created_at.isoformat(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
    finally:
        # Always clean up temp file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except:
                pass  # ignore cleanup errors
        # Note: file.file is already closed by FastAPI or will be garbage collected


@app.get("/feed")
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(
        select(Post).order_by(Post.created_at.desc())
    )
    posts = result.scalars().all()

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