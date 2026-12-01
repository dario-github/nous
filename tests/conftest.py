import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).parent))  # allow `from _paths import ...`

from _paths import CLAWD_ROOT, ENTITIES_ROOT  # noqa: F401 — re-export

# Local KG entities directory ($CLAWD_ROOT/memory/entities). Skip tests that read it when absent.
skip_without_clawd_entities = pytest.mark.skipif(
    not ENTITIES_ROOT.exists(),
    reason=(
        f"Entities directory not found: {ENTITIES_ROOT} "
        "(set CLAWD_ROOT to a populated memory/entities directory to run these tests)."
    ),
)

# Populated nous.db at repo root. Skip when absent (NousDB creates an empty DB on open).
_POPULATED_NOUS_DB = Path(__file__).resolve().parent.parent / "nous.db"
skip_without_populated_nous_db = pytest.mark.skipif(
    not _POPULATED_NOUS_DB.is_file(),
    reason=(
        f"Populated database file not found: {_POPULATED_NOUS_DB}. "
        "Skipping populated-DB checks when local nous.db is absent."
    ),
)

# Latency gate remains 100ms locally; skip on shared CI runners.
skip_latency_gate_on_ci = pytest.mark.skipif(
    "CI" in os.environ,
    reason="CI env var is set; skipping timing-sensitive latency gate on shared runners.",
)

_CLAWD_ENTITY_TESTS = (
    "test_parser.py::TestParsePersonFile::",
    "test_parser.py::TestParseConceptFile::",
    "test_parser.py::TestRelationParsing::",
    "test_parser.py::TestScanEntitiesDir::test_min_entity_count",
    "test_parser.py::TestScanEntitiesDir::test_print_entity_count",
    "test_query.py::TestFindEntity::test_find_existing_entity",
    "test_query.py::TestFindEntity::test_find_returns_all_fields",
    "test_query.py::TestFindByType::test_find_persons",
    "test_sync.py::TestPerformance::test_no_change_under_200ms",
)

_POPULATED_DB_TESTS = (
    "test_audit_fix3_kg_data.py::TestKGNotEmpty::",
)

_CI_LATENCY_TESTS = (
    "test_constraints.py::TestGateAPI::test_gate_latency_is_fast",
)


def pytest_collection_modifyitems(config, items):
    """Apply shared skipif markers to host-data and CI-latency tests."""
    for item in items:
        nodeid = item.nodeid
        if any(needle in nodeid for needle in _CLAWD_ENTITY_TESTS):
            item.add_marker(skip_without_clawd_entities)
        if any(needle in nodeid for needle in _POPULATED_DB_TESTS):
            item.add_marker(skip_without_populated_nous_db)
        if any(needle in nodeid for needle in _CI_LATENCY_TESTS):
            item.add_marker(skip_latency_gate_on_ci)
