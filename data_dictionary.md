# Data dictionary

Source: Sakar, C. & Kastro, Y. (2018). Online Shoppers Purchasing Intention Dataset. UCI. https://doi.org/10.24432/C5F88Q.

One row = one released anonymized session feature vector. No true user or session ID, transaction amount, exact date, channel mapping, website identity, or page-level sequence provided.

| Raw column | Clean FactSessions column | Type / unit | Meaning / transformation |
|---|---|---|---|
| Administrative | Administrative | whole number | Count of administrative-related pages visited. |
| Administrative_Duration | AdministrativeDuration | decimal, source duration | Total time spent on administrative pages; original scale retained. |
| Informational | Informational | whole number | Count of informational pages visited. |
| Informational_Duration | InformationalDuration | decimal, source duration | Total time spent on informational pages. |
| ProductRelated | ProductPages | whole number | Count of product-related pages visited. |
| ProductRelated_Duration | ProductDuration | decimal, source duration | Total time spent on product-related pages. UCI page does not state a unit so no unit conversion is inferred. |
| BounceRates | BounceRate | decimal proportion | Source web analytics bounce-rate feature, not an observed per-session bounce flag. |
| ExitRates | ExitRate | decimal proportion | Source web analytics exit-rate feature, not a session exit count. |
| PageValues | PageValue | decimal, source scale | Page value analytics feature, not session revenue or order amount; kept out of dashboard conversion drivers. |
| SpecialDay | SpecialDayScore | decimal 0–1 | Source proximity score for a special day. Not a calendar date. |
| Month | MonthNumber | integer 1–12 | Source month of visit. June normalized to Jun via key; no year invented. |
| OperatingSystems | OSCode | whole number | Coded operating system category; no names inferred. |
| Browser | BrowserCode | whole number | Coded browser category; no names inferred. |
| Region | RegionCode | whole number | Coded region; no geography inferred. |
| TrafficType | TrafficCode | whole number | Coded source traffic category; no channel names inferred. |
| VisitorType | VisitorSegment | text | Returning_Visitor → Returning; New_Visitor → New; Other retained. |
| Weekend | DayType | text | True → Weekend; False → Weekday. |
| Revenue | Purchased | 0/1 | True means the session ended in shopping, False means it did not; binary outcome, not cash revenue. |
| derived | SourceRowID | whole number | 1-based source row number (surrogate, not user/session identity). |
| derived | RepeatVectorFlag | 0/1 | 1 for identical full raw feature vector after first occurrence; order-based sensitivity flag only. |
| derived | RepeatedGroupFlag | 0/1 | 1 for every member of an exact-vector repeated group. |
| derived | PageBandOrder | whole number | ProductPages bucket key: 1=0; 2=1–5; 3=6–15; 4=16–30; 5=31–60; 6=61+. |
| derived | HighProductPageFlag | 0/1 | ProductPages >84.5, full-sample upper Tukey fence. |
| derived | HighProductDurationFlag | 0/1 | ProductDuration >3384.18678375, upper Tukey fence on original units. |
| derived | NoProductPagePurchaseFlag | 0/1 | Purchased=1 while ProductPages=0. Unusual source combination, retained. |

## Dimensions

- DimMonth: MonthNumber (integer key), MonthName (Jan–Dec). All 12 calendar months, Jan & Apr have no matching rows. No fabricated year/day.
- DimVisitor: VisitorSegment (text key).
- DimDay: DayType (text key).
- DimTraffic: TrafficCode (integer key), TrafficLabel (Code + original code). No traffic channel metadata.
- DimEngagement: PageBandOrder (integer key), PageBand (text label). Sort by order key.
