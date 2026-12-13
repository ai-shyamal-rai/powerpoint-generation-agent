import uuid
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
from app.models.entities import GenerationRun, SlidePlan, SlidePlanItem, GeneratedSlide, Conflict
from app.schemas.contracts import (
    Run,
    RunList,
    RunDetail,
    GeneratedSlideDetail,
    QAFindingDetail,
    Artifact,
    ErrorResponse,
    GenerationStart,
    RegenerateSlides,
)
from app.services.generation_workflow import (
    create_generation_run,
    validate_run_prerequisites,
    start_generation,
    get_plan_items,
    regenerate_slides,
    get_run_with_details,
)

router = APIRouter(tags=["generation"])


@router.get(
    "/projects/{project_id}/generation-runs",
    response_model=RunList,
)
def list_generation_runs(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    List generation versions and stage status.
    """
    runs = (
        db.query(GenerationRun)
        .filter(GenerationRun.project_id == project_id)
        .order_by(GenerationRun.run_number.desc())
        .all()
    )

    items = [
        Run(
            id=run.id,
            project_id=run.project_id,
            plan_id=run.plan_id,
            run_number=run.run_number,
            status=run.status,
            current_stage=run.current_stage,
            created_at=run.created_at,
        )
        for run in runs
    ]

    return RunList(items=items, total=len(items))


@router.post(
    "/projects/{project_id}/generation-runs",
    response_model=Run,
    status_code=202,
    responses={
        409: {"model": ErrorResponse, "description": "Outline not approved or conflicts remain"}
    },
)
def start_generation_run(
    project_id: uuid.UUID,
    request: GenerationStart,
    db: Session = Depends(get_db),
):
    """
    Start generation from the approved outline.
    """
    # Validate prerequisites
    errors = validate_run_prerequisites(db, project_id, request.plan_id)

    if errors:
        raise HTTPException(status_code=409, detail="; ".join(errors))

    # Create the run
    run = create_generation_run(db, project_id, request.plan_id)

    return Run(
        id=run.id,
        project_id=run.project_id,
        plan_id=run.plan_id,
        run_number=run.run_number,
        status=run.status,
        current_stage=run.current_stage,
        created_at=run.created_at,
    )


@router.post(
    "/projects/{project_id}/generation-runs/{run_id}/regenerate",
    response_model=Run,
    status_code=202,
    responses={
        409: {"model": ErrorResponse, "description": "Run not eligible for regeneration"}
    },
)
def regenerate_selected_slides(
    project_id: uuid.UUID,
    run_id: uuid.UUID,
    request: RegenerateSlides,
    db: Session = Depends(get_db),
):
    """
    Regenerate selected stable slide IDs.
    """
    # Get the run
    run = (
        db.query(GenerationRun)
        .filter(
            GenerationRun.id == run_id,
            GenerationRun.project_id == project_id,
        )
        .first()
    )

    if not run:
        raise HTTPException(status_code=404, detail="Generation run not found")

    # Check if run is in a state that allows regeneration
    if run.status not in ("complete", "ready", "failed"):
        raise HTTPException(
            status_code=409,
            detail="Run must be complete, ready, or failed to regenerate slides",
        )

    # Verify the stable slide IDs belong to this run
    existing_slides = (
        db.query(GeneratedSlide)
        .filter(
            GeneratedSlide.run_id == run_id,
            GeneratedSlide.stable_slide_id.in_(request.stable_slide_ids),
        )
        .all()
    )

    if len(existing_slides) != len(request.stable_slide_ids):
        found_ids = {str(s.stable_slide_id) for s in existing_slides}
        missing = [str(sid) for sid in request.stable_slide_ids if str(sid) not in found_ids]
        raise HTTPException(
            status_code=422,
            detail=f"Some stable_slide_ids not found in this run: {missing}",
        )

    # Perform regeneration
    try:
        regenerated = regenerate_slides(db, run_id, request.stable_slide_ids)
    except Exception as e:
        raise HTTPException(
            status_code=409,
            detail=f"Regeneration failed: {str(e)}",
        )

    # Update run status
    run.status = "complete"
    run.current_stage = "complete"
    db.flush()

    return Run(
        id=run.id,
        project_id=run.project_id,
        plan_id=run.plan_id,
        run_number=run.run_number,
        status=run.status,
        current_stage=run.current_stage,
        created_at=run.created_at,
    )


@router.get(
    "/projects/{project_id}/generation-runs/{run_id}",
    response_model=RunDetail,
)
def get_generation_run(
    project_id: uuid.UUID,
    run_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Get run state, slides, findings, and artifacts.
    """
    run = (
        db.query(GenerationRun)
        .filter(
            GenerationRun.id == run_id,
            GenerationRun.project_id == project_id,
        )
        .first()
    )

    if not run:
        raise HTTPException(status_code=404, detail="Generation run not found")

    # Get generated slides
    slides = (
        db.query(GeneratedSlide)
        .filter(GeneratedSlide.run_id == run_id)
        .order_by(GeneratedSlide.slide_number)
        .all()
    )

    slide_details = [
        GeneratedSlideDetail(
            id=slide.id,
            stable_slide_id=slide.stable_slide_id,
            slide_number=slide.slide_number,
            preview_storage_key=slide.preview_storage_key,
        )
        for slide in slides
    ]

    # Get QA findings
    from app.models.entities import QAFinding

    findings = (
        db.query(QAFinding)
        .filter(QAFinding.run_id == run_id)
        .order_by(QAFinding.created_at)
        .all()
    )

    finding_details = [
        QAFindingDetail(
            id=finding.id,
            category=finding.category,
            severity=finding.severity,
            message=finding.message,
            details=finding.details or {},
        )
        for finding in findings
    ]

    # Get output artifacts
    from app.models.entities import OutputArtifact

    artifacts = (
        db.query(OutputArtifact)
        .filter(OutputArtifact.run_id == run_id)
        .order_by(OutputArtifact.created_at.desc())
        .all()
    )

    artifact_details = [
        Artifact(
            id=artifact.id,
            artifact_type=artifact.artifact_type,
            filename=artifact.filename,
            readiness_status=artifact.readiness_status,
            created_at=artifact.created_at,
        )
        for artifact in artifacts
    ]

    return RunDetail(
        id=run.id,
        project_id=run.project_id,
        plan_id=run.plan_id,
        run_number=run.run_number,
        status=run.status,
        current_stage=run.current_stage,
        started_at=run.started_at,
        completed_at=run.completed_at,
        slides=slide_details,
        findings=finding_details,
        artifacts=artifact_details,
    )
