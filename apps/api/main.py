import os
from functools import lru_cache
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

import httpx
import numpy as np
import pandas as pd
from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool
from xgboost import XGBClassifier
from xgboost.core import XGBoostError

from services.anomaly import anomaly_detector
from services.clinical import clinical_service
from services.environmental import env_service
from services.explainer import explain
from services.store import History, account, settings

app = FastAPI()
default_origin = 'https://respira-ai.vercel.app' if os.getenv('RENDER') else 'http://localhost:3000'
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv('WEB_ORIGIN', default_origin)],
                   allow_methods=['GET', 'POST'], allow_headers=['Authorization', 'Content-Type'])
ML = Path(__file__).parent / 'ml'
FEATURES = 'Age Gender BMI Smoking Wheezing FEV1 PEF FEV1_Pct PEF_Pct SpO2 Pollution'.split()


@app.middleware('http')
async def private_response(request, call_next):
    response = await call_next(request)
    response.headers['Cache-Control'] = 'private, no-store'
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, error):
    return JSONResponse({'detail': 'Invalid assessment or query'}, status_code=422)


@app.exception_handler(httpx.HTTPError)
async def unavailable(request, error):
    return JSONResponse({'detail': 'Account or history unavailable'}, status_code=503)


class Assessment(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, allow_inf_nan=False)
    patient_id: UUID | None = None
    patient_name: str = Field(min_length=1, max_length=80)
    age: int = Field(ge=18, le=89, strict=True)
    fev1: float = Field(ge=.5, le=8, strict=True)
    pef: int = Field(ge=50, le=700, strict=True)
    spo2: int = Field(ge=70, le=100, strict=True)
    zip_code: str = Field(pattern=r'^[0-9]{6}$')
    gender: Literal['Male', 'Female']
    smoking: Literal['Non-smoker', 'Ex-smoker', 'Current Smoker']
    wheezing: bool = Field(False, strict=True)
    shortness_of_breath: bool = Field(False, strict=True)
    medication_use: bool = Field(False, strict=True)
    height: float = Field(ge=50, le=250, strict=True)
    weight: float = Field(ge=10, le=300, strict=True)


def features(x):
    ref = (x.age, x.height, x.gender)
    fev = clinical_service.calculate_predicted_fev1(*ref)
    pef = clinical_service.calculate_predicted_pef(*ref)
    return dict(Age=x.age, Gender=int(x.gender == 'Female'),
                BMI=clinical_service.calculate_bmi(x.weight, x.height),
                Smoking=['Non-smoker', 'Ex-smoker', 'Current Smoker'].index(x.smoking),
                Wheezing=int(x.wheezing), FEV1=x.fev1, PEF=x.pef,
                FEV1_Pct=round(x.fev1 / fev * 100, 1), PEF_Pct=round(x.pef / pef * 100, 1),
                SpO2=x.spo2, Pollution=50)


@lru_cache
def load():
    model = XGBClassifier(n_jobs=1)
    model.load_model(ML / 'model_xgb.json')
    threshold = float((ML / 'artifacts/threshold.txt').read_text())
    if model.get_booster().feature_names != FEATURES or not 0 < threshold < 1:
        raise ValueError('Incompatible artifact')
    return model, threshold


def infer(row):
    try:
        model, threshold = load()
        score = float(model.predict_proba(pd.DataFrame([row], columns=FEATURES))[0, 1])
        if not np.isfinite(score) or not 0 <= score <= 1:
            raise ValueError
        return dict(risk_score=score, threshold=threshold, above_cutoff=score >= threshold)
    except (ValueError, OSError, XGBoostError, IndexError, TypeError):
        raise HTTPException(503, 'Scoring unavailable') from None


@app.get('/health')
def health():
    return {'status': 'running'}


@app.get('/ready')
async def ready():
    url, key = settings()
    try:
        await run_in_threadpool(load)
        async with httpx.AsyncClient(base_url=url, headers={'apikey': key}, timeout=8) as client:
            result = await client.get('/rest/v1/rpc/respira_ready')
            result.raise_for_status()
            if result.json() is not True:
                raise ValueError
    except (ValueError, OSError, XGBoostError, httpx.HTTPError):
        raise HTTPException(503, 'Research services unavailable') from None
    return {'status': 'ready'}


@app.post('/predict')
async def predict(x: Assessment, store: History = Depends(account)):
    if x.patient_id and not any(r['patient_id'] == str(x.patient_id) for r in await store.recent()):
        raise HTTPException(404, 'Alias unavailable')
    row = features(x)
    prediction = await run_in_threadpool(infer, row)
    data = x.model_dump(mode='json')
    flags = await run_in_threadpool(anomaly_detector.detect, data)
    environment = await env_service.get_data(x.zip_code)
    data.update(patient_id=str(x.patient_id or uuid4()), bmi=row['BMI'],
                flagged_features=flags['flagged_features'], **prediction)
    await store.append(data)
    return dict(prediction=prediction, environmental_data=environment, anomaly_detection=flags)


@app.get('/history')
async def history(store: History = Depends(account)):
    return await store.recent()


@app.get('/stats')
async def stats(store: History = Depends(account)):
    rows = await store.recent()
    return dict(total_patients=len({r['patient_id'] for r in rows}),
                high_risk_count=sum(r['above_cutoff'] for r in rows),
                avg_fev1=round(sum(r['fev1'] for r in rows)/len(rows), 2) if rows else None)


@app.get('/patients')
async def patients(store: History = Depends(account)):
    latest = {}
    for row in await store.recent():
        latest.setdefault(row['patient_id'], dict(row, last_visit=row['created_at']))
    return list(latest.values())


class Question(BaseModel):
    model_config = ConfigDict(extra='forbid')
    query: str = Field(min_length=1, max_length=500)


@app.post('/explain')
async def glossary(question: Question, store: History = Depends(account)):
    return {'text': await explain(question.query)}
