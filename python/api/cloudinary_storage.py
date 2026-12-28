
import os
from pathlib import Path

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)


def upload_file(file, folder="motorguard"):
    """Upload a file to Cloudinary."""
    if not all([
        os.getenv("CLOUDINARY_CLOUD_NAME"),
        os.getenv("CLOUDINARY_API_KEY"),
        os.getenv("CLOUDINARY_API_SECRET"),
    ]):
        raise RuntimeError("Cloudinary credentials are missing.")

    result = cloudinary.uploader.upload(
        file,
        folder=folder,
        resource_type="auto",
    )

    return {
        "public_id": result.get("public_id"),
        "url": result.get("secure_url"),
        "format": result.get("format"),
        "resource_type": result.get("resource_type"),
        "bytes": result.get("bytes"),
    }


def delete_file(public_id, resource_type="raw"):
    """Delete a stored file from Cloudinary."""
    return cloudinary.uploader.destroy(
        public_id,
        resource_type=resource_type,
        invalidate=True,
    )
