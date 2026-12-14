# Business Intelligence Report: Retail Sales Performance Analysis

## 1. Executive Summary
An end-to-end retail analytics pipeline was built on the public **Sample - Superstore** dataset (`9,994` raw line items -> `9,993` validated line items after removing `1` exact duplicate). Across `5,009` distinct orders and `793` unique customers, the business generated **\$2,296,919.49** in net revenue, **\$286,409.08** in total profit (**12.47%** profit margin), and an Average Order Value (AOV) of **\$458.56**.

While top-line revenue is balanced across all three product categories, **profitability is highly uneven**: excessive discounting in **Furniture** (specifically **Tables** and **Bookcases**) and in the **Central** region severely erodes overall margins.

---

## 2. Key Findings & Revenue Drivers

### 2.1 Category & Sub-Category Performance
| Category | Net Revenue | Revenue Share | Total Profit | Profit Margin | Avg Discount |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Technology** | \$836,154.03 | 36.40% | \$145,454.95 | **17.40%** | 13.23% |
| **Furniture** | \$741,718.42 | 32.29% | \$18,463.33 | **2.49%** | 17.39% |
| **Office Supplies** | \$719,047.03 | 31.30% | \$122,490.80 | **17.04%** | 15.73% |

- **Primary Profit Engines**: **Technology** and **Office Supplies** together deliver **93.55%** of total company profit (`$267,945.75` of `$286,409.08`).
- **Top Sub-Category by Profit**: **Copiers** (`$149,528.03` revenue, `$55,617.82` profit, **37.20%** margin), led by the #1 product overall: *Canon imageCLASS 2200 Advanced Copier* (`$61,599.82` revenue, `$25,199.93` profit, 40.91% margin).
- **Loss-Making Sub-Categories**:
  - **Tables** (Furniture): **-\$17,725.48** net loss (`-8.56%` margin) on `$206,965.53` revenue, driven by a **26.13%** average discount.
  - **Bookcases** (Furniture): **-\$3,472.56** net loss (`-3.02%` margin) on `$114,880.00` revenue (`21.11%` avg discount).
  - **Supplies** (Office Supplies): **-\$1,189.10** net loss (`-2.55%` margin).

### 2.2 Regional Performance
| Rank | Region | Net Revenue | Share | Total Profit | Profit Margin | Orders |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | **West** | \$725,457.82 | 31.58% | \$108,418.45 | **14.94%** | 1,611 |
| 2 | **East** | \$678,499.87 | 29.54% | \$91,534.84 | 13.49% | 1,401 |
| 3 | **Central** | \$501,239.89 | 21.82% | \$39,706.36 | **7.92%** | 1,175 |
| 4 | **South** | \$391,721.90 | 17.05% | \$46,749.43 | 11.93% | 822 |

- **West** and **East** account for **61.12%** of total revenue and **69.81%** of total profit.
- **Central** generates `$501,239.89` in revenue (21.82%) but only **7.92%** profit margin—nearly half the West's margin.

### 2.3 Customer Segments & Top Customers
| Segment | Net Revenue | Share | Profit | Orders | AOV |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Consumer** | \$1,161,401.34 | 50.56% | \$134,119.21 | 2,586 | \$449.11 |
| **Corporate** | \$706,146.37 | 30.74% | \$91,979.13 | 1,514 | \$466.41 |
| **Home Office** | \$429,371.78 | 18.69% | \$60,310.74 | 909 | **\$472.36** |

- **Low Customer Concentration Risk**: The top 10 customers contribute only **6.71%** of total revenue.
- **Unprofitable Top Account**: The #1 customer by revenue, *Sean Miller* (`$25,043.05`), generated a net **loss of -\$1,980.74**, whereas #2 *Tamara Chand* (`$19,052.22`) generated **+\$8,981.32** in profit.

### 2.4 Declining Products (Latest Year vs Prior Year)
Comparing the latest full year against the prior year (for products with `>= $500` prior-year sales):
- *GBC Ibimaster 500 Manual ProClick Binding System* declined by **-\$12,099.58** (`$12,860.56` -> `$760.98`).
- High-ticket office equipment (*High Speed Automatic Electric Letter Opener*, *HP Designjet T520*, *Okidata MB760 Printer*) recorded **\$0.00** sales in the latest year after `$7,834`–`$8,843` in the prior year.

---

## 3. Business Risks
1. **Margin Erosion from Uncapped Discounting**: Discounts above 20%–30% consistently push Furniture and Machines into negative margins.
2. **High-Revenue, Negative-Profit SKUs**: Two of the top 10 revenue-generating products (*Cisco TelePresence System EX90* at `-$1,811.08` and *GBC DocuBind P400* at `-$1,878.17`) lose money on every sale.
3. **Regional Imbalance**: Heavy reliance on West and East (`61.12%` of revenue) while Central underperforms on margin (`7.92%`).

---

## 4. Actionable Recommendations for Management
1. **Cap Discounts on Furniture (Tables & Bookcases) at 15%**: Eliminating `>20%` discounts on Tables (`-$17,725.48` loss) and Bookcases (`-$3,472.56` loss) can recover up to **\$21,198+** in annual/cumulative profit leakage.
2. **Audit Central Region Pricing & Promo Approvals**: Introduce manager-level approval for discounts `>15%` in Central to lift its `7.92%` margin closer to the `13.5%–14.9%` benchmark of East and West.
3. **Expand High-Margin Technology & Home Office Bundles**: Prioritize cross-selling **Copiers** (`37.20%` margin) and **Accessories** (`25.05%` margin) to **Home Office** customers, who already exhibit the highest AOV (`$472.36`).
4. **Review Loss-Making Top-10 SKUs & Accounts**: Re-price or discontinue unbundled discounts on *Cisco TelePresence EX90* and *GBC DocuBind P400*, and review contract terms for loss-making high-volume accounts.

---

## 5. Limitations & Future Improvements
- **Limitations**: Historical US dataset without marketing spend, customer acquisition cost (CAC), or inventory holding costs.
- **Future Scope**: Integrate live Oracle DB refresh via scheduled Airflow/cron jobs, add RFM customer segmentation, and build a demand forecasting module (Prophet/ARIMA) for Q4 holiday peaks.
