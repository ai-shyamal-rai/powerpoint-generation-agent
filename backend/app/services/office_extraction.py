import hashlib
import json
import logging
import re
import uuid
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

from app.models.entities import ContentUnit, ExtractedAsset, FileAsset

logger = logging.getLogger(__name__)

# Content unit types
UNIT_TYPE_PARAGRAPH = "paragraph"
UNIT_TYPE_TABLE = "table"
UNIT_TYPE_CHART = "chart"
UNIT_TYPE_IMAGE = "image"
UNIT_TYPE_NOTE = "note"
UNIT_TYPE_HYPERLINK = "hyperlink"
UNIT_TYPE_HEADING = "heading"


def extract_pptx_content(content: bytes) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Extract content from a PPTX file.
    
    Args:
        content: Binary content of the PPTX file
    
    Returns:
        Tuple of (content_units, extracted_assets)
    """
    content_units = []
    extracted_assets = []
    
    try:
        with ZipFile(BytesIO(content), 'r') as zf:
            # Get list of slide files
            slide_files = sorted([
                f for f in zf.namelist() 
                if f.startswith('ppt/slides/slide') and f.endswith('.xml')
            ])
            
            for slide_idx, slide_file in enumerate(slide_files, 1):
                slide_content = zf.read(slide_file).decode('utf-8', errors='ignore')
                
                # Extract text content
                text_matches = re.findall(
                    r'<a:t>([^<]*)</a:t>',
                    slide_content
                )
                
                for match_idx, text in enumerate(text_matches):
                    if text.strip():
                        content_units.append({
                            "unit_type": UNIT_TYPE_PARAGRAPH,
                            "text_content": text.strip(),
                            "source_location": {
                                "slide": slide_idx,
                                "type": "text",
                                "index": match_idx
                            }
                        })
                
                # Extract hyperlinks
                hyperlink_matches = re.findall(
                    r'<a:hlinkClick[^>]*r:id="([^"]+)"[^>]*>',
                    slide_content
                )
                
                # Get relationships for hyperlinks
                rels_file = slide_file.replace('slides/slide', 'slides/_rels/slide').replace('.xml', '.xml.rels')
                if rels_file in zf.namelist():
                    rels_content = zf.read(rels_file).decode('utf-8', errors='ignore')
                    for rel_id in hyperlink_matches:
                        url_match = re.search(
                            f'Id="{rel_id}"[^>]*Target="([^"]+)"',
                            rels_content
                        )
                        if url_match:
                            url = url_match.group(1)
                            content_units.append({
                                "unit_type": UNIT_TYPE_HYPERLINK,
                                "text_content": url,
                                "source_location": {
                                    "slide": slide_idx,
                                    "type": "hyperlink",
                                    "url": url
                                }
                            })
                
                # Extract notes if present
                notes_file = slide_file.replace('slides/slide', 'notesSlides/notesSlide')
                if notes_file in zf.namelist():
                    notes_content = zf.read(notes_file).decode('utf-8', errors='ignore')
                    notes_text = re.findall(r'<a:t>([^<]*)</a:t>', notes_content)
                    if notes_text:
                        content_units.append({
                            "unit_type": UNIT_TYPE_NOTE,
                            "text_content": ' '.join(notes_text).strip(),
                            "source_location": {
                                "slide": slide_idx,
                                "type": "notes"
                            }
                        })
            
            # Extract images
            media_files = [
                f for f in zf.namelist() 
                if f.startswith('ppt/media/')
            ]
            
            for media_file in media_files:
                media_content = zf.read(media_file)
                extracted_assets.append({
                    "asset_type": "image",
                    "content": media_content,
                    "source_location": {
                        "path": media_file,
                        "type": "image"
                    },
                    "metadata": {
                        "size_bytes": len(media_content),
                        "sha256": hashlib.sha256(media_content).hexdigest()
                    }
                })
            
            # Extract chart data
            chart_files = [
                f for f in zf.namelist() 
                if f.startswith('ppt/charts/chart') and f.endswith('.xml')
            ]
            
            for chart_file in chart_files:
                chart_content = zf.read(chart_file).decode('utf-8', errors='ignore')
                
                # Extract chart title
                title_match = re.search(r'<c:title>.*?<a:t>([^<]*)</a:t>.*?</c:title>', chart_content, re.DOTALL)
                chart_title = title_match.group(1) if title_match else "Untitled Chart"
                
                # Extract series data
                series_data = re.findall(
                    r'<c:pt[^>]*idx="(\d+)"[^>]*><c:v>([^<]*)</c:v></c:pt>',
                    chart_content
                )
                
                if series_data:
                    values_text = ', '.join([f"{idx}: {val}" for idx, val in series_data])
                    content_units.append({
                        "unit_type": UNIT_TYPE_CHART,
                        "text_content": f"{chart_title}: {values_text}",
                        "source_location": {
                            "path": chart_file,
                            "type": "chart"
                        }
                    })
    
    except Exception as e:
        logger.error(f"Error extracting PPTX content: {e}")
    
    return content_units, extracted_assets


def extract_docx_content(content: bytes) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Extract content from a DOCX file.
    
    Args:
        content: Binary content of the DOCX file
    
    Returns:
        Tuple of (content_units, extracted_assets)
    """
    content_units = []
    extracted_assets = []
    
    try:
        with ZipFile(BytesIO(content), 'r') as zf:
            # Read main document
            if 'word/document.xml' not in zf.namelist():
                return content_units, extracted_assets
            
            doc_content = zf.read('word/document.xml').decode('utf-8', errors='ignore')
            
            # Extract paragraphs
            paragraphs = re.findall(
                r'<w:p[^>]*>(.*?)</w:p>',
                doc_content,
                re.DOTALL
            )
            
            para_idx = 0
            for para in paragraphs:
                # Check if it's a heading
                is_heading = bool(re.search(r'<w:pStyle[^>]*val="Heading', para))
                
                # Extract text
                text_matches = re.findall(r'<w:t[^>]*>([^<]*)</w:t>', para)
                text = ' '.join(text_matches).strip()
                
                if text:
                    unit_type = UNIT_TYPE_HEADING if is_heading else UNIT_TYPE_PARAGRAPH
                    content_units.append({
                        "unit_type": unit_type,
                        "text_content": text,
                        "source_location": {
                            "paragraph": para_idx,
                            "type": "heading" if is_heading else "paragraph"
                        }
                    })
                    para_idx += 1
            
            # Extract tables
            tables = re.findall(
                r'<w:tbl[^>]*>(.*?)</w:tbl>',
                doc_content,
                re.DOTALL
            )
            
            for table_idx, table in enumerate(tables):
                rows = re.findall(r'<w:tr[^>]*>(.*?)</w:tr>', table, re.DOTALL)
                table_text_parts = []
                
                for row in rows:
                    cells = re.findall(r'<w:tc[^>]*>(.*?)</w:tc>', row, re.DOTALL)
                    row_text = []
                    for cell in cells:
                        cell_text = ' '.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', cell))
                        row_text.append(cell_text.strip())
                    if row_text:
                        table_text_parts.append(' | '.join(row_text))
                
                if table_text_parts:
                    content_units.append({
                        "unit_type": UNIT_TYPE_TABLE,
                        "text_content": '\n'.join(table_text_parts),
                        "source_location": {
                            "table": table_idx,
                            "type": "table",
                            "rows": len(rows)
                        }
                    })
            
            # Extract hyperlinks
            hyperlinks = re.findall(
                r'<w:hyperlink[^>]*r:id="([^"]+)"[^>]*>.*?</w:hyperlink>',
                doc_content,
                re.DOTALL
            )
            
            # Get relationships
            if 'word/_rels/document.xml.rels' in zf.namelist():
                rels_content = zf.read('word/_rels/document.xml.rels').decode('utf-8', errors='ignore')
                for rel_id in hyperlinks:
                    url_match = re.search(
                        f'Id="{rel_id}"[^>]*Target="([^"]+)"',
                        rels_content
                    )
                    if url_match:
                        url = url_match.group(1)
                        content_units.append({
                            "unit_type": UNIT_TYPE_HYPERLINK,
                            "text_content": url,
                            "source_location": {
                                "type": "hyperlink",
                                "url": url
                            }
                        })
            
            # Extract images
            media_files = [
                f for f in zf.namelist() 
                if f.startswith('word/media/')
            ]
            
            for media_file in media_files:
                media_content = zf.read(media_file)
                extracted_assets.append({
                    "asset_type": "image",
                    "content": media_content,
                    "source_location": {
                        "path": media_file,
                        "type": "image"
                    },
                    "metadata": {
                        "size_bytes": len(media_content),
                        "sha256": hashlib.sha256(media_content).hexdigest()
                    }
                })
    
    except Exception as e:
        logger.error(f"Error extracting DOCX content: {e}")
    
    return content_units, extracted_assets


def create_content_unit(
    db: Session,
    project_id: uuid.UUID,
    file_asset_id: uuid.UUID,
    unit_type: str,
    text_content: str,
    source_location: Dict[str, Any],
    extraction_confidence: Optional[float] = None
) -> ContentUnit:
    """
    Create a ContentUnit record.
    
    Args:
        db: Database session
        project_id: Project UUID
        file_asset_id: Source file UUID
        unit_type: Type of content unit
        text_content: Extracted text
        source_location: Location in source file
        extraction_confidence: Confidence score
    
    Returns:
        Created ContentUnit instance
    """
    unit = ContentUnit(
        id=uuid.uuid4(),
        project_id=project_id,
        file_asset_id=file_asset_id,
        unit_type=unit_type,
        text_content=text_content,
        source_location=source_location,
        extraction_confidence=extraction_confidence,
        disposition="unreviewed"
    )
    
    db.add(unit)
    return unit


def create_extracted_asset(
    db: Session,
    project_id: uuid.UUID,
    file_asset_id: uuid.UUID,
    asset_type: str,
    storage_key: str,
    source_location: Dict[str, Any],
    metadata: Dict[str, Any],
    content_unit_id: Optional[uuid.UUID] = None
) -> ExtractedAsset:
    """
    Create an ExtractedAsset record.
    
    Args:
        db: Database session
        project_id: Project UUID
        file_asset_id: Source file UUID
        asset_type: Type of asset
        storage_key: Storage key for the asset
        source_location: Location in source file
        metadata: Asset metadata
        content_unit_id: Optional related content unit
    
    Returns:
        Created ExtractedAsset instance
    """
    asset = ExtractedAsset(
        id=uuid.uuid4(),
        project_id=project_id,
        file_asset_id=file_asset_id,
        content_unit_id=content_unit_id,
        asset_type=asset_type,
        storage_key=storage_key,
        source_location=source_location,
        asset_metadata=metadata
    )
    
    db.add(asset)
    return asset


def extract_file_content(
    db: Session,
    file_asset: FileAsset,
    content: bytes
) -> Tuple[List[ContentUnit], List[ExtractedAsset]]:
    """
    Extract content from an uploaded file.
    
    Args:
        db: Database session
        file_asset: FileAsset record
        content: Binary file content
    
    Returns:
        Tuple of (content_units, extracted_assets)
    """
    content_units = []
    extracted_assets = []
    
    if file_asset.file_format == "pptx":
        raw_units, raw_assets = extract_pptx_content(content)
    elif file_asset.file_format == "docx":
        raw_units, raw_assets = extract_docx_content(content)
    else:
        logger.warning(f"Unsupported file format: {file_asset.file_format}")
        return content_units, extracted_assets
    
    # Create ContentUnit records
    for raw_unit in raw_units:
        unit = create_content_unit(
            db=db,
            project_id=file_asset.project_id,
            file_asset_id=file_asset.id,
            unit_type=raw_unit["unit_type"],
            text_content=raw_unit["text_content"],
            source_location=raw_unit["source_location"],
            extraction_confidence=raw_unit.get("extraction_confidence")
        )
        content_units.append(unit)
    
    # Create ExtractedAsset records
    for raw_asset in raw_assets:
        # Store the asset content
        from app.services.artifact_storage import store_file_upload
        
        asset_id = uuid.uuid4()
        storage_key = f"extracted/{file_asset.project_id}/{file_asset.id}/{asset_id}"
        
        # Store the content
        full_path = f"/tmp/presentation_artifacts/{storage_key}"
        import os
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'wb') as f:
            f.write(raw_asset["content"])
        
        asset = create_extracted_asset(
            db=db,
            project_id=file_asset.project_id,
            file_asset_id=file_asset.id,
            asset_type=raw_asset["asset_type"],
            storage_key=storage_key,
            source_location=raw_asset["source_location"],
            metadata=raw_asset.get("metadata", {})
        )
        extracted_assets.append(asset)
    
    db.flush()
    
    logger.info(f"Extracted {len(content_units)} content units and {len(extracted_assets)} assets from {file_asset.id}")
    
    return content_units, extracted_assets


def get_extraction_summary(db: Session, file_asset_id: uuid.UUID) -> Dict[str, Any]:
    """
    Get a summary of extracted content for a file.
    
    Args:
        db: Database session
        file_asset_id: File asset UUID
    
    Returns:
        Summary dictionary
    """
    content_units = db.query(ContentUnit).filter(
        ContentUnit.file_asset_id == file_asset_id
    ).all()
    
    extracted_assets = db.query(ExtractedAsset).filter(
        ExtractedAsset.file_asset_id == file_asset_id
    ).all()
    
    # Count by type
    type_counts = {}
    for unit in content_units:
        type_counts[unit.unit_type] = type_counts.get(unit.unit_type, 0) + 1
    
    return {
        "file_asset_id": str(file_asset_id),
        "total_content_units": len(content_units),
        "total_extracted_assets": len(extracted_assets),
        "content_unit_types": type_counts
    }
