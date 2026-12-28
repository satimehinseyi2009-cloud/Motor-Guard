
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from pathlib import Path

from python.api.auth import get_current_user
from python.api.cloudinary_storage import upload_file

router = APIRouter(prefix="/files", tags=["File Storage"])

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".csv",
    ".json",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg",
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_user_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 10 MB limit."
        )

    try:
        from io import BytesIO

        result = upload_file(
            BytesIO(content),
            folder=f"motorguard/{current_user['uid']}/documents"
        )

        return {
            "message": "Document uploaded successfully",
            "filename": file.filename,
            "storage": result
        }

    except Exception as error:
        print(f"Cloudinary upload error: {error}")
        raise HTTPException(
            status_code=500,
            detail="Document upload failed."
        )
