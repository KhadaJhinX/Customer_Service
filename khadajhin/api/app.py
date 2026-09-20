from contextlib import asynccontextmanager

from fastapi import FastAPI

from khadajhin.api.chat_router import chat_router
from khadajhin.utils.database import close_engine, init_db_engine
from khadajhin.utils.http_client import close_http_client, init_http_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_http_client()
    init_db_engine()
    yield
    await close_engine()
    await close_http_client()


app = FastAPI(lifespan=lifespan)
# FastAPI对象
# app = FastAPI()
app.include_router(chat_router)
