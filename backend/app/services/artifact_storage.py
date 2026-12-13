import logging
import os
import shutil
import uuid
from datetime import datetime, timedelta
from typing import Optional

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

from app.models.entities import OutputArtifact, GenerationRun, Project

logger = logging.getLogger(__name__)

# Base path for artifact storage - in production this would be S3 or similar
ARTIFACT_BASE_PATH = os.environ.get("ARTIFACT_STORAGE_PATH", "/tmp/presentation_artifacts")


def _ensure_storage_path():
    """Ensure the artifact storage directory exists."""
    os.makedirs(ARTIFACT_BASE_PATH, exist_ok=True)


def store_artifact(
    db: Session,
    project_id: uuid.UUID,
    run_id: uuid.UUID,
    artifact_type: str,
    filename: str,
    content: bytes,
    retention_days: int = 30
) -> OutputArtifact:
    """
    Store an artifact file and create a database record.
    
    Args:
        db: Database session
        project_id: Project UUID
        run_id: Generation run UUID
        artifact_type: Type of artifact ('pptx' or 'traceability_report')
        filename: Original filename
        content: Binary content of the artifact
        retention_days: Number of days to retain the artifact
    
    Returns:
        OutputArtifact database record
    """
    _ensure_storage_path()
    
    # Generate unique storage key
    artifact_id = uuid.uuid4()
    storage_key = f"{project_id}/{run_id}/{artifact_id}/{filename}"
    full_path = os.path.join(ARTIFACT_BASE_PATH, storage_key)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    # Write file
    with open(full_path, 'wb') as f:
        f.write(content)
    
    # Calculate expiry
    expires_at = datetime.utcnow() + timedelta(days=retention_days)
    
    # Create database record
    artifact = OutputArtifact(
        id=artifact_id,
        project_id=project_id,
        run_id=run_id,
        artifact_type=artifact_type,
        filename=filename,
        storage_key=storage_key,
        integrity_status="pending",
        readiness_status="not_ready",
        expires_at=expires_at
    )
    
    db.add(artifact)
    db.flush()
    
    logger.info(f"Stored artifact {artifact_id} for project {project_id}")
    return artifact


def retrieve_artifact(db: Session, artifact_id: uuid.UUID) -> Optional[bytes]:
    """
    Retrieve artifact content from storage.
    
    Args:
        db: Database session
        artifact_id: Artifact UUID
    
    Returns:
        Binary content of the artifact, or None if not found
    """
    artifact = db.query(OutputArtifact).filter(OutputArtifact.id == artifact_id).first()
    if not artifact:
        return None
    
    full_path = os.path.join(ARTIFACT_BASE_PATH, artifact.storage_key)
    if not os.path.exists(full_path):
        logger.error(f"Artifact file not found at {full_path}")
        return None
    
    with open(full_path, 'rb') as f:
        return f.read()


def delete_artifact(db: Session, artifact_id: uuid.UUID) -> bool:
    """
    Delete an artifact from storage and database.
    
    Args:
        db: Database session
        artifact_id: Artifact UUID
    
    Returns:
        True if deleted, False if not found
    """
    artifact = db.query(OutputArtifact).filter(OutputArtifact.id == artifact_id).first()
    if not artifact:
        return False
    
    # Delete file
    full_path = os.path.join(ARTIFACT_BASE_PATH, artifact.storage_key)
    if os.path.exists(full_path):
        os.remove(full_path)
        # Try to remove empty parent directories
        try:
            os.removedirs(os.path.dirname(full_path))
        except OSError:
            pass  # Directory not empty, that's fine
    
    # Delete database record
    db.delete(artifact)
    db.flush()
    
    logger.info(f"Deleted artifact {artifact_id}")
    return True


def cleanup_expired_artifacts(db: Session) -> int:
    """
    Remove artifacts that have passed their retention period.
    
    Args:
        db: Database session
    
    Returns:
        Number of artifacts deleted
    """
    now = datetime.utcnow()
    expired_artifacts = db.query(OutputArtifact).filter(
        OutputArtifact.expires_at < now
    ).all()
    
    count = 0
    for artifact in expired_artifacts:
        if delete_artifact(db, artifact.id):
            count += 1
    
    if count > 0:
        db.commit()
        logger.info(f"Cleaned up {count} expired artifacts")
    
    return count


def update_artifact_status(
    db: Session,
    artifact_id: uuid.UUID,
    integrity_status: Optional[str] = None,
    readiness_status: Optional[str] = None
) -> Optional[OutputArtifact]:
    """
    Update artifact integrity and readiness status.
    
    Args:
        db: Database session
        artifact_id: Artifact UUID
        integrity_status: New integrity status (optional)
        readiness_status: New readiness status (optional)
    
    Returns:
        Updated artifact or None if not found
    """
    artifact = db.query(OutputArtifact).filter(OutputArtifact.id == artifact_id).first()
    if not artifact:
        return None
    
    if integrity_status:
        artifact.integrity_status = integrity_status
    if readiness_status:
        artifact.readiness_status = readiness_status
    
    db.flush()
    return artifact


def store_file_upload(
    project_id: uuid.UUID,
    file_id: uuid.UUID,
    content: bytes,
    filename: str
) -> str:
    """
    Store an uploaded file (template or source).
    
    Args:
        project_id: Project UUID
        file_id: File asset UUID
        content: Binary content
        filename: Original filename
    
    Returns:
        Storage key for the file
    """
    _ensure_storage_path()
    
    storage_key = f"uploads/{project_id}/{file_id}/{filename}"
    full_path = os.path.join(ARTIFACT_BASE_PATH, storage_key)
    
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    with open(full_path, 'wb') as f:
        f.write(content)
    
    return storage_key


def retrieve_file_upload(storage_key: str) -> Optional[bytes]:
    """
    Retrieve an uploaded file from storage.
    
    Args:
        storage_key: Storage key for the file
    
    Returns:
        Binary content or None if not found
    """
    full_path = os.path.join(ARTIFACT_BASE_PATH, storage_key)
    if not os.path.exists(full_path):
        return None
    
    with open(full_path, 'rb') as f:
        return f.read()
