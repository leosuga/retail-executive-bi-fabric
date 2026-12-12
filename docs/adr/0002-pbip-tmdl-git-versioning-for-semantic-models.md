# ADR-0002: Git-Versioned Power BI Projects (`.pbip` / TMDL) for Semantic Models

- **Status:** Accepted
- **Date:** 2026-12-12
- **Context:** Legacy `.pbix` binary files are opaque to Git diffs, block pull-request code reviews on DAX formulas and relationships, and hide business logic inside proprietary zip archives.

## Decision

Structure the Power BI semantic layer using the modern **Power BI Project (`.pbip`)** and **Tabular Model Definition Language (TMDL)** text format under `powerbi/RetailExecutiveBI.SemanticModel/`.

## Alternatives Considered

- **Committing binary `.pbix` files:** Impossible to inspect DAX measures, relationships, or RLS roles directly on GitHub or in CI checks.

## Consequences

- **Positive:** Every relationship, DAX measure (`_Measures.tmdl`), Calculation Group (`TimeIntelligence.tmdl`), and RLS role (`RegionalManagerRLS.tmdl`) is plain-text, diffable, auditable in GitHub PRs, and validated in CI.
- **Negative / Trade-off:** Requires Power BI Desktop with `.pbip`/TMDL preview/GA enabled when opening locally for visual report layout editing.
