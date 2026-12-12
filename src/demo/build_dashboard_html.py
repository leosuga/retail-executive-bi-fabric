"""Standalone IBCS-inspired 3-page Executive Retail BI interactive HTML demo builder."""

from __future__ import annotations

from pathlib import Path

from src.fabric.kpi_engine import ExecutiveKPIBundle


def _brl(value: float) -> str:
    formatted = f"{value:,.2f}"
    return "R$ " + formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def _sign_cls(val: float) -> str:
    return "pos" if val >= 0 else "neg"


def _bar_color(val: float) -> str:
    return "#16a34a" if val >= 0 else "#dc2626"


def build_executive_dashboard_html(bundle: ExecutiveKPIBundle, output_path: Path) -> Path:
    """Render standalone 3-tab executive BI dashboard fed by verified KPI calculations."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wr = bundle.war_room
    pvm = bundle.pvm_bridge
    ct = bundle.control_tower

    reg_rows = "\n".join(
        f"""
        <tr>
          <td><strong>{r.region}</strong></td>
          <td class="num">{_brl(r.net_revenue_brl)}</td>
          <td class="num">{_brl(r.gross_margin_brl)}</td>
          <td class="num"><span class="pill">{r.margin_pct:.1f}%</span></td>
        </tr>
        """
        for r in wr.regional_breakdown
    )

    rfm_rows = "\n".join(
        f"""
        <tr>
          <td><strong>{seg.segment}</strong></td>
          <td class="num">{seg.customers:,}</td>
          <td class="num">{_brl(seg.monetary_net_brl)}</td>
        </tr>
        """
        for seg in ct.rfm_segments
    )

    pvm_rows = "\n".join(
        f"""
        <tr>
          <td><strong>{c.category}</strong></td>
          <td class="num">{_brl(c.p1_margin_brl)}</td>
          <td class="num">{_brl(c.p2_margin_brl)}</td>
          <td class="num {_sign_cls(c.delta_margin_brl)}">{_brl(c.delta_margin_brl)}</td>
          <td class="num {_sign_cls(c.volume_effect_brl)}">{_brl(c.volume_effect_brl)}</td>
          <td class="num {_sign_cls(c.price_effect_brl)}">{_brl(c.price_effect_brl)}</td>
          <td class="num {_sign_cls(c.cost_effect_brl)}">{_brl(c.cost_effect_brl)}</td>
          <td class="num {_sign_cls(c.mix_effect_brl)}">{_brl(c.mix_effect_brl)}</td>
        </tr>
        """
        for c in pvm.by_category
    )

    stockout_rows = "\n".join(
        f"""
        <tr>
          <td><code>{s.product_id}</code></td>
          <td>{s.category}</td>
          <td class="num">{s.store_count_affected}</td>
          <td class="num neg"><strong>{_brl(s.estimated_7d_lost_revenue_brl)}</strong></td>
        </tr>
        """
        for s in ct.top_stockout_skus
    )

    sup_rows = "\n".join(
        f"""
        <tr>
          <td><code>{sup.supplier_id}</code></td>
          <td><strong>{sup.supplier_name}</strong></td>
          <td>{sup.category_specialty}</td>
          <td class="num {'neg' if sup.otif_pct < 70 else 'pos'}">
            <strong>{sup.otif_pct:.1f}%</strong>
          </td>
          <td class="num">{sup.fill_rate_pct:.1f}%</td>
          <td class="num">{sup.avg_delay_days:+.1f} d</td>
          <td class="num">{_brl(sup.shortage_amount_brl)}</td>
        </tr>
        """
        for sup in ct.supplier_ranking
    )

    pvm_bars = [
        ("May–Jul Margin", pvm.p1_margin_brl, "#1e3a5f"),
        ("Volume Effect", pvm.volume_effect_brl, _bar_color(pvm.volume_effect_brl)),
        ("Price Effect", pvm.price_effect_brl, _bar_color(pvm.price_effect_brl)),
        ("Cost (CMV) Effect", pvm.cost_effect_brl, _bar_color(pvm.cost_effect_brl)),
        ("Mix Effect", pvm.mix_effect_brl, _bar_color(pvm.mix_effect_brl)),
        ("Aug–Oct Margin", pvm.p2_margin_brl, "#1d4ed8"),
    ]
    max_bar = max(abs(val) for _, val, _ in pvm_bars) or 1.0
    bar_cards = "\n".join(
        f"""
        <div class="bar-col">
          <div class="bar-val">{_brl(val)}</div>
          <div class="bar-track">
            <div class="bar-fill" style="height: {max(8, int(abs(val) / max_bar * 140))}px;
              background: {color};"></div>
          </div>
          <div class="bar-lbl">{lbl}</div>
        </div>
        """
        for lbl, val, color in pvm_bars
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Executive Retail Intelligence — Microsoft Fabric &amp; Power BI Demo</title>
<style>
  :root {{
    --bg: #f8fafc;
    --card: #ffffff;
    --ink: #0f172a;
    --muted: #475569;
    --accent: #1d4ed8;
    --navy: #1e3a5f;
    --border: #e2e8f0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--ink);
  }}
  header {{
    background: linear-gradient(120deg, #0f172a 0%, #1e3a5f 100%);
    color: #fff;
    padding: 20px 28px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }}
  header h1 {{ margin: 0; font-size: 1.35rem; }}
  header p {{ margin: 4px 0 0 0; color: #cbd5e1; font-size: 0.88rem; }}
  .tabs {{
    display: flex;
    gap: 8px;
    padding: 14px 28px 0 28px;
    border-bottom: 1px solid var(--border);
    background: #fff;
  }}
  .tab-btn {{
    border: 1px solid transparent;
    border-bottom: none;
    background: transparent;
    padding: 10px 16px;
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--muted);
    cursor: pointer;
    border-radius: 8px 8px 0 0;
  }}
  .tab-btn.active {{
    color: var(--accent);
    background: var(--bg);
    border-color: var(--border);
  }}
  main {{ padding: 22px 28px; max-width: 1280px; margin: 0 auto; }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 20px;
  }}
  .kpi-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 16px;
  }}
  .kpi-label {{
    font-size: 0.78rem;
    text-transform: uppercase;
    color: var(--muted);
    font-weight: 700;
  }}
  .kpi-val {{ font-size: 1.4rem; font-weight: 800; margin: 6px 0 4px 0; color: var(--navy); }}
  .kpi-sub {{ font-size: 0.8rem; color: var(--muted); }}
  .grid-2 {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
    gap: 16px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 16px;
    overflow-x: auto;
  }}
  .card h2 {{ margin: 0 0 12px 0; font-size: 1.02rem; color: var(--navy); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
  th {{
    text-align: left;
    background: #f1f5f9;
    padding: 8px 10px;
    border-bottom: 2px solid var(--border);
    color: var(--navy);
  }}
  td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .pos {{ color: #15803d; }}
  .neg {{ color: #b91c1c; }}
  .pill {{
    background: #eff6ff;
    color: #1d4ed8;
    padding: 2px 8px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.8rem;
  }}
  .bridge-chart {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 12px;
    align-items: end;
    padding: 14px 6px 4px 6px;
  }}
  .bar-col {{ display: flex; flex-direction: column; align-items: center; text-align: center; }}
  .bar-val {{ font-size: 0.78rem; font-weight: 700; margin-bottom: 6px; }}
  .bar-track {{ height: 146px; display: flex; align-items: flex-end; }}
  .bar-fill {{ width: 44px; border-radius: 6px 6px 0 0; }}
  .bar-lbl {{ font-size: 0.76rem; color: var(--muted); margin-top: 6px; font-weight: 600; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Executive Retail Intelligence &amp; Fabric Lakehouse</h1>
    <p>
      Source: <code>{wr.data_source_mode}</code> ·
      Semantic Model: <code>Power BI .pbip / TMDL + Direct Lake</code>
    </p>
  </div>
  <div><span class="pill">{wr.period_days}-Day Omnichannel Window</span></div>
</header>

<div class="tabs">
  <button class="tab-btn active" onclick="showTab('p1', this)">1. War Room C-Level</button>
  <button class="tab-btn" onclick="showTab('p2', this)">2. Margin PVM Bridge</button>
  <button class="tab-btn" onclick="showTab('p3', this)">3. Inventory &amp; OTIF Tower</button>
</div>

<main>
  <section id="p1" class="panel active">
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Net Invoiced Revenue</div>
        <div class="kpi-val">{_brl(wr.net_invoiced_revenue_brl)}</div>
        <div class="kpi-sub">Captured: {_brl(wr.gross_captured_revenue_brl)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Historical Gross Margin (SCD2)</div>
        <div class="kpi-val">{_brl(wr.historical_gross_margin_brl)}</div>
        <div class="kpi-sub">
          {wr.gross_margin_pct:.2f}% · SCD2 protected {_brl(wr.scd2_distortion_avoided_brl)}
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Annualized GMROI</div>
        <div class="kpi-val">{wr.annualized_gmroi:.2f}x</div>
        <div class="kpi-sub">Avg Inventory Cost: {_brl(wr.avg_inventory_cost_brl)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Same-Store Sales (SSS)</div>
        <div class="kpi-val">{_brl(wr.same_store_revenue_brl)}</div>
        <div class="kpi-sub">{wr.same_store_share_pct:.1f}% of net revenue</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Cash Cycle (PME vs PMP)</div>
        <div class="kpi-val">
          {wr.avg_days_of_supply_pme:.1f}d vs {wr.avg_supplier_pmp_days:.1f}d
        </div>
        <div class="kpi-sub">
          Spread: {wr.cash_conversion_spread_days:+.1f}d · OTIF: {wr.sell_in_otif_rate_pct:.1f}%
        </div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h2>Regional Revenue &amp; Margin Breakdown</h2>
        <table>
          <thead>
            <tr>
              <th>Region</th>
              <th class="num">Net Revenue</th>
              <th class="num">Gross Margin</th>
              <th class="num">Margin %</th>
            </tr>
          </thead>
          <tbody>{reg_rows}</tbody>
        </table>
      </div>
      <div class="card">
        <h2>Customer RFM Segments (Recognized Revenue)</h2>
        <table>
          <thead>
            <tr>
              <th>RFM Segment</th>
              <th class="num">Customers</th>
              <th class="num">Net Monetary Value</th>
            </tr>
          </thead>
          <tbody>{rfm_rows}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section id="p2" class="panel">
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">{pvm.period_1_label} Margin</div>
        <div class="kpi-val">{_brl(pvm.p1_margin_brl)}</div>
        <div class="kpi-sub">Baseline historical SCD2</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">{pvm.period_2_label} Margin</div>
        <div class="kpi-val">{_brl(pvm.p2_margin_brl)}</div>
        <div class="kpi-sub">Delta: {_brl(pvm.delta_margin_brl)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Cost (CMV) Inflation Effect</div>
        <div class="kpi-val neg">{_brl(pvm.cost_effect_brl)}</div>
        <div class="kpi-sub">Isolated via SCD2 unit cost</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Mathematical Residual</div>
        <div class="kpi-val pos">{_brl(pvm.residual_brl)}</div>
        <div class="kpi-sub">Exact additive PVM closure</div>
      </div>
    </div>

    <div class="card">
      <h2>Margin Bridge Waterfall ({pvm.period_1_label} → {pvm.period_2_label})</h2>
      <div class="bridge-chart">{bar_cards}</div>
    </div>

    <div class="card">
      <h2>Price-Volume-Mix Decomposition by Category</h2>
      <table>
        <thead>
          <tr>
            <th>Category</th>
            <th class="num">P1 Margin</th>
            <th class="num">P2 Margin</th>
            <th class="num">Delta</th>
            <th class="num">Volume</th>
            <th class="num">Price</th>
            <th class="num">Cost (CMV)</th>
            <th class="num">Mix</th>
          </tr>
        </thead>
        <tbody>{pvm_rows}</tbody>
      </table>
    </div>
  </section>

  <section id="p3" class="panel">
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Curve A Stockout SKUs</div>
        <div class="kpi-val neg">{ct.curve_a_stockout_skus}</div>
        <div class="kpi-sub">Snapshot: {ct.latest_snapshot_date}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">7-Day Revenue at Risk (Curve A)</div>
        <div class="kpi-val neg">{_brl(ct.curve_a_7d_lost_revenue_brl)}</div>
        <div class="kpi-sub">Priority store replenishment</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Curve C Overstock Capital</div>
        <div class="kpi-val">{_brl(ct.curve_c_overstock_capital_brl)}</div>
        <div class="kpi-sub">Markdown / working-capital release</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Phantom Inventory Events</div>
        <div class="kpi-val neg">{ct.phantom_inventory_events}</div>
        <div class="kpi-sub">System stock &gt; 0 &amp; 15+ days zero sales</div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h2>Top Curve A Stockouts (7-Day Revenue Risk)</h2>
        <table>
          <thead>
            <tr>
              <th>SKU</th>
              <th>Category</th>
              <th class="num">Stores</th>
              <th class="num">7d Lost Rev.</th>
            </tr>
          </thead>
          <tbody>{stockout_rows}</tbody>
        </table>
      </div>
      <div class="card">
        <h2>Supplier OTIF &amp; Shortage Control Tower</h2>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Supplier</th>
              <th>Category</th>
              <th class="num">OTIF</th>
              <th class="num">Fill Rate</th>
              <th class="num">Avg Delay</th>
              <th class="num">Shortage</th>
            </tr>
          </thead>
          <tbody>{sup_rows}</tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<script>
  function showTab(id, btn) {{
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    btn.classList.add('active');
  }}
</script>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")
    return output_path
