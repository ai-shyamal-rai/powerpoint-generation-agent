import hashlib
import logging
import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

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

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.models.entities import (
    ContentUnit,
    ContentUnitTopic,
    Conflict,
    SourceCitation,
    Topic,
    FileAsset,
)

logger = logging.getLogger(__name__)

# Similarity threshold for detecting duplicate content
DUPLICATE_SIMILARITY_THRESHOLD = 0.85
# Minimum text length to consider for deduplication
MIN_TEXT_LENGTH_FOR_DEDUP = 50


def extract_text_hash(text: str) -> str:
    """Generate a hash for text content."""
    normalized = re.sub(r'\s+', ' ', text.lower().strip())
    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two text strings.
    Uses a simple Jaccard similarity on word sets.
    """
    if not text1 or not text2:
        return 0.0
    
    # Normalize texts
    words1 = set(re.findall(r'\w+', text1.lower()))
    words2 = set(re.findall(r'\w+', text2.lower()))
    
    if not words1 or not words2:
        return 0.0
    
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    return intersection / union if union > 0 else 0.0


def detect_duplicates(db: Session, project_id: uuid.UUID) -> List[Dict[str, Any]]:
    """
    Detect duplicate or near-duplicate content units within a project.
    
    Args:
        db: Database session
        project_id: Project UUID
    
    Returns:
        List of duplicate groups with their content unit IDs
    """
    content_units = db.query(ContentUnit).filter(
        ContentUnit.project_id == project_id,
        ContentUnit.text_content != ""
    ).all()
    
    duplicate_groups: Dict[str, List[uuid.UUID]] = {}
    processed_ids = set()
    
    for i, unit1 in enumerate(content_units):
        if unit1.id in processed_ids:
            continue
        
        if len(unit1.text_content) < MIN_TEXT_LENGTH_FOR_DEDUP:
            continue
        
        group_id = str(uuid.uuid4())
        group_members = [unit1.id]
        processed_ids.add(unit1.id)
        
        for unit2 in content_units[i+1:]:
            if unit2.id in processed_ids:
                continue
            
            if len(unit2.text_content) < MIN_TEXT_LENGTH_FOR_DEDUP:
                continue
            
            similarity = calculate_text_similarity(unit1.text_content, unit2.text_content)
            
            if similarity >= DUPLICATE_SIMILARITY_THRESHOLD:
                group_members.append(unit2.id)
                processed_ids.add(unit2.id)
                
                # Update duplicate_group on the content unit
                unit2.duplicate_group = uuid.UUID(group_id)
        
        if len(group_members) > 1:
            # Update first unit's duplicate_group
            unit1.duplicate_group = uuid.UUID(group_id)
            duplicate_groups[group_id] = group_members
    
    db.flush()
    
    return [
        {"group_id": group_id, "content_unit_ids": ids}
        for group_id, ids in duplicate_groups.items()
    ]


def detect_conflicts(db: Session, project_id: uuid.UUID) -> List[Conflict]:
    """
    Detect conflicting claims within extracted content.
    
    Args:
        db: Database session
        project_id: Project UUID
    
    Returns:
        List of detected conflicts
    """
    conflicts = []
    
    # Look for numeric conflicts - same metric with different values
    content_units = db.query(ContentUnit).filter(
        ContentUnit.project_id == project_id,
        ContentUnit.unit_type.in_(["table", "chart", "metric"])
    ).all()
    
    # Group by potential metric names (simplified detection)
    metric_pattern = re.compile(r'([\d,]+\.?\d*)\s*([%$€£]?)\s*([a-zA-Z\s]+)')
    
    extracted_metrics: Dict[str, List[Tuple[ContentUnit, float, str]]] = {}
    
    for unit in content_units:
        matches = metric_pattern.findall(unit.text_content)
        for match in matches:
            try:
                value = float(match[0].replace(',', ''))
                unit_symbol = match[1]
                metric_name = match[2].strip().lower()
                
                if metric_name:
                    key = f"{metric_name}_{unit_symbol}"
                    if key not in extracted_metrics:
                        extracted_metrics[key] = []
                    extracted_metrics[key].append((unit, value, unit_symbol))
            except ValueError:
                continue
    
    # Check for conflicts in metrics
    for metric_key, entries in extracted_metrics.items():
        if len(entries) < 2:
            continue
        
        values = [e[1] for e in entries]
        # Check if values differ by more than 5%
        max_val = max(values)
        min_val = min(values)
        
        if max_val > 0 and (max_val - min_val) / max_val > 0.05:
            # Create conflict record
            conflict = Conflict(
                id=uuid.uuid4(),
                project_id=project_id,
                conflict_type="numeric_discrepancy",
                claim_summary=f"Conflicting values for metric: {metric_key}",
                comparison_context={
                    "metric_name": metric_key,
                    "values": [
                        {
                            "content_unit_id": str(e[0].id),
                            "value": e[1],
                            "unit": e[2],
                            "source_location": e[0].source_location
                        }
                        for e in entries
                    ]
                },
                status="unresolved"
            )
            db.add(conflict)
            conflicts.append(conflict)
            
            # Create source citations for evidence
            for entry in entries:
                citation = SourceCitation(
                    id=uuid.uuid4(),
                    project_id=project_id,
                    content_unit_id=entry[0].id,
                    conflict_id=conflict.id,
                    claim_text=f"{metric_key}: {entry[1]}{entry[2]}",
                    provenance_type="source-supported",
                    source_location=entry[0].source_location
                )
                db.add(citation)
    
    db.flush()
    return conflicts


def classify_content_relevance(
    db: Session,
    project_id: uuid.UUID,
    purpose: Optional[str] = None,
    audience: Optional[str] = None
) -> List[ContentUnit]:
    """
    Classify content units by relevance to project purpose and audience.
    
    Args:
        db: Database session
        project_id: Project UUID
        purpose: Project purpose text
        audience: Target audience description
    
    Returns:
        Updated content units with relevance scores
    """
    content_units = db.query(ContentUnit).filter(
        ContentUnit.project_id == project_id
    ).all()
    
    # Simple keyword-based relevance scoring
    # In production, this would use embeddings or LLM-based classification
    purpose_keywords = set()
    audience_keywords = set()
    
    if purpose:
        purpose_keywords = set(re.findall(r'\b[a-zA-Z]{4,}\b', purpose.lower()))
    if audience:
        audience_keywords = set(re.findall(r'\b[a-zA-Z]{4,}\b', audience.lower()))
    
    all_keywords = purpose_keywords | audience_keywords
    
    for unit in content_units:
        if not unit.text_content:
            continue
        
        unit_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', unit.text_content.lower()))
        
        if all_keywords:
            overlap = len(unit_words & all_keywords)
            relevance = min(overlap / min(len(all_keywords), 10), 1.0)
            unit.relevance = round(relevance, 4)
        else:
            unit.relevance = 0.5  # Default neutral relevance
    
    db.flush()
    return content_units


def assign_topics(
    db: Session,
    project_id: uuid.UUID,
    content_unit_id: uuid.UUID,
    topic_ids: List[uuid.UUID],
    confidence: Optional[float] = None
) -> List[ContentUnitTopic]:
    """
    Assign topics to a content unit.
    
    Args:
        db: Database session
        project_id: Project UUID
        content_unit_id: Content unit UUID
        topic_ids: List of topic UUIDs to assign
        confidence: Optional confidence score for all assignments
    
    Returns:
        List of created topic assignments
    """
    # Remove existing assignments
    db.query(ContentUnitTopic).filter(
        ContentUnitTopic.content_unit_id == content_unit_id
    ).delete()
    
    assignments = []
    for topic_id in topic_ids:
        # Verify topic belongs to project
        topic = db.query(Topic).filter(
            Topic.id == topic_id,
            Topic.project_id == project_id
        ).first()
        
        if topic:
            assignment = ContentUnitTopic(
                content_unit_id=content_unit_id,
                topic_id=topic_id,
                confidence=confidence
            )
            db.add(assignment)
            assignments.append(assignment)
    
    db.flush()
    return assignments


def search_content_units(
    db: Session,
    project_id: uuid.UUID,
    query: Optional[str] = None,
    file_asset_id: Optional[uuid.UUID] = None,
    location: Optional[str] = None,
    topic_id: Optional[uuid.UUID] = None,
    offset: int = 0,
    limit: int = 25
) -> Tuple[List[ContentUnit], int]:
    """
    Search and filter content units.
    
    Args:
        db: Database session
        project_id: Project UUID
        query: Text search query
        file_asset_id: Filter by source file
        location: Filter by source location
        topic_id: Filter by topic
        offset: Pagination offset
        limit: Maximum results
    
    Returns:
        Tuple of (content units list, total count)
    """
    q = db.query(ContentUnit).filter(ContentUnit.project_id == project_id)
    
    if query:
        search_term = f"%{query}%"
        q = q.filter(ContentUnit.text_content.ilike(search_term))
    
    if file_asset_id:
        q = q.filter(ContentUnit.file_asset_id == file_asset_id)
    
    if location:
        # Search within JSONB source_location
        q = q.filter(ContentUnit.source_location["path"].astext.ilike(f"%{location}%"))
    
    if topic_id:
        # Join through topic assignments
        q = q.join(ContentUnitTopic).filter(ContentUnitTopic.topic_id == topic_id)
    
    total = q.count()
    
    content_units = q.order_by(ContentUnit.importance.desc().nullslast()).offset(offset).limit(limit).all()
    
    return content_units, total


def get_content_unit_with_topics(db: Session, content_unit_id: uuid.UUID) -> Optional[Dict[str, Any]]:
    """
    Get a content unit with its topic IDs.
    
    Args:
        db: Database session
        content_unit_id: Content unit UUID
    
    Returns:
        Content unit dict with topic_ids included
    """
    unit = db.query(ContentUnit).filter(ContentUnit.id == content_unit_id).first()
    if not unit:
        return None
    
    topic_assignments = db.query(ContentUnitTopic).filter(
        ContentUnitTopic.content_unit_id == content_unit_id
    ).all()
    
    topic_ids = [ta.topic_id for ta in topic_assignments]
    
    return {
        "id": unit.id,
        "file_asset_id": unit.file_asset_id,
        "unit_type": unit.unit_type,
        "text_content": unit.text_content,
        "source_location": unit.source_location,
        "extraction_confidence": float(unit.extraction_confidence) if unit.extraction_confidence is not None else None,
        "relevance": float(unit.relevance) if unit.relevance is not None else None,
        "importance": float(unit.importance) if unit.importance is not None else None,
        "topic_ids": topic_ids
    }


def resolve_conflict(
    db: Session,
    conflict_id: uuid.UUID,
    resolution_type: str,
    content_unit_id: Optional[uuid.UUID] = None,
    corrected_value: Optional[str] = None
) -> Optional[Conflict]:
    """
    Resolve a conflict with user decision.
    
    Args:
        db: Database session
        conflict_id: Conflict UUID
        resolution_type: Type of resolution (select_source, corrected_value, remove_claim)
        content_unit_id: Selected content unit for select_source resolution
        corrected_value: Corrected value for corrected_value resolution
    
    Returns:
        Updated conflict or None if not found
    """
    conflict = db.query(Conflict).filter(Conflict.id == conflict_id).first()
    if not conflict:
        return None
    
    conflict.resolution_type = resolution_type
    conflict.status = "resolved"
    conflict.resolved_at = datetime.utcnow()
    
    if resolution_type == "select_source" and content_unit_id:
        conflict.resolution_value = str(content_unit_id)
    elif resolution_type == "corrected_value" and corrected_value:
        conflict.resolution_value = corrected_value
    elif resolution_type == "remove_claim":
        conflict.resolution_value = "removed"
    
    db.flush()
    return conflict
