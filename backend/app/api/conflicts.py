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
from app.models.entities import Conflict, SourceCitation, ContentUnit
from app.schemas.contracts import ConflictList, Conflict as ConflictSchema, ConflictResolution, ErrorResponse

router = APIRouter(tags=["conflicts"])


@router.get("/projects/{project_id}/conflicts", response_model=ConflictList)
def list_conflicts(
    project_id: uuid.UUID,
    status: Optional[str] = Query(None, pattern="^(unresolved|resolved)$"),
    db: Session = Depends(get_db)
):
    """
    List detected conflicts and duplicate groups.
    
    Returns conflicts with competing source evidence.
    """
    query = db.query(Conflict).filter(Conflict.project_id == project_id)
    
    if status:
        query = query.filter(Conflict.status == status)
    
    conflicts = query.all()
    
    # Build response with evidence
    items = []
    for conflict in conflicts:
        # Get evidence citations
        evidence_citations = db.query(SourceCitation).filter(
            SourceCitation.conflict_id == conflict.id
        ).all()
        
        evidence = []
        for citation in evidence_citations:
            evidence.append({
                "content_unit_id": citation.content_unit_id,
                "claim_text": citation.claim_text,
                "source_location": citation.source_location or {}
            })
        
        items.append(ConflictSchema(
            id=conflict.id,
            conflict_type=conflict.conflict_type,
            claim_summary=conflict.claim_summary,
            comparison_context=conflict.comparison_context or {},
            status=conflict.status,
            resolution_type=conflict.resolution_type,
            resolution_value=conflict.resolution_value,
            evidence=evidence
        ))
    
    return ConflictList(items=items, total=len(items))


@router.post("/projects/{project_id}/conflicts/{conflict_id}/resolve", response_model=ConflictSchema)
def resolve_conflict(
    project_id: uuid.UUID,
    conflict_id: uuid.UUID,
    resolution: ConflictResolution,
    db: Session = Depends(get_db)
):
    """
    Explicitly resolve or remove a conflicting claim.
    
    Valid resolution types: select_source, corrected_value, remove_claim.
    """
    # Find the conflict
    conflict = db.query(Conflict).filter(
        Conflict.id == conflict_id,
        Conflict.project_id == project_id
    ).first()
    
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflict not found")
    
    # Validate resolution based on type
    if resolution.resolution_type == "select_source":
        if not resolution.content_unit_id:
            raise HTTPException(
                status_code=422,
                detail="content_unit_id is required for select_source resolution"
            )
        # Verify content unit exists and is related to this conflict
        content_unit = db.query(ContentUnit).filter(
            ContentUnit.id == resolution.content_unit_id,
            ContentUnit.project_id == project_id
        ).first()
        if not content_unit:
            raise HTTPException(
                status_code=422,
                detail="Content unit not found or not part of this project"
            )
        conflict.resolution_value = str(resolution.content_unit_id)
    
    elif resolution.resolution_type == "corrected_value":
        if not resolution.corrected_value:
            raise HTTPException(
                status_code=422,
                detail="corrected_value is required for corrected_value resolution"
            )
        conflict.resolution_value = resolution.corrected_value
    
    elif resolution.resolution_type == "remove_claim":
        conflict.resolution_value = "removed"
    
    # Update conflict
    conflict.resolution_type = resolution.resolution_type
    conflict.status = "resolved"
    conflict.resolved_at = __import__('datetime').datetime.utcnow()
    
    db.flush()
    
    # Get evidence for response
    evidence_citations = db.query(SourceCitation).filter(
        SourceCitation.conflict_id == conflict.id
    ).all()
    
    evidence = []
    for citation in evidence_citations:
        evidence.append({
            "content_unit_id": citation.content_unit_id,
            "claim_text": citation.claim_text,
            "source_location": citation.source_location or {}
        })
    
    return ConflictSchema(
        id=conflict.id,
        conflict_type=conflict.conflict_type,
        claim_summary=conflict.claim_summary,
        comparison_context=conflict.comparison_context or {},
        status=conflict.status,
        resolution_type=conflict.resolution_type,
        resolution_value=conflict.resolution_value,
        evidence=evidence
    )
