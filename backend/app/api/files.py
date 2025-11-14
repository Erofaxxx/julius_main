"""
File management API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
import os

from app.models.database import get_db, User, CSVFile
from app.models.schemas import CSVFileResponse
from app.core.security import get_current_active_user
from app.services.csv_service import CSVService
from app.core.config import settings

router = APIRouter(prefix="/api/files", tags=["Files"])
csv_service = CSVService()


@router.post("/upload", response_model=CSVFileResponse)
async def upload_csv_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Upload a CSV file"""
    # Validate file extension
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in [f'.{ext}' for ext in settings.allowed_extensions_list]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.allowed_extensions_list)}"
        )

    # Read file content
    file_content = await file.read()

    # Check file size
    if len(file_content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
        )

    # Process file
    try:
        file_metadata = await csv_service.process_csv_file(
            file_content=file_content,
            original_filename=file.filename,
            user_id=current_user.id
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing file: {str(e)}"
        )

    # Save to database
    csv_file = CSVFile(
        user_id=current_user.id,
        filename=file_metadata['filename'],
        original_filename=file_metadata['original_filename'],
        file_path=file_metadata['file_path'],
        file_size=file_metadata['file_size'],
        columns=file_metadata.get('columns'),
        row_count=file_metadata.get('row_count'),
        preview_data=file_metadata.get('preview_data')
    )

    db.add(csv_file)
    db.commit()
    db.refresh(csv_file)

    return csv_file


@router.get("/", response_model=List[CSVFileResponse])
async def get_user_files(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all files for the current user"""
    files = db.query(CSVFile).filter(
        CSVFile.user_id == current_user.id
    ).order_by(CSVFile.created_at.desc()).all()

    return files


@router.get("/{file_id}", response_model=CSVFileResponse)
async def get_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific file"""
    csv_file = db.query(CSVFile).filter(
        CSVFile.id == file_id,
        CSVFile.user_id == current_user.id
    ).first()

    if not csv_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    return csv_file


@router.delete("/{file_id}")
async def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a file"""
    csv_file = db.query(CSVFile).filter(
        CSVFile.id == file_id,
        CSVFile.user_id == current_user.id
    ).first()

    if not csv_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Delete physical file
    csv_service.delete_csv_file(csv_file.file_path)

    # Delete from database
    db.delete(csv_file)
    db.commit()

    return {"message": "File deleted successfully"}
