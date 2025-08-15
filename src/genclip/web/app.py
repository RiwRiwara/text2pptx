"""
FastAPI web application for GenClip
"""
import os
import uvicorn
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from .routes import auth, projects, api, uploads, content
from .database import init_db
from .config import get_settings

# Initialize settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="GenClip Web",
    description="AI-Powered Presentation Generator",
    version="2.0.0",
    docs_url="/api/docs" if settings.debug else None,
    redoc_url="/api/redoc" if settings.debug else None
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else ["http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    max_age=86400  # 24 hours
)

# Mount static files
app.mount("/static", StaticFiles(directory="src/genclip/web/static"), name="static")

# Templates
templates = Jinja2Templates(directory="src/genclip/web/templates")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(projects.router, prefix="/projects", tags=["Projects"])
app.include_router(uploads.router, prefix="/uploads", tags=["Uploads"])
app.include_router(content.router, prefix="/content", tags=["Content"])
app.include_router(api.router, prefix="/api", tags=["API"])

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()

@app.get("/")
async def home(request: Request):
    """Home page"""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "GenClip - AI Presentation Generator"}
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "2.0.0"}

def main():
    """Main entry point for web server"""
    uvicorn.run(
        "genclip.web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )

if __name__ == "__main__":
    main()
