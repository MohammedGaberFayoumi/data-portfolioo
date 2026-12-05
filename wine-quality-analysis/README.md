# Wine Quality: What Separates a Wine the Panel Rates Highly

An analysis of 6,497 Portuguese wines, each measured in a laboratory and scored by a tasting panel. It answers one question:

> Which measured properties go with a higher score from the panel?

The data is real: 1,599 red and 4,898 white "Vinho Verde" wines from the north of Portugal, with 11 laboratory measurements and a score from wine experts. The analysis compares averages. There are no significance tests and no model, and where two things move together it is reported as an association, not a cause.

## Data

- **Dataset:** Wine Quality, UCI Machine Learning Repository
- **Citation:** Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). *Wine Quality* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C56S3T
- **Page:** https://archive.ics.uci.edu/dataset/186/wine+quality
- **Rows:** 1,599 red and 4,898 white wines. One row is one wine.
- **Columns:** 11 laboratory measurements (acidity, sugar, chlorides, sulfur dioxide, density, pH, sulphates, alcohol) and `quality`, the score.
- **The score:** the median of at least three expert tasters, on a 0 to 10 scale. Observed range 3 to 9.
- **Not in the file:** grape variety, vintage, price, producer and region were removed for privacy.

The raw files are not stored in this repo; `scripts/download_data.py` fetches them.

## Method

1. Download the two files and combine them, keeping the colour as a column.
2. Check the data: empty cells, duplicate rows, score range.
3. Put the wines into groups: three alcohol groups, three volatile acidity groups, and wines scored 4 or less, 5-6 and 7 or more.
4. Compare average scores between the groups, separately for red and white, and finish with what the highest-scored wines have in common.

## Checks

| Check | Result |
|---|---|
| Empty cells | 0 |
| Scores outside the 0-10 scale | 0 |
| Score range | 3 to 9 |
| Exact duplicate rows | 1,177 (18.1%) |

The files are clean apart from the duplicates, and **the duplicates are kept**. The measurements are rounded to two or three decimals and there is no wine number in the file, so two different wines can produce the same row. Deleting 18% of the data would assume every duplicate is a typing error, and the data cannot tell us that.

**Red and white are different products.** White averages 6.4 g/L of residual sugar against 2.5 for red, and 138 mg/L of total sulfur dioxide against 46. Every comparison below is made inside a colour, never on the two mixed together.

## Findings

All numbers come from `analysis.ipynb`.

**1. Most wines are scored 5 or 6.** 82.5% of reds and 74.6% of whites sit at 5 or 6. A 7 or better covers 13.6% of reds and 21.6% of whites, and 4 or less covers 3.9% and 3.7%. High quality here is a narrow band, which is why every comparison below is an average over hundreds of wines.

![Score distribution](images/01_quality_scores.png)

**2. Wines with more alcohol score higher.** In three alcohol groups, reds average 5.34 under 10.5%, 5.90 at 10.5-12% and 6.42 at 12% and over. Whites average 5.56, 6.05 and 6.56. The difference between the lowest and highest group is about one point of score in both colours.

![Score by alcohol](images/02_score_by_alcohol.png)

**3. Wines with more volatile acidity score lower.** Reds average 6.20 under 0.3 g/L, 5.93 at 0.3-0.45 and 5.44 at 0.45 and over. Whites average 5.96, 5.78 and 5.46. The two colours are not on the same footing: 1,021 reds sit above 0.45 g/L against 281 whites, so a red at 0.5 g/L is ordinary and a white at that level is unusual.

![Score by volatile acidity](images/03_score_by_volatile_acidity.png)

**4. White scores a little higher and reaches 7 more often.** Average score 5.88 against 5.64, and 21.6% of whites scored 7 or more against 13.6% of reds. The measurements behind those scores are very different: white carries 2.5 times the residual sugar and 3 times the total sulfur dioxide, red carries nearly twice the volatile acidity. A laboratory report read against the wrong colour's range would call a normal white faulty, or miss a fault in a red.

![Red against white scores](images/04_red_vs_white_scores.png)

![Red against white measurements](images/05_red_vs_white_measurements.png)

**5. The highest-scored wines have more alcohol and less volatile acidity.** Reds scored 7 or more average 11.5% alcohol against 10.2% for reds scored 4 or less, and 0.41 g/L of volatile acidity against 0.72. Whites: 11.4% against 10.2%, and 0.27 against 0.38. Residual sugar and total sulfur dioxide do not follow a straight line, so they are not something to read as a quality signal here.

## Recommendations

Three things a winery could check. They follow from the numbers above; they are not conclusions the data proves.

1. **Watch volatile acidity first.** It has the clearest negative link with the score in both colours, and it is something a cellar can control.
2. **Do not treat alcohol as a target on its own.** Stronger wines score higher here, but alcohol follows ripeness and harvest choices that change the wine in other ways too.
3. **Benchmark red and white separately.** Their normal ranges differ by a factor of two or three on sugar, sulfur and volatile acidity.

## Limitations

- **The score is a judgment, not a measurement.** A median of at least three tasters, with no record of who they were or how they were calibrated.
- **Only chemistry is in the file.** Grape variety, vintage, price, producer and region were removed, so the biggest explanations for quality are absent.
- **Two colours, one region, one style.** Vinho Verde from northern Portugal. The relationships may not hold elsewhere.
- **The top and bottom groups are small.** 217 reds and 1,060 whites scored 7 or more; 63 and 183 scored 4 or less.
- **1,177 duplicate rows are kept.** See the checks section.
- **Association only.** Nothing here shows that volatile acidity lowers a score or that alcohol raises one. Both could follow from something not in the file, such as harvest date.
- **Only two measurements were compared.** Alcohol and volatile acidity are examined group by group. The other nine are left for a next step, not dismissed.
- **No test was run.** The differences described are differences in averages. Whether they are larger than chance was not examined.

## Reproduce

```bash
pip install -r requirements.txt
python scripts/download_data.py      # writes data/raw/winequality-red.csv and -white.csv
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

## Repository layout

```
.
├── README.md
├── analysis.ipynb          # checks, comparisons and charts, executed
├── requirements.txt
├── .gitignore              # keeps the raw data out of git
├── scripts/
│   └── download_data.py    # downloads the UCI source files
├── data/
│   └── processed/          # summary tables written by the notebook
└── images/                 # charts used in this README
```

## Tools

Python, pandas, Matplotlib, Jupyter.
