import uuid
from datetime import datetime
from typing import List, Optional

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
    SlidePlan,
    SlidePlanItem,
    SlideLayoutMapping,
    TemplateLayout,
    SlidePattern,
    TemplateProfile,
)
from app.schemas.contracts import (
    Outline,
    OutlineUpdate,
    SlideOutlineResponse,
    LayoutMapping,
    LayoutOverride,
    ErrorResponse,
)

router = APIRouter(tags=["outlines"])


@router.get(
    "/projects/{project_id}/outline",
    response_model=Outline,
)
def get_outline(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Get current outline and slide mappings.
    """
    # Get the latest plan for the project
    plan = (
        db.query(SlidePlan)
        .filter(SlidePlan.project_id == project_id)
        .order_by(SlidePlan.version.desc())
        .first()
    )

    if not plan:
        raise HTTPException(status_code=404, detail="Outline not found")

    # Get plan items
    items = (
        db.query(SlidePlanItem)
        .filter(SlidePlanItem.plan_id == plan.id)
        .order_by(SlidePlanItem.position)
        .all()
    )

    # Build slide responses with layout mappings
    slides = []
    for item in items:
        # Get layout mapping if exists
        layout_mapping = (
            db.query(SlideLayoutMapping)
            .filter(SlideLayoutMapping.plan_item_id == item.id)
            .first()
        )

        mapping_dict = None
        if layout_mapping:
            mapping_dict = {
                "layout_id": str(layout_mapping.layout_id),
                "pattern_id": str(layout_mapping.pattern_id) if layout_mapping.pattern_id else None,
                "rationale": layout_mapping.rationale,
                "confidence": float(layout_mapping.confidence) if layout_mapping.confidence is not None else 0.0,
                "is_override": layout_mapping.is_override,
            }

        slides.append(
            SlideOutlineResponse(
                stable_slide_id=item.stable_slide_id,
                position=item.position,
                title=item.title,
                key_message=item.key_message,
                supporting_points=item.supporting_points or [],
                evidence_content_unit_ids=item.evidence_content_unit_ids or [],
                layout_mapping=mapping_dict,
            )
        )

    return Outline(
        id=plan.id,
        version=plan.version,
        status=plan.status,
        approved_at=plan.approved_at,
        slides=slides,
    )


@router.put(
    "/projects/{project_id}/outline",
    response_model=Outline,
)
def update_outline(
    project_id: uuid.UUID,
    update: OutlineUpdate,
    db: Session = Depends(get_db),
):
    """
    Create or replace the editable outline.
    """
    # Get the latest plan version
    latest_plan = (
        db.query(SlidePlan)
        .filter(SlidePlan.project_id == project_id)
        .order_by(SlidePlan.version.desc())
        .first()
    )

    new_version = (latest_plan.version + 1) if latest_plan else 1

    # Create new plan
    new_plan = SlidePlan(
        id=uuid.uuid4(),
        project_id=project_id,
        version=new_version,
        status="draft",
    )
    db.add(new_plan)
    db.flush()

    # Validate positions are sequential starting from 1
    positions = sorted([s.position for s in update.slides])
    expected = list(range(1, len(update.slides) + 1))
    if positions != expected:
        raise HTTPException(
            status_code=422,
            detail=f"Slide positions must be sequential starting from 1. Got: {positions}",
        )

    # Create plan items
    for slide_data in update.slides:
        item = SlidePlanItem(
            id=uuid.uuid4(),
            plan_id=new_plan.id,
            stable_slide_id=slide_data.stable_slide_id,
            position=slide_data.position,
            title=slide_data.title,
            key_message=slide_data.key_message,
            supporting_points=slide_data.supporting_points or [],
            evidence_content_unit_ids=[str(eid) for eid in slide_data.evidence_content_unit_ids] if slide_data.evidence_content_unit_ids else [],
            visual_type=slide_data.visual_type,
            proposed_pattern_id=slide_data.proposed_pattern_id,
        )
        db.add(item)

    db.flush()

    # Build response
    items = (
        db.query(SlidePlanItem)
        .filter(SlidePlanItem.plan_id == new_plan.id)
        .order_by(SlidePlanItem.position)
        .all()
    )

    slides = [
        SlideOutlineResponse(
            stable_slide_id=item.stable_slide_id,
            position=item.position,
            title=item.title,
            key_message=item.key_message,
            supporting_points=item.supporting_points or [],
            evidence_content_unit_ids=item.evidence_content_unit_ids or [],
            layout_mapping=None,
        )
        for item in items
    ]

    return Outline(
        id=new_plan.id,
        version=new_plan.version,
        status=new_plan.status,
        approved_at=new_plan.approved_at,
        slides=slides,
    )


@router.post(
    "/projects/{project_id}/outline/approve",
    response_model=Outline,
    responses={
        409: {"model": ErrorResponse, "description": "Outline missing or cannot be approved"}
    },
)
def approve_outline(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Explicitly approve the current outline.
    """
    # Get the latest draft plan
    plan = (
        db.query(SlidePlan)
        .filter(
            SlidePlan.project_id == project_id,
            SlidePlan.status == "draft",
        )
        .order_by(SlidePlan.version.desc())
        .first()
    )

    if not plan:
        raise HTTPException(status_code=409, detail="No draft outline to approve")

    # Check if plan has slides
    item_count = (
        db.query(SlidePlanItem)
        .filter(SlidePlanItem.plan_id == plan.id)
        .count()
    )

    if item_count == 0:
        raise HTTPException(status_code=409, detail="Outline has no slides")

    # Approve the plan
    plan.status = "approved"
    plan.approved_at = datetime.utcnow()
    db.flush()

    # Get items for response
    items = (
        db.query(SlidePlanItem)
        .filter(SlidePlanItem.plan_id == plan.id)
        .order_by(SlidePlanItem.position)
        .all()
    )

    slides = [
        SlideOutlineResponse(
            stable_slide_id=item.stable_slide_id,
            position=item.position,
            title=item.title,
            key_message=item.key_message,
            supporting_points=item.supporting_points or [],
            evidence_content_unit_ids=item.evidence_content_unit_ids or [],
            layout_mapping=None,
        )
        for item in items
    ]

    return Outline(
        id=plan.id,
        version=plan.version,
        status=plan.status,
        approved_at=plan.approved_at,
        slides=slides,
    )


@router.put(
    "/projects/{project_id}/slides/{stable_slide_id}/layout",
    response_model=LayoutMapping,
    responses={
        422: {"model": ErrorResponse, "description": "Layout not available in template"}
    },
)
def override_slide_layout(
    project_id: uuid.UUID,
    stable_slide_id: uuid.UUID,
    override: LayoutOverride,
    db: Session = Depends(get_db),
):
    """
    Override a planned slide layout.
    """
    # Get the latest approved or draft plan
    plan = (
        db.query(SlidePlan)
        .filter(SlidePlan.project_id == project_id)
        .order_by(SlidePlan.version.desc())
        .first()
    )

    if not plan:
        raise HTTPException(status_code=404, detail="No outline found")

    # Get the plan item
    item = (
        db.query(SlidePlanItem)
        .filter(
            SlidePlanItem.plan_id == plan.id,
            SlidePlanItem.stable_slide_id == stable_slide_id,
        )
        .first()
    )

    if not item:
        raise HTTPException(status_code=404, detail="Slide not found in outline")

    # Verify layout exists in project's template
    template_profile = (
        db.query(TemplateProfile)
        .filter(TemplateProfile.project_id == project_id)
        .first()
    )

    if not template_profile:
        raise HTTPException(status_code=409, detail="No template profile available")

    layout = (
        db.query(TemplateLayout)
        .filter(
            TemplateLayout.id == override.layout_id,
            TemplateLayout.profile_id == template_profile.id,
        )
        .first()
    )

    if not layout:
        raise HTTPException(
            status_code=422,
            detail="Layout is not available in the project's template",
        )

    # Create or update layout mapping
    existing_mapping = (
        db.query(SlideLayoutMapping)
        .filter(SlideLayoutMapping.plan_item_id == item.id)
        .first()
    )

    if existing_mapping:
        existing_mapping.layout_id = override.layout_id
        existing_mapping.is_override = True
        existing_mapping.rationale = "User override"
        existing_mapping.confidence = 1.0
        mapping = existing_mapping
    else:
        mapping = SlideLayoutMapping(
            id=uuid.uuid4(),
            plan_item_id=item.id,
            layout_id=override.layout_id,
            rationale="User override",
            confidence=1.0,
            is_override=True,
        )
        db.add(mapping)

    db.flush()

    return LayoutMapping(
        plan_item_id=item.id,
        layout_id=mapping.layout_id,
        pattern_id=mapping.pattern_id,
        rationale=mapping.rationale,
        confidence=float(mapping.confidence) if mapping.confidence is not None else 1.0,
        is_override=mapping.is_override,
    )
