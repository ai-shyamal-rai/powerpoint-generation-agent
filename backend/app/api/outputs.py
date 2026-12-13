import uuid
from typing import Union

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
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
from app.models.entities import OutputArtifact, GenerationRun, Project
from app.schemas.contracts import TraceabilityReport, ErrorResponse
from app.services.artifact_storage import retrieve_artifact
from app.services.presentation_rendering import generate_traceability_report

router = APIRouter(tags=["outputs"])


@router.get(
    "/projects/{project_id}/outputs/{artifact_id}/download",
    response_model=None,
    responses={
        200: {
            "description": "Artifact bytes or traceability report",
            "content": {
                "application/vnd.openxmlformats-officedocument.presentationml.presentation": {},
                "application/json": {},
            },
        },
        409: {"model": ErrorResponse, "description": "Artifact not ready for export"},
    },
)
def download_artifact(
    project_id: uuid.UUID,
    artifact_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Download a ready PPTX or traceability report.
    """
    # Get the artifact
    artifact = (
        db.query(OutputArtifact)
        .filter(
            OutputArtifact.id == artifact_id,
            OutputArtifact.project_id == project_id,
        )
        .first()
    )

    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")

    # Check readiness
    if artifact.readiness_status != "ready":
        raise HTTPException(
            status_code=409,
            detail="Artifact is not ready for export",
        )

    # Check integrity
    if artifact.integrity_status == "failed":
        raise HTTPException(
            status_code=409,
            detail="Artifact failed integrity check",
        )

    # Retrieve the content
    content = retrieve_artifact(db, artifact_id)

    if content is None:
        raise HTTPException(
            status_code=409,
            detail="Artifact content not available",
        )

    # Return based on artifact type
    if artifact.artifact_type == "pptx":
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            headers={
                "Content-Disposition": f'attachment; filename="{artifact.filename}"'
            },
        )
    elif artifact.artifact_type == "traceability_report":
        # For traceability report, return as JSON
        import json
        report_data = json.loads(content.decode("utf-8"))
        return report_data
    else:
        # Return as generic binary
        return Response(
            content=content,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f'attachment; filename="{artifact.filename}"'
            },
        )
