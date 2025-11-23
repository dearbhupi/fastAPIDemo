from fastapi import FastAPI, HTTPException
from src import schemas
from src.db import Post, create_db, get_async_session
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from contextlib import contextmanager, asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()
    yield



app = FastAPI()

text_posts ={1: {"title": "New Post", "Content": "First Post of the day"},
             2: {"title": "Second Post", "Content": "Second Post of the day"},
             3: {"title": "learn Python", "Content": "Learn Python"},
             4: {"title": "learn SQL", "Content": "SQL is awesome"},
             5: {"title": "learn C#", "Content": "C# is fun"},
             6: {"title": "learn FastAPI", "Content": "FastAPI is fast"},
             7: {"title": "learn SQLALCHEMY", "Content": "SQLALCHEMY is a middle man called ORM"},
             8: {"title": "Learn DSA", "Content": "Most important thing to do"},}
#
# @app.get("/posts")
# def get_posts():
#     return text_posts



#query PARAMETER

@app.get("/posts")
def get_query_posts(limit: int = None):
    if limit:
        return list(text_posts.values())[:limit]
    return text_posts

@app.get("/posts/{id}")
def get_post(id: int):
    if id not in text_posts:
        raise HTTPException(status_code=404, detail="Post not found")
    return text_posts.get(id)

@app.post("/posts")
def create_post(post: schemas.PostCreate):
    new_post={"title": post.title, "content": post.content}
    text_posts[max(text_posts.keys()) +1] = new_post
    return new_post
