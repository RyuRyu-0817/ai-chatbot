from fastapi import FastAPI
from contextlib import asynccontextmanager
from .db.base import init_db
import uvicorn
# APIエンドポイント
from .api import users, token, chats, messages


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(token.router, prefix="/token", tags=["token"])
# app.include_router(chats.router, prefix="/chats", tags=["chats"])
# app.include_router(messages.router, prefix="/messages", tags=["messages"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)