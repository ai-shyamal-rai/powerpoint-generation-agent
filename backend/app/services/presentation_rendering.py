import hashlib
import json
import logging
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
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
    GenerationRun,
    GeneratedSlide,
    SlidePlanItem,
    SlideLayoutMapping,
    TemplateLayout,
    OutputArtifact,
    SourceCitation,
)
from app.services.artifact_storage import store_artifact

logger = logging.getLogger(__name__)

# XML namespaces for PPTX
PPTX_NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
}


def generate_slide_xml(
    slide_number: int,
    title: str,
    body_text: str,
    bullet_points: List[str],
    notes: Optional[str] = None,
    layout_index: int = 1
) -> str:
    """
    Generate XML content for a slide.
    
    Args:
        slide_number: Slide number
        title: Slide title
        body_text: Main body text
        bullet_points: List of bullet points
        notes: Optional speaker notes
        layout_index: Layout index to use
    
    Returns:
        Slide XML content
    """
    # Build bullet points XML
    bullet_xml = ""
    if bullet_points:
        bullet_items = "".join([
            f'<a:p><a:pPr><a:buFont typeface="Arial"/><a:buChar char="•"/></a:pPr><a:r><a:rPr/><a:t>{_escape_xml(bp)}</a:t></a:r></a:p>'
            for bp in bullet_points
        ])
        bullet_xml = f'<a:p>{bullet_items}</a:p>'
    
    # Build body text XML
    body_xml = ""
    if body_text:
        body_xml = f'<a:p><a:r><a:rPr/><a:t>{_escape_xml(body_text)}</a:t></a:r></a:p>'
    
    # Build notes XML
    notes_xml = ""
    if notes:
        notes_xml = f"""<p:notes>
            <p:cSld>
                <p:spTree>
                    <p:sp>
                        <p:nvSpPr><p:nvPr/><p:cNvSpPr/></p:nvSpPr>
                        <p:spPr/>
                        <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{_escape_xml(notes)}</a:t></a:r></a:p></p:txBody>
                    </p:sp>
                </p:spTree>
            </p:cSld>
        </p:notes>"""
    
    slide_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:p="{PPTX_NS['p']}" xmlns:a="{PPTX_NS['a']}" xmlns:r="{PPTX_NS['r']}">
    <p:cSld>
        <p:spTree>
            <p:sp>
                <p:nvSpPr><p:nvPr/><p:cNvSpPr/></p:nvSpPr>
                <p:spPr/>
                <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr/><a:t>{_escape_xml(title)}</a:t></a:r></a:p></p:txBody>
            </p:sp>
            <p:sp>
                <p:nvSpPr><p:nvPr/><p:cNvSpPr/></p:nvSpPr>
                <p:spPr/>
                <p:txBody><a:bodyPr/><a:lstStyle/>{body_xml}{bullet_xml}</p:txBody>
            </p:sp>
        </p:spTree>
    </p:cSld>
    <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""
    
    return slide_xml


def _escape_xml(text: str) -> str:
    """Escape special characters for XML."""
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def generate_content_types_xml() -> str:
    """Generate Content_Types.xml for PPTX."""
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="xml" ContentType="application/xml"/>
    <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
    <Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>
    <Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>
    <Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
    <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
    <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
</Types>"""


def generate_presentation_xml(slide_count: int) -> str:
    """Generate presentation.xml for PPTX."""
    slide_ids = "".join([
        f'<p:sldId id="{256 + i}" r:id="rId{i + 3}"/>'
        for i in range(slide_count)
    ])
    
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:p="{PPTX_NS['p']}" xmlns:r="{PPTX_NS['r']}">
    <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
    <p:sldIdLst>{slide_ids}</p:sldIdLst>
    <p:sldSz cx="9144000" cy="6858000" type="screen4x3"/>
    <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""


def generate_rels_xml(slide_count: int) -> str:
    """Generate _rels/.rels for PPTX."""
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""


def generate_presentation_rels_xml(slide_count: int) -> str:
    """Generate ppt/_rels/presentation.xml.rels."""
    relationships = "".join([
        f'<Relationship Id="rId{i + 3}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i + 1}.xml"/>'
        for i in range(slide_count)
    ])
    
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>
    {relationships}
</Relationships>"""


def generate_slide_master_xml() -> str:
    """Generate a basic slide master."""
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:p="{PPTX_NS['p']}" xmlns:a="{PPTX_NS['a']}" xmlns:r="{PPTX_NS['r']}">
    <p:cSld><p:spTree><p:sp><p:nvSpPr><p:nvPr/><p:cNvSpPr/></p:nvSpPr><p:spPr/></p:sp></p:spTree></p:cSld>
    <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
</p:sldMaster>"""


def generate_slide_layout_xml() -> str:
    """Generate a basic slide layout."""
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:p="{PPTX_NS['p']}" xmlns:a="{PPTX_NS['a']}" xmlns:r="{PPTX_NS['r']}">
    <p:cSld><p:spTree><p:sp><p:nvSpPr><p:nvPr/><p:cNvSpPr/></p:nvSpPr><p:spPr/></p:sp></p:spTree></p:cSld>
</p:sldLayout>"""


def generate_theme_xml() -> str:
    """Generate a basic theme."""
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Office Theme">
    <a:themeElements><a:clrScheme name="Office"><a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1><a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1><a:lt2><a:srgbClr val="E6E6E6"/></a:lt2><a:dk2><a:srgbClr val="1F497D"/></a:dk2><a:accent1><a:srgbClr val="4F81BD"/></a:accent1><a:accent2><a:srgbClr val="C0504D"/></a:accent2><a:accent3><a:srgbClr val="9BBB59"/></a:accent3><a:accent4><a:srgbClr val="8064A2"/></a:accent4><a:accent5><a:srgbClr val="4BACC6"/></a:accent5><a:accent6><a:srgbClr val="F79646"/></a:accent6><a:hlink><a:srgbClr val="0000FF"/></a:hlink><a:folHlink><a:srgbClr val="800080"/></a:folHlink></a:clrScheme><a:fontScheme name="Office"><a:majorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme><a:fmtScheme name="Office"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:prstDash val="solid"/></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements>
</a:theme>"""


def generate_pptx(
    slides: List[Dict[str, Any]],
    project_name: str = "Presentation"
) -> bytes:
    """
    Generate a PPTX file from slide specifications.
    
    Args:
        slides: List of slide specifications
        project_name: Project name for metadata
    
    Returns:
        Binary content of the PPTX file
    """
    buffer = BytesIO()
    
    with ZipFile(buffer, 'w') as zf:
        # Add content types
        zf.writestr('[Content_Types].xml', generate_content_types_xml())
        
        # Add root relationships
        zf.writestr('_rels/.rels', generate_rels_xml(len(slides)))
        
        # Add presentation
        zf.writestr('ppt/presentation.xml', generate_presentation_xml(len(slides)))
        zf.writestr('ppt/_rels/presentation.xml.rels', generate_presentation_rels_xml(len(slides)))
        
        # Add theme
        zf.writestr('ppt/theme/theme1.xml', generate_theme_xml())
        
        # Add slide master and layout
        zf.writestr('ppt/slideMasters/slideMaster1.xml', generate_slide_master_xml())
        zf.writestr('ppt/slideLayouts/slideLayout1.xml', generate_slide_layout_xml())
        
        # Add slides
        for i, slide_spec in enumerate(slides, 1):
            slide_xml = generate_slide_xml(
                slide_number=i,
                title=slide_spec.get("title", f"Slide {i}"),
                body_text=slide_spec.get("body_text", ""),
                bullet_points=slide_spec.get("bullet_points", []),
                notes=slide_spec.get("notes")
            )
            zf.writestr(f'ppt/slides/slide{i}.xml', slide_xml)
    
    buffer.seek(0)
    return buffer.getvalue()


def render_presentation(
    db: Session,
    run_id: uuid.UUID,
    project_name: str = "Presentation"
) -> Optional[OutputArtifact]:
    """
    Render a presentation from a generation run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        project_name: Project name
    
    Returns:
        Created OutputArtifact or None
    """
    # Get the run and its slides
    run = db.query(GenerationRun).filter(GenerationRun.id == run_id).first()
    if not run:
        logger.error(f"Generation run {run_id} not found")
        return None
    
    slides = db.query(GeneratedSlide).filter(
        GeneratedSlide.run_id == run_id
    ).order_by(GeneratedSlide.slide_number).all()
    
    if not slides:
        logger.error(f"No slides found for run {run_id}")
        return None
    
    # Build slide specifications
    slide_specs = []
    for slide in slides:
        spec = slide.generation_specification or {}
        slide_specs.append({
            "title": spec.get("title", ""),
            "body_text": spec.get("body_text", ""),
            "bullet_points": spec.get("bullet_points", []),
            "notes": spec.get("notes", "")
        })
    
    # Generate PPTX
    pptx_content = generate_pptx(slide_specs, project_name)
    
    # Store the artifact
    artifact = store_artifact(
        db=db,
        project_id=run.project_id,
        run_id=run_id,
        artifact_type="pptx",
        filename=f"{project_name.replace(' ', '_')}_v{run.run_number}.pptx",
        content=pptx_content
    )
    
    logger.info(f"Rendered presentation artifact {artifact.id} for run {run_id}")
    return artifact


def generate_traceability_report(
    db: Session,
    run_id: uuid.UUID,
    project_id: uuid.UUID
) -> Dict[str, Any]:
    """
    Generate a traceability report for a run.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        project_id: Project UUID
    
    Returns:
        Traceability report dictionary
    """
    # Get slides
    slides = db.query(GeneratedSlide).filter(
        GeneratedSlide.run_id == run_id
    ).order_by(GeneratedSlide.slide_number).all()
    
    # Get citations
    citations = db.query(SourceCitation).filter(
        SourceCitation.project_id == project_id
    ).all()
    
    # Build slide traceability
    slide_traces = []
    for slide in slides:
        spec = slide.generation_specification or {}
        
        # Get citations for this slide
        slide_citations = [
            {
                "claim_text": c.claim_text,
                "provenance_type": c.provenance_type,
                "source_location": c.source_location,
                "content_unit_id": str(c.content_unit_id) if c.content_unit_id else None
            }
            for c in citations
            if c.generated_slide_id == slide.id
        ]
        
        slide_traces.append({
            "slide_number": slide.slide_number,
            "stable_slide_id": str(slide.stable_slide_id),
            "title": spec.get("title", ""),
            "citations": slide_citations
        })
    
    return {
        "project_id": str(project_id),
        "run_id": str(run_id),
        "generated_at": datetime.utcnow().isoformat(),
        "slides": slide_traces,
        "total_citations": len(citations)
    }


def store_traceability_report(
    db: Session,
    run_id: uuid.UUID,
    project_id: uuid.UUID,
    project_name: str = "Presentation"
) -> Optional[OutputArtifact]:
    """
    Generate and store a traceability report.
    
    Args:
        db: Database session
        run_id: Generation run UUID
        project_id: Project UUID
        project_name: Project name
    
    Returns:
        Created OutputArtifact or None
    """
    report = generate_traceability_report(db, run_id, project_id)
    
    report_content = json.dumps(report, indent=2, default=str).encode('utf-8')
    
    artifact = store_artifact(
        db=db,
        project_id=project_id,
        run_id=run_id,
        artifact_type="traceability_report",
        filename=f"{project_name.replace(' ', '_')}_traceability_v{1}.json",
        content=report_content
    )
    
    logger.info(f"Stored traceability report {artifact.id} for run {run_id}")
    return artifact


def compute_content_hash(content: bytes) -> str:
    """Compute SHA256 hash of content."""
    return hashlib.sha256(content).hexdigest()


def update_slide_preview(
    db: Session,
    slide_id: uuid.UUID,
    preview_key: str
) -> Optional[GeneratedSlide]:
    """
    Update the preview storage key for a slide.
    
    Args:
        db: Database session
        slide_id: Generated slide UUID
        preview_key: Storage key for the preview
    
    Returns:
        Updated slide or None
    """
    slide = db.query(GeneratedSlide).filter(GeneratedSlide.id == slide_id).first()
    if not slide:
        return None
    
    slide.preview_storage_key = preview_key
    db.flush()
    
    return slide
