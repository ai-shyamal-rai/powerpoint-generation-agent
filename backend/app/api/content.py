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
from app.models.entities import ContentUnit, ContentUnitTopic
from app.schemas.contracts import ContentUnitList, ContentUnit as ContentUnitSchema

router = APIRouter(tags=["content"])


@router.get("/projects/{project_id}/content-units", response_model=ContentUnitList)
def search_content_units(
    project_id: uuid.UUID,
    q: Optional[str] = Query(None, max_length=500),
    file_asset_id: Optional[uuid.UUID] = None,
    location: Optional[str] = Query(None, max_length=255),
    topic_id: Optional[uuid.UUID] = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Search and filter extracted content.
    
    Supports text search, filtering by file, location, and topic.
    """
    query = db.query(ContentUnit).filter(ContentUnit.project_id == project_id)
    
    # Text search
    if q:
        search_term = f"%{q}%"
        query = query.filter(ContentUnit.text_content.ilike(search_term))
    
    # Filter by file asset
    if file_asset_id:
        query = query.filter(ContentUnit.file_asset_id == file_asset_id)
    
    # Filter by location (search in JSONB)
    if location:
        # Use JSONB containment for location search
        query = query.filter(ContentUnit.source_location["path"].astext.ilike(f"%{location}%"))
    
    # Filter by topic
    if topic_id:
        query = query.join(ContentUnitTopic).filter(ContentUnitTopic.topic_id == topic_id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination and ordering
    content_units = query.order_by(
        ContentUnit.importance.desc().nullslast()
    ).offset(offset).limit(limit).all()
    
    # Build response with topic IDs
    items = []
    for unit in content_units:
        # Get topic assignments
        topic_assignments = db.query(ContentUnitTopic).filter(
            ContentUnitTopic.content_unit_id == unit.id
        ).all()
        
        topic_ids = [ta.topic_id for ta in topic_assignments]
        
        items.append(ContentUnitSchema(
            id=unit.id,
            file_asset_id=unit.file_asset_id,
            unit_type=unit.unit_type,
            text_content=unit.text_content,
            source_location=unit.source_location or {},
            extraction_confidence=float(unit.extraction_confidence) if unit.extraction_confidence is not None else None,
            relevance=float(unit.relevance) if unit.relevance is not None else None,
            importance=float(unit.importance) if unit.importance is not None else None,
            topic_ids=topic_ids
        ))
    
    return ContentUnitList(
        items=items,
        total=total,
        offset=offset,
        limit=limit
    )
