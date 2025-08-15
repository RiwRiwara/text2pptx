"""
API routes for AI generation
"""
import json
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List

from ..database import get_db, Project, Presentation, Resource
from ..config import get_settings
from .auth import get_current_user
from ...ai import ContentEngine
from ...generator import JSONSlideGeneratorV2

router = APIRouter()
settings = get_settings()

class GenerationRequest(BaseModel):
    """Request model for AI generation"""
    project_id: str
    prompt: str
    audience: str = "general"
    style: str = "professional"
    slide_count: int = 5
    use_rag: bool = True

class GenerationResponse(BaseModel):
    """Response model for AI generation"""
    presentation_id: str
    status: str
    message: str

@router.post("/generate", response_model=GenerationResponse)
async def generate_presentation(
    request: GenerationRequest,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate presentation using AI"""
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
    
    # Create presentation record
    presentation = Presentation(
        project_id=uuid.UUID(request.project_id),
        title=f"Generated from: {request.prompt[:50]}...",
        json_data={},  # Will be filled by background task
        generation_params={
            "prompt": request.prompt,
            "audience": request.audience,
            "style": request.style,
            "slide_count": request.slide_count,
            "use_rag": request.use_rag
        }
    )
    
    db.add(presentation)
    await db.commit()
    await db.refresh(presentation)
    
    # Start background generation
    background_tasks.add_task(
        generate_presentation_background,
        str(presentation.id),
        request,
        str(project.id)
    )
    
    return GenerationResponse(
        presentation_id=str(presentation.id),
        status="processing",
        message="Presentation generation started"
    )

async def generate_presentation_background(
    presentation_id: str,
    request: GenerationRequest,
    project_id: str
):
    """Background task for presentation generation"""
    async with AsyncSession(bind=db.bind) as db:
        try:
            # Check if Azure API keys are configured
            from ..config import get_settings
            settings = get_settings()
            
            if not settings.azure_openai_endpoint or not settings.azure_openai_api_key:
                # Update presentation with configuration error
                result = await db.execute(
                    select(Presentation).where(Presentation.id == uuid.UUID(presentation_id))
                )
                presentation = result.scalar_one_or_none()
                
                if presentation:
                    presentation.json_data = {
                        "error": "Azure OpenAI API keys not configured. Please set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in your .env file."
                    }
                    await db.commit()
                return
            
            # Initialize AI engine
            content_engine = ContentEngine()
            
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
            
            # Generate presentation JSON
            presentation_data = await content_engine.generate_full_presentation(
                topic=request.prompt,
                audience=request.audience,
                style=request.style,
                slide_count=request.slide_count,
                use_rag=request.use_rag,
                context_documents=resources_context
            )
            
            # Update presentation record
            result = await db.execute(
                select(Presentation).where(Presentation.id == uuid.UUID(presentation_id))
            )
            presentation = result.scalar_one_or_none()
            
            if presentation:
                presentation.json_data = presentation_data
                presentation.title = presentation_data.get("metadata", {}).get("title", "Generated Presentation")
                
                # Generate PPTX file
                output_dir = Path(settings.output_dir) / project_id
                output_dir.mkdir(parents=True, exist_ok=True)
                
                json_path = output_dir / f"{presentation_id}.json"
                pptx_path = output_dir / f"{presentation_id}.pptx"
                
                # Save JSON
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(presentation_data, f, indent=2, ensure_ascii=False)
                
                # Generate PPTX
                generator = JSONSlideGeneratorV2()
                result_path = generator.generate_from_json(str(json_path), str(pptx_path))
                
                presentation.pptx_path = str(result_path)
                await db.commit()
                
        except Exception as e:
            # Update presentation with error
            result = await db.execute(
                select(Presentation).where(Presentation.id == uuid.UUID(presentation_id))
            )
            presentation = result.scalar_one_or_none()
            
            if presentation:
                presentation.json_data = {"error": str(e)}
                await db.commit()

@router.get("/status/{presentation_id}")
async def get_generation_status(
    presentation_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get generation status"""
    result = await db.execute(
        select(Presentation).where(Presentation.id == uuid.UUID(presentation_id))
    )
    presentation = result.scalar_one_or_none()
    
    if not presentation:
        raise HTTPException(status_code=404, detail="Presentation not found")
    
    # Verify ownership through project
    project_result = await db.execute(
        select(Project).where(
            Project.id == presentation.project_id,
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = project_result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Determine status
    if "error" in presentation.json_data:
        status = "error"
        message = presentation.json_data["error"]
    elif presentation.pptx_path:
        status = "completed"
        message = "Presentation generated successfully"
    elif presentation.json_data:
        status = "generating_pptx"
        message = "Generating PowerPoint file..."
    else:
        status = "processing"
        message = "Generating content..."
    
    return {
        "presentation_id": presentation_id,
        "status": status,
        "message": message,
        "title": presentation.title,
        "created_at": presentation.created_at.isoformat()
    }

@router.get("/download/{presentation_id}")
async def download_presentation(
    presentation_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Download generated presentation"""
    result = await db.execute(
        select(Presentation).where(Presentation.id == uuid.UUID(presentation_id))
    )
    presentation = result.scalar_one_or_none()
    
    if not presentation:
        raise HTTPException(status_code=404, detail="Presentation not found")
    
    # Verify ownership through project
    project_result = await db.execute(
        select(Project).where(
            Project.id == presentation.project_id,
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = project_result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not presentation.pptx_path or not Path(presentation.pptx_path).exists():
        raise HTTPException(status_code=404, detail="Presentation file not found")
    
    return FileResponse(
        path=presentation.pptx_path,
        filename=f"{presentation.title}.pptx",
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )
