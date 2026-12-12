# VertiPaq & Direct Lake Semantic Model Optimization Guide

This semantic model follows **Microsoft Fabric Direct Lake** and **VertiPaq** memory-efficiency best practices so executive dashboards refresh in sub-second latency without unnecessary Capacity Unit (CU) throttling.

---

## 1. Structural Design Rules Applied in `.pbip` / TMDL

| Optimization Control | Applied Setting | VertiPaq / Direct Lake Impact |
| :--- | :--- | :--- |
| **Pure Star Schema** | 3 Facts + 5 Conformed Dimensions, single-direction `1:*` filters | Eliminates ambiguous filter paths and expensive bi-directional cross-filtering. |
| **V-Order Delta Parquet** | `spark.sql.parquet.vorder.enabled = true` in Fabric Notebook | Optimizes Delta Parquet row-group sorting and dictionary encoding directly for VertiPaq transcoding. |
| **Z-Order Clustering** | `OPTIMIZE ... ZORDER BY (store_id, product_id)` | Co-locates common regional/SKU filter blocks on OneLake storage. |
| **No Auto Date/Time** | Disabled in `model.tmdl`; single conformed `dim_date_retail` | Prevents hidden per-column calendar tables from bloating model memory. |
| **Numeric Types & Precision** | `decimal` / `double` only where required; binary flags as `int64` (`0/1`) | Maximizes Run-Length Encoding (RLE) compression on high-row-count facts. |
| **Calculation Groups** | `TimeIntelligence.tmdl` replaces duplicate MoM/QTD/SCD2 measures | Reduces measure proliferation by 5× while keeping display folders clean. |

---

## 2. DAX Studio / VertiPaq Analyzer Audit Checklist

When opening `powerbi/RetailExecutiveBI.pbip` in Power BI Desktop + DAX Studio:

- [ ] **Total Model Memory Footprint:** Verify `fct_sales_omnicanal` + `fct_inventory_daily` dictionary sizes remain compact (< 10 MB for the 22,952-row portfolio dataset; linear scaling benchmarked for 10M+ rows).
- [ ] **High-Cardinality Columns:** Ensure `order_id` and `customer_id` are never used in visual axes when aggregated KPIs suffice, and verify `product_version_sk` joins cleanly via Hash encoding.
- [ ] **Direct Lake Fallback Check:** Confirm no calculated columns or unsupported Power Query steps force Direct Lake fallback to DirectQuery over SQL Analytics Endpoint.
- [ ] **Cold vs. Warm Cache Timing:** Measure Page 1 (War Room), Page 2 (PVM Waterfall), and Page 3 (Inventory Tower) via Performance Analyzer targeting `< 500 ms` per visual.
