"""
Pydantic models for web application
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class UserCreate(BaseModel):
    """User creation model"""
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """User login model"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response model"""
    id: uuid.UUID
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectCreate(BaseModel):
    """Project creation model"""
    name: str
    description: Optional[str] = ""
    prompt: Optional[str] = ""


class ProjectUpdate(BaseModel):
    """Project update model"""
    name: Optional[str] = None
    description: Optional[str] = None
    prompt: Optional[str] = None
    status: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None


class ProjectResponse(BaseModel):
    """Project response model"""
    id: uuid.UUID
    name: str
    description: Optional[str]
    prompt: Optional[str]
    status: str
    settings: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ResourceResponse(BaseModel):
    """Resource response model"""
    id: uuid.UUID
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    processed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class PresentationResponse(BaseModel):
    """Presentation response model"""
    id: uuid.UUID
    title: str
    pptx_path: Optional[str]
    generation_params: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True
