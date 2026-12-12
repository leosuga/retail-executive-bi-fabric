"""Automated tests for Fabric PySpark notebook, PBIP/TMDL model, KPI math, PVM, and HTML demo."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from src.demo.build_dashboard_html import build_executive_dashboard_html
from src.fabric.kpi_engine import compute_executive_kpis

PROJECT_ROOT = Path(__file__).resolve().parents[1]
P01_GOLD_DIR = PROJECT_ROOT.parent / "retail-modern-data-platform" / "data" / "gold"


def test_pvm_mathematical_closure_and_kpis_standalone_fallback() -> None:
    # Passing a non-existent folder exercises the deterministic standalone CI fallback
    bundle = compute_executive_kpis(PROJECT_ROOT / "non_existent_gold_dir")
    assert bundle.war_room.data_source_mode == "standalone_synthetic_fallback"
    assert bundle.war_room.net_invoiced_revenue_brl > 0
    assert bundle.war_room.annualized_gmroi > 0
    assert abs(bundle.pvm_bridge.residual_brl) <= 0.05
    assert bundle.control_tower.curve_a_stockout_skus > 0
    assert bundle.control_tower.phantom_inventory_events > 0
    assert len(bundle.control_tower.supplier_ranking) >= 2


def test_real_p01_gold_handoff_if_present() -> None:
    if not P01_GOLD_DIR.exists():
        return
    bundle = compute_executive_kpis(P01_GOLD_DIR)
    assert bundle.war_room.data_source_mode == "p0_1_gold_export"
    assert bundle.war_room.net_invoiced_revenue_brl > 1_000_000.0
    assert bundle.war_room.annualized_gmroi > 0
    assert abs(bundle.pvm_bridge.residual_brl) <= 0.05
    assert len(bundle.war_room.regional_breakdown) == 5
    assert len(bundle.control_tower.supplier_ranking) == 12


def test_build_interactive_html_demo_contains_three_screens(tmp_path: Path) -> None:
    gold_source = P01_GOLD_DIR if P01_GOLD_DIR.exists() else None
    bundle = compute_executive_kpis(gold_source)
    out = build_executive_dashboard_html(bundle, tmp_path / "demo.html")

    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "1. War Room C-Level" in content
    assert "2. Margin PVM Bridge" in content
    assert "3. Inventory &amp; OTIF Tower" in content
    assert "Annualized GMROI" in content


def test_fabric_notebook_and_pbip_tmdl_artifacts_valid() -> None:
    nb_path = PROJECT_ROOT / "notebooks" / "01_fabric_lakehouse_gold_delta.ipynb"
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    joined_src = "\n".join("".join(c["source"]) for c in nb["cells"])
    assert "spark.sql.parquet.vorder.enabled" in joined_src
    assert "ZORDER BY" in joined_src

    pbip_path = PROJECT_ROOT / "powerbi" / "RetailExecutiveBI.pbip"
    pbism_path = (
        PROJECT_ROOT / "powerbi" / "RetailExecutiveBI.SemanticModel" / "definition.pbism"
    )
    assert json.loads(pbip_path.read_text(encoding="utf-8"))["version"] == "1.0"
    assert json.loads(pbism_path.read_text(encoding="utf-8"))["version"] == "4.2"

    tmdl_dir = PROJECT_ROOT / "powerbi" / "RetailExecutiveBI.SemanticModel" / "definition"
    measures_tmdl = (tmdl_dir / "tables" / "_Measures.tmdl").read_text(encoding="utf-8")
    assert "GMROI (Annualized)" in measures_tmdl
    assert "Same-Store Net Revenue (SSS)" in measures_tmdl
    assert "Supplier OTIF Rate %" in measures_tmdl

    assert (tmdl_dir / "model.tmdl").exists()
    assert (tmdl_dir / "relationships.tmdl").exists()
    assert (tmdl_dir / "tables" / "TimeIntelligence.tmdl").exists()
    assert (tmdl_dir / "roles" / "RegionalManagerRLS.tmdl").exists()

    svg_path = PROJECT_ROOT / "docs" / "assets" / "fabric_bi_architecture.svg"
    ET.fromstring(svg_path.read_text(encoding="utf-8"))
