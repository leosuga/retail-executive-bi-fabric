"""Executive KPI engine consuming P0.1 Gold exports (or standalone fallback for CI)."""

from __future__ import annotations

import csv
import random
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass(frozen=True)
class RegionalMetric:
    region: str
    net_revenue_brl: float
    gross_margin_brl: float
    margin_pct: float


@dataclass(frozen=True)
class CategoryPVM:
    category: str
    p1_margin_brl: float
    p2_margin_brl: float
    delta_margin_brl: float
    volume_effect_brl: float
    price_effect_brl: float
    cost_effect_brl: float
    mix_effect_brl: float


@dataclass(frozen=True)
class StockoutItem:
    product_id: str
    category: str
    store_count_affected: int
    estimated_7d_lost_revenue_brl: float


@dataclass(frozen=True)
class SupplierRiskItem:
    supplier_id: str
    supplier_name: str
    category_specialty: str
    deliveries: int
    otif_pct: float
    fill_rate_pct: float
    shortage_amount_brl: float
    avg_delay_days: float


@dataclass(frozen=True)
class RFMSegmentMetric:
    segment: str
    customers: int
    monetary_net_brl: float


@dataclass(frozen=True)
class WarRoomSummary:
    data_source_mode: str
    period_days: int
    gross_captured_revenue_brl: float
    net_invoiced_revenue_brl: float
    historical_gross_margin_brl: float
    gross_margin_pct: float
    scd2_distortion_avoided_brl: float
    same_store_revenue_brl: float
    same_store_share_pct: float
    avg_inventory_cost_brl: float
    annualized_gmroi: float
    avg_days_of_supply_pme: float
    avg_supplier_pmp_days: float
    cash_conversion_spread_days: float
    sell_in_otif_rate_pct: float
    sell_in_avg_fill_rate_pct: float
    regional_breakdown: list[RegionalMetric]


@dataclass(frozen=True)
class PVMBridgeSummary:
    period_1_label: str
    period_2_label: str
    p1_margin_brl: float
    p2_margin_brl: float
    delta_margin_brl: float
    volume_effect_brl: float
    price_effect_brl: float
    cost_effect_brl: float
    mix_effect_brl: float
    residual_brl: float
    by_category: list[CategoryPVM]


@dataclass(frozen=True)
class ControlTowerSummary:
    latest_snapshot_date: str
    curve_a_stockout_skus: int
    curve_a_7d_lost_revenue_brl: float
    curve_c_overstock_capital_brl: float
    phantom_inventory_events: int
    top_stockout_skus: list[StockoutItem]
    supplier_ranking: list[SupplierRiskItem]
    rfm_segments: list[RFMSegmentMetric]


@dataclass(frozen=True)
class ExecutiveKPIBundle:
    war_room: WarRoomSummary
    pvm_bridge: PVMBridgeSummary
    control_tower: ControlTowerSummary


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _generate_fallback_gold_tables(seed: int = 42) -> dict[str, list[dict[str, str]]]:
    """Generate a compact deterministic Gold table set when P0.1 sibling folder is absent."""
    rng = random.Random(seed)
    stores = [
        {
            "store_id": f"STR-{i:03d}",
            "region": ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"][(i - 1) % 5],
            "same_store_eligible": "1" if i <= 8 else "0",
        }
        for i in range(1, 11)
    ]
    stores.append(
        {"store_id": "ECOM-01", "region": "Sudeste", "same_store_eligible": "1"}
    )

    suppliers = [
        {
            "supplier_id": "SUP-001",
            "supplier_name": "TecnoBrasil S.A.",
            "category_specialty": "Eletrônicos",
            "payment_terms_days": "45",
        },
        {
            "supplier_id": "SUP-002",
            "supplier_name": "MegaVolt Importadora",
            "category_specialty": "Eletrônicos",
            "payment_terms_days": "30",
        },
        {
            "supplier_id": "SUP-003",
            "supplier_name": "Moda Urbana Dist.",
            "category_specialty": "Moda & Acessórios",
            "payment_terms_days": "60",
        },
    ]

    skus = [
        ("SKU-0001", "Eletrônicos", "A", 900.0, 540.0, 620.0),
        ("SKU-0002", "Casa & Cozinha", "A", 280.0, 150.0, 175.0),
        ("SKU-0003", "Moda & Acessórios", "B", 160.0, 72.0, 78.0),
        ("SKU-0004", "Alimentos & Bebidas", "C", 65.0, 42.0, 48.0),
    ]

    sales: list[dict[str, str]] = []
    start = date(2026, 5, 1)
    for d_off in range(180):
        cur_d = start + timedelta(days=d_off)
        is_p2 = cur_d >= date(2026, 8, 1)
        for o_i in range(4):
            oid = f"ORD-{d_off:03d}-{o_i}"
            st = rng.choice(stores)
            pid, cat, abc, price_p1, cost_p1, cost_p2 = rng.choice(skus)
            qty = rng.randint(1, 3)
            price = price_p1 * (1.03 if is_p2 else 1.0)
            cost = cost_p2 if is_p2 else cost_p1
            gross = round(qty * price, 2)
            rec = 0 if (d_off + o_i) % 15 == 0 else 1
            canc = gross if rec == 0 else 0.0
            disc = round(gross * 0.05, 2) if rec == 1 else 0.0
            tax = round((gross - disc) * 0.18, 2) if rec == 1 else 0.0
            net = round(gross - canc - disc - tax, 2)
            hist_cogs = round(qty * cost, 2) if rec == 1 else 0.0
            hist_m = round(net - hist_cogs, 2) if rec == 1 else 0.0
            naive_cogs = round(qty * cost_p2, 2) if rec == 1 else 0.0
            naive_m = round(net - naive_cogs, 2) if rec == 1 else 0.0
            sales.append(
                {
                    "order_id": oid,
                    "order_item_seq": "1",
                    "order_date": cur_d.isoformat(),
                    "customer_id": f"CUST-{(d_off * 4 + o_i) % 180:05d}",
                    "store_id": st["store_id"],
                    "channel": "ecommerce" if st["store_id"] == "ECOM-01" else "physical_store",
                    "is_financially_recognized": str(rec),
                    "product_id": pid,
                    "category": cat,
                    "abc_class": abc,
                    "quantity": str(qty),
                    "gross_captured_revenue_brl": str(gross),
                    "net_invoiced_revenue_brl": str(net),
                    "historical_cogs_brl": str(hist_cogs),
                    "historical_gross_margin_brl": str(hist_m),
                    "naive_scd1_margin_brl": str(naive_m),
                }
            )

    inventory: list[dict[str, str]] = []
    for d_back in range(3):
        snap_d = (date(2026, 10, 27) - timedelta(days=d_back)).isoformat()
        for st in stores[:5]:
            for pid, cat, abc, price_p1, _, cost_p2 in skus:
                is_so = abc == "A" and st["store_id"] == "STR-001"
                is_os = abc == "C"
                is_ph = abc == "B" and st["store_id"] == "STR-002"
                qty = 0 if is_so else (95 if is_os else 24)
                dos = 0.0 if is_so else (110.0 if is_os else 16.0)
                inventory.append(
                    {
                        "snapshot_date": snap_d,
                        "store_id": st["store_id"],
                        "product_id": pid,
                        "category": cat,
                        "abc_class": abc,
                        "system_stock_qty": str(qty),
                        "days_of_supply": str(dos),
                        "stockout_flag": "1" if is_so else "0",
                        "overstock_flag": "1" if is_os else "0",
                        "phantom_inventory_flag": "1" if is_ph else "0",
                        "stock_value_at_cost_brl": str(round(qty * cost_p2, 2)),
                        "estimated_7d_lost_revenue_brl": (
                            str(round(3.2 * price_p1 * 7, 2)) if is_so else "0.0"
                        ),
                    }
                )

    sell_in: list[dict[str, str]] = []
    for idx in range(30):
        sup = suppliers[idx % len(suppliers)]
        is_bad = sup["supplier_id"] == "SUP-002"
        otif = 0 if (is_bad and idx % 2 == 0) else 1
        fill = 0.80 if (is_bad and idx % 3 == 0) else 1.0
        delay = 3 if otif == 0 else 0
        sell_in.append(
            {
                "delivery_id": f"DEL-{idx:04d}",
                "supplier_id": sup["supplier_id"],
                "supplier_name": sup["supplier_name"],
                "category": sup["category_specialty"],
                "otif_flag": str(otif),
                "fill_rate_pct": str(fill),
                "shortage_amount_brl": str(round((1.0 - fill) * 5000.0, 2)),
                "delay_days": str(delay),
            }
        )

    customers = [
        {"rfm_segment": "Champions", "monetary_net_brl": "42000.0"},
        {"rfm_segment": "Loyal", "monetary_net_brl": "58000.0"},
        {"rfm_segment": "Potential", "monetary_net_brl": "28000.0"},
        {"rfm_segment": "At Risk", "monetary_net_brl": "19000.0"},
    ]

    return {
        "dim_store": stores,
        "dim_supplier": suppliers,
        "dim_customer_rfm": customers,
        "fct_sales_omnicanal": sales,
        "fct_inventory_daily": inventory,
        "fct_sell_in_purchases": sell_in,
    }


def _compute_pvm_bridge(
    sales_rows: list[dict[str, str]],
    p1_end: str = "2026-07-31",
) -> PVMBridgeSummary:
    """Compute exact additive 4-factor Price-Volume-Mix decomposition across SKUs."""
    # Aggregate recognized units, net revenue, and historical COGS per (sku, category, period)
    sku_cat: dict[str, str] = {}
    p1_data: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])  # qty, rev, cogs
    p2_data: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])

    for row in sales_rows:
        if int(row["is_financially_recognized"]) != 1:
            continue
        sku = row["product_id"]
        sku_cat[sku] = row["category"]
        qty = float(row["quantity"])
        rev = float(row["net_invoiced_revenue_brl"])
        cogs = float(row["historical_cogs_brl"])
        target = p1_data if row["order_date"] <= p1_end else p2_data
        target[sku][0] += qty
        target[sku][1] += rev
        target[sku][2] += cogs

    all_skus = sorted(set(p1_data.keys()) | set(p2_data.keys()))
    q1_total = sum(v[0] for v in p1_data.values())
    q2_total = sum(v[0] for v in p2_data.values())

    cat_acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    # [p1_m, p2_m, vol, price, cost, mix]

    for sku in all_skus:
        q1, r1, c1 = p1_data[sku]
        q2, r2, c2 = p2_data[sku]
        m1 = r1 - c1
        m2 = r2 - c2
        cat = sku_cat[sku]

        if q1 > 0 and q2 > 0:
            p1_unit, c1_unit, m1_unit = r1 / q1, c1 / q1, m1 / q1
            p2_unit, c2_unit = r2 / q2, c2 / q2
            s1 = q1 / q1_total
            s2 = q2 / q2_total

            vol_eff = (q2_total - q1_total) * s1 * m1_unit
            mix_eff = q2_total * (s2 - s1) * m1_unit
            price_eff = q2 * (p2_unit - p1_unit)
            cost_eff = -q2 * (c2_unit - c1_unit)
        elif q1 == 0 and q2 > 0:
            vol_eff, price_eff, cost_eff, mix_eff = 0.0, 0.0, 0.0, m2
        else:
            m1_unit = m1 / q1 if q1 > 0 else 0.0
            s1 = (q1 / q1_total) if q1_total > 0 else 0.0
            vol_eff = (q2_total - q1_total) * s1 * m1_unit
            mix_eff = q2_total * (0.0 - s1) * m1_unit
            price_eff = 0.0
            cost_eff = 0.0

        acc = cat_acc[cat]
        acc[0] += m1
        acc[1] += m2
        acc[2] += vol_eff
        acc[3] += price_eff
        acc[4] += cost_eff
        acc[5] += mix_eff

    by_category: list[CategoryPVM] = []
    tot_p1 = tot_p2 = tot_vol = tot_price = tot_cost = tot_mix = 0.0
    for cat, (m1_c, m2_c, v_c, p_c, cost_c, mix_c) in sorted(cat_acc.items()):
        tot_p1 += m1_c
        tot_p2 += m2_c
        tot_vol += v_c
        tot_price += p_c
        tot_cost += cost_c
        tot_mix += mix_c
        by_category.append(
            CategoryPVM(
                category=cat,
                p1_margin_brl=round(m1_c, 2),
                p2_margin_brl=round(m2_c, 2),
                delta_margin_brl=round(m2_c - m1_c, 2),
                volume_effect_brl=round(v_c, 2),
                price_effect_brl=round(p_c, 2),
                cost_effect_brl=round(cost_c, 2),
                mix_effect_brl=round(mix_c, 2),
            )
        )

    p1_r = round(tot_p1, 2)
    p2_r = round(tot_p2, 2)
    delta_r = round(p2_r - p1_r, 2)
    vol_r = round(tot_vol, 2)
    price_r = round(tot_price, 2)
    cost_r = round(tot_cost, 2)
    mix_r = round(tot_mix, 2)
    residual = round(delta_r - (vol_r + price_r + cost_r + mix_r), 2)

    return PVMBridgeSummary(
        period_1_label="May–Jul 2026",
        period_2_label="Aug–Oct 2026",
        p1_margin_brl=p1_r,
        p2_margin_brl=p2_r,
        delta_margin_brl=delta_r,
        volume_effect_brl=vol_r,
        price_effect_brl=price_r,
        cost_effect_brl=cost_r,
        mix_effect_brl=mix_r,
        residual_brl=residual,
        by_category=by_category,
    )


def compute_executive_kpis(gold_dir: Path | None = None) -> ExecutiveKPIBundle:
    """Compute all 3 executive screens from P0.1 Gold CSVs or standalone CI fallback."""
    required = [
        "dim_store.csv",
        "dim_supplier.csv",
        "dim_customer_rfm.csv",
        "fct_sales_omnicanal.csv",
        "fct_inventory_daily.csv",
        "fct_sell_in_purchases.csv",
    ]
    if gold_dir is not None and all((gold_dir / fname).exists() for fname in required):
        source_mode = "p0_1_gold_export"
        tables = {
            fname.removesuffix(".csv"): _read_csv_rows(gold_dir / fname)
            for fname in required
        }
    else:
        source_mode = "standalone_synthetic_fallback"
        tables = _generate_fallback_gold_tables()

    stores_map = {r["store_id"]: r for r in tables["dim_store"]}
    sales = tables["fct_sales_omnicanal"]
    inventory = tables["fct_inventory_daily"]
    sell_in = tables["fct_sell_in_purchases"]
    suppliers = tables["dim_supplier"]
    customers = tables["dim_customer_rfm"]

    # 1. War Room KPIs
    unique_dates = {r["order_date"] for r in sales}
    period_days = max(1, len(unique_dates))

    gross_cap = sum(float(r["gross_captured_revenue_brl"]) for r in sales)
    net_rev = sum(float(r["net_invoiced_revenue_brl"]) for r in sales)
    hist_margin = sum(float(r["historical_gross_margin_brl"]) for r in sales)
    naive_margin = sum(float(r["naive_scd1_margin_brl"]) for r in sales)
    sss_rev = sum(
        float(r["net_invoiced_revenue_brl"])
        for r in sales
        if stores_map.get(r["store_id"], {}).get("same_store_eligible") == "1"
    )

    reg_acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for r in sales:
        reg = stores_map.get(r["store_id"], {}).get("region", "Unknown")
        reg_acc[reg][0] += float(r["net_invoiced_revenue_brl"])
        reg_acc[reg][1] += float(r["historical_gross_margin_brl"])

    regional_breakdown = [
        RegionalMetric(
            region=reg,
            net_revenue_brl=round(rev, 2),
            gross_margin_brl=round(mar, 2),
            margin_pct=round((mar / rev * 100.0) if rev > 0 else 0.0, 2),
        )
        for reg, (rev, mar) in sorted(reg_acc.items(), key=lambda kv: kv[1][0], reverse=True)
    ]

    # Inventory average across snapshot dates for GMROI
    inv_by_day: dict[str, float] = defaultdict(float)
    for r in inventory:
        inv_by_day[r["snapshot_date"]] += float(r["stock_value_at_cost_brl"])
    avg_inv_cost = (sum(inv_by_day.values()) / len(inv_by_day)) if inv_by_day else 1.0
    annualized_margin = hist_margin * (365.0 / period_days)
    gmroi = annualized_margin / avg_inv_cost if avg_inv_cost > 0 else 0.0

    latest_snap = max(inv_by_day.keys())
    latest_inv = [r for r in inventory if r["snapshot_date"] == latest_snap]
    avg_dos = (
        sum(float(r["days_of_supply"]) for r in latest_inv) / len(latest_inv)
        if latest_inv
        else 0.0
    )
    avg_pmp = (
        sum(float(s["payment_terms_days"]) for s in suppliers) / len(suppliers)
        if suppliers
        else 0.0
    )

    otif_rate = (
        sum(int(r["otif_flag"]) for r in sell_in) / len(sell_in) * 100.0 if sell_in else 0.0
    )
    fill_rate = (
        sum(float(r["fill_rate_pct"]) for r in sell_in) / len(sell_in) * 100.0
        if sell_in
        else 0.0
    )

    war_room = WarRoomSummary(
        data_source_mode=source_mode,
        period_days=period_days,
        gross_captured_revenue_brl=round(gross_cap, 2),
        net_invoiced_revenue_brl=round(net_rev, 2),
        historical_gross_margin_brl=round(hist_margin, 2),
        gross_margin_pct=round((hist_margin / net_rev * 100.0) if net_rev > 0 else 0.0, 2),
        scd2_distortion_avoided_brl=round(hist_margin - naive_margin, 2),
        same_store_revenue_brl=round(sss_rev, 2),
        same_store_share_pct=round((sss_rev / net_rev * 100.0) if net_rev > 0 else 0.0, 2),
        avg_inventory_cost_brl=round(avg_inv_cost, 2),
        annualized_gmroi=round(gmroi, 2),
        avg_days_of_supply_pme=round(avg_dos, 1),
        avg_supplier_pmp_days=round(avg_pmp, 1),
        cash_conversion_spread_days=round(avg_pmp - avg_dos, 1),
        sell_in_otif_rate_pct=round(otif_rate, 2),
        sell_in_avg_fill_rate_pct=round(fill_rate, 2),
        regional_breakdown=regional_breakdown,
    )

    # 2. PVM Margin Bridge
    pvm_bridge = _compute_pvm_bridge(sales)

    # 3. Control Tower
    so_skus: dict[str, tuple[str, set[str], float]] = {}
    overstock_cap = 0.0
    phantom_cnt = 0
    total_7d_risk = 0.0

    for r in latest_inv:
        if r["stockout_flag"] == "1" and r["abc_class"] == "A":
            pid = r["product_id"]
            risk = float(r["estimated_7d_lost_revenue_brl"])
            total_7d_risk += risk
            if pid not in so_skus:
                so_skus[pid] = (r["category"], set(), 0.0)
            cat_s, st_set, acc_risk = so_skus[pid]
            st_set.add(r["store_id"])
            so_skus[pid] = (cat_s, st_set, acc_risk + risk)
        if r["overstock_flag"] == "1":
            overstock_cap += float(r["stock_value_at_cost_brl"])
        if r["phantom_inventory_flag"] == "1":
            phantom_cnt += 1

    top_stockouts = [
        StockoutItem(
            product_id=pid,
            category=cat_s,
            store_count_affected=len(st_set),
            estimated_7d_lost_revenue_brl=round(risk, 2),
        )
        for pid, (cat_s, st_set, risk) in sorted(
            so_skus.items(), key=lambda kv: kv[1][2], reverse=True
        )
    ][:8]

    sup_meta = {s["supplier_id"]: s for s in suppliers}
    sup_acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0])
    # [count, otif_sum, fill_sum, shortage_sum, delay_sum]
    for r in sell_in:
        sid = r["supplier_id"]
        a = sup_acc[sid]
        a[0] += 1
        a[1] += int(r["otif_flag"])
        a[2] += float(r["fill_rate_pct"])
        a[3] += float(r["shortage_amount_brl"])
        a[4] += float(r["delay_days"])

    supplier_ranking = [
        SupplierRiskItem(
            supplier_id=sid,
            supplier_name=sup_meta[sid]["supplier_name"],
            category_specialty=sup_meta[sid]["category_specialty"],
            deliveries=int(a[0]),
            otif_pct=round((a[1] / a[0]) * 100.0, 2),
            fill_rate_pct=round((a[2] / a[0]) * 100.0, 2),
            shortage_amount_brl=round(a[3], 2),
            avg_delay_days=round(a[4] / a[0], 1),
        )
        for sid, a in sup_acc.items()
    ]
    supplier_ranking.sort(key=lambda item: item.otif_pct)

    rfm_acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for r in customers:
        seg = r["rfm_segment"]
        rfm_acc[seg][0] += 1
        rfm_acc[seg][1] += float(r["monetary_net_brl"])

    rfm_segments = [
        RFMSegmentMetric(
            segment=seg,
            customers=int(vals[0]),
            monetary_net_brl=round(vals[1], 2),
        )
        for seg, vals in sorted(rfm_acc.items(), key=lambda kv: kv[1][1], reverse=True)
    ]

    control_tower = ControlTowerSummary(
        latest_snapshot_date=latest_snap,
        curve_a_stockout_skus=len(so_skus),
        curve_a_7d_lost_revenue_brl=round(total_7d_risk, 2),
        curve_c_overstock_capital_brl=round(overstock_cap, 2),
        phantom_inventory_events=phantom_cnt,
        top_stockout_skus=top_stockouts,
        supplier_ranking=supplier_ranking,
        rfm_segments=rfm_segments,
    )

    return ExecutiveKPIBundle(
        war_room=war_room,
        pvm_bridge=pvm_bridge,
        control_tower=control_tower,
    )
