"""
Project management routes
"""
from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional
import uuid

from ..database import get_db, Project, Resource, Presentation, SlideContent
from .auth import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="src/genclip/web/templates")

@router.get("/")
async def projects_list(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List user projects"""
    result = await db.execute(
        select(Project)
        .where(Project.user_id == uuid.UUID(user_id))
        .order_by(desc(Project.updated_at))
    )
    projects = result.scalars().all()
    
    return templates.TemplateResponse(
        "projects/list.html",
        {"request": request, "projects": projects}
    )

@router.get("/new")
async def new_project_page(request: Request, user_id: str = Depends(get_current_user)):
    """New project page"""
    return templates.TemplateResponse("projects/new.html", {"request": request})

@router.post("/new")
async def create_project(
    request: Request,
    name: str = Form(...),
    description: str = Form(""),
    prompt: str = Form(""),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create new project"""
    project = Project(
        user_id=uuid.UUID(user_id),
        name=name,
        description=description,
        prompt=prompt,
        status="draft"
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    
    return RedirectResponse(url=f"/projects/{project.id}", status_code=302)

@router.get("/{project_id}")
async def project_detail(
    request: Request,
    project_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Project detail page"""
    # Get project
    result = await db.execute(
        select(Project).where(
            Project.id == uuid.UUID(project_id),
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get resources
    resources_result = await db.execute(
        select(Resource).where(Resource.project_id == project.id)
        .order_by(desc(Resource.created_at))
    )
    resources = resources_result.scalars().all()
    
    # Get presentations
    presentations_result = await db.execute(
        select(Presentation).where(Presentation.project_id == project.id)
        .order_by(desc(Presentation.created_at))
    )
    presentations = presentations_result.scalars().all()
    
    # Get slide contents
    slide_contents_result = await db.execute(
        select(SlideContent).where(SlideContent.project_id == project.id)
        .order_by(desc(SlideContent.created_at))
    )
    slide_contents = slide_contents_result.scalars().all()
    
    return templates.TemplateResponse(
        "projects/detail.html",
        {
            "request": request,
            "project": project,
            "resources": resources,
            "presentations": presentations,
            "slide_contents": slide_contents
        }
    )

@router.post("/{project_id}/update")
async def update_project(
    request: Request,
    project_id: str,
    name: str = Form(...),
    description: str = Form(""),
    prompt: str = Form(""),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update project"""
    result = await db.execute(
        select(Project).where(
            Project.id == uuid.UUID(project_id),
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project.name = name
    project.description = description
    project.prompt = prompt
    
    await db.commit()
    
    return RedirectResponse(url=f"/projects/{project_id}", status_code=302)

@router.post("/{project_id}/delete")
async def delete_project(
    project_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete project"""
    result = await db.execute(
        select(Project).where(
            Project.id == uuid.UUID(project_id),
            Project.user_id == uuid.UUID(user_id)
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    await db.delete(project)
    await db.commit()
    
    return RedirectResponse(url="/projects", status_code=302)
