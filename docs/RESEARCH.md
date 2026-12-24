# Research notes

## What the classifier learns

The frozen JSON booster has eleven named columns and a binary logistic objective. The historical training script uses 500 rounds, depth 5 and learning rate 0.05. No categorical pickle is needed at inference. The stored threshold is 0.42000000000000004, displayed as 0.42.

| Ordered inputs | Meaning |
| --- | --- |
| Age, Gender, BMI | Years 18–89, male 0 or female 1 as encoded by the generator, kg divided by squared height in metres |
| Smoking, Wheezing | Never, former or current mapped to 0, 1, 2 and a binary symptom |
| FEV1, PEF | Litres and litres per minute |
| FEV1_Pct, PEF_Pct | 100 times each raw measurement divided by its reference estimate, rounded to one decimal |
| SpO2, Pollution | Saturation in percent and a simulation index. The dashboard sets the latter to 50 as a reproducible scenario |

The reference functions are project approximations. Height and weight are required. The classifier excludes the alias, postal code, medication flag and breathlessness. The model does not adjust the result for observed weather. Simulated labels depend directly on the FEV1 ratio, saturation and pollution. The generator draws a binary outcome and forces positives above an internal rule value. Those rules describe the simulator only.

## Data boundaries

The 50,000-row master table has 36,979 negatives and 13,021 positives, no missing cells and no exact duplicate rows. Its schema and label pattern are consistent with the simulator. A manifest proving the exact generating run is unavailable. All 50,000 rows match the saved combined splits. The remaining 23,958 rows match the amount required for class balancing. The historical pipeline applied SMOTE before an 80/20 split. The training table has 59,166 rows and the other partition has 14,792, both balanced with no exact feature duplicates or shared feature rows. Synthetic neighbours can still cross partitions, and interpolation can produce invalid categories.

Three other CSVs have 9,756, 2,392 and 2,082 data rows. Their presence does not prove inclusion in training. Their original licenses, provenance and permissions for redistribution are unresolved. The legacy merge logic mixed diagnosis and exacerbation labels and produced a different schema. Do not use these files for training or redistribute them without clearance. No independently verified patient cohort is available.

## Reproduction

Run from the API directory in the [documented environment](../README.md#setup).

```sh
python -m ml.evaluate
python -m ml.train
```

The first command loads the frozen model, checks feature names and rejects exact matches with either saved partition. It draws 10,000 simulated cases with NumPy RandomState seed 20261224. The classifier, cutoff and generator rules are fixed before evaluation. This tests the classifier across the generator distribution, including input combinations outside the dashboard bounds. It is neither a clinical holdout nor an end-to-end estimate for fixed pollution.

The matrix uses true rows and predicted columns in order 0, 1. Average precision is the recall-weighted sum of precision, not trapezoidal PR area. Calibration points show mean score and observed fraction for nonempty equal-width bins. The [JSON report](evaluation.json) includes the booster SHA-256. Run `python docs/figures.py` from the repository root to render the figures from this report. The inherited metrics file belongs to a resampled partition and is unsuitable as independent evidence.

The second command creates a separate candidate with fresh generation, deduplication and stratified 80/10/10 partitions. It chooses a threshold by validation F1 and evaluates it once on the final partition. It never replaces the served model. This experiment has a different population and is not the source of the README metrics.

## Request boundaries

```mermaid
sequenceDiagram
    participant W as Web
    participant A as API
    participant S as Supabase
    participant M as Local models
    W->>A: Assessment with bearer token
    A->>S: Verify user
    S-->>A: Owner ID
    A->>M: Ordered features and outlier inputs
    M-->>A: Score and separate flags
    opt Weather configured
        A->>OpenWeather: Postal code and country
        OpenWeather-->>A: Observations or unavailable
    end
    A->>S: Insert under owner with user token
    S-->>A: Save acknowledgement
    A-->>W: Result
```

The API returns 401 without a valid session, 422 for invalid input, 404 for an unknown returning alias and 503 when scoring or persistence fails. A failed insert cannot produce a successful result. Retries after an ambiguous connection failure can duplicate visits. History, alias lookup and summaries cover the latest 100 rows. The outlier model fits 10,000 independently simulated reference rows with a fixed seed. Flag descriptions use simple deviations and do not explain the booster.

## Data handling

Use a dedicated synthetic workspace. Session cookies support Supabase authentication. Assessment values stay out of query strings. The API marks responses private and non-cacheable. Browser history data lives in a query cache cleared on sign-out or account changes. Avoid secrets in client settings. OpenWeather receives a postal code only when configured. Optional Gemini receives predefined topic names on multi-topic questions. Raw questions and patient values stay out of provider prompts. Neither provider is required for the test suite.
