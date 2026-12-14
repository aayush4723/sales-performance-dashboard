# KPI Definitions & Business Formulas

| KPI Name | Formula | Granularity | Purpose |
| --- | --- | --- | --- |
| **Total Revenue (Net Sales)** | $\sum \text{sales}$ | Overall / Period / Slice | Primary top-line sales performance metric (net of discounts). |
| **Total Gross Sales** | $\sum \frac{\text{sales}}{1 - \text{discount}}$ | Overall / Period | Pre-discount revenue baseline. |
| **Total Profit** | $\sum \text{profit}$ | Overall / Period / Slice | Bottom-line earnings contribution. |
| **Profit Margin %** | $\frac{\text{Total Profit}}{\text{Total Revenue}} \times 100$ | Overall / Category / Region | Operational profitability efficiency. |
| **Total Orders** | $\text{COUNT}(\text{DISTINCT } \text{order\_id})$ | Overall / Period / Segment | Transaction volume (distinct customer orders, not line items). |
| **Average Order Value (AOV)** | $\frac{\text{Total Revenue}}{\text{Total Orders}}$ | Overall / Segment / Region | Average basket size in USD per order. |
| **Total Quantity** | $\sum \text{quantity}$ | Overall / Product | Physical unit volume moved. |
| **MoM Revenue Growth %** | $\frac{\text{Rev}_t - \text{Rev}_{t-1}}{\text{Rev}_{t-1}} \times 100$ | Monthly | Short-term momentum and seasonality tracking. |
| **YoY Revenue Growth %** | $\frac{\text{Rev}_{y,q} - \text{Rev}_{y-1,q}}{\text{Rev}_{y-1,q}} \times 100$ | Quarterly / Annual | Long-term growth normalized for seasonality. |
| **Revenue Share %** | $\frac{\text{Slice Revenue}}{\text{Total Revenue}} \times 100$ | Region / Segment / Customer | Concentration and Pareto (80/20) analysis. |
