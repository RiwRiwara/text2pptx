"""
Content generation and editing routes
"""
import json
import uuid
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from pydantic import BaseModel

from ..database import get_db, SlideContent, Project, Resource
from .auth import get_current_user

templates = Jinja2Templates(directory="src/genclip/web/templates")

from ..config import get_settings

router = APIRouter()
settings = get_settings()

class ContentGenerationRequest(BaseModel):
    """Request model for content generation"""
    project_id: str
    prompt: str
    slide_count: int = 5
    use_rag: bool = True

class SlideContentUpdate(BaseModel):
    """Request model for updating slide content"""
    slide_id: int
    title: str
    content: str
    bullet_points: List[str] = []

class ContentApprovalRequest(BaseModel):
    """Request model for approving content"""
    content_id: str

@router.post("/generate-content")
async def generate_slide_content(
    request: ContentGenerationRequest,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate slide content structure using RAG"""
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == uuid.UUID(request.project_id),
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Create slide content record
    slide_content = SlideContent(
        project_id=uuid.UUID(request.project_id),
        title=f"Content for: {request.prompt[:50]}...",
        content_data={},  # Will be filled by background task
        status="generating",
        generation_prompt=request.prompt
    )
    
    db.add(slide_content)
    await db.commit()
    await db.refresh(slide_content)
    
    # Start background content generation
    background_tasks.add_task(
        generate_content_background,
        str(slide_content.id),
        request,
        str(project.id)
    )
    
    return JSONResponse({
        "content_id": str(slide_content.id),
        "status": "generating",
        "message": "Content generation started"
    })

async def generate_content_background(
    content_id: str,
    request: ContentGenerationRequest,
    project_id: str
):
    """Background task for content generation"""
    async with AsyncSession(bind=db.bind) as db:
        try:
            # Check if Azure API keys are configured
            if not settings.azure_openai_endpoint or not settings.azure_openai_api_key:
                # Update content with configuration error
                result = await db.execute(
                    select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
                )
                content = result.scalar_one_or_none()
                
                if content:
                    content.content_data = {
                        "error": "Azure OpenAI API keys not configured. Please set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in your .env file."
                    }
                    content.status = "error"
                    await db.commit()
                return
            
            # Get project resources for RAG context
            resources_context = []
            if request.use_rag:
                resources_result = await db.execute(
                    select(Resource).where(Resource.project_id == uuid.UUID(project_id))
                )
                resources = resources_result.scalars().all()
                
                # Process resources for RAG (simplified)
                for resource in resources:
                    if resource.file_type in ['txt', 'md', 'pdf']:
                        # In a real implementation, you'd extract text content
                        resources_context.append({
                            "filename": resource.original_filename,
                            "content": f"Resource: {resource.original_filename}"
                        })
            
            # Generate slide content structure
            slide_structure = await generate_slide_structure(
                prompt=request.prompt,
                slide_count=request.slide_count,
                resources=resources_context
            )
            
            # Update slide content record
            result = await db.execute(
                select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
            )
            content = result.scalar_one_or_none()
            
            if content:
                content.content_data = slide_structure
                content.status = "draft"
                content.title = slide_structure.get("title", "Generated Content")
                await db.commit()
                
        except Exception as e:
            # Update content with error
            result = await db.execute(
                select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
            )
            content = result.scalar_one_or_none()
            
            if content:
                content.content_data = {"error": str(e)}
                content.status = "error"
                await db.commit()

async def generate_slide_structure(prompt: str, slide_count: int, resources: List[Dict]) -> Dict[str, Any]:
    """Generate slide content structure using existing AI engine"""
    try:
        # Use the existing ContentEngine from the core system
        from ...ai import ContentEngine
        
        content_engine = ContentEngine()
        
        # Generate presentation using the existing system
        presentation_data = await content_engine.generate_full_presentation(
            topic=prompt,
            audience="general",
            style="professional",
            slide_count=slide_count,
            use_rag=len(resources) > 0,
            context_documents=resources
        )
        
        # Convert to editable structure
        slides = []
        if "slides" in presentation_data:
            for i, slide in enumerate(presentation_data["slides"]):
                slides.append({
                    "id": i + 1,
                    "title": slide.get("title", f"Slide {i + 1}"),
                    "content": slide.get("content", ""),
                    "bullet_points": slide.get("bullet_points", []),
                    "notes": slide.get("notes", ""),
                    "layout": slide.get("layout", "title_and_content")
                })
        
        return {
            "title": presentation_data.get("metadata", {}).get("title", f"Presentation: {prompt}"),
            "slides": slides,
            "resources_used": [r["filename"] for r in resources],
            "generation_params": {
                "prompt": prompt,
                "slide_count": slide_count,
                "use_rag": len(resources) > 0
            }
        }
        
    except Exception as e:
        # Fallback to mock structure if AI engine fails
        return {
            "title": f"Presentation: {prompt}",
            "slides": [
                {
                    "id": i,
                    "title": f"Slide {i}: Topic {i}",
                    "content": f"Content for slide {i} based on: {prompt}",
                    "bullet_points": [
                        f"Key point {j} for slide {i}" for j in range(1, 4)
                    ],
                    "notes": f"Speaker notes for slide {i}",
                    "layout": "title_and_content"
                }
                for i in range(1, slide_count + 1)
            ],
            "resources_used": [r["filename"] for r in resources],
            "generation_params": {
                "prompt": prompt,
                "slide_count": slide_count,
                "use_rag": len(resources) > 0
            },
            "fallback_used": True,
            "error": str(e)
        }

@router.get("/content/{content_id}")
async def get_slide_content(
    content_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get slide content for editing"""
    result = await db.execute(
        select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
    )
    content = result.scalar_one_or_none()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Verify ownership through project
    project_result = await db.execute(
        select(Project).where(
            Project.id == content.project_id,
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = project_result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return {
        "content_id": str(content.id),
        "title": content.title,
        "status": content.status,
        "content_data": content.content_data,
        "generation_prompt": content.generation_prompt,
        "created_at": content.created_at.isoformat(),
        "updated_at": content.updated_at.isoformat()
    }

@router.put("/content/{content_id}")
async def update_slide_content(
    content_id: str,
    updates: Dict[str, Any],
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update slide content"""
    result = await db.execute(
        select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
    )
    content = result.scalar_one_or_none()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Verify ownership through project
    project_result = await db.execute(
        select(Project).where(
            Project.id == content.project_id,
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = project_result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Update content data
    content.content_data = updates.get("content_data", content.content_data)
    content.title = updates.get("title", content.title)
    content.status = "draft"  # Reset to draft when edited
    
    await db.commit()
    
    return JSONResponse({
        "message": "Content updated successfully",
        "content_id": content_id
    })

@router.post("/content/{content_id}/approve")
async def approve_content(
    content_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Approve content for slide generation"""
    result = await db.execute(
        select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
    )
    content = result.scalar_one_or_none()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Verify ownership through project
    project_result = await db.execute(
        select(Project).where(
            Project.id == content.project_id,
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = project_result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    content.status = "approved"
    await db.commit()
    
    return JSONResponse({
        "message": "Content approved for slide generation",
        "content_id": content_id
    })

@router.get("/project/{project_id}/contents")
async def list_project_contents(
    project_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all slide contents for a project"""
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == uuid.UUID(project_id),
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get slide contents
    contents_result = await db.execute(
        select(SlideContent).where(SlideContent.project_id == uuid.UUID(project_id))
        .order_by(desc(SlideContent.updated_at))
    )
    contents = contents_result.scalars().all()
    
    return [
        {
            "content_id": str(content.id),
            "title": content.title,
            "status": content.status,
            "generation_prompt": content.generation_prompt,
            "slide_count": len(content.content_data.get("slides", [])) if content.content_data else 0,
            "created_at": content.created_at.isoformat(),
            "updated_at": content.updated_at.isoformat()
        }
        for content in contents
    ]

@router.get("/content/{content_id}/edit", response_class=HTMLResponse)
async def edit_slide_content_page(
    request: Request,
    content_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Render the slide content editing page"""
    result = await db.execute(
        select(SlideContent).where(SlideContent.id == uuid.UUID(content_id))
    )
    content = result.scalar_one_or_none()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Verify user owns the project
    project_result = await db.execute(
        select(Project).where(Project.id == content.project_id)
    )
    project = project_result.scalar_one_or_none()
    
    if not project or project.user_id != uuid.UUID(user_id):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return templates.TemplateResponse("content/edit.html", {
        "request": request,
        "content": content,
        "user_id": user_id
    })
