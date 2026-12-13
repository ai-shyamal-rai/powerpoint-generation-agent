import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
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
from app.models.entities import (
    FileAsset,
    TemplateProfile,
    TemplateLayout,
    SlidePattern,
    Project,
)
from app.schemas.contracts import (
    TemplateProfile as TemplateProfileSchema,
    Layout,
    Pattern,
    WorkflowStatus,
    PatternCorrection,
    ErrorResponse,
)
from app.services.template_analysis import (
    get_template_profile,
    get_template_layouts,
    get_slide_patterns,
    update_pattern_label,
    analyze_template,
)
from app.services.artifact_storage import retrieve_file_upload

router = APIRouter(tags=["template"])


@router.post(
    "/projects/{project_id}/template/analyse",
    response_model=WorkflowStatus,
    status_code=202,
    responses={
        409: {"model": ErrorResponse, "description": "No valid template available"}
    },
)
def analyse_template(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Start or retry template analysis.
    """
    # Verify project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get template file asset
    template_file = (
        db.query(FileAsset)
        .filter(
            FileAsset.project_id == project_id,
            FileAsset.role == "template",
        )
        .first()
    )

    if not template_file:
        raise HTTPException(
            status_code=409,
            detail="No valid template is available",
        )

    # Check if already analyzed
    existing_profile = (
        db.query(TemplateProfile)
        .filter(TemplateProfile.file_asset_id == template_file.id)
        .first()
    )

    if existing_profile and existing_profile.analysis_status == "complete":
        return WorkflowStatus(
            status="complete",
            message="Template analysis already complete",
        )

    # Get file content
    content = retrieve_file_upload(template_file.storage_key)
    if not content:
        raise HTTPException(
            status_code=409,
            detail="Template file content not available",
        )

    # Perform analysis
    try:
        profile = analyze_template(db, template_file.id, content)
        if profile:
            return WorkflowStatus(
                status="accepted",
                message=f"Template analysis started for file {template_file.id}",
            )
        else:
            raise HTTPException(
                status_code=409,
                detail="Template analysis failed",
            )
    except Exception as e:
        raise HTTPException(
            status_code=409,
            detail=f"Template analysis failed: {str(e)}",
        )


@router.get(
    "/projects/{project_id}/template-profile",
    response_model=TemplateProfileSchema,
    responses={
        404: {"model": ErrorResponse, "description": "Profile not available"}
    },
)
def get_template_profile_endpoint(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Get template profile, layouts, and patterns.
    """
    profile = get_template_profile(db, project_id)

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Template profile not available",
        )

    # Get layouts
    layouts = get_template_layouts(db, profile.id)
    layout_schemas = [
        Layout(
            id=l.id,
            layout_key=l.layout_key,
            name=l.name,
            placeholder_data=l.placeholder_data or [],
            style_constraints=l.style_constraints or {},
            reference_slide_id=l.reference_slide_id,
        )
        for l in layouts
    ]

    # Get patterns
    patterns = get_slide_patterns(db, profile.id)
    pattern_schemas = [
        Pattern(
            id=p.id,
            detected_label=p.detected_label,
            corrected_label=p.corrected_label,
            confidence=float(p.confidence) if p.confidence is not None else None,
        )
        for p in patterns
    ]

    return TemplateProfileSchema(
        id=profile.id,
        analysis_status=profile.analysis_status,
        slide_width=float(profile.slide_width) if profile.slide_width is not None else None,
        slide_height=float(profile.slide_height) if profile.slide_height is not None else None,
        theme_metadata=profile.theme_metadata or {},
        master_metadata=profile.master_metadata or [],
        design_constraints=profile.design_constraints or {},
        layouts=layout_schemas,
        patterns=pattern_schemas,
    )


@router.patch(
    "/projects/{project_id}/patterns/{pattern_id}",
    response_model=Pattern,
    responses={
        422: {"model": ErrorResponse, "description": "Invalid label"}
    },
)
def correct_pattern_label(
    project_id: uuid.UUID,
    pattern_id: uuid.UUID,
    correction: PatternCorrection,
    db: Session = Depends(get_db),
):
    """
    Correct a detected template pattern label.
    """
    # Verify pattern exists and belongs to project
    pattern = (
        db.query(SlidePattern)
        .join(TemplateProfile)
        .filter(
            SlidePattern.id == pattern_id,
            TemplateProfile.project_id == project_id,
        )
        .first()
    )

    if not pattern:
        raise HTTPException(status_code=404, detail="Pattern not found")

    # Update the corrected label
    updated_pattern = update_pattern_label(db, pattern_id, correction.corrected_label)

    if not updated_pattern:
        raise HTTPException(
            status_code=422,
            detail="Failed to update pattern label",
        )

    return Pattern(
        id=updated_pattern.id,
        detected_label=updated_pattern.detected_label,
        corrected_label=updated_pattern.corrected_label,
        confidence=float(updated_pattern.confidence) if updated_pattern.confidence is not None else None,
    )
