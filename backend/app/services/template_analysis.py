import hashlib
import json
import logging
import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from zipfile import ZipFile
from io import BytesIO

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
    FileAsset,
    TemplateProfile,
    TemplateLayout,
    SlidePattern,
    Project,
)

logger = logging.getLogger(__name__)

# Analysis status values
STATUS_PENDING = "pending"
STATUS_ANALYZING = "analyzing"
STATUS_COMPLETE = "complete"
STATUS_FAILED = "failed"

# Default slide dimensions (EMU - English Metric Units)
DEFAULT_SLIDE_WIDTH = 9144000  # 10 inches
DEFAULT_SLIDE_HEIGHT = 6858000  # 7.5 inches


def extract_pptx_structure(content: bytes) -> Dict[str, Any]:
    """
    Extract structural information from a PPTX file.
    
    Args:
        content: Binary content of the PPTX file
    
    Returns:
        Dictionary containing extracted structure
    """
    structure = {
        "slide_width": DEFAULT_SLIDE_WIDTH,
        "slide_height": DEFAULT_SLIDE_HEIGHT,
        "masters": [],
        "layouts": [],
        "theme": {},
        "slides": [],
        "placeholders": []
    }
    
    try:
        with ZipFile(BytesIO(content), 'r') as zf:
            # Extract presentation.xml for dimensions
            if 'ppt/presentation.xml' in zf.namelist():
                pres_content = zf.read('ppt/presentation.xml').decode('utf-8', errors='ignore')
                
                # Extract slide size
                size_match = re.search(r'<p:sldSz[^>]*cx="(\d+)"[^>]*cy="(\d+)"', pres_content)
                if size_match:
                    structure["slide_width"] = int(size_match.group(1))
                    structure["slide_height"] = int(size_match.group(2))
            
            # Extract theme information
            theme_files = [f for f in zf.namelist() if f.startswith('ppt/theme/') and f.endswith('.xml')]
            for theme_file in theme_files:
                theme_content = zf.read(theme_file).decode('utf-8', errors='ignore')
                
                # Extract color scheme
                colors = re.findall(r'<a:srgbClr val="([A-Fa-f0-9]{6})"', theme_content)
                if colors:
                    structure["theme"]["colors"] = colors[:12]  # Limit to first 12 colors
                
                # Extract font scheme
                fonts = re.findall(r'<a:latin typeface="([^"]+)"', theme_content)
                if fonts:
                    structure["theme"]["fonts"] = list(set(fonts))
            
            # Extract slide master information
            master_files = [f for f in zf.namelist() if f.startswith('ppt/slideMasters/') and f.endswith('.xml')]
            for master_file in master_files:
                master_content = zf.read(master_file).decode('utf-8', errors='ignore')
                
                master_id = re.search(r'<p:sldMaster[^>]*>', master_content)
                master_name = master_file.split('/')[-1].replace('.xml', '')
                
                structure["masters"].append({
                    "name": master_name,
                    "path": master_file
                })
            
            # Extract slide layout information
            layout_files = [f for f in zf.namelist() if f.startswith('ppt/slideLayouts/') and f.endswith('.xml')]
            for layout_file in layout_files:
                layout_content = zf.read(layout_file).decode('utf-8', errors='ignore')
                
                layout_name = layout_file.split('/')[-1].replace('.xml', '')
                
                # Extract placeholders
                placeholders = []
                placeholder_matches = re.findall(
                    r'<p:sp[^>]*>.*?<p:nvSpPr>.*?<p:nvPr>.*?<p:ph[^>]*type="([^"]+)"[^>]*>.*?</p:sp>',
                    layout_content,
                    re.DOTALL
                )
                
                for ph_type in placeholder_matches:
                    placeholders.append({"type": ph_type})
                
                structure["layouts"].append({
                    "name": layout_name,
                    "path": layout_file,
                    "placeholders": placeholders
                })
            
            # Extract slide information
            slide_files = sorted([f for f in zf.namelist() if f.startswith('ppt/slides/slide') and f.endswith('.xml')])
            
            for slide_file in slide_files:
                slide_content = zf.read(slide_file).decode('utf-8', errors='ignore')
                
                slide_num = re.search(r'slide(\d+)\.xml', slide_file)
                slide_number = int(slide_num.group(1)) if slide_num else len(structure["slides"]) + 1
                
                # Extract text content for pattern detection
                texts = re.findall(r'<a:t>([^<]*)</a:t>', slide_content)
                text_content = ' '.join(texts)
                
                # Extract shapes count
                shapes = re.findall(r'<p:sp[^>]*>', slide_content)
                
                structure["slides"].append({
                    "number": slide_number,
                    "path": slide_file,
                    "text_preview": text_content[:200] if text_content else "",
                    "shape_count": len(shapes)
                })
    
    except Exception as e:
        logger.error(f"Error extracting PPTX structure: {e}")
    
    return structure


def detect_patterns(structure: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Detect patterns in template slides.
    
    Args:
        structure: Extracted template structure
    
    Returns:
        List of detected patterns
    """
    patterns = []
    
    for slide in structure.get("slides", []):
        text = slide.get("text_preview", "").lower()
        shape_count = slide.get("shape_count", 0)
        
        # Detect common slide patterns
        detected_label = "content"
        confidence = 0.5
        
        # Title slide detection
        if slide.get("number") == 1:
            detected_label = "title"
            confidence = 0.9
        # Section header detection
        elif "section" in text or "agenda" in text or "overview" in text:
            detected_label = "section_header"
            confidence = 0.8
        # Content with bullets
        elif shape_count > 3 and len(text) > 50:
            detected_label = "content"
            confidence = 0.7
        # Two-column layout
        elif shape_count > 5:
            detected_label = "two_column"
            confidence = 0.6
        # Image slide
        elif "image" in text or "figure" in text or "chart" in text:
            detected_label = "visual"
            confidence = 0.7
        # Conclusion
        elif "conclusion" in text or "summary" in text or "thank" in text:
            detected_label = "conclusion"
            confidence = 0.85
        # Appendix
        elif "appendix" in text or "backup" in text:
            detected_label = "appendix"
            confidence = 0.85
        
        patterns.append({
            "slide_number": slide.get("number"),
            "detected_label": detected_label,
            "confidence": confidence,
            "text_preview": slide.get("text_preview", "")[:100]
        })
    
    return patterns


def create_template_profile(
    db: Session,
    file_asset: FileAsset,
    content: bytes
) -> TemplateProfile:
    """
    Create a template profile from an uploaded template.
    
    Args:
        db: Database session
        file_asset: FileAsset record for the template
        content: Binary content of the template
    
    Returns:
        Created TemplateProfile instance
    """
    # Extract structure
    structure = extract_pptx_structure(content)
    
    # Create profile
    profile = TemplateProfile(
        id=uuid.uuid4(),
        project_id=file_asset.project_id,
        file_asset_id=file_asset.id,
        slide_width=structure.get("slide_width"),
        slide_height=structure.get("slide_height"),
        theme_metadata=structure.get("theme", {}),
        master_metadata=structure.get("masters", []),
        design_constraints={
            "fonts": structure.get("theme", {}).get("fonts", []),
            "colors": structure.get("theme", {}).get("colors", [])
        },
        representative_slides=structure.get("slides", [])[:5],
        analysis_status=STATUS_ANALYZING
    )
    
    db.add(profile)
    db.flush()
    
    # Create layout records
    for i, layout_data in enumerate(structure.get("layouts", [])):
        layout = TemplateLayout(
            id=uuid.uuid4(),
            profile_id=profile.id,
            layout_key=f"layout_{i + 1}",
            name=layout_data.get("name", f"Layout {i + 1}"),
            placeholder_data=layout_data.get("placeholders", []),
            style_constraints={},
            reference_slide_id=None
        )
        db.add(layout)
    
    # Detect and create patterns
    patterns = detect_patterns(structure)
    
    for pattern_data in patterns:
        pattern = SlidePattern(
            id=uuid.uuid4(),
            profile_id=profile.id,
            detected_label=pattern_data.get("detected_label", "content"),
            confidence=pattern_data.get("confidence", 0.5),
            representative_slide_id=str(pattern_data.get("slide_number", ""))
        )
        db.add(pattern)
    
    # Update profile status
    profile.analysis_status = STATUS_COMPLETE
    profile.analysed_at = datetime.utcnow()
    
    db.flush()
    
    logger.info(f"Created template profile {profile.id} with {len(structure.get('layouts', []))} layouts")
    
    return profile


def get_template_profile(db: Session, project_id: uuid.UUID) -> Optional[TemplateProfile]:
    """
    Get the template profile for a project.
    
    Args:
        db: Database session
        project_id: Project UUID
    
    Returns:
        TemplateProfile or None
    """
    return db.query(TemplateProfile).filter(
        TemplateProfile.project_id == project_id
    ).first()


def get_template_layouts(db: Session, profile_id: uuid.UUID) -> List[TemplateLayout]:
    """
    Get all layouts for a template profile.
    
    Args:
        db: Database session
        profile_id: Template profile UUID
    
    Returns:
        List of TemplateLayout instances
    """
    return db.query(TemplateLayout).filter(
        TemplateLayout.profile_id == profile_id
    ).all()


def get_slide_patterns(db: Session, profile_id: uuid.UUID) -> List[SlidePattern]:
    """
    Get all patterns for a template profile.
    
    Args:
        db: Database session
        profile_id: Template profile UUID
    
    Returns:
        List of SlidePattern instances
    """
    return db.query(SlidePattern).filter(
        SlidePattern.profile_id == profile_id
    ).all()


def update_pattern_label(
    db: Session,
    pattern_id: uuid.UUID,
    corrected_label: str
) -> Optional[SlidePattern]:
    """
    Update the corrected label for a pattern.
    
    Args:
        db: Database session
        pattern_id: Pattern UUID
        corrected_label: User-corrected label
    
    Returns:
        Updated SlidePattern or None
    """
    pattern = db.query(SlidePattern).filter(SlidePattern.id == pattern_id).first()
    if not pattern:
        return None
    
    pattern.corrected_label = corrected_label
    db.flush()
    
    logger.info(f"Updated pattern {pattern_id} with corrected label: {corrected_label}")
    return pattern


def get_layout_by_id(db: Session, layout_id: uuid.UUID) -> Optional[TemplateLayout]:
    """
    Get a layout by ID.
    
    Args:
        db: Database session
        layout_id: Layout UUID
    
    Returns:
        TemplateLayout or None
    """
    return db.query(TemplateLayout).filter(TemplateLayout.id == layout_id).first()


def get_pattern_by_id(db: Session, pattern_id: uuid.UUID) -> Optional[SlidePattern]:
    """
    Get a pattern by ID.
    
    Args:
        db: Database session
        pattern_id: Pattern UUID
    
    Returns:
        SlidePattern or None
    """
    return db.query(SlidePattern).filter(SlidePattern.id == pattern_id).first()


def analyze_template(
    db: Session,
    file_asset_id: uuid.UUID,
    content: bytes
) -> Optional[TemplateProfile]:
    """
    Analyze a template file and create a profile.
    
    Args:
        db: Database session
        file_asset_id: File asset UUID
        content: Binary content of the template
    
    Returns:
        Created TemplateProfile or None
    """
    file_asset = db.query(FileAsset).filter(FileAsset.id == file_asset_id).first()
    if not file_asset:
        logger.error(f"File asset {file_asset_id} not found")
        return None
    
    if file_asset.role != "template":
        logger.error(f"File asset {file_asset_id} is not a template")
        return None
    
    # Check if profile already exists
    existing_profile = db.query(TemplateProfile).filter(
        TemplateProfile.file_asset_id == file_asset_id
    ).first()
    
    if existing_profile:
        logger.info(f"Template profile already exists for file asset {file_asset_id}")
        return existing_profile
    
    # Create new profile
    profile = create_template_profile(db, file_asset, content)
    
    # Update file asset status
    file_asset.processing_status = "analysed"
    db.flush()
    
    return profile


def get_profile_summary(db: Session, profile_id: uuid.UUID) -> Dict[str, Any]:
    """
    Get a summary of a template profile.
    
    Args:
        db: Database session
        profile_id: Profile UUID
    
    Returns:
        Summary dictionary
    """
    profile = db.query(TemplateProfile).filter(TemplateProfile.id == profile_id).first()
    if not profile:
        return {}
    
    layouts = get_template_layouts(db, profile_id)
    patterns = get_slide_patterns(db, profile_id)
    
    return {
        "id": str(profile.id),
        "analysis_status": profile.analysis_status,
        "slide_width": float(profile.slide_width) if profile.slide_width else None,
        "slide_height": float(profile.slide_height) if profile.slide_height else None,
        "layout_count": len(layouts),
        "pattern_count": len(patterns),
        "analysed_at": profile.analysed_at.isoformat() if profile.analysed_at else None
    }
