---
type: Architecture
title: PowerPoint Generation Agent architecture
description: Stack, components, API, data model, screens and file map of PowerPoint Generation Agent.
tags:
- architecture
- overview
stack:
- FastAPI
- SQLAlchemy
- Pydantic
- pandas
- React
- Vite
- axios
- React Router
- Recharts
- Docker
- PostgreSQL
files_documented: 65
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:25Z'
status: stable
---

# Overview

PowerPoint Generation Agent has 65 documented source files built with FastAPI, SQLAlchemy, Pydantic, pandas, React, Vite, axios, React Router, Recharts, Docker, PostgreSQL.

Start here, then open a file's doc for every function in it. Each doc links back to its source path; read the source only when the doc is not enough.

# Components

| Part | Files | Entry points |
|------|-------|--------------|
| `(repository root)` | 1 | - |
| `backend` | 39 | [`backend/app/main.py`](/files/backend/app/main.py.md) |
| `frontend` | 25 | [`frontend/src/App.jsx`](/files/frontend/src/App.jsx.md), [`frontend/src/main.jsx`](/files/frontend/src/main.jsx.md) |

# API endpoints

| Method | Path | File |
|--------|------|------|
| GET | `/` | [`backend/app/main.py`](/files/backend/app/main.py.md) |
| GET | `/api/health` | [`backend/app/main.py`](/files/backend/app/main.py.md) |
| GET | `/api/projects` | [`backend/app/api/projects.py`](/files/backend/app/api/projects.py.md) |
| POST | `/api/projects` | [`backend/app/api/projects.py`](/files/backend/app/api/projects.py.md) |
| DELETE | `/api/projects/{project_id}` | [`backend/app/api/projects.py`](/files/backend/app/api/projects.py.md) |
| GET | `/api/projects/{project_id}` | [`backend/app/api/projects.py`](/files/backend/app/api/projects.py.md) |
| GET | `/api/projects/{project_id}/conflicts` | [`backend/app/api/conflicts.py`](/files/backend/app/api/conflicts.py.md) |
| POST | `/api/projects/{project_id}/conflicts/{conflict_id}/resolve` | [`backend/app/api/conflicts.py`](/files/backend/app/api/conflicts.py.md) |
| GET | `/api/projects/{project_id}/content-units` | [`backend/app/api/content.py`](/files/backend/app/api/content.py.md) |
| POST | `/api/projects/{project_id}/files` | [`backend/app/api/files.py`](/files/backend/app/api/files.py.md) |
| GET | `/api/projects/{project_id}/generation-runs` | [`backend/app/api/generation.py`](/files/backend/app/api/generation.py.md) |
| POST | `/api/projects/{project_id}/generation-runs` | [`backend/app/api/generation.py`](/files/backend/app/api/generation.py.md) |
| GET | `/api/projects/{project_id}/generation-runs/{run_id}` | [`backend/app/api/generation.py`](/files/backend/app/api/generation.py.md) |
| POST | `/api/projects/{project_id}/generation-runs/{run_id}/regenerate` | [`backend/app/api/generation.py`](/files/backend/app/api/generation.py.md) |
| GET | `/api/projects/{project_id}/outline` | [`backend/app/api/outlines.py`](/files/backend/app/api/outlines.py.md) |
| PUT | `/api/projects/{project_id}/outline` | [`backend/app/api/outlines.py`](/files/backend/app/api/outlines.py.md) |
| POST | `/api/projects/{project_id}/outline/approve` | [`backend/app/api/outlines.py`](/files/backend/app/api/outlines.py.md) |
| GET | `/api/projects/{project_id}/outputs/{artifact_id}/download` | [`backend/app/api/outputs.py`](/files/backend/app/api/outputs.py.md) |
| PATCH | `/api/projects/{project_id}/patterns/{pattern_id}` | [`backend/app/api/template.py`](/files/backend/app/api/template.py.md) |
| PUT | `/api/projects/{project_id}/slides/{stable_slide_id}/layout` | [`backend/app/api/outlines.py`](/files/backend/app/api/outlines.py.md) |
| GET | `/api/projects/{project_id}/template-profile` | [`backend/app/api/template.py`](/files/backend/app/api/template.py.md) |
| POST | `/api/projects/{project_id}/template/analyse` | [`backend/app/api/template.py`](/files/backend/app/api/template.py.md) |
| GET | `/health` | [`backend/app/main.py`](/files/backend/app/main.py.md) |
| GET | `/{full_path:path}` | [`backend/app/main.py`](/files/backend/app/main.py.md) |

# Data model

| Table | Model | Columns | File |
|-------|-------|---------|------|
| `presentation_conflicts` | `Conflict` | id, project_id, conflict_type, claim_summary, comparison_context, status, resolution_type, resolution_value, resolved_at | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_content_unit_topics` | `ContentUnitTopic` | content_unit_id, topic_id, confidence | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_content_units` | `ContentUnit` | id, project_id, file_asset_id, unit_type, text_content, source_location, extraction_confidence, relevance, importance, duplicate_group, disposition, omission_reason | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_extracted_assets` | `ExtractedAsset` | id, project_id, file_asset_id, content_unit_id, asset_type, storage_key, source_location, attribution, asset_metadata | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_file_assets` | `FileAsset` | id, project_id, role, filename, file_format, size_bytes, sha256, storage_key, processing_status, warnings, uploaded_at | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_generated_slides` | `GeneratedSlide` | id, run_id, plan_item_id, stable_slide_id, slide_number, generation_specification, preview_storage_key, content_hash | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_generation_runs` | `GenerationRun` | id, project_id, plan_id, run_number, status, current_stage, stage_state, configuration_version, model_version, prompt_version, retry_count, token_usage | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_output_artifacts` | `OutputArtifact` | id, project_id, run_id, artifact_type, filename, storage_key, integrity_status, readiness_status, created_at, expires_at | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_project_settings` | `ProjectSettings` | project_id, purpose, audience, desired_slide_min, desired_slide_max, tone, language, presentation_type, must_include_topics, exclusions, appendix_preference, source_file_limit | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_projects` | `Project` | id, name, description, status, created_at, updated_at, deletion_status | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_qa_findings` | `QAFinding` | id, run_id, generated_slide_id, category, severity, message, details, created_at | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_slide_layout_mappings` | `SlideLayoutMapping` | id, plan_item_id, layout_id, pattern_id, reference_slide_id, rationale, confidence, is_override | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_slide_patterns` | `SlidePattern` | id, profile_id, layout_id, detected_label, corrected_label, confidence, representative_slide_id | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_slide_plan_items` | `SlidePlanItem` | id, plan_id, stable_slide_id, position, title, key_message, supporting_points, evidence_content_unit_ids, visual_type, proposed_pattern_id | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_slide_plans` | `SlidePlan` | id, project_id, version, status, approved_at, created_at | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_source_citations` | `SourceCitation` | id, project_id, content_unit_id, conflict_id, generated_slide_id, claim_text, provenance_type, calculation_formula, calculation_inputs, source_location | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_template_layouts` | `TemplateLayout` | id, profile_id, layout_key, name, placeholder_data, style_constraints, reference_slide_id | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_template_profiles` | `TemplateProfile` | id, project_id, file_asset_id, slide_width, slide_height, theme_metadata, master_metadata, design_constraints, representative_slides, analysis_status, analysed_at | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |
| `presentation_topics` | `Topic` | id, project_id, name, description | [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) |

# Screens

| URL | Component | File |
|-----|-----------|------|
| `/` | `ProjectList` | [`frontend/src/pages/ProjectList.jsx`](/files/frontend/src/pages/ProjectList.jsx.md) |
| `/projects/:projectId` | `ProjectWorkspace` | [`frontend/src/pages/ProjectWorkspace.jsx`](/files/frontend/src/pages/ProjectWorkspace.jsx.md) |
| `*` | `ProjectList` | [`frontend/src/pages/ProjectList.jsx`](/files/frontend/src/pages/ProjectList.jsx.md) |

# File map

Every documented file, grouped by folder: path, role and a short description.

## Repository root

| File | Role | Description |
|------|------|-------------|
| [`Dockerfile`](/files/Dockerfile.md) | Container build | Builds the container image from node:20-slim, python:3.11-slim; starts with ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3000"]. |

## `backend/`

| File | Role | Description |
|------|------|-------------|
| [`backend/requirements.txt`](/files/backend/requirements.txt.md) | Python dependencies | Python packages: fastapi, uvicorn, pydantic, pydantic-settings, sqlalchemy, alembic, psycopg2-binary, python-multipart, python-dotenv, httpx, boto3, passlib,… |
| [`backend/secretsmanager.py`](/files/backend/secretsmanager.py.md) | Python module | Python module: `_sanitize_db_url`, `get_secret`, `get_bedrock_model_id`, `get_aws_region` and 1 more. |

## `backend/app/`

| File | Role | Description |
|------|------|-------------|
| [`backend/app/__init__.py`](/files/backend/app/__init__.py.md) | Python module | Package init. |
| [`backend/app/agentic_db_schema.py`](/files/backend/app/agentic_db_schema.py.md) | Python module | Python module (agentic_db_schema.py). |
| [`backend/app/database.py`](/files/backend/app/database.py.md) | Database connection | Configures the SQLAlchemy database engine and session infrastructure used by the application. |
| [`backend/app/main.py`](/files/backend/app/main.py.md) | Application entry point | This module initializes the FastAPI application, prepares database tables, registers API routes, and serves the application health checks and frontend files. |
| [`backend/app/secretsmanager.py`](/files/backend/app/secretsmanager.py.md) | Python module | Python module: `_sanitize_db_url`, `get_secret`, `get_bedrock_model_id`, `get_aws_region` and 1 more. |

## `backend/app/api/`

| File | Role | Description |
|------|------|-------------|
| [`backend/app/api/__init__.py`](/files/backend/app/api/__init__.py.md) | Python module | Package init. |
| [`backend/app/api/conflicts.py`](/files/backend/app/api/conflicts.py.md) | API routes | This module exposes API routes for listing project conflicts with source evidence and recording their resolutions. |
| [`backend/app/api/content.py`](/files/backend/app/api/content.py.md) | API routes | Provides an API route for searching and filtering extracted content units within a project. |
| [`backend/app/api/files.py`](/files/backend/app/api/files.py.md) | API routes | Provides an API route for validating and uploading template or source files to a project. |
| [`backend/app/api/generation.py`](/files/backend/app/api/generation.py.md) | API routes | This module exposes API routes for listing generation runs, starting generation, regenerating slides, and retrieving run details. |
| [`backend/app/api/outlines.py`](/files/backend/app/api/outlines.py.md) | API routes | This module exposes API routes for retrieving and editing project slide outlines, approving them, and overriding slide layout mappings. |
| [`backend/app/api/outputs.py`](/files/backend/app/api/outputs.py.md) | API routes | Provides an API route for downloading ready output artifacts associated with a project. |
| [`backend/app/api/projects.py`](/files/backend/app/api/projects.py.md) | API routes | This module exposes API routes for creating, listing, retrieving, and deleting projects and their associated project data. |
| [`backend/app/api/template.py`](/files/backend/app/api/template.py.md) | API routes | This module exposes API routes for analyzing a project’s uploaded presentation template, retrieving its profile, and correcting detected pattern labels. |

## `backend/app/models/`

| File | Role | Description |
|------|------|-------------|
| [`backend/app/models/__init__.py`](/files/backend/app/models/__init__.py.md) | Database models | Marks the models directory as a Python package. |
| [`backend/app/models/entities.py`](/files/backend/app/models/entities.py.md) | Database models | Defines SQLAlchemy models for project configuration, uploaded and extracted content, slide generation, and output artifacts. |

## `backend/app/schemas/`

| File | Role | Description |
|------|------|-------------|
| [`backend/app/schemas/__init__.py`](/files/backend/app/schemas/__init__.py.md) | Request/response schemas | Marks the schemas directory as a Python package. |
| [`backend/app/schemas/contracts.py`](/files/backend/app/schemas/contracts.py.md) | Request/response schemas | Defines Pydantic request and response models for project, file, outline, generation, layout, pattern, and conflict API data. |

## `backend/app/services/`

| File | Role | Description |
|------|------|-------------|
| [`backend/app/services/__init__.py`](/files/backend/app/services/__init__.py.md) | Business logic (service) | Marks the services directory as a Python package. |
| [`backend/app/services/artifact_storage.py`](/files/backend/app/services/artifact_storage.py.md) | Business logic (service) | This service stores and retrieves generated artifacts and uploaded files on the configured local filesystem while maintaining database records and retention… |
| [`backend/app/services/bedrock_client.py`](/files/backend/app/services/bedrock_client.py.md) | Business logic (service) | Provides a lazily initialized AWS Bedrock Runtime client and helpers for generating text and parsing schema-shaped JSON responses. |
| [`backend/app/services/content_intelligence.py`](/files/backend/app/services/content_intelligence.py.md) | Business logic (service) | This service analyzes project content units to identify duplicates, conflicting claims, relevance, topics, and searchable content. |
| [`backend/app/services/file_validation.py`](/files/backend/app/services/file_validation.py.md) | Business logic (service) | This service validates uploaded template and source files and creates or updates their file-asset records. |
| [`backend/app/services/generation_workflow.py`](/files/backend/app/services/generation_workflow.py.md) | Business logic (service) | This service manages generation runs that turn an approved slide plan into generated slide content and presentation artifacts. |
| [`backend/app/services/office_extraction.py`](/files/backend/app/services/office_extraction.py.md) | Business logic (service) | Extracts text and assets from office documents and provides helpers for storing and summarizing extracted content. |
| [`backend/app/services/presentation_qa.py`](/files/backend/app/services/presentation_qa.py.md) | Business logic (service) | This service checks generated slides and output artifacts for presentation quality issues and stores QA findings for generation runs. |
| [`backend/app/services/presentation_rendering.py`](/files/backend/app/services/presentation_rendering.py.md) | Business logic (service) | This file provides service functions for generating presentation XML and PowerPoint artifacts and for handling rendering-related traceability and slide… |
| [`backend/app/services/template_analysis.py`](/files/backend/app/services/template_analysis.py.md) | Business logic (service) | This service extracts PowerPoint template structure and manages the resulting template profiles, layouts, and slide patterns. |

## `backend/tests/`

| File | Role | Description |
|------|------|-------------|
| [`backend/tests/__init__.py`](/files/backend/tests/__init__.py.md) | Tests | Package init. |
| [`backend/tests/conftest.py`](/files/backend/tests/conftest.py.md) | Tests | Backend test setup, written by the pipeline (AGENTIC_SDLC_TEST_HARNESS). |
| [`backend/tests/test_acceptance_journeys.py`](/files/backend/tests/test_acceptance_journeys.py.md) | Tests | Provides acceptance tests and database helpers for project setup, file processing, outlining, generation, and deletion API journeys. |
| [`backend/tests/test_files.py`](/files/backend/tests/test_files.py.md) | Tests | Tests: `client`, `db`, `create_test_project`, `create_minimal_pptx` and 5 more. |
| [`backend/tests/test_generation.py`](/files/backend/tests/test_generation.py.md) | Tests | Provides API tests and database helpers for generation-run creation, listing, details, slide regeneration, artifacts, and layout mapping. |
| [`backend/tests/test_generation_service_regressions.py`](/files/backend/tests/test_generation_service_regressions.py.md) | Tests | Tests: `test_extracted_asset_metadata_keeps_database_column_name`, `test_generate_text_adapts_bedrock_response`. |
| [`backend/tests/test_projects.py`](/files/backend/tests/test_projects.py.md) | Tests | Tests: `client`, `db`, `TestProjectCreation`, `TestProjectListing` and 3 more. |
| [`backend/tests/test_workflow.py`](/files/backend/tests/test_workflow.py.md) | Tests | Provides API workflow tests and database helpers for outlines, conflicts, generation runs, template analysis, and slide-layout overrides. |
| [`backend/tests/test_zz_api_smoke.py`](/files/backend/tests/test_zz_api_smoke.py.md) | Tests | API smoke tests, written by the pipeline (AGENTIC_SDLC_API_SMOKE). |

## `frontend/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/index.html`](/files/frontend/index.html.md) | HTML page | HTML page titled "PowerPoint Generation Agent". |
| [`frontend/package.json`](/files/frontend/package.json.md) | Node package manifest | Package `powerpoint-generation-agent-frontend` v1.0.0; dependencies: axios, react, react-dom, react-router-dom, recharts; scripts: dev, build, test |
| [`frontend/vite.config.js`](/files/frontend/vite.config.js.md) | Build/tool configuration | Build/tool configuration (vite.config.js). |

## `frontend/scripts/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/scripts/agentic-syntax-check.cjs`](/files/frontend/scripts/agentic-syntax-check.cjs.md) | Script | Script (agentic-syntax-check.cjs). |

## `frontend/src/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/src/App.jsx`](/files/frontend/src/App.jsx.md) | App shell and routing | This file provides the application header and routes users to the project list or a project workspace. |
| [`frontend/src/App.smoke.test.jsx`](/files/frontend/src/App.smoke.test.jsx.md) | Tests | Render smoke test (generated by the pipeline — deterministic). |
| [`frontend/src/App.test.jsx`](/files/frontend/src/App.test.jsx.md) | Tests | Tests (App.test.jsx). |
| [`frontend/src/acceptance.test.jsx`](/files/frontend/src/acceptance.test.jsx.md) | Tests | Tests (acceptance.test.jsx). |
| [`frontend/src/agentic-base.css`](/files/frontend/src/agentic-base.css.md) | Stylesheet | Styles. |
| [`frontend/src/agentic-fallback.css`](/files/frontend/src/agentic-fallback.css.md) | Stylesheet | Styles for .back-link, .breadcrumb-row, .button-secondary, .checkbox-field, .checkbox-input, .conflict-card, .empty-state, .field. |
| [`frontend/src/main.jsx`](/files/frontend/src/main.jsx.md) | Frontend entry point | Frontend entry point (main.jsx). |

## `frontend/src/components/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/src/components/ArtifactDownloads.jsx`](/files/frontend/src/components/ArtifactDownloads.jsx.md) | UI component | Lists a generation run’s output artifacts and provides downloads for artifacts marked ready. |
| [`frontend/src/components/ConflictReview.jsx`](/files/frontend/src/components/ConflictReview.jsx.md) | UI component | Loads and displays a project’s unresolved conflicts so users can review evidence and save resolutions. |
| [`frontend/src/components/ContentInventory.jsx`](/files/frontend/src/components/ContentInventory.jsx.md) | UI component | Searches and displays extracted content units for a project, optionally filtered by source file. |
| [`frontend/src/components/FileUpload.jsx`](/files/frontend/src/components/FileUpload.jsx.md) | UI component | Renders a project-file upload form and a table of registered files, with validation and upload status messages. |
| [`frontend/src/components/GenerationReview.jsx`](/files/frontend/src/components/GenerationReview.jsx.md) | UI component | Reviews a project’s outline approval, generation runs, slide previews, and quality findings, and lets users start generation or regenerate selected slides. |
| [`frontend/src/components/OutlineEditor.jsx`](/files/frontend/src/components/OutlineEditor.jsx.md) | UI component | Renders a project outline editor for adding, editing, ordering, saving, approving, and assigning layouts to presentation slides. |
| [`frontend/src/components/ProjectForm.jsx`](/files/frontend/src/components/ProjectForm.jsx.md) | UI component | Collects a project brief and presentation preferences and submits them to create a project. |
| [`frontend/src/components/TemplateReview.jsx`](/files/frontend/src/components/TemplateReview.jsx.md) | UI component | Loads and displays a project’s template profile, including its layouts, detected patterns, theme metadata, and design constraints. |

## `frontend/src/pages/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/src/pages/ProjectList.jsx`](/files/frontend/src/pages/ProjectList.jsx.md) | Page (screen) | This file renders the Projects screen, loading existing projects and allowing users to create and open projects. |
| [`frontend/src/pages/ProjectWorkspace.jsx`](/files/frontend/src/pages/ProjectWorkspace.jsx.md) | Page (screen) | This file renders a selected project's workspace, overview, workflow sections, and deletion controls. |

## `frontend/src/services/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/src/services/api.js`](/files/frontend/src/services/api.js.md) | API client | This file defines frontend API operations for projects, uploaded files, templates, content, conflicts, outlines, generation runs, and downloadable artifacts. |
| [`frontend/src/services/http.js`](/files/frontend/src/services/http.js.md) | API client | This file provides a fetch-based HTTP client that builds API URLs, serializes request data, parses responses, and reports errors. |

## `frontend/src/styles/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/src/styles/app.css`](/files/frontend/src/styles/app.css.md) | Stylesheet | Styles for .app-shell, .app-header, .app-header-inner, .brand, .brand-mark, .primary-nav, .nav-link, .nav-link--active. |

## `frontend/src/test/`

| File | Role | Description |
|------|------|-------------|
| [`frontend/src/test/setup.js`](/files/frontend/src/test/setup.js.md) | Script | Script (setup.js). |
