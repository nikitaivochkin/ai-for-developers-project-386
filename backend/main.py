from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import migrate
from generated.apis.default_api import router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    migrate()
    yield


app = FastAPI(title="Календарь звонков", lifespan=lifespan)
app.include_router(router)
