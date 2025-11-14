"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# CSV File Schemas
class CSVFileResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    columns: Optional[List[Dict[str, Any]]] = None
    row_count: Optional[int] = None
    preview_data: Optional[List[Dict[str, Any]]] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Chat Schemas
class ChatCreate(BaseModel):
    csv_file_id: int
    title: Optional[str] = None


class ChatResponse(BaseModel):
    id: int
    csv_file_id: int
    title: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    content: str


class VisualizationData(BaseModel):
    type: str  # 'static' or 'interactive'
    path: str
    format: str  # 'png', 'svg', 'html'


class ExecutionResult(BaseModel):
    success: bool
    output: Optional[Any] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    code: Optional[str] = None
    execution_result: Optional[Dict[str, Any]] = None
    visualizations: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Analysis Request
class AnalysisRequest(BaseModel):
    chat_id: int
    message: str
    csv_file_ids: Optional[List[int]] = None  # For multi-file analysis


# Analysis Response
class AnalysisResponse(BaseModel):
    message: MessageResponse
    analysis: str
    visualizations: List[VisualizationData] = []
