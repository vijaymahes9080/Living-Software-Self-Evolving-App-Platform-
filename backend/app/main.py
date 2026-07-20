from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from backend.app.core.config import settings
from backend.app.api.v1 import telemetry
from backend.app.api.v1 import explorer
from backend.app.api.v1 import agent
from backend.app.api.v1 import suggestions

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Engine API for self-evolving applications running on open-source stack.",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS Middleware configurations
origins = [
    "http://localhost:3000",  # Next.js Default
    "http://localhost:5173",  # Vite Default
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(
    telemetry.router,
    prefix=f"{settings.API_V1_STR}/telemetry",
    tags=["telemetry"]
)

app.include_router(
    explorer.router,
    prefix=f"{settings.API_V1_STR}/explorer",
    tags=["explorer"]
)

app.include_router(
    agent.router,
    prefix=f"{settings.API_V1_STR}/agent",
    tags=["agent"]
)

app.include_router(
    suggestions.router,
    prefix=f"{settings.API_V1_STR}/suggestions",
    tags=["suggestions"]
)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=3001, reload=True)
