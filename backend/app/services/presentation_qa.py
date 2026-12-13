import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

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

from app.models.entities import (
    GenerationRun,
    GeneratedSlide,
    QAFinding,
    OutputArtifact,
)

logger = logging.getLogger(__name__)

# QA Finding categories
CATEGORY_INTEGRITY = "integrity"
CATEGORY_OVERFLOW = "overflow"
CATEGORY_GROUNDING = "grounding"
CATEGORY_READABILITY = "readability"
CATEGORY_FORMATTING = "formatting"
CATEGORY_COMPLETENESS = "completeness"

# Severity levels
SEVERITY_INFO = "info"
SEVERITY_LOW = "low"
SEVERITY_MEDIUM = "medium"
SEVERITY_HIGH = "high"
SEVERITY_CRITICAL = "critical"

# QA thresholds
MIN_FONT_SIZE = 8.0
MAX_TEXT_LENGTH_PER_SLIDE = 2000
MAX_BULLET_POINTS = 8
MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 100


def create_qa_finding(
    db: Session,
    run_id: uuid.UUID,
    category: str,
    severity: str,
    message: str,
    generated_slide_id: Optional[uuid.UUID] = None,
    details: Optional[Dict[str, Any]] = None
) -> QAFinding:
    """
    Create a QA finding record.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        category: Finding category
        severity: Finding severity
        message: User-readable message
        generated_slide_id: Optional affected slide
        details: Optional diagnostic details
    
    Returns:
        Created QAFinding instance
    """
    finding = QAFinding(
        id=uuid.uuid4(),
        run_id=run_id,
        generated_slide_id=generated_slide_id,
        category=category,
        severity=severity,
        message=message,
        details=details or {},
        created_at=datetime.utcnow()
    )
    
    db.add(finding)
    db.flush()
    
    logger.info(f"Created QA finding {finding.id}: [{severity}] {category} - {message}")
    return finding


def check_slide_completeness(
    db: Session,
    run_id: uuid.UUID,
    slide: GeneratedSlide
) -> List[QAFinding]:
    """
    Check if a slide has all required content.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        slide: GeneratedSlide to check
    
    Returns:
        List of QA findings
    """
    findings = []
    spec = slide.generation_specification or {}
    
    # Check for title
    title = spec.get("title", "")
    if not title or len(title.strip()) < MIN_TITLE_LENGTH:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_COMPLETENESS,
            severity=SEVERITY_HIGH,
            message=f"Slide {slide.slide_number} has missing or too short title",
            generated_slide_id=slide.id,
            details={"title_length": len(title) if title else 0}
        )
        findings.append(finding)
    
    # Check for body content
    body_text = spec.get("body_text", "")
    bullet_points = spec.get("bullet_points", [])
    
    if not body_text and not bullet_points:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_COMPLETENESS,
            severity=SEVERITY_MEDIUM,
            message=f"Slide {slide.slide_number} has no body content",
            generated_slide_id=slide.id,
            details={}
        )
        findings.append(finding)
    
    return findings


def check_text_overflow(
    db: Session,
    run_id: uuid.UUID,
    slide: GeneratedSlide
) -> List[QAFinding]:
    """
    Check for text overflow issues.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        slide: GeneratedSlide to check
    
    Returns:
        List of QA findings
    """
    findings = []
    spec = slide.generation_specification or {}
    
    # Calculate total text length
    total_length = 0
    
    title = spec.get("title", "")
    total_length += len(title)
    
    subtitle = spec.get("subtitle", "")
    total_length += len(subtitle)
    
    body_text = spec.get("body_text", "")
    total_length += len(body_text)
    
    bullet_points = spec.get("bullet_points", [])
    for point in bullet_points:
        total_length += len(str(point))
    
    if total_length > MAX_TEXT_LENGTH_PER_SLIDE:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_OVERFLOW,
            severity=SEVERITY_MEDIUM,
            message=f"Slide {slide.slide_number} has excessive text ({total_length} chars)",
            generated_slide_id=slide.id,
            details={"total_chars": total_length, "limit": MAX_TEXT_LENGTH_PER_SLIDE}
        )
        findings.append(finding)
    
    # Check bullet point count
    if len(bullet_points) > MAX_BULLET_POINTS:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_OVERFLOW,
            severity=SEVERITY_LOW,
            message=f"Slide {slide.slide_number} has too many bullet points ({len(bullet_points)})",
            generated_slide_id=slide.id,
            details={"bullet_count": len(bullet_points), "limit": MAX_BULLET_POINTS}
        )
        findings.append(finding)
    
    return findings


def check_title_length(
    db: Session,
    run_id: uuid.UUID,
    slide: GeneratedSlide
) -> List[QAFinding]:
    """
    Check title length constraints.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        slide: GeneratedSlide to check
    
    Returns:
        List of QA findings
    """
    findings = []
    spec = slide.generation_specification or {}
    
    title = spec.get("title", "")
    
    if len(title) > MAX_TITLE_LENGTH:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_FORMATTING,
            severity=SEVERITY_LOW,
            message=f"Slide {slide.slide_number} title is too long ({len(title)} chars)",
            generated_slide_id=slide.id,
            details={"title_length": len(title), "limit": MAX_TITLE_LENGTH}
        )
        findings.append(finding)
    
    return findings


def check_content_grounding(
    db: Session,
    run_id: uuid.UUID,
    slide: GeneratedSlide,
    evidence_ids: List[uuid.UUID]
) -> List[QAFinding]:
    """
    Check if slide content is properly grounded in evidence.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        slide: GeneratedSlide to check
        evidence_ids: List of evidence content unit IDs
    
    Returns:
        List of QA findings
    """
    findings = []
    spec = slide.generation_specification or {}
    
    # Check if evidence is referenced
    citations = spec.get("evidence_citations", [])
    
    if evidence_ids and not citations:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_GROUNDING,
            severity=SEVERITY_MEDIUM,
            message=f"Slide {slide.slide_number} has no evidence citations despite available evidence",
            generated_slide_id=slide.id,
            details={"available_evidence": len(evidence_ids)}
        )
        findings.append(finding)
    
    return findings


def run_slide_qa(
    db: Session,
    run_id: uuid.UUID,
    slide: GeneratedSlide,
    evidence_ids: Optional[List[uuid.UUID]] = None
) -> List[QAFinding]:
    """
    Run all QA checks for a single slide.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        slide: GeneratedSlide to check
        evidence_ids: Optional list of evidence IDs
    
    Returns:
        List of all QA findings for the slide
    """
    all_findings = []
    
    all_findings.extend(check_slide_completeness(db, run_id, slide))
    all_findings.extend(check_text_overflow(db, run_id, slide))
    all_findings.extend(check_title_length(db, run_id, slide))
    
    if evidence_ids:
        all_findings.extend(check_content_grounding(db, run_id, slide, evidence_ids))
    
    return all_findings


def run_package_qa(
    db: Session,
    run_id: uuid.UUID,
    slides: List[GeneratedSlide]
) -> List[QAFinding]:
    """
    Run package-level QA checks.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        slides: List of generated slides
    
    Returns:
        List of package-level QA findings
    """
    findings = []
    
    # Check slide count
    if len(slides) == 0:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_INTEGRITY,
            severity=SEVERITY_CRITICAL,
            message="Presentation has no slides",
            generated_slide_id=None,
            details={}
        )
        findings.append(finding)
    
    # Check for duplicate titles
    titles = []
    for slide in slides:
        spec = slide.generation_specification or {}
        title = spec.get("title", "")
        if title:
            titles.append((slide.id, title))
    
    seen_titles = set()
    for slide_id, title in titles:
        title_lower = title.lower().strip()
        if title_lower in seen_titles:
            finding = create_qa_finding(
                db=db,
                run_id=run_id,
                category=CATEGORY_INTEGRITY,
                severity=SEVERITY_LOW,
                message=f"Duplicate slide title detected: '{title}'",
                generated_slide_id=slide_id,
                details={"title": title}
            )
            findings.append(finding)
        seen_titles.add(title_lower)
    
    # Check slide ordering
    slide_numbers = [s.slide_number for s in slides]
    expected_numbers = list(range(1, len(slides) + 1))
    
    if slide_numbers != expected_numbers:
        finding = create_qa_finding(
            db=db,
            run_id=run_id,
            category=CATEGORY_INTEGRITY,
            severity=SEVERITY_MEDIUM,
            message="Slide numbering is not sequential",
            generated_slide_id=None,
            details={"actual_numbers": slide_numbers, "expected_numbers": expected_numbers}
        )
        findings.append(finding)
    
    return findings


def run_full_qa(
    db: Session,
    run_id: uuid.UUID,
    evidence_map: Optional[Dict[uuid.UUID, List[uuid.UUID]]] = None
) -> Dict[str, Any]:
    """
    Run full QA for a generation run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        evidence_map: Optional mapping of slide_id to evidence IDs
    
    Returns:
        QA summary dictionary
    """
    # Get all slides for the run
    slides = db.query(GeneratedSlide).filter(
        GeneratedSlide.run_id == run_id
    ).order_by(GeneratedSlide.slide_number).all()
    
    all_findings = []
    
    # Run slide-level QA
    for slide in slides:
        evidence_ids = []
        if evidence_map and slide.id in evidence_map:
            evidence_ids = evidence_map[slide.id]
        
        findings = run_slide_qa(db, run_id, slide, evidence_ids)
        all_findings.extend(findings)
    
    # Run package-level QA
    package_findings = run_package_qa(db, run_id, slides)
    all_findings.extend(package_findings)
    
    # Calculate summary
    severity_counts = {}
    category_counts = {}
    
    for finding in all_findings:
        severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
        category_counts[finding.category] = category_counts.get(finding.category, 0) + 1
    
    # Determine overall status
    critical_count = severity_counts.get(SEVERITY_CRITICAL, 0)
    high_count = severity_counts.get(SEVERITY_HIGH, 0)
    
    if critical_count > 0:
        overall_status = "failed"
    elif high_count > 3:
        overall_status = "needs_review"
    elif high_count > 0:
        overall_status = "acceptable"
    else:
        overall_status = "passed"
    
    db.flush()
    
    return {
        "run_id": str(run_id),
        "overall_status": overall_status,
        "total_findings": len(all_findings),
        "severity_counts": severity_counts,
        "category_counts": category_counts,
        "slides_checked": len(slides)
    }


def get_qa_findings_for_run(
    db: Session,
    run_id: uuid.UUID,
    severity_filter: Optional[str] = None,
    category_filter: Optional[str] = None
) -> List[QAFinding]:
    """
    Get QA findings for a run with optional filters.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        severity_filter: Optional severity filter
        category_filter: Optional category filter
    
    Returns:
        List of QA findings
    """
    query = db.query(QAFinding).filter(QAFinding.run_id == run_id)
    
    if severity_filter:
        query = query.filter(QAFinding.severity == severity_filter)
    
    if category_filter:
        query = query.filter(QAFinding.category == category_filter)
    
    return query.order_by(QAFinding.created_at).all()


def get_qa_summary(db: Session, run_id: uuid.UUID) -> Dict[str, Any]:
    """
    Get a summary of QA findings for a run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
    
    Returns:
        Summary dictionary
    """
    findings = db.query(QAFinding).filter(QAFinding.run_id == run_id).all()
    
    severity_counts = {}
    category_counts = {}
    
    for finding in findings:
        severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
        category_counts[finding.category] = category_counts.get(finding.category, 0) + 1
    
    return {
        "run_id": str(run_id),
        "total_findings": len(findings),
        "severity_counts": severity_counts,
        "category_counts": category_counts
    }


def check_artifact_integrity(
    db: Session,
    artifact_id: uuid.UUID,
    content: bytes
) -> Dict[str, Any]:
    """
    Check the integrity of an output artifact.
    
    Args:
        db: Database session
        artifact_id: Artifact UUID
        content: Binary content of the artifact
    
    Returns:
        Integrity check result
    """
    artifact = db.query(OutputArtifact).filter(OutputArtifact.id == artifact_id).first()
    if not artifact:
        return {"valid": False, "error": "Artifact not found"}
    
    issues = []
    
    # Check minimum size
    if len(content) < 1024:
        issues.append("File is too small to be valid")
    
    # Check ZIP signature for PPTX
    if artifact.artifact_type == "pptx":
        if content[:4] != b'PK\x03\x04':
            issues.append("Invalid PPTX format - not a valid ZIP archive")
        else:
            # Check for required Office parts
            if b'[Content_Types]' not in content[:50000]:
                issues.append("Invalid PPTX structure - missing Content_Types")
    
    # Update artifact status
    if issues:
        artifact.integrity_status = "failed"
        artifact.readiness_status = "not_ready"
    else:
        artifact.integrity_status = "passed"
    
    db.flush()
    
    return {
        "artifact_id": str(artifact_id),
        "valid": len(issues) == 0,
        "issues": issues
    }
