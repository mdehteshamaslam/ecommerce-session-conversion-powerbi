# Commerce Lens — E-commerce Session Conversion

**[Live Interactive Dashboard](https://mdehteshamaslam.github.io/ecommerce-session-conversion-powerbi/)** · [Offline HTML](index.html) · [Preview](preview.png)

Digital journey analytics project: where are conversion rates higher or lower across historical sampled web sessions, and which sufficiently large segments merit a closer product/checkout investigation? Unlike a retail sales dashboard, this project analyzes session behavior and binary purchase outcomes, not products sold, revenue, margin, or regional sales.

![Dashboard preview](preview.png)

## Dataset provenance and license

- Sakar, C. & Kastro, Y. (2018). *Online Shoppers Purchasing Intention Dataset* [Dataset]. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5F88Q.
- Official page: https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset (verified 23 Dec 2026).
- Exact retrieved archive: https://archive.ics.uci.edu/static/public/468/online+shoppers+purchasing+intention+dataset.zip (HTTP 200, 23 Dec 2026). Extracted unmodified online_shoppers_intention.csv file preserved in data/raw; SHA-256 b3055ee355f59134d851d32641183cb4a8b45def7124d2f50442a042f358e0d9.
- License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Redistribution/adaptation permitted with attribution and indication of changes. Changes: rename fields, normalize month and visitor labels, encode outcome/day, add surrogate row key and quality/engagement flags, construct dimensions, aggregate and visualize. Original attribution preserved. No endorsement implied.
- Scope: anonymized e-commerce session feature vectors from a one-year research sample donated in 2018, designed to represent distinct users. Exact year, website identity, page sequence and acquisition channel mappings are not supplied. No personal identifiers. Revenue is Boolean (purchase outcome), not a financial amount. January and April have no released rows; not evidence of no real site traffic. Use as historical analysis, not a representative current site or causal experiment.

## Project architecture and cleaning

Python (pandas) ingests original CSV, checks schema and numerical/categorical domains, retains the source snapshot, profiles raw and clean data, exports fact and five small dimensions, flags repeated vectors and outlying page metrics, and builds a complete self-contained interactive HTML from the cleaned rows. Power BI model uses a single session-grain fact table with Month, Visitor, Day, Traffic and Engagement dimensions. Dashboard payload holds only fields required by the interactive report, embedded directly in the HTML (no network requests or libraries).

| Quality test | Raw | Clean |
|---|---:|---:|
| Rows | 12,330 | 12,330 |
| Columns | 18 | 25 (fact) |
| Missing cells | 0 | 0 |
| Exact repeated vectors after first | 125 | 125 flagged, retained |
| Rows in repeated vector groups | 201 | 201 flagged |
| Invalid count/proportion values | 0 | 0 |
| Purchase outcomes | 1,908 | 1,908 |
| High product page counts (>84.5) | 987 | 987 flagged |
| High product duration (>3384.1868, source scale) | 961 | 961 flagged |
| Purchased with zero product pages | 6 | 6 flagged |
| Duplicate surrogate keys | N/A | 0 |
| Dimension-key orphans | N/A | 0 |

All 288 June labels normalized; exact repeats are not demonstrable duplicate sessions because no true session key exists. Preserve them by default (matches source totals). Optional exclude-after-first sensitivity test gives 12,205 sessions and unchanged 1,908 purchases, raising conversion from 15.47% to 15.63% (+0.16 percentage points). Zero-page purchases and extreme engagement values are kept because source tracking semantics are unknown. Full raw and clean profiles, quality audit, source hash, dictionary, and decisions in docs/.

## Dashboard and KPI definitions

- **Purchase conversion:** purchased sessions / all selected sessions; blank if none.
- **Sessions:** row count under selection; not inferred total site visitors.
- **Purchased sessions:** sum of binary purchase outcome; NOT revenue or total purchases.
- **Average product pages:** arithmetic mean of ProductPages under selected scope.
- Month bars show purchase share and counts. Blank/no-data categories are not zero conversion. Visitor segment bars compare weighted group rates, engagement bars show page-count cohort rates, traffic table shows eight highest-volume codes, rate and gap to selection. Bars within each comparison scale relative to the highest shown rate; rates are explicitly labelled.
- Filters: month, visitor type, weekday/weekend, coded source traffic, and repeat-vector sensitivity; reset returns original sample. Dynamic findings require at least 100 sessions per relevant group for comparisons. Traffic candidate is the below-selection-rate code with the largest observed session count times gap, among codes with ≥100 sessions; this is a diagnostic prioritization score, not projected conversions.
- Use product-page count groups as exposure segmentation, not a funnel: no ordered events are supplied. PageValue retained in dataset only; it is not treated as a driver or cash revenue.

## Results and recommendations

| Metric | Observed result |
|---|---:|
| Sessions | 12,330 |
| Purchased sessions | 1,908 |
| Non-purchased sessions | 10,422 |
| Conversion | 15.47% |
| Avg product-related pages | 31.73 |
| New visitors | 422 / 1,694 = 24.91% |
| Returning visitors | 1,470 / 10,551 = 13.93% |
| November | 760 / 2,998 = 25.35% |
| May | 365 / 3,364 = 10.85% |
| 1–5 product pages | 96 / 2,331 = 4.12% |
| 61+ product pages | 440 / 1,677 = 26.24% |

- November contributed the most purchases (760) and had the highest monthly conversion (25.35%). Compare cohort mix and tracking across sampled months, rather than assuming a seasonal causal effect.
- New visitor conversion was about 11 percentage points higher than returning visitor conversion. Returning visitors dominate sampled volume, so examine returning-session paths and differences in intent.
- The 1–5 product-page band had 4.12% conversion, versus 26.24% for 61+ pages. Higher observed page counts may reflect existing purchase intent, so test discovery and checkout improvements rather than trying to force page views.
- Traffic code 3 had 180/2,052 purchases (8.77%) against overall 15.47%, and code 13 had 43/738 (5.83%). Code 3 is the largest volume-weighted below-baseline gap among eligible codes. Map the anonymized codes to real channels before any budget/action decision.
- No statistical causal identification or representativeness is implied; cohort differences can be confounded and small groups are noisy. One-year sample is not a consecutive daily event log. No amounts, costs, orders per session, acquisition channel meanings, or lifetime value. No claim of revenue impact.

## Run and reproduce

Open index.html in a modern browser; offline filters, charts and table need no external assets. For the complete directory structure extract ecommerce-session-conversion-powerbi.zip. The GitHub root includes browseable key files; raw data and all original directories and detailed profiles are in the ZIP. Rebuild and test:

```bash
python -m pip install -r requirements.txt
python src/clean.py
python src/preview.py
node src/test-dashboard.js
```

Preview is an independently generated static Matplotlib rendering of the full dataset and dashboard layout, not a screenshot. For Power BI Desktop use data/clean/FactSessions.csv and all five dimension CSVs; follow powerbi/Model.md, add each DAX measure from Measures.dax, import theme.json. Power BI Desktop is unavailable here, so no native PBIX is included. The interactive HTML is the functioning dashboard.

## Files
- index.html — standalone dashboard
- preview.png — dashboard preview
- data/raw/ — untouched licensed source
- data/clean/ — modeled fact/dimensions
- docs/ — dictionary, before/after profiles, audit and quality notes
- src/ — Python transformation, HTML source, preview script, JS test
- powerbi/ — Power BI model, DAX, theme
- requirements.txt — pinned runtime dependencies
