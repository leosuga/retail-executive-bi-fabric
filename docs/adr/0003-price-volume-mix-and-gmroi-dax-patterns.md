# ADR-0003: Additive Price-Volume-Mix (PVM) & Annualized GMROI Patterns

- **Status:** Accepted
- **Date:** 2026-12-12
- **Context:** Naive variance analyses either leave an unexplained "interaction residual" between price and volume or compare inventory stockouts in isolation without linking working capital efficiency (GMROI) and supplier delays (OTIF).

## Decision

Standardize an **exact additive 4-component PVM decomposition** (`Volume + Price + Cost + Mix == Delta Margin`) at SKU grain and couple it with **Annualized GMROI** (`Annualized Gross Margin / Average Inventory Cost`) across both TMDL DAX measures and the Python verification engine (`src/fabric/kpi_engine.py`).

## Alternatives Considered

- **Simple Revenue YoY/MoM % without Cost/Mix isolation:** Hides supplier CMV inflation and category mix dilution inside aggregate revenue swings.

## Consequences

- **Positive:** 100% mathematical reconciliation (`residual < R$ 0.01`) between Period 1 and Period 2 margins; connects Commercial pricing, Supply Chain CMV, and Finance profitability in a single executive waterfall.
- **Negative / Trade-off:** New SKUs introduced only in Period 2 have zero baseline unit margin and are cleanly attributed to the Mix Effect to prevent division by zero.
