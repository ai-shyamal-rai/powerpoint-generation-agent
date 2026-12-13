# backend/tests/

* [__init__.py](/files/backend/tests/__init__.py.md) - Package init.
* [conftest.py](/files/backend/tests/conftest.py.md) - Backend test setup, written by the pipeline (AGENTIC_SDLC_TEST_HARNESS).
* [test_acceptance_journeys.py](/files/backend/tests/test_acceptance_journeys.py.md) - Provides acceptance tests and database helpers for project setup, file processing, outlining, generation, and deletion API journeys.
* [test_files.py](/files/backend/tests/test_files.py.md) - Tests: `client`, `db`, `create_test_project`, `create_minimal_pptx` and 5 more.
* [test_generation.py](/files/backend/tests/test_generation.py.md) - Provides API tests and database helpers for generation-run creation, listing, details, slide regeneration, artifacts, and layout mapping.
* [test_generation_service_regressions.py](/files/backend/tests/test_generation_service_regressions.py.md) - Tests: `test_extracted_asset_metadata_keeps_database_column_name`, `test_generate_text_adapts_bedrock_response`.
* [test_projects.py](/files/backend/tests/test_projects.py.md) - Tests: `client`, `db`, `TestProjectCreation`, `TestProjectListing` and 3 more.
* [test_workflow.py](/files/backend/tests/test_workflow.py.md) - Provides API workflow tests and database helpers for outlines, conflicts, generation runs, template analysis, and slide-layout overrides.
* [test_zz_api_smoke.py](/files/backend/tests/test_zz_api_smoke.py.md) - API smoke tests, written by the pipeline (AGENTIC_SDLC_API_SMOKE).
