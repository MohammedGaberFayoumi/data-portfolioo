# Bike Share Demand: When Washington DC Rides

An analysis of two years of hourly trips from Capital Bikeshare, the bike-share system in Washington DC. It answers four operational questions:

> When is demand highest and lowest, by hour, day type, season and month? How much of the variation follows weather? How does demand split between members and casual riders? What does that mean for rebalancing bikes and planning capacity?

The data is real: 17,379 hourly records covering 731 days of 2011 and 2012, with the weather recorded at the same hours.

## Data

- **Dataset:** Bike Sharing, UCI Machine Learning Repository
- **Citation:** Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894
- **Page:** https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset
- **Content:** hourly and daily rental counts from the Capital Bikeshare system in Washington DC, 1 January 2011 to 31 December 2012, with weather, temperature, humidity and wind speed for each hour. \`hour.csv\` is the working file (17,379 rows); \`day.csv\` (731 rows) is used to check the hourly rows add up.
- **Counts:** \`cnt\` is total rides; \`casual\` is single trips and day passes, \`registered\` is annual and monthly members. \`cnt = casual + registered\` in every row.
- **Temperature:** \`temp\` and \`atemp\` are min-max scaled, not Celsius. The published scaling is (t - (-8)) / (39 - (-8)) for \`temp\` and (t - (-16)) / (50 - (-16)) for \`atemp\`, so Celsius is \`47 x temp - 8\`. The dataset readme's "divided to 41 (max)" is the width of the range without the offset; using it directly would put January at 8 C instead of 1 C.
- **Seasons:** the readme labels them 1: spring to 4: winter, but January sits in season 1. Temperature settles it: winter averages 6.1 C and summer 25.2 C, so the labels here are 1 winter, 2 spring, 3 summer, 4 fall, as on the UCI variable table.
- **License:** check the terms on the UCI page before reusing the data. The raw files are not stored in this repo; \`scripts/download_data.py\` fetches them.

## Method

1. Download the source zip and keep \`hour.csv\` and \`day.csv\` (\`scripts/download_data.py\`).
2. Check the data before analysing it: duplicates, empty cells, whether the count columns agree, whether the hourly rows reproduce the daily totals, and whether every hour of the period is present.
3. Derive the fields the questions need: a real timestamp, Celsius temperature, a day type (working day against weekend or holiday), five hour bands, and a comfortable-weather flag (10-30 C and no rain).
4. Aggregate with pandas: mean rides per hour by day type and hour, average rides per day by month, per season, by weather category and temperature band, and casual and registered totals by segment.
5. Measure how concentrated demand is: peak hour against average hour, share of the day in each hour band, and how many days a year run above a given level.
6. Report correlations as associations. No hypothesis tests and no model.

## Checks

| Check | Result |
|---|---|
| Duplicate rows | 0 |
| Empty cells | 0 |
| Rows where \`cnt\` is not \`casual + registered\` | 0 |
| Days where the hourly rows do not sum to \`day.csv\` | 0 |
| Missing hourly records | 165 of 17,544 (0.9%) |

The file is clean, and the one gap is documented rather than filled: 165 hours are absent, 56 of them in January 2011 and 36 in October 2012 (the hurricane Sandy closure). Missing hours are excluded from averages, not imputed. The temperature conversion was checked once against ERA5 monthly means for Washington DC (Open-Meteo archive, 38.85 N, 77.04 W): the monthly averages agree within 0.7 C on average and within 2 C in winter.

## Findings

All numbers come from \`analysis.ipynb\`.

**1. Demand repeats every season and grew by two thirds in a year.** The two years hold 3,292,679 rides: 2,672,662 registered (81.2%) and 620,017 casual (18.8%). The average day carried 3,406 rides in 2011 and 5,600 in 2012, +64.4%; on the months both years share (March to December) it went from 3,780 to 6,045 a day, +59.9%. The median day is 4,548 rides, and 94 days of 731 went above 7,000.

![Daily rides](images/01_daily_rides.png)

**2. A working day has two commute peaks, a weekend has one midday hump.** On working days rides peak at 08:00 (477 an hour) and 17:00 (525 an hour), and fall to 5 an hour at 03:00. Between midnight and 06:00 the system carries 2.1% of a working day's rides. Weekends and holidays peak once, at 13:00 (373 an hour), with a broad block from 10:00 to 17:00, and the night never stops: 00:00 to 02:00 carries 91, 70 and 53 rides an hour against 37, 17 and 9 on working days.

![Hourly profile](images/02_hourly_profile.png)

The heatmap shows the same split across the week: the 08:00 and 17:00 bands exist Monday to Friday and disappear at the weekend. Daily totals barely move between days (Friday 4,690 against Sunday 4,229, about 10%), so the shape of the day matters far more than the day's total.

![Hour by weekday](images/03_hour_weekday_heatmap.png)

**3. Winter is a quarter of the hours and one seventh of the rides.** Winter is 24.4% of the hours but 14.3% of the rides, at 2,604 rides a day; summer is 25.9% of the hours and 32.2% of the rides, at 5,644 a day. September is the best month (7,286 rides a day in 2012) and January the worst (1,232 a day in 2011, 3,121 in 2012). Every month of 2012 beat the same month of 2011.

![Monthly average day](images/04_monthly_mean_daily_rides.png)

**4. Rain and snow cut hourly demand by 45%; demand climbs with temperature.** Clear or partly cloudy hours average 205 rides, misty hours 175, light rain or snow 112. Rain and snow are 8.2% of the hours and 4.8% of the rides. By temperature, the average hour carries 57 rides below 0 C, 135 at 5-10 C, 225 at 20-25 C and 326 above 30 C. The correlation with hourly rides is +0.40 for temperature and -0.32 for humidity; wind speed barely registers at +0.09. Hours between 10 and 30 C with no rain are 57.4% of all hours and 70.2% of all rides, at 232 rides an hour against 132 in other hours.

![Weather and temperature](images/05_weather_and_temperature.png)

**5. Members ride to work, casual riders ride at midday and at weekends.** Casual riders are 18.8% of all rides but 13.2% on working days and 31.7% at weekends. Their share is 5% at 07:00-08:00, when the system is almost entirely members commuting, and peaks at 31% at 14:00. By season they are 22.2% of spring rides and 12.9% of winter rides. They also grew more slowly than members, +50.8% against +68.4%, so their share fell from 19.9% to 18.2%.

![Casual share by hour](images/06_casual_share_by_hour.png)

**6. Eight hours carry 60% of a working day's rides.** 06:00-09:00 and 16:00-19:00 are a third of the day and 60.2% of its rides; 00:00-06:00 is 2.1%. The busiest hour of a working day averages 525 rides against an average hour of 191, 2.7 times more. At the weekend the pattern inverts: 10:00-15:00 carries 47.0% of the day and the night 5.9%. The busiest hour in the file is 977 rides (Wednesday 12 September 2012, 18:00, of which 886 registered) and the busiest day 8,714 rides (Saturday 15 September 2012).

![Hour bands](images/07_hour_band_shares.png)

Public holidays sit below both: 3,735 rides a day against 4,527 on normal days, about 17% quieter, and quieter than the weekend average too.

## Recommendations

These follow from the numbers above. They are things to test, not conclusions the data proves.

1. **Move bikes before 06:00 and between 10:00 and 15:00.** The commute windows are when the fleet is in use and moving bikes costs riders; the quiet windows are when a truck can work without taking a bike away from someone.
2. **Run a different weekend schedule.** Weekend demand is one midday block, so rebalancing belongs at 09:00-16:00, and weekend night maintenance windows are shorter: 00:00-02:00 is two to four times busier at a weekend than on a working day.
3. **Size for the peak hour, not the average day.** The peak hour runs at 2.7 times the average hour and 94 days a year carry more than 7,000 rides against a median day of 4,548. A fleet planned around the median is short on a quarter of the calendar.
4. **Staff to the weather, not only to the season.** Rain and snow hours run at 55% of clear-hour demand and comfortable hours at 1.75 times other hours. A flexible crew plan can follow that; a fixed one cannot.
5. **Plan the year around September, not July.** September is the busiest month and winter carries 14% of annual rides, so capacity sized to July is idle by October.
6. **Treat casual riders as their own segment.** They are 32% of weekend rides and 5% of the morning commute, concentrated in spring and summer. Growth in this period came from membership (+68% against +51%), so the two need different plans.

## What I'd look at next

- **Separate weather from season.** The +0.40 correlation with temperature pools summer hours, daytime hours and weekend hours. Comparing hours of the same day type and month, or fitting a small model with month, hour and weather together, would say how much of the 45% rain drop is weather and how much is the hours rain falls in. It needs only this file.
- **Split the 64% growth into supply and appetite.** Capital Bikeshare was adding stations and bikes through both years, so part of the 2011 to 2012 increase is more capacity. The operator's published annual reports and system data give stations and docks by month, which would let the growth be read per bike in service instead of per system.
- **Bound the 165 missing hours.** They sit mostly in January 2011 (56) and October 2012 (36, the Sandy closure). Recomputing the January average and the 2012 average with those hours bounded rather than dropped would show whether "every month of 2012 beat 2011" depends on the gap.
- **Move from the system total to stations.** `hour.csv` is one number per hour, which is why the rebalancing advice is about when and not where. The operator publishes trip-level files with start and end stations; one year of those would turn "move bikes before 06:00" into the list of stations that empty out in the morning peak.
- **Ask whether membership grew or members rode more.** Rides are counted, not riders, so +68.4% registered could be new members or the same people riding more. That distinction decides whether the plan is acquisition or retention, and it needs trip-level data to settle.

## Limitations

- **Trips, not bikes.** The data counts rides, not the bikes and docks available. When a station is empty, the record shows a short trip or no trip, not the rider who gave up, so every peak here is a floor.
- **Growth is partly supply.** Capital Bikeshare was adding stations and bikes through 2011 and 2012. Part of the 60% increase is more supply, not more appetite, and nothing here forecasts a later year.
- **No station or route.** \`hour.csv\` is a system total per hour. The rebalancing guidance is about timing, not about which stations need bikes, which needs the trip-level files Capital Bikeshare publishes.
- **One weather reading for a whole city.** A single category and temperature per hour, with no wind direction and no precipitation amount.
- **Association, not cause.** Temperature correlates with rides at +0.40, but hot hours are also summer hours, daytime hours and weekend hours. No test was run and no model was fitted, so nothing here isolates a single cause.
- **Two years, one city, one system.** The seasonality is two winters and two summers; one mild winter would move the averages.
- **Averages hide days.** The hourly averages pool every hour of that type, including rain, holidays and the storm day. That is why the tables show medians next to means.
- **Missing hours.** 165 hours (0.9%) are absent, mostly January 2011 and the Sandy closure. They are excluded rather than imputed.
- **Temperature conversion is an assumption.** It is the published scaling and it was checked against an independent reanalysis, but the dataset does not state Celsius itself.

## Reproduce

\`\`\`bash
pip install -r requirements.txt
python scripts/download_data.py # writes data/raw/hour.csv and data/raw/day.csv
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
\`\`\`

## Repository layout

\`\`\`
.
├── README.md
├── analysis.ipynb # checks, analysis and charts, executed
├── requirements.txt
├── .gitignore # keeps the raw data out of git
├── scripts/
│ └── download_data.py # downloads the UCI source files
├── data/
│ └── processed/ # aggregate CSVs written by the notebook
└── images/ # charts used in this README
\`\`\`

## Tools

Python, pandas, NumPy, Matplotlib, Jupyter.
