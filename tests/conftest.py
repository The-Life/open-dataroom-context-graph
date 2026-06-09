from pathlib import Path

import json

import pytest
from openpyxl import Workbook


@pytest.fixture
def mini_dataroom(tmp_path: Path) -> Path:
    root = tmp_path / "dataroom"
    (root / "metadata").mkdir(parents=True)
    (root / "customer_contracts").mkdir()
    (root / "vendor_agreements").mkdir()
    entities = {
        "company": {"name": "Northstar Dental Group", "industry": "Dental services"},
        "customers": [
            {"name": "Buckeye Family Health Plan", "annual_revenue_millions": 5.8}
        ],
        "vendors": [
            {"name": "CloudDent Practice Systems", "risk_level": "high"}
        ],
        "employees": [{"name": "Maya Patel", "role": "CEO"}],
        "revenue": {"2025_total_millions": 24.8, "growth_pct_2024_to_2025": 11.7},
        "risks": [
            {
                "id": "R-001",
                "title": "Revenue growth inconsistency",
                "severity": "high",
                "source_documents": ["cim.md", "revenue_summary.xlsx"],
            }
        ],
    }
    (root / "metadata" / "entities.json").write_text(json.dumps(entities), encoding="utf-8")
    (root / "cim.md").write_text(
        "Northstar Dental Group serves Buckeye Family Health Plan and relies on CloudDent Practice Systems.",
        encoding="utf-8",
    )
    (root / "customer_contracts" / "buckeye.md").write_text(
        "Buckeye Family Health Plan contract with Northstar Dental Group.", encoding="utf-8"
    )
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Revenue"
    sheet.append(["Company", "Revenue 2025", "Growth"])
    sheet.append(["Northstar Dental Group", 24.8, "11.7%"] )
    workbook.save(root / "revenue_summary.xlsx")
    return root
