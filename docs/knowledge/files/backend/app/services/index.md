# backend/app/services/

* [__init__.py](/files/backend/app/services/__init__.py.md) - Marks the services directory as a Python package.
* [artifact_storage.py](/files/backend/app/services/artifact_storage.py.md) - This service stores and retrieves generated artifacts and uploaded files on the configured local filesystem while maintaining database records and retention…
* [bedrock_client.py](/files/backend/app/services/bedrock_client.py.md) - Provides a lazily initialized AWS Bedrock Runtime client and helpers for generating text and parsing schema-shaped JSON responses.
* [content_intelligence.py](/files/backend/app/services/content_intelligence.py.md) - This service analyzes project content units to identify duplicates, conflicting claims, relevance, topics, and searchable content.
* [file_validation.py](/files/backend/app/services/file_validation.py.md) - This service validates uploaded template and source files and creates or updates their file-asset records.
* [generation_workflow.py](/files/backend/app/services/generation_workflow.py.md) - This service manages generation runs that turn an approved slide plan into generated slide content and presentation artifacts.
* [office_extraction.py](/files/backend/app/services/office_extraction.py.md) - Extracts text and assets from office documents and provides helpers for storing and summarizing extracted content.
* [presentation_qa.py](/files/backend/app/services/presentation_qa.py.md) - This service checks generated slides and output artifacts for presentation quality issues and stores QA findings for generation runs.
* [presentation_rendering.py](/files/backend/app/services/presentation_rendering.py.md) - This file provides service functions for generating presentation XML and PowerPoint artifacts and for handling rendering-related traceability and slide…
* [template_analysis.py](/files/backend/app/services/template_analysis.py.md) - This service extracts PowerPoint template structure and manages the resulting template profiles, layouts, and slide patterns.
