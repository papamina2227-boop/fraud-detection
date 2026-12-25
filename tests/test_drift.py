import json

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

REFERENCE_FILE = PROJECT_ROOT / "data/reference/reference_transactions.csv"
DRIFT_FILE = PROJECT_ROOT / "data/drift/drift_transactions.csv"

HTML_REPORT = PROJECT_ROOT / "reports/data_drift_report.html"
JSON_REPORT = PROJECT_ROOT / "reports/data_drift_report.json"


# Test 1 : vérifier les données de référence
def test_reference_data_exists():
    assert REFERENCE_FILE.exists()


# Test 2 : vérifier les données avec dérive
def test_drift_data_exists():
    assert DRIFT_FILE.exists()


# Test 3 : vérifier le rapport HTML
def test_html_report_exists():
    assert HTML_REPORT.exists()


# Test 4 : vérifier le rapport JSON
def test_json_report_exists():
    assert JSON_REPORT.exists()


# Test 5 : vérifier le contenu du rapport JSON
def test_json_report_content():
    with open(JSON_REPORT, "r", encoding="utf-8") as file:
        report = json.load(file)

    assert isinstance(report, dict)
    assert len(report) > 0