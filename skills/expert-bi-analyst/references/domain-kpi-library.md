# Domain KPI Starter Library

Starting points, not answers. Every KPI picked from here still needs a definition card, an owner and a target from the business. The "trap" column is where definitions usually go wrong.

## Contents
Finance · Sales & commercial · Marketing · Customer & service · Operations & production · Supply chain & inventory · HR / people · IT delivery & service management · Retail banking · Credit risk & collections · Compliance & data protection · Healthcare · Project & portfolio (PMO)

---

## Finance
| KPI | Formula | Trap |
|---|---|---|
| Revenue vs budget | Actual revenue ÷ budget − 1 | Budget phasing (monthly vs annual ÷ 12) |
| Gross margin % | (Revenue − COGS) ÷ revenue | Ratio of sums across products |
| Operating expense vs budget | Actual opex ÷ budget | Accrual timing; one-offs |
| Cost-to-income ratio | Operating expenses ÷ operating income | Definition of income (net of provisions?) |
| EBITDA margin | EBITDA ÷ revenue | Adjusted vs reported |
| Days sales outstanding (DSO) | AR ÷ revenue × days | Period-end vs average AR |
| Cash conversion cycle | DSO + DIO − DPO | Consistent day basis |
| Forecast accuracy | 1 − |actual − forecast| ÷ actual | Bias hidden by absolute error — also track signed bias |

## Sales & commercial
| KPI | Formula | Trap |
|---|---|---|
| Sales vs target | Actual ÷ target | Target at different grain |
| Win rate | Won ÷ (won + lost) | Exclude open deals; count vs value |
| Pipeline coverage | Open pipeline value (weighted) ÷ remaining target | Stale opportunities inflate it |
| Average deal size | Won value ÷ won deals | Skew — median too |
| Sales cycle length | Median days create → close (won) | Survivorship of fast deals |
| Customer acquisition cost (CAC) | S&M cost ÷ new customers | Period alignment of cost vs acquisitions |
| Share of wallet / products per customer | Products held ÷ active customers | Definition of "active" |

## Marketing
| KPI | Formula | Trap |
|---|---|---|
| Conversion rate (by funnel stage) | Stage n+1 ÷ stage n | Attribution window |
| Cost per lead / acquisition | Spend ÷ leads (or customers) | Organic vs paid mix |
| Campaign ROI | (Incremental margin − cost) ÷ cost | Incrementality needs a control group |
| Customer lifetime value (CLV) | Avg margin per period × expected lifetime | Lifetime from churn assumption |
| CLV : CAC | CLV ÷ CAC | Both on the same segment and margin basis |

## Customer & service
| KPI | Formula | Trap |
|---|---|---|
| Net Promoter Score | % promoters − % detractors | Small n; response bias |
| CSAT | Satisfied responses ÷ responses | Scale definition (4–5 of 5?) |
| First contact resolution | Resolved at first contact ÷ contacts | Repeat contacts within X days |
| Average / median handling time | Median handle time | Pushes speed over quality — pair with FCR |
| Complaint rate | Complaints ÷ 1,000 customers or transactions | Normalise for volume |
| SLA compliance | Items resolved within SLA ÷ items resolved | Open breached items not counted |
| Churn / attrition rate | Customers lost ÷ customers at start | Voluntary vs involuntary; definition of "lost" |

## Operations & production
| KPI | Formula | Trap |
|---|---|---|
| Throughput | Units completed per period | Mix of unit complexity |
| Cycle time / lead time | Median end − start | Calendar vs working days |
| Productivity | Output ÷ FTE (or hours) | Different output weights |
| Utilisation | Productive hours ÷ available hours | Band target, not "higher is better" |
| OEE | Availability × performance × quality | Planned downtime treatment |
| First pass yield | Units right first time ÷ units | Rework counted twice |
| Backlog / WIP age | Count and median age of open items | Totals hide aging tail |

## Supply chain & inventory
| KPI | Formula | Trap |
|---|---|---|
| OTIF | Orders on time and in full ÷ orders | Promise date vs request date |
| Inventory turnover / days on hand | COGS ÷ avg inventory; 365 ÷ turnover | Semi-additive inventory |
| Fill rate | Units shipped ÷ units ordered | Line vs unit vs order level |
| Stock-out rate | SKU-days out of stock ÷ SKU-days | Phantom inventory |
| Forecast accuracy (MAPE / WMAPE) | Weighted absolute % error | MAPE explodes on low volumes — use WMAPE |

## HR / people
| KPI | Formula | Trap |
|---|---|---|
| Headcount / FTE | Period-end count | Semi-additive; contractors in or out? |
| Attrition rate (annualised) | Leavers ÷ average headcount | Voluntary vs total; annualisation |
| Time to hire | Median days requisition → acceptance | Cancelled requisitions |
| Absence rate | Absence days ÷ scheduled days | Leave types included |
| Training hours per employee | Hours ÷ avg headcount | Completion vs enrolment |
| Saudisation / localisation rate | Nationals ÷ total (per regulator's rules) | Use the regulator's exact counting rules |
Personal data: aggregate; minimum group size; agree audience with HR.

## IT delivery & service management
| KPI | Formula | Trap |
|---|---|---|
| On-time delivery % | Delivered ≤ committed date ÷ delivered | Committed date re-baselined silently |
| Lead time (request → production) | Median, P85 days | Clock-start definition |
| Throughput | Items deployed per period | Item size varies — combine with lead time |
| Change failure rate | Changes causing incident/rollback ÷ changes | Linking incidents to changes |
| MTTR | Median time to restore service | Mean dominated by long outages |
| Deployment frequency | Deployments per period per product | Batch size |
| WIP / backlog aging | Open items by age bucket | Totals without age |
| Incident volume per 1,000 users | Incidents ÷ users × 1,000 | Normalise |
| SLA compliance (incidents/requests) | Within SLA ÷ resolved | Paused-clock rules |
| Estimate accuracy | Actual effort ÷ estimated effort | Show distribution, not average |
DORA's four keys (deployment frequency, lead time for changes, change failure rate, time to restore) are a well-researched starting set.

## Retail banking
| KPI | Formula | Trap |
|---|---|---|
| Deposits / loans growth | Period-end balance vs prior | Semi-additive balances |
| Net interest margin | Net interest income ÷ average earning assets | Average, not period-end |
| Loan-to-deposit ratio | Loans ÷ deposits | Regulator's definition |
| Cross-sell ratio | Products ÷ customer | Active product definition |
| Digital adoption | Digitally active customers ÷ active customers | "Active" window (30/90 days) |
| Customer acquisition / attrition | New and closed relationships | Dormant vs closed |
| Cost-to-income | Opex ÷ operating income | |

## Credit risk & collections
| KPI | Formula | Trap |
|---|---|---|
| NPL ratio | Non-performing loans ÷ gross loans | Regulatory stage/days-past-due rule |
| Delinquency by bucket | Balance in 30/60/90+ DPD ÷ portfolio | Balance vs count |
| Roll rates | Balance moving bucket n → n+1 ÷ balance in n | Needs monthly snapshots |
| Vintage default curve | Cumulative default % by months since booking | Cohort, not calendar |
| Cure rate | Accounts returning current ÷ delinquent | Window definition |
| Collection efficiency | Collected ÷ due | Partial payments |
| Cost of risk | Provision charge ÷ average loans | Annualise consistently |

## Compliance & data protection
| KPI | Formula | Trap |
|---|---|---|
| Requests closed within statutory deadline | On time ÷ closed | Deadline rules (calendar days, extensions) |
| Open requests aging | Count by age vs deadline | Show near-breach |
| Audit findings closure | Closed on time ÷ due | Re-opened findings |
| Policy attestation completion | Completed ÷ required | Population changes |
| Incidents / breaches reported in time | Reported within regulatory window ÷ reportable | Classification consistency |

## Healthcare
| KPI | Formula | Trap |
|---|---|---|
| Average length of stay | Median inpatient days | Outliers; case mix |
| Bed occupancy | Occupied bed-days ÷ available bed-days | Band target |
| Readmission rate (30-day) | Readmissions ÷ discharges | Planned readmissions |
| Waiting time to appointment | Median days | Survivorship of booked |

## Project & portfolio (PMO)
| KPI | Formula | Trap |
|---|---|---|
| Schedule performance (SPI) | Earned value ÷ planned value | Needs credible % complete |
| Cost performance (CPI) | Earned value ÷ actual cost | Same |
| Milestones on time | On-time milestones ÷ due milestones | Re-baselining |
| Benefits realised vs planned | Realised ÷ planned benefit | Attribution |
| Portfolio health (RAG) | Rules on schedule, cost, risk, scope | Self-reported RAG "watermelons" (green outside, red inside) — derive from data
