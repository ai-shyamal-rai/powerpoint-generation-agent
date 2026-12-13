from pydantic import ConfigDict
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Union
from uuid import UUID

from pydantic import BaseModel, Field
from pydantic import field_validator as field_validator
# AGENTIC_SDLC_LENIENT_RESPONSE: output models take the database's values in
# the type they declare. Pydantic v2 refuses a date / number / UUID for a `str`
# field, 2.5 for an `int`, a timestamp for a `date`, JSON text for a list or a
# dict; PostgreSQL hands back Decimal and timezone-aware datetimes where SQLite
# did not. Each of those was a 500 on a GET. Request models are not touched.
def _agentic_lenient_value(cls, name, value):
    import datetime as _dt
    import decimal as _decimal
    import enum as _enum
    import json as _json
    import types as _types
    import typing as _typing
    import uuid as _uuid

    if value is None:
        return value
    field = getattr(cls, "model_fields", {}).get(name)
    if field is None:
        return value
    target = field.annotation
    if _typing.get_origin(target) in (_typing.Union, getattr(_types, "UnionType", None)):
        options = [a for a in _typing.get_args(target) if a is not type(None)]
        if len(options) != 1:
            return value
        target = options[0]
    origin = _typing.get_origin(target) or target
    try:
        if target is str and not isinstance(value, str):
            if isinstance(value, _enum.Enum):
                value = value.value
            if isinstance(value, (_dt.date, _dt.time)):
                return value.isoformat()
            if isinstance(value, (int, float, _decimal.Decimal, _uuid.UUID)) and not isinstance(value, bool):
                return str(value)
            return value
        if target is int and isinstance(value, (float, _decimal.Decimal)) and not isinstance(value, bool):
            return int(round(value))
        if target is _dt.date and isinstance(value, _dt.datetime):
            return value.date()
        if target is _dt.datetime and isinstance(value, _dt.date) and not isinstance(value, _dt.datetime):
            return _dt.datetime.combine(value, _dt.time())
        if origin in (list, tuple, set) and isinstance(value, str):
            parsed = _json.loads(value)
            return parsed if isinstance(parsed, list) else value
        if origin is dict and isinstance(value, str):
            parsed = _json.loads(value)
            return parsed if isinstance(parsed, dict) else value
    except Exception:
        return value
    return value


# --- Request Schemas ---

class ProjectSettingsCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    purpose: Optional[str] = Field(None, max_length=5000)
    audience: Optional[str] = Field(None, max_length=2000)
    desired_slide_min: Optional[int] = Field(None, ge=1, le=100)
    desired_slide_max: Optional[int] = Field(None, ge=1, le=100)
    tone: Optional[str] = Field(None, max_length=100)
    language: str = Field(default="English", max_length=40)
    presentation_type: Optional[str] = Field(None, max_length=100)
    must_include_topics: List[str] = Field(default_factory=list, max_length=255)
    exclusions: List[str] = Field(default_factory=list, max_length=255)
    appendix_preference: bool = Field(default=False)


class ProjectCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=10000)
    settings: Optional[ProjectSettingsCreate] = None


class ConflictResolution(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    resolution_type: Literal["select_source", "corrected_value", "remove_claim"]
    content_unit_id: Optional[UUID] = None
    corrected_value: Optional[str] = Field(None, max_length=5000)


class SlideOutlineItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    stable_slide_id: UUID
    position: int = Field(..., ge=1)
    title: str = Field(..., min_length=1, max_length=500)
    key_message: str = Field(..., max_length=5000)
    supporting_points: List[str] = Field(default_factory=list, max_length=2000)
    evidence_content_unit_ids: List[UUID] = Field(default_factory=list)
    visual_type: Optional[str] = Field(None, max_length=100)
    proposed_pattern_id: Optional[UUID] = None


class OutlineUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slides: List[SlideOutlineItem]


class LayoutOverride(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    layout_id: UUID


class GenerationStart(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    plan_id: UUID


class RegenerateSlides(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    stable_slide_ids: List[UUID] = Field(..., min_length=1)


class PatternCorrection(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    corrected_label: str = Field(..., min_length=1, max_length=255)


# --- Response Schemas ---

class Project(BaseModel):
    id: Optional[UUID] = None
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    settings: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ProjectList(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: Optional[List[Project]] = None
    total: Optional[int] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class FileAsset(BaseModel):
    id: UUID
    project_id: UUID
    role: Literal["template", "source"]
    filename: str
    file_format: Literal["pptx", "docx"]
    size_bytes: int
    processing_status: str
    warnings: List[str] = Field(default_factory=list)

    class Config:
        from_attributes = True


class Artifact(BaseModel):
    id: Optional[UUID] = None
    artifact_type: Optional[Literal["pptx", "traceability_report"]] = None
    filename: Optional[str] = None
    readiness_status: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ProjectDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    project: Optional[Project] = None
    files: Optional[List[FileAsset]] = None
    output_versions: Optional[List[Artifact]] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class Layout(BaseModel):
    id: Optional[UUID] = None
    layout_key: Optional[str] = None
    name: Optional[str] = None
    placeholder_data: List[Dict[str, Any]] = None
    style_constraints: Dict[str, Any] = None
    reference_slide_id: Optional[str] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class Pattern(BaseModel):
    id: Optional[UUID] = None
    detected_label: Optional[str] = None
    corrected_label: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class TemplateProfile(BaseModel):
    id: Optional[UUID] = None
    analysis_status: Optional[str] = None
    slide_width: Optional[float] = None
    slide_height: Optional[float] = None
    theme_metadata: Dict[str, Any] = Field(default_factory=dict)
    master_metadata: List[Dict[str, Any]] = Field(default_factory=list)
    design_constraints: Dict[str, Any] = Field(default_factory=dict)
    layouts: Optional[List[Layout]] = None
    patterns: Optional[List[Pattern]] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ContentUnit(BaseModel):
    id: Optional[UUID] = None
    file_asset_id: Optional[UUID] = None
    unit_type: Optional[str] = None
    text_content: Optional[str] = None
    source_location: Dict[str, Any] = None
    extraction_confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    relevance: Optional[float] = Field(None, ge=0.0, le=1.0)
    importance: Optional[float] = Field(None, ge=0.0, le=1.0)
    topic_ids: Optional[List[UUID]] = Field(default_factory=list)

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ContentUnitList(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: Optional[List[ContentUnit]] = None
    total: Optional[int] = None
    offset: Optional[int] = None
    limit: Optional[int] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ConflictEvidence(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    content_unit_id: Optional[UUID] = None
    claim_text: Optional[str] = None
    source_location: Dict[str, Any] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class Conflict(BaseModel):
    id: Optional[UUID] = None
    conflict_type: Optional[str] = None
    claim_summary: Optional[str] = None
    comparison_context: Dict[str, Any] = Field(default_factory=dict)
    status: Optional[str] = None
    resolution_type: Optional[str] = None
    resolution_value: Optional[str] = None
    evidence: Optional[List[ConflictEvidence]] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ConflictList(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: Optional[List[Conflict]] = None
    total: Optional[int] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class SlideOutlineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    stable_slide_id: Optional[UUID] = None
    position: Optional[int] = None
    title: Optional[str] = None
    key_message: Optional[str] = None
    supporting_points: Optional[List[str]] = Field(default_factory=list)
    evidence_content_unit_ids: Optional[List[UUID]] = Field(default_factory=list)
    layout_mapping: Optional[Dict[str, Any]] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class Outline(BaseModel):
    id: Optional[UUID] = None
    version: Optional[int] = None
    status: Optional[Literal["draft", "approved"]] = None
    approved_at: Optional[datetime] = None
    slides: Optional[List[SlideOutlineResponse]] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class LayoutMapping(BaseModel):
    plan_item_id: Optional[UUID] = None
    layout_id: Optional[UUID] = None
    pattern_id: Optional[UUID] = None
    rationale: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    is_override: Optional[bool] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class Run(BaseModel):
    id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    plan_id: Optional[UUID] = None
    run_number: Optional[int] = None
    status: Optional[str] = None
    current_stage: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class RunList(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: Optional[List[Run]] = None
    total: Optional[int] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class GeneratedSlideDetail(BaseModel):
    id: Optional[UUID] = None
    stable_slide_id: Optional[UUID] = None
    slide_number: Optional[int] = None
    preview_storage_key: Optional[str] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class QAFindingDetail(BaseModel):
    id: Optional[UUID] = None
    category: Optional[str] = None
    severity: Optional[str] = None
    message: Optional[str] = None
    details: Dict[str, Any] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class RunDetail(BaseModel):
    id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    plan_id: Optional[UUID] = None
    run_number: Optional[int] = None
    status: Optional[str] = None
    current_stage: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    slides: Optional[List[GeneratedSlideDetail]] = None
    findings: Optional[List[QAFindingDetail]] = None
    artifacts: Optional[List[Artifact]] = None

    class Config:
        from_attributes = True

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class WorkflowStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    status: Optional[str] = None
    message: Optional[str] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class DeletionStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    status: Optional[str] = None
    message: Optional[str] = None

    @field_validator("*", mode="before")
    @classmethod
    def _agentic_lenient(cls, value, info):
        return _agentic_lenient_value(cls, info.field_name, value)


class ErrorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    detail: str


class TraceabilityReport(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    project_id: UUID
    run_id: UUID
    generated_at: datetime
    slides: List[Dict[str, Any]]
    citations: List[Dict[str, Any]]
