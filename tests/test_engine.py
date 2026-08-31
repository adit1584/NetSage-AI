"""Unit tests for NetSageEngine and dataset validation (src/engine.py)."""
import pytest
from src.engine import NetSageEngine


@pytest.fixture
def engine():
    return NetSageEngine()


def test_dataset_coverage_and_schema(engine):
    df = engine.load_dataset()
    # Requirement: At least 30 cases
    assert len(df) >= 30, f"Expected at least 30 cases, found {len(df)}"

    required_columns = [
        "case_id",
        "symptom",
        "topology_note",
        "concept_tag",
        "severity",
        "expected_fault",
        "osi_layer",
        "target_device",
        "show_outputs",
    ]
    for col in required_columns:
        assert col in df.columns, f"Missing required column: {col}"
        # Ensure no nulls in required columns
        assert df[col].isnull().sum() == 0, f"Found null entries in column {col}"


def test_diagnose_uc_01_case(engine):
    case = engine.get_case("NET-001")
    assert case is not None
    assert case["case_id"] == "NET-001"

    diag = engine.diagnose_case(case)
    assert diag["case_id"] == "NET-001"
    assert "deterministic_check" in diag
    assert "ai_diagnosis" in diag

    ai = diag["ai_diagnosis"]
    assert "root_cause" in ai
    assert "osi_layer" in ai
    assert "confidence" in ai
    assert "evidence" in ai
    assert "next_command" in ai
    assert "fix_steps" in ai
    assert len(ai["fix_steps"]) > 0
    assert ai["confidence"] > 0.8


def test_audit_logging_and_metrics(engine):
    metrics_before = engine.get_audit_metrics()
    assert metrics_before["total_reviews"] >= 5  # Initial 5 human corrections

    # Record a test review
    entry = engine.record_human_action(
        case_id="NET-TEST-999",
        concept_tag="VLAN & Trunking",
        severity="High",
        ai_diagnosis={"root_cause": "Test fault", "confidence": 0.95},
        human_decision="Accepted",
        operator_id="TEST_OPERATOR",
        operator_notes="Unit test execution verification.",
        deployed_fix=["configure terminal", "no shutdown"],
    )

    assert entry["audit_id"].startswith("AUDIT-")
    assert entry["human_decision"] == "Accepted"
    assert entry["agreement_match"] is True

    metrics_after = engine.get_audit_metrics()
    assert metrics_after["total_reviews"] == metrics_before["total_reviews"] + 1
