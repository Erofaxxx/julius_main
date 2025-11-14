"""
Chat and analysis API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.database import get_db, User, Chat, CSVFile, Message
from app.models.schemas import (
    ChatCreate, ChatResponse, MessageResponse,
    AnalysisRequest, AnalysisResponse
)
from app.core.security import get_current_active_user
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/api/chats", tags=["Chats"])
analysis_service = AnalysisService()


@router.post("/", response_model=ChatResponse)
async def create_chat(
    chat_data: ChatCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new chat session"""
    # Verify CSV file belongs to user
    csv_file = db.query(CSVFile).filter(
        CSVFile.id == chat_data.csv_file_id,
        CSVFile.user_id == current_user.id
    ).first()

    if not csv_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CSV file not found"
        )

    # Create chat
    chat = Chat(
        user_id=current_user.id,
        csv_file_id=chat_data.csv_file_id,
        title=chat_data.title or f"Analysis of {csv_file.original_filename}"
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return chat


@router.get("/", response_model=List[ChatResponse])
async def get_user_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all chats for the current user"""
    chats = db.query(Chat).filter(
        Chat.user_id == current_user.id
    ).order_by(Chat.updated_at.desc()).all()

    return chats


@router.get("/{chat_id}", response_model=ChatResponse)
async def get_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific chat"""
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    return chat


@router.get("/{chat_id}/messages", response_model=List[MessageResponse])
async def get_chat_messages(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all messages for a chat"""
    # Verify chat belongs to user
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    messages = await analysis_service.get_chat_messages(chat_id, db)

    return messages


@router.post("/analyze")
async def analyze(
    request: AnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Analyze CSV data based on user query"""
    # Verify chat belongs to user
    chat = db.query(Chat).filter(
        Chat.id == request.chat_id,
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    try:
        # Process analysis
        result = await analysis_service.process_analysis_request(
            chat_id=request.chat_id,
            user_message=request.message,
            db=db,
            csv_file_ids=request.csv_file_ids
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis error: {str(e)}"
        )


@router.delete("/{chat_id}")
async def delete_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a chat"""
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    db.delete(chat)
    db.commit()

    return {"message": "Chat deleted successfully"}


@router.patch("/{chat_id}/title")
async def update_chat_title(
    chat_id: int,
    title: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update chat title"""
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    chat.title = title
    db.commit()
    db.refresh(chat)

    return chat
