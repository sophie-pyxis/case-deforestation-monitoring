# Architecture: Deforestation by municipality

## Who reads what

Organised as ISO/IEC/IEEE 42010 suggests: a reader, their concern and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Inspector | Where do I go first? | From alert to priority |
| GIS analyst | Is the area right? | Three mistakes and their fix |
| Data engineer | When does it stop? | What each check protects |

### What each check protects

![Each step up protects the public number a little more](img/steps.svg)

## Quality attributes

Names from ISO/IEC 25010. An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Functional correctness | Area reconciles or the run stops | `ReconciliationError` |
| Accuracy | Equal-area projection | `test_area_matches_the_ellipsoid_where_one_utm_zone_does_not` |
| Reliability | Broken shapes are repaired, unknown coordinates refused | `test_broken_geometry_is_repaired_and_unknown_crs_is_refused` |

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *In one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology |
| Decision records | E, Opportunities and Solutions |
| CI and tests | G, Implementation Governance |

