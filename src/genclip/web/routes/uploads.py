"""
File upload routes
"""
import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, Request, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import get_db, Project, Resource
from ..config import get_settings
from .auth import get_current_user

router = APIRouter()
settings = get_settings()

# Ensure upload directory exists
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {
    'pdf', 'doc', 'docx', 'txt', 'md',
    'jpg', 'jpeg', 'png', 'gif', 'bmp',
    'mp4', 'avi', 'mov', 'wmv',
    'ppt', 'pptx', 'xls', 'xlsx',
    'json', 'csv'
}

def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@router.post("/{project_id}")
async def upload_file(
    request: Request,
    project_id: str,
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload file to project"""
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
    
    # Validate file
    if not file.filename:
        return JSONResponse(
            status_code=400,
            content={"error": "No file selected"}
        )
    
    if not allowed_file(file.filename):
        return JSONResponse(
            status_code=400,
            content={"error": "File type not allowed"}
        )
    
    if file.size and file.size > settings.max_file_size:
        return JSONResponse(
            status_code=400,
            content={"error": "File too large"}
        )
    
    # Generate unique filename
    file_extension = file.filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = Path(settings.upload_dir) / project_id / unique_filename
    
    # Create project directory
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save file
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Create resource record
        resource = Resource(
            project_id=uuid.UUID(project_id),
            filename=unique_filename,
            original_filename=file.filename,
            file_type=file_extension,
            file_size=len(content),
            file_path=str(file_path),
            file_metadata={
                "content_type": file.content_type,
                "upload_ip": request.client.host if request.client else None
            }
        )
        
        db.add(resource)
        await db.commit()
        await db.refresh(resource)
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "File uploaded successfully",
                "resource_id": str(resource.id),
                "filename": resource.original_filename
            }
        )
        
    except Exception as e:
        # Clean up file if database operation fails
        if file_path.exists():
            file_path.unlink()
        
        return JSONResponse(
            status_code=500,
            content={"error": f"Upload failed: {str(e)}"}
        )

@router.delete("/{project_id}/{resource_id}")
async def delete_file(
    project_id: str,
    resource_id: str,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete uploaded file"""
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
    
    # Get resource
    resource_result = await db.execute(
        select(Resource).where(
            Resource.id == uuid.UUID(resource_id),
            Resource.project_id == uuid.UUID(project_id)
        )
    )
    resource = resource_result.scalar_one_or_none()
    
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    # Delete file
    file_path = Path(resource.file_path)
    if file_path.exists():
        file_path.unlink()
    
    # Delete database record
    await db.delete(resource)
    await db.commit()
    
    return JSONResponse(
        status_code=200,
        content={"message": "File deleted successfully"}
    )
