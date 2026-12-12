# ADR-0001: Microsoft Fabric OneLake, PySpark Delta V-Order & Direct Lake Mode

- **Status:** Accepted
- **Date:** 2026-12-12
- **Context:** Traditional enterprise Power BI architectures either duplicate Lakehouse data into scheduled Import refreshes (introducing data latency and double storage) or suffer slow interactive query performance on DirectQuery.

## Decision

Ingest P0.1 Gold exports (`data/gold/`) into Microsoft Fabric OneLake using PySpark (`notebooks/01_fabric_lakehouse_gold_delta.ipynb`) with **V-Order Parquet optimization** (`spark.sql.parquet.vorder.enabled = true`) and **`OPTIMIZE ... ZORDER BY (store_id, product_id)`**, preparing the Lakehouse tables directly for **Power BI Direct Lake** consumption.

## Alternatives Considered

- **Power BI Import Only over CSV/SQL:** Fast at small scale, but requires scheduled full/incremental dataset refreshes and duplicates storage outside OneLake.
- **DirectQuery over SQL Endpoint:** Avoids import copies, but incurs SQL query round-trip overhead on every executive slicer click.

## Consequences

- **Positive:** Combines Import-like in-memory VertiPaq speed with zero-copy OneLake Delta freshness; proves PySpark + Delta Lake engineering fluency alongside BI modeling.
- **Negative / Trade-off:** Requires strict schema alignment (no ad-hoc Power Query transformations on Direct Lake tables — all transformations stay upstream in P0.1 / PySpark).
