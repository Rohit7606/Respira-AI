[![Respira AI respiratory decision support research prototype with layered teal paper lungs](docs/assets/respira-ai.png)](docs/assets/respira-ai.png)

# Respira-AI

Respira-AI brings respiratory measurements, a model score and a history of earlier assessments into one workspace. Researchers can follow a simulated case from intake through scoring, compare visits and inspect measurements that stand out from a synthetic reference population.

**Research prototype. Use synthetic data only. The score has no clinical validation and must never guide diagnosis, triage or treatment.**

[![Next.js](docs/assets/next.svg)](docs/assets/next.svg) [![TypeScript](docs/assets/ts.svg)](docs/assets/ts.svg) [![FastAPI](docs/assets/api.svg)](docs/assets/api.svg) [![XGBoost](docs/assets/xgb.svg)](docs/assets/xgb.svg) [![Supabase](docs/assets/db.svg)](docs/assets/db.svg)

[Walkthrough](#walkthrough) · [Gallery](#gallery) · [Model](#model) · [Evaluation](#evaluation) · [Architecture](#architecture) · [Setup](#setup) · [Testing](#testing)

## Respiratory Assessment

The seeded intake example shows respiratory measurements alongside recent activity. Its high-risk counter illustrates sample data. The current dashboard counts assessments at or above the model cutoff.

[![Respira-AI intake form beside the recent activity list and score trend for synthetic cases](docs/assets/assessment.png)](docs/assets/assessment.png)

## Why combine these views?

A single reading tells only part of the story. Forced expiratory volume in one second (FEV1), peak expiratory flow (PEF) and oxygen saturation use different units. A change in one measure can be hard to interpret without knowing what else changed between visits.

Respira-AI lets researchers ask three separate questions. How does a trained classifier score these inputs? Does the combination look unusual against a simulated reference? How does this visit compare with earlier ones under the same alias? The interface keeps those answers separate so a change in score or an outlier flag can be investigated on its own terms.

### From measurements to a score

The API encodes each assessment and calculates reference ratios. XGBoost returns a score that the dashboard compares with the saved cutoff.

[![Illustrated path from respiratory inputs through feature preparation and XGBoost to the research dashboard with a 0.42 cutoff](docs/assets/overview.png)](docs/assets/overview.png)

## Walkthrough

Follow Ashwin from intake to the glossary, then review Arjun’s two seeded visits and six outlier cards. The intake and history illustrations preserve the project’s seeded examples. The local API scores the new captures using seeded aliases and synthetic inputs.

[![Workflow showing intake, scoring, glossary, repeated assessments and outlier review](docs/assets/journey.gif)](docs/assets/journey.gif)

[Browse the static gallery](#gallery) · [Open the score view](docs/assets/score.png)

## Gallery

<details>
<summary><strong>Weather &amp; Air Quality</strong></summary>

### Read local conditions alongside the score

This sample shows an estimated AQI of 114. The dashboard reports OpenWeather readings on a 1–5 scale. Local conditions provide context without changing the [model score](docs/assets/score.png).

[![Estimated environmental readings showing PM2.5 of 40.9, a temperature of 35°C and 78% humidity](docs/assets/weather.png)](docs/assets/weather.png)

</details>

<details>
<summary><strong>Patient History &amp; Trends</strong></summary>

### Compare visits for one alias

Arjun’s two seeded visits illustrate how the chart tracks a score over time. The improvement label describes a lower model score and gives no evidence of clinical benefit.

[![Arjun selected in the seeded history list with two visits, average FEV1 and a descending score chart](docs/assets/history.png)](docs/assets/history.png)

</details>

<details>
<summary><strong>Anomaly Monitoring</strong></summary>

### Inspect unusual combinations of measurements

Isolation Forest flags unusual combinations against a simulated reference. These six examples reuse the seeded aliases and FEV1 readings with synthetic inputs for other fields.

[![Six outlier cards with synthetic aliases, model scores and unusual FEV1, peak flow or oxygen saturation readings](docs/assets/flags.png)](docs/assets/flags.png)

</details>

<details>
<summary><strong>AI-Assisted Explanations</strong></summary>

### Check the source of an explanation

The local glossary explains measurement units and reference ratios. For questions spanning multiple topics, optional Gemini assistance selects a predefined entry.

[![Model guide open beside the score with a local glossary answer about FEV1 and peak flow](docs/assets/glossary.png)](docs/assets/glossary.png)

</details>

## Model

The XGBoost classifier learns a synthetic binary label derived from a simulated FEV1 ratio, oxygen saturation and a pollution index. The generator introduces randomness and forces some labels positive. Learning those rules does not establish that the classifier predicts asthma, exacerbations or future events.

[![Simulation and historical training produce a frozen classifier that scores eleven features against its saved cutoff](docs/assets/pipeline.svg)](docs/assets/pipeline.svg)

At inference, FastAPI calculates BMI and two percentages using the project's reference formulas. It orders eleven features to match the booster. The pollution input stays at 50 on the simulator's 0–99 scale. OpenWeather reports PM2.5 in different units, so a weather observation never changes the score.

The gauge expresses the positive-class score as a percentage. The saved cutoff of 0.42 determines the displayed class. Isolation Forest checks age, FEV1, PEF and oxygen saturation independently. Its flags do not change the score.

## Evaluation

A frozen-model check uses 10,000 fresh simulations with 2,556 positive labels. The evaluation keeps the stored threshold fixed and checks for exact feature overlap with both saved partitions. It supplies the generator's varying pollution index, whereas the dashboard fixes that feature.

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

[![Confusion matrix with 1,057 false positives and 354 false negatives beside a ten-bin calibration plot](docs/assets/evaluation.svg)](docs/assets/evaluation.svg)

The mean score is 31.51% against a positive fraction of 25.56%. Several bins overestimate the observed frequency. The gauge therefore carries no probability guarantee or confidence interval. [Read the evaluation protocol](docs/RESEARCH.md) or inspect the [computed results](docs/evaluation.json).

## Architecture

Next.js and TypeScript render the dashboard. TanStack Query refreshes recent activity after a successful save. FastAPI verifies a Supabase session before scoring or reading history. The API uses the caller's token and a separate owner filter when querying Postgres.

[![Next.js sends an authenticated assessment to FastAPI, which runs local models, requests optional weather, saves the result and returns it to the dashboard](docs/assets/architecture.svg)](docs/assets/architecture.svg)

The glossary runs on a separate request. Local rules identify supported topics. When several topics match, Gemini can choose a starting topic from that list. The panel always displays predefined research text. It cannot explain an individual's feature contributions.

## Setup

Use Python 3.12 and Node.js 24. Start in a fresh checkout. In the first terminal, create an isolated environment and start the loopback API with its in-memory account and history fixture.

```sh
cd apps/api
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest==9.1.1
python fixture_server.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. In a second terminal, create `apps/web/.env.local` with these local settings before starting Next.js.

```dotenv
NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:8765
NEXT_PUBLIC_SUPABASE_ANON_KEY=fixture
NEXT_PUBLIC_API_URL=http://127.0.0.1:8765
```

```sh
cd apps/web
npm ci
npm run dev -- -H 127.0.0.1
```

Open [the local sign-in page](http://localhost:3000/auth). Use `fixture@example.invalid` and any invented test password of at least eight characters. The fixture accepts arbitrary credentials and shares one simulated identity. Restart it to discard all visits.

## Deployment

The [listed web application](https://respira-ai.vercel.app) presents sign-in. The [listed API documentation](https://respira-ai.onrender.com/docs) may take time to wake. These links do not establish version parity or authenticated inference. Keep the fixture local. [Deployment prerequisites](DEPLOY.md) cover schema, environment and access checks.

## Testing

From the activated API directory, run `python -m pytest -q test_research.py` and `python -m ml.evaluate`. In the web directory, run `npm run lint`, `npx tsc --noEmit` and `npm run build` with the local settings above. With both fixture services running, install Chromium using `npx playwright install chromium` and run `node journey.mjs` against a fresh session.

## Privacy and limits

Use fictional aliases throughout. The dashboard reads the latest 100 assessments for the account. That window limits retrieval, not retention. A configured database keeps saved rows until deletion. Optional weather lookup sends a six-digit postal code to OpenWeather. Never place identifying information in the glossary or form.

## Sustainability & Social Impact

<table><tr><td width="84"><a href="docs/assets/goal.svg"><img src="docs/assets/goal.svg" width="70" alt="White heart and pulse on SDG 3 green"></a></td><td><strong><a href="https://sdgs.un.org/goals/goal3">SDG 3 · Good Health and Well-being</a></strong><br>Respira-AI supports research into how respiratory measurements and model limitations are presented together. Effects on care or access have not been measured.</td></tr></table>

[Engineering and data notes](docs/RESEARCH.md) · [Figure generator](docs/figures.py) · [Verification workflow](.github/workflows/research.yml)
