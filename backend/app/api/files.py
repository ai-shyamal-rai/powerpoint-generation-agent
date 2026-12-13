import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
# AGENTIC_SDLC_WIN_RUNTIME: restore the Windows runtime environment when tests launch Python with a minimal PATH.
import os as _agentic_os
import sys as _agentic_sys

if _agentic_sys.platform.startswith("win"):
    _agentic_root = _agentic_os.environ.get("SystemRoot") or _agentic_os.environ.get("WINDIR") or r"C:\Windows"
    _agentic_os.environ.setdefault("SystemRoot", _agentic_root)
    _agentic_os.environ.setdefault("WINDIR", _agentic_root)
    _agentic_path = _agentic_os.environ.get("PATH", "")
    _agentic_extra = []
    for _agentic_candidate in (_agentic_root, _agentic_os.path.join(_agentic_root, "System32")):
        if _agentic_candidate and _agentic_candidate not in _agentic_path:
            _agentic_extra.append(_agentic_candidate)
    if _agentic_extra:
        _agentic_os.environ["PATH"] = _agentic_path + (";" if _agentic_path else "") + ";".join(_agentic_extra)

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import FileAsset, Project
from app.schemas.contracts import FileAsset as FileAssetSchema, ErrorResponse
from app.services.file_validation import (
    validate_upload,
    create_file_asset,
    update_processing_status,
)
from app.services.artifact_storage import store_file_upload

router = APIRouter(tags=["files"])

# Maximum file size (100 MB)
MAX_FILE_SIZE = 100 * 1024 * 1024


@router.post(
    "/projects/{project_id}/files",
    response_model=FileAssetSchema,
    status_code=201,
    responses={
        413: {"model": ErrorResponse, "description": "File exceeds configured size limit"},
        422: {"model": ErrorResponse, "description": "Invalid file"}
    }
)
async def upload_file(
    project_id: uuid.UUID,
    role: str = Form(..., pattern="^(template|source)$"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload one template or source file.
    
    Validates file type, size, corruption, encryption, and duplicates.
    Supported formats: .pptx (template), .pptx/.docx (source).
    """
    # Verify project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Check file size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {MAX_FILE_SIZE // (1024*1024)} MB limit"
        )
    
    # Validate the upload
    is_valid, warnings, detected_format, error_message = validate_upload(
        db=db,
        project_id=project_id,
        filename=file.filename or "",
        content=content,
        role=role
    )
    
    if not is_valid:
        raise HTTPException(status_code=422, detail=error_message)
    
    # Store the file
    file_id = uuid.uuid4()
    storage_key = store_file_upload(
        project_id=project_id,
        file_id=file_id,
        content=content,
        filename=file.filename or ""
    )
    
    # Compute SHA256
    import hashlib
    sha256 = hashlib.sha256(content).hexdigest()
    
    # If this is a template and one already exists, mark it for replacement
    if role == "template":
        existing_template = db.query(FileAsset).filter(
            FileAsset.project_id == project_id,
            FileAsset.role == "template"
        ).first()
        
        if existing_template:
            # Add warning about replacement
            if "Replacing existing template file" not in warnings:
                warnings.append("Replacing existing template file")
    
    # Create file asset record
    file_asset = create_file_asset(
        db=db,
        project_id=project_id,
        filename=file.filename or "",
        file_format=detected_format,
        role=role,
        size_bytes=len(content),
        sha256=sha256,
        storage_key=storage_key,
        warnings=warnings
    )
    
    # Update project status if this is the first template
    if role == "template" and project.status == "setup":
        project.status = "template_uploaded"
        db.flush()
    
    return FileAssetSchema(
        id=file_asset.id,
        project_id=file_asset.project_id,
        role=file_asset.role,
        filename=file_asset.filename,
        file_format=file_asset.file_format,
        size_bytes=file_asset.size_bytes,
        processing_status=file_asset.processing_status,
        warnings=file_asset.warnings or []
    )
