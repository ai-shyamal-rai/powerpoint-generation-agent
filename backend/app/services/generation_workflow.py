import json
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
    SlidePlan,
    SlidePlanItem,
    GeneratedSlide,
    SlideLayoutMapping,
    TemplateLayout,
    Conflict,
    OutputArtifact,
)
from app.services.bedrock_client import generate_text

logger = logging.getLogger(__name__)

# Workflow stages
STAGE_QUEUED = "queued"
STAGE_CONTENT_GENERATION = "content_generation"
STAGE_LAYOUT_MAPPING = "layout_mapping"
STAGE_RENDERING = "rendering"
STAGE_QA = "qa"
STAGE_COMPLETE = "complete"
STAGE_FAILED = "failed"

# Run statuses
STATUS_QUEUED = "queued"
STATUS_RUNNING = "running"
STATUS_FAILED = "failed"
STATUS_COMPLETE = "complete"
STATUS_READY = "ready"

# Maximum retries per stage
MAX_STAGE_RETRIES = 3


def create_generation_run(
    db: Session,
    project_id: uuid.UUID,
    plan_id: uuid.UUID
) -> GenerationRun:
    """
    Create a new generation run.
    
    Args:
        db: Database session
        project_id: Project UUID
        plan_id: Approved slide plan UUID
    
    Returns:
        Created GenerationRun instance
    """
    # Get the next run number
    existing_runs = db.query(GenerationRun).filter(
        GenerationRun.project_id == project_id
    ).count()
    
    run = GenerationRun(
        id=uuid.uuid4(),
        project_id=project_id,
        plan_id=plan_id,
        run_number=existing_runs + 1,
        status=STATUS_QUEUED,
        current_stage=STAGE_QUEUED,
        stage_state={},
        retry_count=0,
        token_usage={}
    )
    
    db.add(run)
    db.flush()
    
    logger.info(f"Created generation run {run.id} for project {project_id}")
    return run


def validate_run_prerequisites(db: Session, project_id: uuid.UUID, plan_id: uuid.UUID) -> List[str]:
    """
    Validate that a generation run can be started.
    
    Args:
        db: Database session
        project_id: Project UUID
        plan_id: Slide plan UUID
    
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    # Check plan exists and is approved
    plan = db.query(SlidePlan).filter(
        SlidePlan.id == plan_id,
        SlidePlan.project_id == project_id
    ).first()
    
    if not plan:
        errors.append("Slide plan not found")
    elif plan.status != "approved":
        errors.append("Slide plan must be approved before generation")
    
    # Check for unresolved conflicts
    unresolved_conflicts = db.query(Conflict).filter(
        Conflict.project_id == project_id,
        Conflict.status == "unresolved"
    ).count()
    
    if unresolved_conflicts > 0:
        errors.append(f"{unresolved_conflicts} unresolved conflicts must be resolved")
    
    return errors


def start_generation(db: Session, run_id: uuid.UUID) -> GenerationRun:
    """
    Start a generation run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
    
    Returns:
        Updated GenerationRun instance
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        raise ValueError(f"Generation run {run_id} not found")
    
    run.status = STATUS_RUNNING
    run.current_stage = STAGE_CONTENT_GENERATION
    run.started_at = datetime.utcnow()
    
    db.flush()
    return run


def get_plan_items(db: Session, plan_id: uuid.UUID) -> List[SlidePlanItem]:
    """
    Get all plan items for a slide plan.
    
    Args:
        db: Database session
        plan_id: Slide plan UUID
    
    Returns:
        List of SlidePlanItem instances ordered by position
    """
    return db.query(SlidePlanItem).filter(
        SlidePlanItem.plan_id == plan_id
    ).order_by(SlidePlanItem.position).all()


def generate_slide_content(
    db: Session,
    run_id: uuid.UUID,
    plan_item: SlidePlanItem,
    template_constraints: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Generate content for a single slide using Bedrock.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        plan_item: Slide plan item to generate content for
        template_constraints: Optional template design constraints
    
    Returns:
        Generated content specification
    """
    system_prompt = """You are an expert presentation content generator. Generate clear, concise, 
and impactful slide content that effectively communicates the key message. 
All factual claims must be supported by the provided evidence. 
Return valid JSON only."""
    
    prompt = f"""Generate content for a presentation slide:

Title: {plan_item.title}
Key Message: {plan_item.key_message}

Supporting Points:
{chr(10).join(f"- {p}" for p in (plan_item.supporting_points or []))}

Return JSON with this structure:
{{
  "title": "<slide title>",
  "subtitle": "<optional subtitle>",
  "body_text": "<main content>",
  "bullet_points": ["<point 1>", "<point 2>"],
  "notes": "<speaker notes>"
}}
"""
    
    if template_constraints:
        prompt += f"\nTemplate Constraints:\n{json.dumps(template_constraints, indent=2)}\n"
    
    try:
        response = generate_text(
            prompt=prompt,
            max_tokens=2048,
            temperature=0.5,
            system_prompt=system_prompt
        )
        
        content_text = response.get("content", "")
        
        # Parse JSON response
        try:
            content = json.loads(content_text)
        except json.JSONDecodeError:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{[\s\S]*\}', content_text)
            if json_match:
                content = json.loads(json_match.group())
            else:
                content = {
                    "title": plan_item.title,
                    "body_text": content_text,
                    "bullet_points": [],
                    "notes": ""
                }
        
        return {
            "content": content,
            "token_usage": response.get("usage", {}),
            "model_id": response.get("model_id")
        }
    except Exception as e:
        logger.error(f"Error generating slide content: {e}")
        raise


def create_generated_slide(
    db: Session,
    run_id: uuid.UUID,
    plan_item: SlidePlanItem,
    slide_number: int,
    generation_specification: Dict[str, Any]
) -> GeneratedSlide:
    """
    Create a generated slide record.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        plan_item: Source plan item
        slide_number: Position in the presentation
        generation_specification: Generated content specification
    
    Returns:
        Created GeneratedSlide instance
    """
    slide = GeneratedSlide(
        id=uuid.uuid4(),
        run_id=run_id,
        plan_item_id=plan_item.id,
        stable_slide_id=plan_item.stable_slide_id,
        slide_number=slide_number,
        generation_specification=generation_specification
    )
    
    db.add(slide)
    db.flush()
    
    return slide


def map_slide_layout(
    db: Session,
    plan_item_id: uuid.UUID,
    layout_id: uuid.UUID,
    pattern_id: Optional[uuid.UUID] = None,
    rationale: str = "",
    confidence: float = 0.8,
    is_override: bool = False
) -> SlideLayoutMapping:
    """
    Create or update a slide layout mapping.
    
    Args:
        db: Database session
        plan_item_id: Plan item UUID
        layout_id: Selected layout UUID
        pattern_id: Optional pattern UUID
        rationale: Mapping rationale
        confidence: Mapping confidence
        is_override: Whether this is a user override
    
    Returns:
        Created or updated SlideLayoutMapping instance
    """
    # Check for existing mapping
    existing = db.query(SlideLayoutMapping).filter(
        SlideLayoutMapping.plan_item_id == plan_item_id
    ).first()
    
    if existing:
        existing.layout_id = layout_id
        existing.pattern_id = pattern_id
        existing.rationale = rationale
        existing.confidence = confidence
        existing.is_override = is_override
        db.flush()
        return existing
    
    mapping = SlideLayoutMapping(
        id=uuid.uuid4(),
        plan_item_id=plan_item_id,
        layout_id=layout_id,
        pattern_id=pattern_id,
        rationale=rationale,
        confidence=confidence,
        is_override=is_override
    )
    
    db.add(mapping)
    db.flush()
    
    return mapping


def update_run_stage(
    db: Session,
    run_id: uuid.UUID,
    stage: str,
    stage_state: Optional[Dict[str, Any]] = None
) -> GenerationRun:
    """
    Update the current stage of a generation run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        stage: New stage name
        stage_state: Optional stage state data
    
    Returns:
        Updated GenerationRun instance
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        raise ValueError(f"Generation run {run_id} not found")
    
    run.current_stage = stage
    
    if stage_state:
        existing_state = run.stage_state or {}
        existing_state.update(stage_state)
        run.stage_state = existing_state
    
    db.flush()
    return run


def complete_run(db: Session, run_id: uuid.UUID) -> GenerationRun:
    """
    Mark a generation run as complete.
    
    Args:
        db: Database session
        run_id: Generation run UUID
    
    Returns:
        Updated GenerationRun instance
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        raise ValueError(f"Generation run {run_id} not found")
    
    run.status = STATUS_COMPLETE
    run.current_stage = STAGE_COMPLETE
    run.completed_at = datetime.utcnow()
    
    db.flush()
    return run


def fail_run(
    db: Session,
    run_id: uuid.UUID,
    failure_details: Dict[str, Any]
) -> GenerationRun:
    """
    Mark a generation run as failed.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        failure_details: Details about the failure
    
    Returns:
        Updated GenerationRun instance
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        raise ValueError(f"Generation run {run_id} not found")
    
    run.status = STATUS_FAILED
    run.current_stage = STAGE_FAILED
    run.failure_details = failure_details
    run.completed_at = datetime.utcnow()
    
    db.flush()
    return run


def increment_retry_count(db: Session, run_id: uuid.UUID) -> int:
    """
    Increment the retry count for a generation run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
    
    Returns:
        New retry count
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        raise ValueError(f"Generation run {run_id} not found")
    
    run.retry_count = (run.retry_count or 0) + 1
    db.flush()
    return run.retry_count


def can_retry_stage(db: Session, run_id: uuid.UUID) -> bool:
    """
    Check if a stage can be retried.
    
    Args:
        db: Database session
        run_id: Generation run UUID
    
    Returns:
        True if retry is allowed
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        return False
    
    return (run.retry_count or 0) < MAX_STAGE_RETRIES


def get_run_with_details(db: Session, run_id: uuid.UUID) -> Optional[Dict[str, Any]]:
    """
    Get a generation run with all related details.
    
    Args:
        db: Database session
        run_id: Generation run UUID
    
    Returns:
        Run details dictionary or None
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        return None
    
    # Get generated slides
    slides = db.query(GeneratedSlide).filter(
        GeneratedSlide.run_id == run_id
    ).order_by(GeneratedSlide.slide_number).all()
    
    # Get output artifacts
    artifacts = db.query(OutputArtifact).filter(
        OutputArtifact.run_id == run_id
    ).all()
    
    return {
        "run": run,
        "slides": slides,
        "artifacts": artifacts
    }


def regenerate_slides(
    db: Session,
    run_id: uuid.UUID,
    stable_slide_ids: List[uuid.UUID]
) -> List[GeneratedSlide]:
    """
    Regenerate specific slides in a run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        stable_slide_ids: List of stable slide IDs to regenerate
    
    Returns:
        List of regenerated slides
    """
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        raise ValueError(f"Generation run {run_id} not found")
    
    # Get existing slides to regenerate
    existing_slides = db.query(GeneratedSlide).filter(
        GeneratedSlide.run_id == run_id,
        GeneratedSlide.stable_slide_id.in_(stable_slide_ids)
    ).all()
    
    regenerated = []
    
    for slide in existing_slides:
        # Get the plan item
        plan_item = db.query(SlidePlanItem).filter(
            SlidePlanItem.id == slide.plan_item_id
        ).first()
        
        if plan_item:
            # Generate new content
            try:
                result = generate_slide_content(db, run_id, plan_item)
                
                # Update the slide
                slide.generation_specification = result.get("content", {})
                db.flush()
                regenerated.append(slide)
            except Exception as e:
                logger.error(f"Failed to regenerate slide {slide.id}: {e}")
    
    return regenerated
