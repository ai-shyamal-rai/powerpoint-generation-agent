import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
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
from app.models.entities import Project as ProjectModel, ProjectSettings, FileAsset, OutputArtifact
from app.schemas.contracts import (
    Project,
    ProjectCreate,
    ProjectList,
    ProjectDetail,
    FileAsset as FileAssetSchema,
    Artifact,
    DeletionStatus,
    ErrorResponse,
)

router = APIRouter(tags=["projects"])


@router.get("/projects", response_model=ProjectList)
def list_projects(
    status: Optional[str] = Query(None, max_length=40),
    db: Session = Depends(get_db),
):
    """
    List projects with optional status filter.
    """
    query = db.query(ProjectModel)

    if status:
        query = query.filter(ProjectModel.status == status)

    projects = query.order_by(ProjectModel.updated_at.desc()).all()

    items = []
    for p in projects:
        # Get settings as dict
        settings_dict = {}
        if p.settings:
            settings_dict = {
                "purpose": p.settings.purpose,
                "audience": p.settings.audience,
                "desired_slide_min": p.settings.desired_slide_min,
                "desired_slide_max": p.settings.desired_slide_max,
                "tone": p.settings.tone,
                "language": p.settings.language,
                "presentation_type": p.settings.presentation_type,
                "must_include_topics": p.settings.must_include_topics or [],
                "exclusions": p.settings.exclusions or [],
                "appendix_preference": p.settings.appendix_preference,
            }

        items.append(
            Project(
                id=p.id,
                name=p.name,
                description=p.description,
                status=p.status,
                created_at=p.created_at,
                updated_at=p.updated_at,
                settings=settings_dict,
            )
        )

    return ProjectList(items=items, total=len(items))


@router.post(
    "/projects",
    response_model=Project,
    status_code=201,
    responses={
        422: {"model": ErrorResponse, "description": "Field validation error"}
    },
)
def create_project(
    project_create: ProjectCreate,
    db: Session = Depends(get_db),
):
    """
    Create a project with optional description and settings.
    """
    # Create project
    project = ProjectModel(
        id=uuid.uuid4(),
        name=project_create.name,
        description=project_create.description,
        status="setup",
    )
    db.add(project)
    db.flush()

    # Create settings if provided
    if project_create.settings:
        settings = ProjectSettings(
            project_id=project.id,
            purpose=project_create.settings.purpose,
            audience=project_create.settings.audience,
            desired_slide_min=project_create.settings.desired_slide_min,
            desired_slide_max=project_create.settings.desired_slide_max,
            tone=project_create.settings.tone,
            language=project_create.settings.language,
            presentation_type=project_create.settings.presentation_type,
            must_include_topics=project_create.settings.must_include_topics or [],
            exclusions=project_create.settings.exclusions or [],
            appendix_preference=project_create.settings.appendix_preference,
        )
        db.add(settings)
    else:
        # Create default settings
        settings = ProjectSettings(project_id=project.id)
        db.add(settings)

    db.flush()

    # Build response
    settings_dict = {
        "purpose": settings.purpose,
        "audience": settings.audience,
        "desired_slide_min": settings.desired_slide_min,
        "desired_slide_max": settings.desired_slide_max,
        "tone": settings.tone,
        "language": settings.language,
        "presentation_type": settings.presentation_type,
        "must_include_topics": settings.must_include_topics or [],
        "exclusions": settings.exclusions or [],
        "appendix_preference": settings.appendix_preference,
    }

    return Project(
        id=project.id,
        name=project.name,
        description=project.description,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
        settings=settings_dict,
    )


@router.get(
    "/projects/{project_id}",
    response_model=ProjectDetail,
    responses={
        404: {"model": ErrorResponse, "description": "Project not found"}
    },
)
def get_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Get project status and output versions.
    """
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get settings as dict
    settings_dict = {}
    if project.settings:
        settings_dict = {
            "purpose": project.settings.purpose,
            "audience": project.settings.audience,
            "desired_slide_min": project.settings.desired_slide_min,
            "desired_slide_max": project.settings.desired_slide_max,
            "tone": project.settings.tone,
            "language": project.settings.language,
            "presentation_type": project.settings.presentation_type,
            "must_include_topics": project.settings.must_include_topics or [],
            "exclusions": project.settings.exclusions or [],
            "appendix_preference": project.settings.appendix_preference,
        }

    project_response = Project(
        id=project.id,
        name=project.name,
        description=project.description,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
        settings=settings_dict,
    )

    # Get file assets
    file_assets = (
        db.query(FileAsset)
        .filter(FileAsset.project_id == project_id)
        .order_by(FileAsset.uploaded_at.desc())
        .all()
    )

    files = [
        FileAssetSchema(
            id=f.id,
            project_id=f.project_id,
            role=f.role,
            filename=f.filename,
            file_format=f.file_format,
            size_bytes=f.size_bytes,
            processing_status=f.processing_status,
            warnings=f.warnings or [],
        )
        for f in file_assets
    ]

    # Get output artifacts
    output_artifacts = (
        db.query(OutputArtifact)
        .filter(OutputArtifact.project_id == project_id)
        .order_by(OutputArtifact.created_at.desc())
        .all()
    )

    output_versions = [
        Artifact(
            id=a.id,
            artifact_type=a.artifact_type,
            filename=a.filename,
            readiness_status=a.readiness_status,
            created_at=a.created_at,
        )
        for a in output_artifacts
    ]

    return ProjectDetail(
        project=project_response,
        files=files,
        output_versions=output_versions,
    )


@router.delete(
    "/projects/{project_id}",
    response_model=DeletionStatus,
    status_code=202,
    responses={
        404: {"model": ErrorResponse, "description": "Project not found"}
    },
)
def delete_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Request project data deletion.
    """
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Mark for deletion instead of immediate delete
    project.deletion_status = "scheduled"
    project.status = "deletion_scheduled"
    project.updated_at = datetime.utcnow()
    db.flush()

    return DeletionStatus(
        status="scheduled",
        message=f"Project {project_id} scheduled for deletion",
    )
