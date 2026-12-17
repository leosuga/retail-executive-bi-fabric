# Executive Retail Intelligence & Microsoft Fabric Lakehouse

[![CI — Retail Executive BI & Fabric](https://github.com/leosuga/retail-executive-bi-fabric/actions/workflows/ci.yml/badge.svg)](https://github.com/leosuga/retail-executive-bi-fabric/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Microsoft Fabric + Power BI PBIP](https://img.shields.io/badge/Stack-Microsoft_Fabric_%7C_PySpark_Delta_%7C_Power_BI_TMDL-15803D)](powerbi/)

> **Português (BR):** [Leia a versão em Português (`README.pt-br.md`)](README.pt-br.md)
>
> **Live Interactive Demo (1-Click, No Setup):** [Open Executive War Room, PVM Bridge & Control Tower ↗](https://lsanalytics.ia.br/demos/retail-executive-bi/) · [Full Case Study](https://lsanalytics.ia.br/cases/01-executive-retail-intelligence)

The executive BI, semantic modeling, and Lakehouse serving layer built directly on top of [**`retail-modern-data-platform` (P0.1)**](https://github.com/leosuga/retail-modern-data-platform). Designed to answer the three questions that drive retail profitability in under 30 seconds:
1. **Where are we losing margin?** (Exact 4-factor additive **Price-Volume-Mix** waterfall isolating Volume, Price, Supplier CMV Inflation via SCD2, and Category Mix with `R$ 0.00` residual).
2. **Where is working capital trapped or bleeding revenue?** (Annualized **GMROI**, **Curve A Stockout 7-day Risk**, **Curve C Overstock**, **Phantom Inventory**, and **Cash Cycle PME vs. PMP**).
3. **Which suppliers are starving store shelves?** (**OTIF**, **Fill Rate**, and **Shortage Value** ranking connected to inventory risk).

---

## Architecture Overview (Fabric Lakehouse + Power BI `.pbip` / TMDL)

![Microsoft Fabric Lakehouse and Power BI PBIP Architecture](docs/assets/fabric_bi_architecture.svg)

---

## Verified Executive Output (Consuming P0.1 Gold Exports)

| Executive Screen | Indicator | Verified Output |
| :--- | :--- | :--- |
| **1. C-Level War Room** | Net Invoiced Revenue (`180d`) | `R$ 2,048,995.60` (`100.0%` Same-Store Eligible) |
| **1. C-Level War Room** | Historical Gross Margin (SCD2) | `R$ 456,460.78` (`22.28%` · SCD2 protected `R$ 101,631.75`) |
| **1. C-Level War Room** | Annualized GMROI & Cash Cycle | `0.21x` (`Avg Inv: R$ 4,514,560.89`) · PME `38.1d` vs. PMP `43.8d` (`+5.6d` spread) |
| **2. Margin PVM Bridge** | `May–Jul` → `Aug–Oct 2026` Delta | `R$ 261,714.08` → `R$ 194,746.70` (**`R$ -66,967.38`**) |
| **2. Margin PVM Bridge** | Additive PVM Components | Volume `+R$ 15,890.18` · Price `+R$ 21,377.49` · **CMV `-R$ 95,814.45`** · Mix `-R$ 8,420.60` (**Residual: `R$ 0.00`**) |
| **3. Inventory & OTIF Tower** | Latest-Day Risk & Suppliers | `9` Curve A stockouts (`R$ 117,019.62` 7d risk) · `R$ 1,576,133.69` Curve C overstock · `34` phantom events · `65.00%` OTIF (`3` suppliers <70%) |

---

## Engineering Highlights

- **Microsoft Fabric Lakehouse PySpark Notebook ([`01_fabric_lakehouse_gold_delta.ipynb`](notebooks/01_fabric_lakehouse_gold_delta.ipynb)):** Enables `spark.sql.parquet.vorder.enabled=true` and `optimizeWrite`, enforces explicit Spark `StructType` schemas on all 8 Gold tables, writes managed **Delta Lake** tables (`Tables/gold_*`), and runs `OPTIMIZE ... ZORDER BY (store_id, product_id)` for **Direct Lake** readiness.
- **Git-Versioned Power BI Project (`.pbip` / TMDL) ([`powerbi/`](powerbi/)):** Plain-text semantic model enabling Git PR reviews on relationships ([`relationships.tmdl`](powerbi/RetailExecutiveBI.SemanticModel/definition/relationships.tmdl)), 20+ DAX measures organized in 5 display folders ([`_Measures.tmdl`](powerbi/RetailExecutiveBI.SemanticModel/definition/tables/_Measures.tmdl)), a `TimeIntelligence` Calculation Group ([`TimeIntelligence.tmdl`](powerbi/RetailExecutiveBI.SemanticModel/definition/tables/TimeIntelligence.tmdl)), and Regional Row-Level Security ([`RegionalManagerRLS.tmdl`](powerbi/RetailExecutiveBI.SemanticModel/definition/roles/RegionalManagerRLS.tmdl)).
- **Interactive 3-Screen HTML Demo & Mathematical Proof Engine ([`kpi_engine.py`](src/fabric/kpi_engine.py)):** Computes all War Room, PVM Bridge, and Control Tower metrics from P0.1 exports (with deterministic standalone fallback for isolated CI) and renders a standalone IBCS-inspired 3-tab HTML dashboard (`demo/executive_war_room.html`).
- **Documentation & Governance:**
  - [Executive Metrics Catalog (Math & DAX)](docs/metrics_catalog.md)
  - [VertiPaq & Direct Lake Optimization Guide](docs/vertipaq_audit.md)
  - ADRs: [0001 Fabric OneLake/V-Order](docs/adr/0001-fabric-onelake-delta-vorder-direct-lake.md) · [0002 PBIP/TMDL Git Versioning](docs/adr/0002-pbip-tmdl-git-versioning-for-semantic-models.md) · [0003 Additive PVM & GMROI](docs/adr/0003-price-volume-mix-and-gmroi-dax-patterns.md)

---

## Quickstart (Local Verification in < 5 Seconds)

```bash
# 1. Verify KPIs, PVM mathematical closure (R$ 0.00 residual) & generate interactive HTML demo
python -m src.cli run-all

# 2. Run automated test suite (PVM math, P0.1 handoff, Notebook JSON, PBIP/TMDL & SVG validation)
pytest tests -q

# 3. Run linter
ruff check src tests
```

---

## Repository Structure

```text
retail-executive-bi-fabric/
├── .github/workflows/ci.yml                 # CI: ruff + pytest + KPI & HTML demo build
├── docs/
│   ├── adr/                                 # Architecture Decision Records (0001–0003)
│   ├── assets/fabric_bi_architecture.svg    # End-to-end Fabric + PBIP architecture diagram
│   ├── metrics_catalog.md                   # Business math & DAX catalog (GMROI, PVM, OTIF)
│   └── vertipaq_audit.md                    # VertiPaq & Direct Lake memory tuning checklist
├── notebooks/
│   └── 01_fabric_lakehouse_gold_delta.ipynb # Fabric PySpark V-Order + Delta Z-Order notebook
├── powerbi/
│   ├── RetailExecutiveBI.pbip               # Git-versioned Power BI Project entrypoint
│   └── RetailExecutiveBI.SemanticModel/     # TMDL model, relationships, DAX, Calc Group & RLS
├── src/
│   ├── cli.py                               # CLI (compute | build-demo | run-all)
│   ├── fabric/kpi_engine.py                 # Additive PVM, GMROI, SSS & Control Tower engine
│   └── demo/build_dashboard_html.py         # Standalone 3-screen IBCS HTML demo builder
└── tests/test_fabric_bi.py                  # Automated KPI, PVM, Notebook & TMDL tests
```
