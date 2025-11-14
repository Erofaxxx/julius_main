"""
Visualizations API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os

from app.models.database import get_db, User
from app.core.security import get_current_active_user
from app.core.config import settings

router = APIRouter(prefix="/api/visualizations", tags=["Visualizations"])


@router.get("/{filename}")
async def get_visualization(
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a visualization file"""
    file_path = os.path.join(settings.OUTPUT_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Visualization not found"
        )

    # Determine media type based on extension
    extension = os.path.splitext(filename)[1].lower()
    media_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.svg': 'image/svg+xml',
        '.html': 'text/html'
    }

    media_type = media_types.get(extension, 'application/octet-stream')

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=filename
    )
