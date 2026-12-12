# Executive Retail Metrics Catalog (Business Math & DAX)

This catalog standardizes every strategic indicator exposed across the Semantic Model ([`_Measures.tmdl`](../powerbi/RetailExecutiveBI.SemanticModel/definition/tables/_Measures.tmdl)) and validated mathematically by [`kpi_engine.py`](../src/fabric/kpi_engine.py).

---

## 1. Revenue & P&L Integrity (`01. Revenue & P&L`)

- **Gross Captured Revenue (Commercial):** Total value of orders captured across POS and e-commerce before cancellations/returns, discounts, and taxes.
- **Net Invoiced Revenue (Finance):** Recognized revenue from `delivered` and `invoiced` orders net of cancellations, returns, promotional discounts, and taxes (`is_financially_recognized = 1`).
- **Historical Gross Margin (SCD2):**
  $$\text{Gross Margin} = \text{Net Invoiced Revenue} - \text{Historical COGS (SCD2)}$$
  $$\text{Gross Margin \%} = \frac{\text{Gross Margin}}{\text{Net Invoiced Revenue}}$$

---

## 2. Additive Price-Volume-Mix Margin Bridge (`02. Margin & PVM Bridge`)

To explain **why** Gross Margin changed between **Period 1 (May–Jul 2026)** and **Period 2 (Aug–Oct 2026)** with **zero unexplained residual**, we decompose $\Delta M = M_2 - M_1$ across every SKU $i$ with total units $Q_t = \sum_i q_{i,t}$ and share $s_{i,t} = q_{i,t} / Q_t$:

1. **Volume Effect:** $\sum_i (Q_2 - Q_1) \cdot s_{i,1} \cdot m_{i,1}$ — profit change driven purely by total unit volume expansion/contraction at baseline mix and unit margin.
2. **Price Effect:** $\sum_i q_{i,2} \cdot (p_{i,2} - p_{i,1})$ — profit change from net realized unit price movements (list price changes and discount depth).
3. **Cost (CMV) Effect:** $-\sum_i q_{i,2} \cdot (c_{i,2} - c_{i,1})$ — profit erosion or gain caused by supplier replacement cost (CMV) shifts tracked via `dim_product_scd2`.
4. **Mix Effect:** $\sum_i Q_2 \cdot (s_{i,2} - s_{i,1}) \cdot m_{i,1}$ — profit impact from shifts in SKU share toward higher- or lower-margin categories.

$$\Delta \text{Gross Margin} \equiv \text{Volume Effect} + \text{Price Effect} + \text{Cost Effect} + \text{Mix Effect}$$

---

## 3. Inventory Intelligence, GMROI & Working Capital (`03. Inventory & GMROI`)

- **GMROI (Gross Margin Return on Inventory Investment, Annualized):**
  $$\text{GMROI} = \frac{\text{Annualized Gross Margin (BRL)}}{\text{Average Inventory Value at Cost (BRL)}}$$
  Indicates how many reais of gross margin are generated annually per `R$ 1.00` invested in stock. Values `< 1.0x` signal capital destruction; `> 2.5x` indicate healthy high-turn merchandise.
- **Days of Supply (PME — *Prazo Médio de Estocagem*):**
  $$\text{Days of Supply} = \frac{\text{System Stock Qty}}{\text{Avg Daily Sales Qty}}$$
- **Curve A Stockout Risk (7d Lost Revenue):**
  $$\text{7d Risk} = \sum_{\text{Curve A, Stockout}=1} \text{Avg Daily Sales Qty} \times \text{List Price} \times 7$$
- **Phantom Inventory:** SKUs with `system_stock_qty > 0` AND `days_since_last_sale >= 15` on high-velocity Curve A/B items — typically caused by theft, damage, or mis-receiving not registered in ERP.

---

## 4. Supply Chain & Cash Conversion (`04. Supply Chain OTIF`)

- **Fill Rate (%):** $\frac{\text{Received Qty}}{\text{Ordered Qty}}$ — isolates vendor order cuts (*ruptura na origem*).
- **OTIF (%):** Percentage of supplier deliveries arriving on or before `expected_delivery_date` **AND** with `received_qty >= ordered_qty`.
- **Cash Conversion Spread (PME vs. PMP):** Compares average inventory holding days (**PME**) against supplier payment terms (**PMP**) from `dim_supplier.payment_terms_days`.

---

## 5. Same-Store Sales (`05. Same-Store Sales`)

Filters `fct_sales_omnicanal` exclusively where `dim_store[same_store_eligible] = 1` (stores operating >= 12 months) so organic store growth is never masked by newly opened store expansion.
