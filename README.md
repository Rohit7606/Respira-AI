[![Respira AI respiratory decision support research prototype with layered teal paper lungs](docs/assets/respira-ai.png)](docs/assets/respira-ai.png)

# Respira-AI

Respira-AI is a research workspace for comparing respiratory measurements across visits. Enter a simulated assessment, see how a classifier scores it and check whether the measurements form an unusual combination.

> **Research use only.** Use synthetic data only. The model lacks clinical validation and must never guide diagnosis, triage or treatment.

[![Next.js](docs/assets/next.svg)](apps/web/package.json) [![TypeScript](docs/assets/ts.svg)](apps/web/tsconfig.json) [![FastAPI](docs/assets/api.svg)](apps/api/main.py) [![XGBoost](docs/assets/xgb.svg)](apps/api/ml/evaluate.py) [![Supabase](docs/assets/db.svg)](apps/api/schema.sql)

[Walkthrough](#interactive-walkthrough) · [Gallery](#gallery) · [Model](#machine-learning-pipeline) · [Evaluation](#model-evaluation) · [Architecture](#system-architecture) · [Quick start](#getting-started) · [Docs](#documentation)

## Respiratory Assessment

Choose a new or returning case, enter lung function and oxygen readings, then review recent scores alongside the intake form.

[![Dashboard with respiratory intake fields, a returning case option and recent activity beside a trend line](docs/assets/assessment.png)](docs/assets/assessment.png)

## Why Respira-AI?

Suppose a simulated case has a lower score at its second visit. What changed? The history chart shows the direction of the change. The measurements show whether airflow or oxygen saturation shifted. A separate outlier check can flag a combination worth inspecting even when the score is low.

Together, these views help researchers study how a model responds to different inputs. A falling score alone says nothing about recovery.

## Key Features

| Feature | What you can do |
| --- | --- |
| Respiratory assessment | Record forced expiratory volume in one second (FEV1), peak expiratory flow (PEF), oxygen saturation (SpO₂) and symptoms under a fictional alias. |
| Model scoring | Compare the XGBoost score with the 42% cutoff that separates the two simulated classes. |
| Environmental context | Look up temperature, humidity, fine particulate matter (PM2.5) and air quality by Indian postal code. |
| Visit history | Select a returning case to compare scores and lung measurements across visits. |
| Anomaly detection | Review unusual combinations of age, FEV1, PEF and SpO₂ independently of the classifier. |
| Measurement glossary | Look up units, reference ratios, model scores and the meaning of an outlier flag. |
| Account access | Sign in to save assessments and return to your own history. |

## Interactive Walkthrough

Follow an assessment from intake to the model guide, then explore a repeat visit and the anomaly dashboard. To try it yourself, [run the local demo](#getting-started).

[![Animated walkthrough of intake, scoring, the measurement glossary, visit history and outlier review](docs/assets/journey.gif)](docs/assets/journey.gif)

## Gallery

[Respiratory assessment](#respiratory-assessment) starts the workflow. Expand a view below to explore the results, or select an image to see it at full size.

<details>
<summary><strong>Assessment Results</strong></summary>

### Compare a score with the cutoff

The gauge shows a score of 0.4%, below the 42% cutoff. The model can score a visit even when weather data is unavailable.

[![Respiratory model score of 0.4% below the cutoff, with recent assessments on the right](docs/assets/score.png)](docs/assets/score.png)

</details>

<details>
<summary><strong>Patient History &amp; Trends</strong></summary>

### Follow one case across visits

Select an alias to see the visit count, average FEV1 and score trajectory. Arjun’s chart shows a drop between two assessments.

[![Arjun’s two visits with a descending score chart and average FEV1 in litres](docs/assets/history.png)](docs/assets/history.png)

</details>

<details>
<summary><strong>Anomaly Detection</strong></summary>

### Inspect flagged measurements

Each card pairs a model score with unusual readings. Compare flagged cases to spot recurring patterns such as low peak flow.

[![Six outlier cards showing model scores, FEV1 and flags for unusual measurements](docs/assets/flags.png)](docs/assets/flags.png)

</details>

<details>
<summary><strong>Weather &amp; Air Quality</strong></summary>

### Read local conditions

Despite the “Real-time” label, this [estimated AQI of 114](docs/RESEARCH.md#air-quality-scales) comes from simulated PM2.5 of 40.9 µg/m³. OpenWeather reports AQI on a separate 1–5 scale.

[![Estimated air quality of 114 with PM2.5 of 40.9, temperature of 35°C and 78% humidity](docs/assets/weather.png)](docs/assets/weather.png)

</details>

<details>
<summary><strong>Interactive Measurement Glossary</strong></summary>

### Look up a measurement

Open the model guide beside a result to check how FEV1 and peak flow are measured and compared with reference values.

[![The Measurements topic explains litres, litres per minute and reference ratios beside the score](docs/assets/glossary.png)](docs/assets/glossary.png)

</details>

## Machine Learning Pipeline

The simulator generates cases and assigns a binary label using the FEV1 reference ratio, oxygen saturation, pollution and a random draw. Some combinations always receive the positive label. XGBoost learns to reproduce this synthetic target.

[![Respiratory measurements pass through feature preparation and XGBoost to produce a dashboard score with a 0.42 cutoff](docs/assets/overview.png)](docs/assets/overview.png)

FastAPI calculates body mass index (BMI) and expresses FEV1 and PEF as percentages of their reference values. It orders eleven features for the saved classifier. The dashboard fixes the pollution index at 50 because the simulator’s scale has no direct conversion from measured PM2.5.

Isolation Forest compares four inputs with a separate reference sample of 10,000 simulated cases. Its flags never change the classifier score.

[![Training balances cases before splitting. Scoring branches into XGBoost and Isolation Forest. A separate evaluation varies pollution across fresh simulations.](docs/assets/pipeline.svg)](docs/assets/pipeline.svg)

## Model Evaluation

On 10,000 fresh simulations, the classifier identified 2,202 of 2,556 positive cases and missed 354. It also classified 1,057 negative cases as positive. That means roughly one in three positive predictions was a false positive.

| Metric | Synthetic result |
| --- | ---: |
| Accuracy | 85.89% |
| Precision | 67.57% |
| Recall | 86.15% |
| Specificity | 85.80% |
| F1 | 0.7574 |
| ROC-AUC | 0.9501 |
| Average precision | 0.8888 |
| Brier score | 0.0852 |

### How closely do scores match observed frequencies?

The mean score was 31.51%, while 25.56% of simulated cases had positive labels. Points below the diagonal show where the model overestimates that frequency.

[![Confusion matrix at the fixed cutoff and a ten-bin plot comparing mean scores with observed positive fractions](docs/assets/evaluation.svg)](docs/assets/evaluation.svg)

The gauge reports an uncalibrated score. A score of 70% does not mean a 70% chance of disease. Two details matter when interpreting the results.

- **Training split.** SMOTE generated additional minority examples before the train/test split. Closely related samples could therefore appear in both partitions.
- **Evaluation population.** The [evaluation](docs/RESEARCH.md#reproduction) uses the saved classifier and cutoff on fresh simulations with pollution varying from 0 to 99. The results describe that range of simulations. Performance at the dashboard’s fixed value may differ.

## System Architecture

Next.js sends the assessment with a Supabase access token. FastAPI verifies the session, runs both models and saves the result under the account ID. After the write succeeds, the dashboard displays the result and refreshes recent activity.

[![Next.js and Supabase Auth connect to FastAPI, which runs local models and saves visits in PostgreSQL. Dashed branches show optional OpenWeather and Gemini requests.](docs/assets/architecture.svg)](docs/assets/architecture.svg)

The glossary handles questions separately. Local rules match topics. When several match, Gemini can select one from the list. The guide always displays predefined text and cannot attribute an individual score to specific inputs.

## Technology Stack

| Responsibility | Technology |
| --- | --- |
| Dashboard and charts | Next.js, React, TypeScript, TanStack Query, Recharts |
| API and validation | Python, FastAPI, Pydantic, HTTPX |
| Machine learning | XGBoost, scikit-learn, NumPy, pandas |
| Database | Supabase PostgreSQL with row-level security |
| Authentication | Supabase Auth |
| Optional services | OpenWeather for local conditions, Gemini for glossary topic selection |
| Testing and CI | pytest, Playwright, ESLint, TypeScript and GitHub Actions |

## Getting Started

Use **Python 3.12** and **Node.js 24**. The local demo needs no external accounts or API keys.

### 1. Start the local API

From the repository root, run the following in a shell. On Windows PowerShell, replace the activation line with `.\.venv\Scripts\Activate.ps1`.

```sh
cd apps/api
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest==9.1.1
python fixture_server.py
```

### 2. Start the dashboard

In a fresh checkout, create `apps/web/.env.local` with these values.

```dotenv
NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:8765
NEXT_PUBLIC_SUPABASE_ANON_KEY=fixture
NEXT_PUBLIC_API_URL=http://127.0.0.1:8765
```

Open a second terminal at the repository root.

```sh
cd apps/web
npm ci
npm run dev -- -H 127.0.0.1
```

### 3. Try a repeat visit

Open [local sign-in](http://localhost:3000/auth) with `fixture@example.invalid` and an invented password of at least eight characters. Save a fictional case, select **Returning** and change one reading. Open **Patient History** to compare the visits.

The local server shares one in-memory identity and clears all visits on restart. Keep it on loopback.

## Deployment

[Open Respira-AI](https://respira-ai.vercel.app) or [explore the FastAPI endpoints](https://respira-ai.onrender.com/docs). The hosted API can take a minute to wake after inactivity. The [deployment guide](DEPLOY.md) covers authentication, database policies and service configuration.

## Testing

### API and model

With the virtual environment active in `apps/api`, run the tests and reproduce the saved model evaluation.

```sh
python -m pytest -q test_research.py
python -m ml.evaluate
```

### Web and browser

In `apps/web`, stop the development server before building. Keep the local API running.

```sh
npm run lint
npx tsc --noEmit
npm run build
npx playwright install chromium
npm run start -- -H 127.0.0.1
```

In another terminal, run `node journey.mjs` from `apps/web` to exercise sign-in, scoring, the glossary, history, anomaly review and error handling.

## Privacy & Limitations

- Use fictional aliases and synthetic measurements. Keep identifying details out of forms and questions.
- History shows the latest 100 assessments per account. Hosted records remain in the database until deleted.
- When enabled, OpenWeather receives a six-digit postal code. Gemini receives only matching topic names. Neither service needs the assessment record.
- The reference formulas are approximations. An outlier flag cannot establish medical urgency.

## Sustainability & Social Impact

<table><tr><td width="84"><a href="docs/assets/goal.svg"><img src="docs/assets/goal.svg" width="70" alt="White heart and pulse on SDG 3 green"></a></td><td><strong><a href="https://sdgs.un.org/goals/goal3">SDG 3 · Good Health and Well-being</a></strong><br>Respira-AI supports research into how respiratory measurements and model limitations are presented together. Effects on care or access have not been measured.</td></tr></table>

## Documentation

[Research methods](docs/RESEARCH.md) · [Evaluation data](docs/evaluation.json) · [Rebuild the illustrations](docs/RESEARCH.md#rebuild-the-illustrations) · [CI workflow](.github/workflows/research.yml)
