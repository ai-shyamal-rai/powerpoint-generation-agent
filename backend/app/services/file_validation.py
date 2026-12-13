import hashlib
import logging
import uuid
from typing import List, Optional, Tuple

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

from app.models.entities import FileAsset, Project

logger = logging.getLogger(__name__)

# File validation constants
MAX_FILE_SIZE_BYTES = 100 * 1024 * 1024  # 100 MB
ALLOWED_TEMPLATE_FORMATS = ["pptx"]
ALLOWED_SOURCE_FORMATS = ["pptx", "docx"]


def compute_sha256(content: bytes) -> str:
    """Compute SHA256 hash of file content."""
    return hashlib.sha256(content).hexdigest()


def validate_file_format(filename: str, role: str) -> Tuple[bool, Optional[str]]:
    """
    Validate file format based on role.
    
    Args:
        filename: Original filename
        role: File role ('template' or 'source')
    
    Returns:
        Tuple of (is_valid, detected_format or error_message)
    """
    if not filename:
        return False, "Filename is required"
    
    # Extract extension
    parts = filename.rsplit('.', 1)
    if len(parts) != 2:
        return False, "File must have an extension"
    
    file_format = parts[1].lower()
    
    if role == "template":
        if file_format not in ALLOWED_TEMPLATE_FORMATS:
            return False, f"Template must be a .pptx file, got .{file_format}"
        return True, file_format
    
    if role == "source":
        if file_format not in ALLOWED_SOURCE_FORMATS:
            return False, f"Source must be .pptx or .docx, got .{file_format}"
        return True, file_format
    
    return False, f"Invalid role: {role}"


def validate_file_size(size_bytes: int) -> Tuple[bool, Optional[str]]:
    """
    Validate file size is within limits.
    
    Args:
        size_bytes: File size in bytes
    
    Returns:
        Tuple of (is_valid, error_message or None)
    """
    if size_bytes <= 0:
        return False, "File is empty"
    
    if size_bytes > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES / (1024 * 1024)
        actual_mb = size_bytes / (1024 * 1024)
        return False, f"File exceeds {max_mb:.0f} MB limit ({actual_mb:.1f} MB)"
    
    return True, None


def check_duplicate_upload(db: Session, project_id: uuid.UUID, sha256: str) -> Tuple[bool, Optional[FileAsset]]:
    """
    Check if a file with the same content hash already exists.
    
    Args:
        db: Database session
        project_id: Project UUID
        sha256: SHA256 hash of file content
    
    Returns:
        Tuple of (is_duplicate, existing_file_asset or None)
    """
    existing = db.query(FileAsset).filter(
        FileAsset.project_id == project_id,
        FileAsset.sha256 == sha256
    ).first()
    
    return existing is not None, existing


def validate_file_not_encrypted(content: bytes, file_format: str) -> Tuple[bool, Optional[str]]:
    """
    Check if a file appears to be encrypted.
    
    Args:
        content: File content bytes
        file_format: File format (pptx, docx)
    
    Returns:
        Tuple of (is_valid, error_message or None)
    """
    # Office files are ZIP archives - check for ZIP signature
    if content[:4] == b'PK\x03\x04':
        # Valid ZIP/Office file structure
        return True, None
    
    # Check for encrypted Office file markers
    # Encrypted files often start with different signatures
    if len(content) > 8:
        # Check for common encrypted file indicators
        if content[:8] == b'D0CF11E0':
            # OLE compound document (could be encrypted)
            return False, "File appears to be encrypted or password-protected"
    
    return True, None


def validate_file_not_corrupt(content: bytes, file_format: str) -> Tuple[bool, Optional[str]]:
    """
    Basic corruption check for Office files.
    
    Args:
        content: File content bytes
        file_format: File format (pptx, docx)
    
    Returns:
        Tuple of (is_valid, error_message or None)
    """
    # Minimum size check
    if len(content) < 1024:
        return False, "File is too small to be a valid Office document"
    
    # ZIP signature check (Office files are ZIP archives)
    if content[:4] != b'PK\x03\x04':
        return False, "File does not appear to be a valid Office document"
    
    # Check for Content_Types file (required in Office packages)
    # This is a basic check - full validation would require parsing
    try:
        # Look for [Content_Types].xml in the ZIP
        if b'[Content_Types]' not in content[:10000]:
            return False, "File structure is invalid or corrupted"
    except Exception:
        return False, "File could not be validated"
    
    return True, None


def validate_upload(
    db: Session,
    project_id: uuid.UUID,
    filename: str,
    content: bytes,
    role: str
) -> Tuple[bool, List[str], Optional[str], Optional[str]]:
    """
    Comprehensive file upload validation.
    
    Args:
        db: Database session
        project_id: Project UUID
        filename: Original filename
        content: File content bytes
        role: File role ('template' or 'source')
    
    Returns:
        Tuple of (is_valid, warnings, detected_format or None, error_message or None)
    """
    warnings = []
    
    # Validate format
    is_valid, result = validate_file_format(filename, role)
    if not is_valid:
        return False, [], None, result
    
    file_format = result
    
    # Validate size
    is_valid, error = validate_file_size(len(content))
    if not is_valid:
        return False, [], None, error
    
    # Check for encryption
    is_valid, error = validate_file_not_encrypted(content, file_format)
    if not is_valid:
        return False, [], None, error
    
    # Check for corruption
    is_valid, error = validate_file_not_corrupt(content, file_format)
    if not is_valid:
        return False, [], None, error
    
    # Check for duplicate
    sha256 = compute_sha256(content)
    is_duplicate, existing = check_duplicate_upload(db, project_id, sha256)
    if is_duplicate:
        return False, [], None, f"Duplicate file: a file with this content already exists as '{existing.filename}'"
    
    # Check project file limits
    project = db.query(Project).filter(Project.id == project_id).first()
    if project:
        existing_files = db.query(FileAsset).filter(
            FileAsset.project_id == project_id,
            FileAsset.role == role
        ).count()
        
        if role == "template" and existing_files >= 1:
            warnings.append("Replacing existing template file")
        
        if role == "source":
            settings = project.settings
            if settings and settings.source_file_limit:
                if existing_files >= settings.source_file_limit:
                    return False, [], None, f"Maximum source file limit ({settings.source_file_limit}) reached"
    
    return True, warnings, file_format, None


def create_file_asset(
    db: Session,
    project_id: uuid.UUID,
    filename: str,
    file_format: str,
    role: str,
    size_bytes: int,
    sha256: str,
    storage_key: str,
    warnings: List[str]
) -> FileAsset:
    """
    Create a FileAsset record after successful validation.
    
    Args:
        db: Database session
        project_id: Project UUID
        filename: Original filename
        file_format: Validated file format
        role: File role
        size_bytes: File size
        sha256: Content hash
        storage_key: Storage key for the file
        warnings: List of validation warnings
    
    Returns:
        Created FileAsset instance
    """
    file_asset = FileAsset(
        id=uuid.uuid4(),
        project_id=project_id,
        role=role,
        filename=filename,
        file_format=file_format,
        size_bytes=size_bytes,
        sha256=sha256,
        storage_key=storage_key,
        processing_status="uploaded",
        warnings=warnings
    )
    
    db.add(file_asset)
    db.flush()
    
    logger.info(f"Created file asset {file_asset.id} for project {project_id}")
    return file_asset


def update_processing_status(
    db: Session,
    file_asset_id: uuid.UUID,
    status: str,
    warnings: Optional[List[str]] = None
) -> Optional[FileAsset]:
    """
    Update file processing status.
    
    Args:
        db: Database session
        file_asset_id: File asset UUID
        status: New processing status
        warnings: Additional warnings to append
    
    Returns:
        Updated FileAsset or None if not found
    """
    file_asset = db.query(FileAsset).filter(FileAsset.id == file_asset_id).first()
    if not file_asset:
        return None
    
    file_asset.processing_status = status
    
    if warnings:
        existing_warnings = file_asset.warnings or []
        file_asset.warnings = existing_warnings + warnings
    
    db.flush()
    return file_asset
