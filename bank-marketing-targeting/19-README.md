# Bank Telemarketing: What Drives a Subscription, and Can a Model Do Better Than a Simple Rule?

A statistical and predictive analysis of real phone-campaign data from a Portuguese retail bank. It goes one step past description and asks three questions:

1. **Why** do some contacts convert and others not?
2. **Is each pattern real,** or an artefact of when and how the contacts were made?
3. **Can a model rank contacts better than a simple rule,** tested the way it would be used (trained on the past, scored on the future)?

## Data

- **Dataset:** Bank Marketing, UCI Machine Learning Repository
- **Citation:** Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306
- **Page:** https://archive.ics.uci.edu/dataset/222/bank+marketing
- **Content:** direct marketing by phone for a bank term deposit. File used: `bank-additional-full.csv`, 41,188 contact records from May 2008 to November 2010, ordered by date, 21 columns (client profile, contact details, previous campaign outcome, five macro-economic indicators, and the outcome `y`).
- **Outcome:** 4,640 of 41,188 records ended in a subscription, an 11.3% conversion rate.
- **License:** check the terms on the UCI page before reusing the data. The raw file is not stored in this repo. `scripts/download_data.py` fetches it.
- **Terminology:** each row is one phone-contact record, called a "call" below. The column `campaign` is documented as the number of contacts made to that client during this campaign, including the last one.

## Method

1. **Clean** and document each decision with counts.
2. **Describe** segments with SQL (SQLite), using window functions, CTEs and NTILE. The queries are saved in `sql/`. Rates carry 95% Wilson confidence intervals.
3. **Test** three claims stated in advance, using a chi-square test, a Mantel-Haenszel stratified test and an adjusted logistic regression (statsmodels). Assumptions are checked and a Bonferroni threshold (0.05 / 3 = 0.017) is used.
4. **Predict** with logistic regression and gradient boosting (scikit-learn). Validation uses both random cross-validation and a time-ordered split (train on the first 80% of calls, test on the last 20%).
5. **Compare against baselines:** random calling, a simple rule ("call previous successes first"), and the same models without macro columns. Uncertainty comes from bootstrap intervals.

## Cleaning decisions

| Decision | Rows affected | Why |
|---|---:|---|
| Keep exact duplicate rows | 12 | There is no client ID, so identical rows can be different clients. Conversion is 11.265% with them and 11.266% without. |
| Keep `unknown` as its own category | 12,718 cells (default: 8,597) | Refusing to answer may carry information. Dropping `default = unknown` would remove 21% of the data. |
| Replace `pdays = 999` with a `previously_contacted` flag and a days-since-contact value (empty for new clients) | 39,673 (96.3%) | 999 is a code for "not contacted before", not a number of days. |
| **Exclude `duration` (call length) from the model** | all rows | It is known only after the call ends, so it cannot be used to decide whom to call. It makes a model look far better than it is. |
| Use row order as time order | all rows | The documentation says the file is ordered by date. There is no year column, so no calendar dates are invented. |

## Findings

All numbers come from `analysis.ipynb`.

### Why: what separates subscribers from the rest

**1. A previous campaign success is the strongest signal.** 65.1% of contacts with a previous success subscribed (1,373 contacts), against 14.2% after a previous failure and 8.8% for clients with no previous campaign. After adjustment (finding 4) the odds ratio for a previous success is 4.6 (95% CI 4.0 to 5.2).

![Previous outcome and channel](images/02_previous_outcome_and_channel.png)

**2. Conversion falls as the number of contacts to a client rises.** Conversion is 13.0% with 1 contact, 11.5% with 2, 10.7% with 3, 9.4% with 4, 7.5% with 5 and 5.5% with 6 or more. Contacts 1 to 3 account for 88.1% of subscribers. Records with 6 or more contacts are 8.2% of all records and 4.0% of subscribers.

![Conversion by contacts to client](images/01_conversion_by_contacts_to_client.png)

**3. Conversion is far higher when interest rates are low.** In the lowest fifth of 3-month Euribor values (0.63 to 1.30) conversion is 30.9%. In the fifth from 4.19 to 4.86 it is 3.5%. Segment rates also vary: 65+ clients 47.2% (663 contacts), under-25s 24.0%, 35 to 54 year olds 8.7%; students 31.4%, retired clients 25.2%, blue-collar workers 6.9%.

![Conversion by Euribor](images/03_conversion_by_euribor.png)

### Is it real: testing the claims

The file changes a lot over time. In the first 80% of calls conversion is 6.4%, 57.4% of contacts are on cellular phones and the average Euribor is 4.27. In the last 20% conversion is 30.8%, 87.9% are cellular and the average Euribor is 1.03. Only 174 clients in the first 80% had been contacted before, against 1,341 in the last 20%. Raw comparisons can therefore mix up *what* was done with *when* it was done.

**4. The channel effect is real but much smaller than it first looks.** Cellular contacts convert at 14.7% (95% CI 14.3% to 15.2%) against 5.2% (4.9% to 5.6%) for landline. The crude odds ratio is 3.13. Comparing channels within strata of period and previous outcome (Mantel-Haenszel, 6 strata) gives a pooled odds ratio of 1.93 (1.77 to 2.11). Adjusting for previous outcome, contact count, age, month and Euribor in a logistic regression gives 1.18 (1.06 to 1.30, p = 0.002). Most of the raw gap came from cellular calls being used more in the favourable period. Only a small independent advantage remains.

**5. The contact-count decline survives adjustment, but weakly.** The adjusted odds ratio per extra contact is 0.94 (0.92 to 0.96). It is not clear that making fewer calls would save subscribers: clients who are hard to convert also receive more contacts.

**6. Statistical checks.** All three pre-stated claims pass the Bonferroni threshold of 0.017. Chi-square expected counts are large (minimum 1,694.8). The Breslow-Day test does not find strong evidence that the channel effect differs between strata (p = 0.057, borderline). The regression has a pseudo R-squared of 0.20. The macro columns are strongly correlated (Euribor with employment variation 0.97 and with number of employees 0.95), so their separate effects cannot be told apart, and only Euribor is used in the regression. P-values assume independent rows, and with no client ID that is probably not true. Treat them as optimistic.

### Can a model rank contacts: a validated answer

The model uses only information known before the call. Four fixed configurations were compared. None was tuned on the test set.

| Features | Model | AUC, random CV | AUC, time-ordered test | Subscribers in top 20% of calls |
|---|---|---:|---:|---:|
| Client + campaign + macro | Logistic regression | 0.791 | 0.748 | 38.4% |
| Client + campaign + macro | Gradient boosting | 0.803 | 0.664 | 35.3% |
| Client + campaign only | Logistic regression | 0.761 | 0.701 | 36.2% |
| Client + campaign only | Gradient boosting | 0.774 | 0.677 | 35.4% |
| Benchmark rule: previous success first, then random | none | n/a | 0.628 | 37.2% |

**7. Random cross-validation overstates performance.** Gradient boosting scores 0.803 under random CV and 0.664 on the time-ordered test. The test period is different from the training period, which is what a bank would face.

**8. A simpler model wins out of time.** Logistic regression beats gradient boosting by 0.084 AUC (95% bootstrap interval 0.074 to 0.095). The main model's time-ordered AUC is 0.748 (0.736 to 0.759).

**9. The model barely beats the simple rule.** Calling the best-ranked 20% of contacts reaches 38.4% of subscribers, against 37.2% for the rule "call previous successes first". The difference is +1.2 percentage points, with a 95% bootstrap interval of -0.3 to +2.7, so it includes zero. Both beat random calling, which reaches about 20%.

![Cumulative gains](images/04_cumulative_gains.png)

**10. The model leans on period variables.** Shuffling `previously_contacted` lowers test AUC by 0.102. Month lowers it by 0.060, employment variation rate by 0.048 and number of employees by 0.044. Much of what the model learns is about the economic period, not the client.

![Feature importance](images/05_feature_importance.png)

**11. The probabilities are not well calibrated out of time.** The mean predicted probability on the test set is 25.5% against an actual 30.8%. The top decile of scores is predicted at 78.0% and converts at 56.7%. The ranking is useful, the raw probabilities are not.

![Calibration](images/06_calibration.png)

**What ranking would save.** On the test set, calling the best-ranked 20% of contacts (1,648 calls) reached 976 subscribers at a 59.2% conversion rate and 1.7 calls per subscriber. Calling everyone took 3.2 calls per subscriber. The simple rule gets most of that benefit.

## Recommendations

These follow from the numbers. They are things to test, not proven effects.

1. **Prioritise clients with a previous campaign success.** They convert at 65.1% and the gain from a more complex model on top of that is small and uncertain.
2. **Test a cap on contact attempts,** for example 5, with a randomly chosen group kept at the current practice. Contacts 6 and above are 8.2% of records and 4.0% of subscribers, but the data cannot show whether the capped clients would have subscribed anyway.
3. **Do not credit the channel with the whole gap.** Cellular looks three times better in raw odds, but about 1.2 times better once period and previous outcome are held fixed. A randomised channel test would settle it.
4. **Before relying on any model, pilot it** against the simple rule on a randomly split list, and re-check calibration. The model's inputs depend heavily on the economic period.
5. **Retrain regularly,** because the training period and the later period differed so much.

## Limitations

- **Observational data.** Nothing here proves cause. Contacts were chosen by the bank, not randomly assigned, so every pattern could reflect who was called, when and how.
- **No client ID.** One client can appear in several rows. P-values and intervals assume independent rows and are likely too narrow.
- **No calendar year.** Time order comes from the documented row order. The first and last parts of the file are very different (conversion 6.4% against 30.8%), so a single time split is one test, not a guarantee. It would be better to repeat it with several rolling splits.
- **Only contacted clients.** There is no data on clients who were never called, so the "what ranking would save" figure is a replay of past calls. It does not measure the effect of changing who is called.
- **Selection in contact counts.** Clients who need many contacts may be harder to convert from the start.
- **Calls with a previous outcome are few in the training period** (174 previously contacted clients), so the model learned that signal from little data.
- **Model choice after seeing results.** The main model was picked after seeing four fixed configurations on the test set. Treat the choice as indicative.
- **Macro columns are collinear.** Their separate effects cannot be interpreted.
- **Strata with few contacts.** Some Mantel-Haenszel strata hold only a handful of landline subscribers (4 and 5 in the smallest two).
- **Old data.** The data is from 2008 to 2010, a period that includes the financial crisis. Present-day behaviour may differ.
- **Revenue and cost are not in the data.** Conversion rate is not profit. Call cost, deposit size and customer value are not available.

## Reproduce

```bash
pip install -r requirements.txt
python scripts/download_data.py      # writes data/raw/bank-additional-full.csv
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

## Repository layout

```
.
├── README.md
├── analysis.ipynb          # cleaning, SQL, tests, models and charts, executed
├── requirements.txt
├── .gitignore              # keeps the raw data out of git
├── scripts/
│   └── download_data.py    # downloads the UCI source file
├── sql/                    # the SQL queries used in the notebook
├── data/
│   └── processed/          # small result tables produced by the notebook
└── images/                 # charts used in this README
```

## Tools

Python, pandas, SQL (SQLite), SciPy, statsmodels, scikit-learn, Matplotlib, Jupyter.
