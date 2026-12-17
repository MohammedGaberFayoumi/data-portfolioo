# Model

Star schema, one fact and five dimensions. The fact table is at permit grain: one row per permit issued, which is the only grain the source file has.

```
DimDate ──┐
DimPermitType ──┤
DimWorkType ──┼──> FactPermits
DimCommunityArea ──┤
DimWard ──┘
```

| Table | Rows (2016–2023) | Columns used |
| --- | ---: | --- |
| FactPermits | 339,086 | permit_id, permit_type, work_type, community_area, ward, issue_date, applied_date, processing_days, reported_cost, total_fee, street |
| DimDate | 2,917 | date (one row per calendar day with a permit) |
| DimPermitType | 9 | permit_type |
| DimWorkType | 18 | work_type |
| DimCommunityArea | 79 | community_area |
| DimWard | 52 | ward |

## Relationships

| From | To | Cardinality | Direction |
| --- | --- | --- | --- |
| DimDate[date] | FactPermits[issue_date] | one to many | single |
| DimPermitType[permit_type] | FactPermits[permit_type] | one to many | single |
| DimWorkType[work_type] | FactPermits[work_type] | one to many | single |
| DimCommunityArea[community_area] | FactPermits[community_area] | one to many | single |
| DimWard[ward] | FactPermits[ward] | one to many | single |

`DimDate` is marked as the date table, and `DimDate[date]` is a real Date column, not text. That single setting is what lets `SAMEPERIODLASTYEAR` and the year-over-year measures work.

## Why this shape

- **One fact, five dimensions** keeps every visual filtered by the same rules, so a slicer on permit type or area moves every number on a page together.
- **The date table is separate** because the source has two dates per permit (applied and issued). Only the issue date is related; the applied date stays in the fact table for processing-time analysis.
- **Reported cost stays at permit grain** and the outlier rule is a measure, not a filter on the table, so the raw total is always one click away.
