"""CLI entrypoint for retail-executive-bi-fabric."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.demo.build_dashboard_html import build_executive_dashboard_html
from src.fabric.kpi_engine import ExecutiveKPIBundle, compute_executive_kpis

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GOLD_DIR = PROJECT_ROOT.parent / "retail-modern-data-platform" / "data" / "gold"
DEFAULT_DEMO_HTML = PROJECT_ROOT / "demo" / "executive_war_room.html"


def _print_kpi_report(bundle: ExecutiveKPIBundle) -> None:
    wr = bundle.war_room
    pvm = bundle.pvm_bridge
    ct = bundle.control_tower

    print("\n=== Executive Retail BI & Fabric Lakehouse — KPI Verification ===")
    print(f"Data Source Mode: {wr.data_source_mode} ({wr.period_days} days)")
    print("\n[Screen 1] C-Level War Room:")
    print(f"  Net Invoiced Revenue:       R$ {wr.net_invoiced_revenue_brl:,.2f}")
    print(
        f"  Historical Margin (SCD2):   R$ {wr.historical_gross_margin_brl:,.2f} "
        f"({wr.gross_margin_pct:.2f}%)"
    )
    print(f"  SCD2 Distortion Protected:  R$ {wr.scd2_distortion_avoided_brl:,.2f}")
    print(
        f"  Same-Store Sales (SSS):     R$ {wr.same_store_revenue_brl:,.2f} "
        f"({wr.same_store_share_pct:.2f}%)"
    )
    print(
        f"  Annualized GMROI:           {wr.annualized_gmroi:.2f}x "
        f"(Avg Inv Cost: R$ {wr.avg_inventory_cost_brl:,.2f})"
    )
    print(
        f"  Cash Cycle (PME vs PMP):    {wr.avg_days_of_supply_pme:.1f}d vs "
        f"{wr.avg_supplier_pmp_days:.1f}d (Spread: {wr.cash_conversion_spread_days:+.1f}d)"
    )

    print(f"\n[Screen 2] Price-Volume-Mix Bridge ({pvm.period_1_label} -> {pvm.period_2_label}):")
    print(f"  Period 1 Margin:            R$ {pvm.p1_margin_brl:,.2f}")
    print(f"  Period 2 Margin:            R$ {pvm.p2_margin_brl:,.2f}")
    print(f"  Delta Margin:               R$ {pvm.delta_margin_brl:,.2f}")
    print(f"  (+) Volume Effect:          R$ {pvm.volume_effect_brl:,.2f}")
    print(f"  (+) Price Effect:           R$ {pvm.price_effect_brl:,.2f}")
    print(f"  (+) Cost (CMV) Effect:      R$ {pvm.cost_effect_brl:,.2f}")
    print(f"  (+) Mix Effect:             R$ {pvm.mix_effect_brl:,.2f}")
    print(f"  [Additive Residual]:        R$ {pvm.residual_brl:,.2f}")

    print(f"\n[Screen 3] Inventory & OTIF Control Tower (Snapshot: {ct.latest_snapshot_date}):")
    print(
        f"  Curve A Stockout SKUs:      {ct.curve_a_stockout_skus} "
        f"(7d Risk: R$ {ct.curve_a_7d_lost_revenue_brl:,.2f})"
    )
    print(f"  Curve C Overstock Capital:  R$ {ct.curve_c_overstock_capital_brl:,.2f}")
    print(f"  Phantom Inventory Events:   {ct.phantom_inventory_events}")
    critical = [s for s in ct.supplier_ranking if s.otif_pct < 70.0]
    print(
        f"  Supplier OTIF / Fill Rate:  {wr.sell_in_otif_rate_pct:.2f}% / "
        f"{wr.sell_in_avg_fill_rate_pct:.2f}% ({len(critical)} suppliers < 70% OTIF)"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Executive Retail BI & Fabric CLI")
    parser.add_argument(
        "command",
        choices=["compute", "build-demo", "run-all"],
        help="Execution stage.",
    )
    parser.add_argument("--gold-dir", type=Path, default=DEFAULT_GOLD_DIR)
    parser.add_argument("--demo-out", type=Path, default=DEFAULT_DEMO_HTML)
    args = parser.parse_args(argv)

    bundle = compute_executive_kpis(args.gold_dir)

    if args.command in ("compute", "run-all"):
        _print_kpi_report(bundle)

    if args.command in ("build-demo", "run-all"):
        out = build_executive_dashboard_html(bundle, args.demo_out)
        print(f"\nBuilt interactive 3-screen executive HTML demo at {out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
