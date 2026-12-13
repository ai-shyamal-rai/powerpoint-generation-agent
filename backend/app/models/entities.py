import uuid
from datetime import datetime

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

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Project(Base):
    __tablename__ = "presentation_projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(40), nullable=False, default="setup")
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    deletion_status = Column(String(30), nullable=False, default="active")

    settings = relationship("ProjectSettings", back_populates="project", uselist=False, cascade="all, delete-orphan")
    file_assets = relationship("FileAsset", back_populates="project", cascade="all, delete-orphan")
    template_profiles = relationship("TemplateProfile", back_populates="project", cascade="all, delete-orphan")
    content_units = relationship("ContentUnit", back_populates="project", cascade="all, delete-orphan")
    topics = relationship("Topic", back_populates="project", cascade="all, delete-orphan")
    conflicts = relationship("Conflict", back_populates="project", cascade="all, delete-orphan")
    slide_plans = relationship("SlidePlan", back_populates="project", cascade="all, delete-orphan")
    generation_runs = relationship("GenerationRun", back_populates="project", cascade="all, delete-orphan")
    output_artifacts = relationship("OutputArtifact", back_populates="project", cascade="all, delete-orphan")


class ProjectSettings(Base):
    __tablename__ = "presentation_project_settings"

    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), primary_key=True)
    purpose = Column(Text, nullable=True)
    audience = Column(Text, nullable=True)
    desired_slide_min = Column(Integer, nullable=True)
    desired_slide_max = Column(Integer, nullable=True)
    tone = Column(String(100), nullable=True)
    language = Column(String(40), nullable=False, default="English")
    presentation_type = Column(String(100), nullable=True)
    must_include_topics = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    exclusions = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    appendix_preference = Column(Boolean, nullable=False, default=False)
    source_file_limit = Column(Integer, nullable=False, default=10)
    source_page_limit = Column(Integer, nullable=False, default=150)
    retention_days = Column(Integer, nullable=False, default=30)
    minimum_font_size = Column(Numeric(5, 2), nullable=True)

    project = relationship("Project", back_populates="settings")


class FileAsset(Base):
    __tablename__ = "presentation_file_assets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)
    filename = Column(String(255), nullable=False)
    file_format = Column(String(10), nullable=False)
    size_bytes = Column(BigInteger, nullable=False)
    sha256 = Column(String(64), nullable=False)
    storage_key = Column(Text, nullable=False)
    processing_status = Column(String(30), nullable=False, default="uploaded")
    warnings = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    uploaded_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    project = relationship("Project", back_populates="file_assets")
    template_profile = relationship("TemplateProfile", back_populates="file_asset", uselist=False, cascade="all, delete-orphan")
    content_units = relationship("ContentUnit", back_populates="file_asset", cascade="all, delete-orphan")
    extracted_assets = relationship("ExtractedAsset", back_populates="file_asset", cascade="all, delete-orphan")


class TemplateProfile(Base):
    __tablename__ = "presentation_template_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    file_asset_id = Column(UUID(as_uuid=True), ForeignKey("presentation_file_assets.id", ondelete="CASCADE"), nullable=False, unique=True)
    slide_width = Column(Numeric(12, 4), nullable=True)
    slide_height = Column(Numeric(12, 4), nullable=True)
    theme_metadata = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    master_metadata = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    design_constraints = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    representative_slides = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    analysis_status = Column(String(30), nullable=False, default="pending")
    analysed_at = Column(DateTime(timezone=True), nullable=True)

    project = relationship("Project", back_populates="template_profiles")
    file_asset = relationship("FileAsset", back_populates="template_profile")
    layouts = relationship("TemplateLayout", back_populates="profile", cascade="all, delete-orphan")
    patterns = relationship("SlidePattern", back_populates="profile", cascade="all, delete-orphan")


class TemplateLayout(Base):
    __tablename__ = "presentation_template_layouts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    profile_id = Column(UUID(as_uuid=True), ForeignKey("presentation_template_profiles.id", ondelete="CASCADE"), nullable=False)
    layout_key = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    placeholder_data = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    style_constraints = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    reference_slide_id = Column(String(255), nullable=True)

    profile = relationship("TemplateProfile", back_populates="layouts")
    layout_mappings = relationship("SlideLayoutMapping", back_populates="layout", cascade="all, delete-orphan")


class SlidePattern(Base):
    __tablename__ = "presentation_slide_patterns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    profile_id = Column(UUID(as_uuid=True), ForeignKey("presentation_template_profiles.id", ondelete="CASCADE"), nullable=False)
    layout_id = Column(UUID(as_uuid=True), ForeignKey("presentation_template_layouts.id", ondelete="SET NULL"), nullable=True)
    detected_label = Column(String(255), nullable=False)
    corrected_label = Column(String(255), nullable=True)
    confidence = Column(Numeric(5, 4), nullable=True)
    representative_slide_id = Column(String(255), nullable=True)

    profile = relationship("TemplateProfile", back_populates="patterns")
    layout = relationship("TemplateLayout")
    plan_items = relationship("SlidePlanItem", back_populates="proposed_pattern")
    layout_mappings = relationship("SlideLayoutMapping", back_populates="pattern")


class ContentUnit(Base):
    __tablename__ = "presentation_content_units"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    file_asset_id = Column(UUID(as_uuid=True), ForeignKey("presentation_file_assets.id", ondelete="CASCADE"), nullable=False)
    unit_type = Column(String(40), nullable=False)
    text_content = Column(Text, nullable=False, default="")
    source_location = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    extraction_confidence = Column(Numeric(5, 4), nullable=True)
    relevance = Column(Numeric(5, 4), nullable=True)
    importance = Column(Numeric(5, 4), nullable=True)
    duplicate_group = Column(UUID(as_uuid=True), nullable=True)
    disposition = Column(String(30), nullable=False, default="unreviewed")
    omission_reason = Column(String(255), nullable=True)

    project = relationship("Project", back_populates="content_units")
    file_asset = relationship("FileAsset", back_populates="content_units")
    extracted_assets = relationship("ExtractedAsset", back_populates="content_unit")
    topic_assignments = relationship("ContentUnitTopic", back_populates="content_unit", cascade="all, delete-orphan")
    citations = relationship("SourceCitation", back_populates="content_unit")


class ExtractedAsset(Base):
    __tablename__ = "presentation_extracted_assets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    file_asset_id = Column(UUID(as_uuid=True), ForeignKey("presentation_file_assets.id", ondelete="CASCADE"), nullable=False)
    content_unit_id = Column(UUID(as_uuid=True), ForeignKey("presentation_content_units.id", ondelete="SET NULL"), nullable=True)
    asset_type = Column(String(40), nullable=False)
    storage_key = Column(Text, nullable=False)
    source_location = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    attribution = Column(Text, nullable=True)
    asset_metadata = Column("metadata", JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)

    content_unit = relationship("ContentUnit", back_populates="extracted_assets")


class Topic(Base):
    __tablename__ = "presentation_topics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    project = relationship("Project", back_populates="topics")
    content_assignments = relationship("ContentUnitTopic", back_populates="topic", cascade="all, delete-orphan")


class ContentUnitTopic(Base):
    __tablename__ = "presentation_content_unit_topics"

    content_unit_id = Column(UUID(as_uuid=True), ForeignKey("presentation_content_units.id", ondelete="CASCADE"), primary_key=True)
    topic_id = Column(UUID(as_uuid=True), ForeignKey("presentation_topics.id", ondelete="CASCADE"), primary_key=True)
    confidence = Column(Numeric(5, 4), nullable=True)

    content_unit = relationship("ContentUnit", back_populates="topic_assignments")
    topic = relationship("Topic", back_populates="content_assignments")


class Conflict(Base):
    __tablename__ = "presentation_conflicts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    conflict_type = Column(String(40), nullable=False)
    claim_summary = Column(Text, nullable=False)
    comparison_context = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    status = Column(String(30), nullable=False, default="unresolved")
    resolution_type = Column(String(30), nullable=True)
    resolution_value = Column(Text, nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    project = relationship("Project", back_populates="conflicts")
    evidence = relationship("SourceCitation", back_populates="conflict")


class SlidePlan(Base):
    __tablename__ = "presentation_slide_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    version = Column(Integer, nullable=False)
    status = Column(String(30), nullable=False, default="draft")
    approved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    project = relationship("Project", back_populates="slide_plans")
    items = relationship("SlidePlanItem", back_populates="plan", cascade="all, delete-orphan")
    generation_runs = relationship("GenerationRun", back_populates="plan")


class SlidePlanItem(Base):
    __tablename__ = "presentation_slide_plan_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("presentation_slide_plans.id", ondelete="CASCADE"), nullable=False)
    stable_slide_id = Column(UUID(as_uuid=True), nullable=False)
    position = Column(Integer, nullable=False)
    title = Column(String(500), nullable=False)
    key_message = Column(Text, nullable=False, default="")
    supporting_points = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    evidence_content_unit_ids = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    visual_type = Column(String(100), nullable=True)
    proposed_pattern_id = Column(UUID(as_uuid=True), ForeignKey("presentation_slide_patterns.id", ondelete="SET NULL"), nullable=True)

    plan = relationship("SlidePlan", back_populates="items")
    proposed_pattern = relationship("SlidePattern", back_populates="plan_items")
    layout_mapping = relationship("SlideLayoutMapping", back_populates="plan_item", uselist=False, cascade="all, delete-orphan")
    generated_slides = relationship("GeneratedSlide", back_populates="plan_item")


class SlideLayoutMapping(Base):
    __tablename__ = "presentation_slide_layout_mappings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plan_item_id = Column(UUID(as_uuid=True), ForeignKey("presentation_slide_plan_items.id", ondelete="CASCADE"), nullable=False, unique=True)
    layout_id = Column(UUID(as_uuid=True), ForeignKey("presentation_template_layouts.id"), nullable=False)
    pattern_id = Column(UUID(as_uuid=True), ForeignKey("presentation_slide_patterns.id", ondelete="SET NULL"), nullable=True)
    reference_slide_id = Column(String(255), nullable=True)
    rationale = Column(Text, nullable=False)
    confidence = Column(Numeric(5, 4), nullable=False)
    is_override = Column(Boolean, nullable=False, default=False)

    plan_item = relationship("SlidePlanItem", back_populates="layout_mapping")
    layout = relationship("TemplateLayout", back_populates="layout_mappings")
    pattern = relationship("SlidePattern", back_populates="layout_mappings")


class GenerationRun(Base):
    __tablename__ = "presentation_generation_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("presentation_slide_plans.id"), nullable=False)
    run_number = Column(Integer, nullable=False)
    status = Column(String(30), nullable=False, default="queued")
    current_stage = Column(String(80), nullable=False, default="queued")
    stage_state = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    configuration_version = Column(String(100), nullable=True)
    model_version = Column(String(150), nullable=True)
    prompt_version = Column(String(100), nullable=True)
    retry_count = Column(Integer, nullable=False, default=0)
    token_usage = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    cost_estimate = Column(Numeric(12, 6), nullable=True)
    failure_details = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    project = relationship("Project", back_populates="generation_runs")
    plan = relationship("SlidePlan", back_populates="generation_runs")
    generated_slides = relationship("GeneratedSlide", back_populates="run", cascade="all, delete-orphan")
    output_artifacts = relationship("OutputArtifact", back_populates="run", cascade="all, delete-orphan")
    qa_findings = relationship("QAFinding", back_populates="run", cascade="all, delete-orphan")


class GeneratedSlide(Base):
    __tablename__ = "presentation_generated_slides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("presentation_generation_runs.id", ondelete="CASCADE"), nullable=False)
    plan_item_id = Column(UUID(as_uuid=True), ForeignKey("presentation_slide_plan_items.id"), nullable=False)
    stable_slide_id = Column(UUID(as_uuid=True), nullable=False)
    slide_number = Column(Integer, nullable=False)
    generation_specification = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    preview_storage_key = Column(Text, nullable=True)
    content_hash = Column(String(64), nullable=True)

    run = relationship("GenerationRun", back_populates="generated_slides")
    plan_item = relationship("SlidePlanItem", back_populates="generated_slides")
    citations = relationship("SourceCitation", back_populates="generated_slide")
    qa_findings = relationship("QAFinding", back_populates="generated_slide")


class SourceCitation(Base):
    __tablename__ = "presentation_source_citations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    content_unit_id = Column(UUID(as_uuid=True), ForeignKey("presentation_content_units.id", ondelete="SET NULL"), nullable=True)
    conflict_id = Column(UUID(as_uuid=True), ForeignKey("presentation_conflicts.id", ondelete="SET NULL"), nullable=True)
    generated_slide_id = Column(UUID(as_uuid=True), ForeignKey("presentation_generated_slides.id", ondelete="CASCADE"), nullable=True)
    claim_text = Column(Text, nullable=False)
    provenance_type = Column(String(30), nullable=False)
    calculation_formula = Column(Text, nullable=True)
    calculation_inputs = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=list)
    source_location = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)

    content_unit = relationship("ContentUnit", back_populates="citations")
    conflict = relationship("Conflict", back_populates="evidence")
    generated_slide = relationship("GeneratedSlide", back_populates="citations")


class OutputArtifact(Base):
    __tablename__ = "presentation_output_artifacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("presentation_projects.id", ondelete="CASCADE"), nullable=False)
    run_id = Column(UUID(as_uuid=True), ForeignKey("presentation_generation_runs.id", ondelete="CASCADE"), nullable=False)
    artifact_type = Column(String(30), nullable=False)
    filename = Column(String(255), nullable=False)
    storage_key = Column(Text, nullable=False)
    integrity_status = Column(String(30), nullable=False, default="pending")
    readiness_status = Column(String(30), nullable=False, default="not_ready")
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    expires_at = Column(DateTime(timezone=True), nullable=True)

    project = relationship("Project", back_populates="output_artifacts")
    run = relationship("GenerationRun", back_populates="output_artifacts")


class QAFinding(Base):
    __tablename__ = "presentation_qa_findings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("presentation_generation_runs.id", ondelete="CASCADE"), nullable=False)
    generated_slide_id = Column(UUID(as_uuid=True), ForeignKey("presentation_generated_slides.id", ondelete="CASCADE"), nullable=True)
    category = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    details = Column(JSONB().with_variant(JSON(), "sqlite"), nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    run = relationship("GenerationRun", back_populates="qa_findings")
    generated_slide = relationship("GeneratedSlide", back_populates="qa_findings")
