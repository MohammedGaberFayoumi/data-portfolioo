# Hotel bookings: where the cancellations come from

**The question.** Two Portuguese hotels took 119,210 bookings due to arrive between July 2015 and August 2017. 37.1% of them were cancelled. Which bookings cancel, and how much room revenue does that put at risk?

The deliverable is one Excel workbook, \`hotel-bookings-dashboard.xlsx\`. Every summary number in it is a \`COUNTIFS\`/\`SUMIFS\` formula over the Bookings sheet, so it recalculates if the data changes. No Python is needed to read it.

![Dashboard](images/dashboard.png)

## Data

Antonio, N., de Almeida, A. & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief 22, 41-49. DOI [10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126), CC BY 4.0.

The CSV used: 

- 119,390 published rows: real bookings from a resort hotel in the Algarve and a city hotel in Lisbon.
- 180 rows have no guest at all (adults, children and babies all zero). They are not bookings of anyone, so they were removed, leaving **119,210**.
- Nothing else was dropped. Duplicates, missing countries and negative prices stay in the file and are explained in the Checks sheet.

## Method

1. Clean the file: remove the 180 zero-guest rows, fill 4 missing \`children\` values with 0, keep every other row as published.
2. Build two measures on the Bookings sheet: \`nights = weekend nights + week nights\`, \`booking value = ADR × nights\`.
3. Summarise with \`COUNTIFS\`/\`SUMIFS\` on four sheets: by month, by segment, by lead time, by deposit type.
4. Put the five charts that answer the question on one page, with the numbers underneath.

This is a descriptive project. It says where the cancellations sit. It does not predict which guest will cancel.

## Checks

| Check | Result | What it means |
| --- | --- | --- |
| Rows in the published file | 119,390 | Two hotels, arrivals July 2015 to August 2017. |
| Rows removed: booking with no guest | 180 | Adults + children + babies = 0. |
| Rows in the workbook | 119,210 | Everything below uses these rows. |
| Exact duplicate rows kept | 31,994 | The file has no booking ID, so two real bookings can look identical. Deleting them would delete real demand. |
| Missing country | 488 | Left blank and excluded from country counts. |
| Missing children | 4 | Filled with 0: the booking lists no children. |
| Agent / company "NULL" | 16,340 | Not a gap. The authors state NULL means the booking came without an agent or company. |
| ADR of zero | 1,959 | Mostly complimentary and group stays. Real, but kept out of the average price. |
| ADR below zero | 1 | One row at -6.38. A data error, kept in the file, kept out of averages. |
| Highest ADR | €5,400 | One row. It is why the workbook reports median price as well as mean. |
| Bookings with zero nights | 645 | Day-use or incomplete records. They add nothing to room nights. |
| Cancelled includes no-shows | 1,206 | A no-show is counted as a cancellation, which is how the source records it. |

## Findings

**1. Cancellation is the normal case, not the exception.** 44,199 of 119,210 bookings were cancelled. They took 154,151 of 408,443 room nights (37.7%) and 39.2% of the booked room value: €16.7M of €42.7M. The average paid rate is €103.5 a night, the median €95.

**2. The city hotel loses more than the resort.** City Hotel: 79,163 bookings, 41.8% cancelled, €10.9M at risk. Resort Hotel: 40,047 bookings, 27.8% cancelled, €5.8M at risk. Two thirds of the exposure sits in one property.

**3. Lead time is the strongest single signal in the file.** Cancellations rise at every step from 9.4% for bookings made 0-6 days ahead to 57.0% for bookings made 180+ days ahead. The 180+ group is 20.7% of bookings but 31.8% of all cancellations.

| Lead time | Bookings | Cancelled | Cancel rate |
| --- | ---: | ---: | ---: |
| 0-6 days | 18,306 | 1,713 | 9.4% |
| 7-30 days | 20,274 | 5,455 | 26.9% |
| 31-90 days | 29,529 | 11,141 | 37.7% |
| 91-180 days | 26,420 | 11,819 | 44.7% |
| 180+ days | 24,681 | 14,071 | 57.0% |

**4. Groups cancel far more than direct bookers.** Groups: 19,791 bookings, 61.1% cancelled, 34,389 room nights lost. Direct: 12,582 bookings, 15.4% cancelled. Online travel agents sit in between at 36.8%, and they are the largest source of bookings (56,408), so they carry the most lost nights (82,765).

**5. "Non Refund" deposits cancel 99.4% of the time, and that is a recording problem, not a pricing insight.** 14,494 of 14,587 non-refundable bookings were cancelled. A guest who has paid in full and cannot get the money back does not cancel at that rate. In this PMS, the non-refundable flag is attached to the bookings that were later cancelled or re-booked, not to the ones that stuck.

**6. August is the month to protect.** 13,861 bookings and 20,288 room nights lost, €3.0M at risk, the highest of any month. January is the smallest on every measure.

## Recommendations

Each of these is a test, not a policy.

1. **Confirm long-lead bookings at 30 days.** Bookings made 180+ days ahead carry a 57% cancellation rate. A confirmation step at day 30 either reconfirms them or frees the rooms 5 months earlier than a no-show would.
2. **Re-price or cap group blocks.** Groups cancel 61% of the time. Ask for a deposit at 90 days on group blocks over a set size and compare the room nights recovered with the group revenue lost.
3. **Fix the deposit flag before using it.** 99.4% on "Non Refund" means the field is filled at cancellation time. Until that is corrected, no pricing decision should use it.
4. **Check the commission cost of each channel.** Online travel agents bring 47% of bookings and 54% of the lost nights, but the file has no commission column, so this project cannot say whether they are worth it. That needs the finance side.
5. **Protect August capacity first.** It is the month with the most bookings, the most nights lost and the highest value at risk.

## What I'd look at next

- **Use the special-requests column.** Every booking records how many special requests it carries, and none of the four summary sheets uses it. Cancellation by number of requests is the cheapest test left in this file: either it adds a second strong signal next to lead time or it rules one out.
- **Test whether lead time survives a segment split.** 57.0% on bookings made 180+ days ahead may be groups wearing a long lead time. Crossing lead time with market segment, and reading each segment on its own, would show whether a 30-day confirmation rule should target long lead times or group blocks.
- **Prove the deposit flag is a recording artefact.** The 99.4% figure is an inference from the rate itself. Grouping non-refundable bookings by arrival month and by cancelled against not cancelled would show whether the flag clusters on the cancelled rows, which is the evidence the recommendation needs before anyone changes the PMS field.
- **Read August as a rate, not only as a volume.** August is the largest month on bookings, room nights and value at risk. If its cancellation rate is close to the file average, the exposure is size rather than behaviour, and capacity protection matters more than a deposit rule; if the rate is also the highest, the month has a booking problem on top of a size problem.
- **Bring in commission and occupancy.** Whether an OTA booking is worth its cancellations depends on the commission paid and on whether the freed room was resold. Neither column is in this file, so this is the one step that needs the hotels' finance and PMS reports.

## Limitations

- Two hotels in one country, 2015-2017. This is not the Portuguese or the European market.
- The file records the booking, not the reason. It cannot say why anyone cancelled, whether the room was resold, or what the cancellation cost after resale.
- Value at risk is ADR × nights: the room revenue those bookings would have billed. It is not profit and not a refund figure.
- 31,994 exact duplicate rows are kept because the file has no booking ID. Some may be true repeats of the same stay.
- About 41% of bookings are domestic (Portugal), which shapes the seasonality.
- No inventory, no occupancy, so a cancelled room night is not automatically a lost sale.

## Reproduce

1. Download the CSV from the link above.
2. Replace the rows on the Bookings sheet, keeping the same columns.
3. Every number on the other sheets recalculates: they are formulas over that sheet, not pasted values.

The workbook was built with Python and \`xlsxwriter\`; the shipped file needs no Python.

## Repository layout

\`\`\`
hotel-bookings-dashboard/
├── README.md
├── hotel-bookings-dashboard.xlsx # the deliverable
└── images/
 └── dashboard.png # page 1 of the workbook
\`\`\`

Sheets in the workbook: \`Dashboard\`, \`By month\`, \`By segment\`, \`By lead time\`, \`Checks\`, \`Bookings\` (119,210 rows, filterable), \`Notes\`.

## Tools

Excel formulas (\`COUNTIFS\`, \`SUMIFS\`, \`IFERROR\`), native Excel charts, data validation of every figure against the source CSV, LibreOffice for the PDF render used in the image above.
