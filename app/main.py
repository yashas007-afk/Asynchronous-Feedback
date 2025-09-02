from fastapi import FastAPI
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine
from . import models
from .database import engine
from .exceptions import register_exception_handlers
from .routers import health as health_router, feedback as feedback_router

app = FastAPI(title="Feedback Service")
register_exception_handlers(app)

# Register routers
app.include_router(health_router.router)
app.include_router(feedback_router.router)

@app.on_event("startup")
async def on_startup() -> None:
    try:
        
        async with engine.begin() as conn:
            await conn.run_sync(models.Base.metadata.create_all)
    except OperationalError:
        
        pass
