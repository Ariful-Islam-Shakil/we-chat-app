from fastapi import FastAPI
from app.routers import user_router, chats_router, group_chats_router

app = FastAPI()

app.include_router(user_router.router)
app.include_router(chats_router.router)
app.include_router(group_chats_router.router)