import asyncio
import os
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

import main
from ml.data_engine import partitions
from services.environmental import env_service
from services.explainer import explain
from services.store import History

CASE = dict(patient_name='Sample 07', age=42, gender='Female', smoking='Non-smoker',
            height=172, weight=68, fev1=2.5, pef=350, spo2=97, zip_code='600001')


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(env_service, 'api_key', None)
    monkeypatch.delenv('OPENWEATHERMAP_API_KEY', raising=False)
    monkeypatch.delenv('GEMINI_API_KEY', raising=False)
    history = AsyncMock()
    history.recent.return_value = []
    main.app.dependency_overrides[main.account] = lambda: history
    with TestClient(main.app) as api:
        yield api, history
    main.app.dependency_overrides.clear()


def test_route_and_score(client):
    api, history = client
    assert [r.endpoint for r in main.app.routes if r.path == '/predict'] == [main.predict]
    assert api.post('/predict_debug', json=CASE).status_code == 404
    row = main.features(main.Assessment(**CASE))
    assert list(row) == main.FEATURES
    assert (row['Gender'], row['Smoking'], row['BMI'], row['Pollution']) == (1, 0, 23., 50)
    assert row['FEV1_Pct'] == round(2.5/main.clinical_service.calculate_predicted_fev1(42,172,'Female')*100,1)
    result = api.post('/predict', json=CASE).json()
    assert result['prediction'] == main.infer(row)
    assert result['prediction']['threshold'] == pytest.approx(.42)
    assert result['environmental_data'] is None and 'trust_signal' not in result
    history.append.assert_awaited_once()
    history.recent.return_value = [history.append.await_args.args[0] | dict(created_at='fixture', id='fixture')]
    assert api.get('/stats').json()['total_patients'] == 1
    assert api.get('/patients').json()[0]['patient_name'] == 'Sample 07'


@pytest.mark.parametrize('changes', [dict(age=17), dict(pef=70.5), dict(height=None),
                         dict(weight=0), dict(gender='unknown'), dict(spo2=101),
                         dict(fev1='nan'), dict(patient_name=' '), dict(owner_id='other')])
def test_validation(client, changes):
    response = client[0].post('/predict', json=CASE | changes)
    assert response.status_code == 422 and 'Sample' not in response.text


def test_foreign_patient(client):
    assert client[0].post('/predict', json=CASE | dict(patient_id=str(uuid4()))).status_code == 404
    client[1].append.assert_not_called()


def test_absent_model(client):
    with patch('main.load', side_effect=OSError):
        assert client[0].post('/predict', json=CASE).status_code == 503
    client[1].append.assert_not_called()


def test_session_required():
    with TestClient(main.app) as api:
        for route in ('history', 'patients', 'stats'):
            assert api.get('/'+route).status_code == 401
        assert api.post('/predict', json=CASE).status_code == 401
        assert api.post('/explain', json={'query':'score'}).status_code == 401


def test_owner_filter_and_insert():
    async def exercise():
        rows = []
        def handler(request):
            import json
            if request.method == 'POST':
                rows.append(json.loads(request.content))
                return httpx.Response(201)
            return httpx.Response(200, json=[
                dict(r, id='fixture', created_at='fixture') for r in rows
                if 'eq.' + r['owner_id'] == request.url.params['owner_id']])
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url='https://fixture.invalid') as db:
            a, b = History(db, 'a'), History(db, 'b')
            await a.append(CASE)
            assert len(await a.recent()) == 1 and await b.recent() == []
    asyncio.run(exercise())


def test_provider_failure(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'fixture')
    monkeypatch.setattr(env_service, 'api_key', 'fixture')
    with patch.object(httpx.AsyncClient, 'get', side_effect=httpx.TimeoutException('fixture')), \
         patch.object(httpx.AsyncClient, 'post', side_effect=httpx.TimeoutException('fixture')) as provider:
        assert asyncio.run(env_service.get_data('600001')) is None
        assert asyncio.run(explain('Sample 07 measurements and weather')).startswith('Local glossary')
        assert 'Sample 07' not in str(provider.call_args)


def test_synthetic_split():
    a,b,c = partitions(1000)
    assert not (set(a.index)&set(b.index) or set(a.index)&set(c.index) or set(b.index)&set(c.index))


def test_glossary_allowlist(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'fixture')
    for choice, prefix in [('environment', 'Gemini-assisted'), ('other', 'Local glossary')]:
        response = httpx.Response(200, request=httpx.Request('POST', 'https://fixture.invalid'),
                                  json={'candidates':[{'content':{'parts':[{'text':choice}]}}]})
        with patch.object(httpx.AsyncClient, 'post', return_value=response):
            assert asyncio.run(explain('weather and flags')).startswith(prefix)


def test_session_rejected(monkeypatch):
    monkeypatch.setenv('SUPABASE_URL', 'https://fixture.invalid')
    monkeypatch.setenv('SUPABASE_ANON_KEY', 'fixture')
    with patch.object(httpx.AsyncClient, 'get', return_value=httpx.Response(401)), TestClient(main.app) as api:
        assert api.get('/history', headers={'Authorization':'Bearer invalid'}).status_code == 401


@pytest.mark.parametrize('healthy', [True, False])
def test_readiness_uses_no_patient_data(monkeypatch, healthy):
    monkeypatch.setenv('SUPABASE_URL', 'https://fixture.invalid')
    monkeypatch.delenv('SUPABASE_ANON_KEY', raising=False)
    monkeypatch.setenv('SUPABASE_KEY', 'fixture')
    response = httpx.Response(200, request=httpx.Request('GET', 'https://fixture.invalid'), json=healthy)
    with patch.object(httpx.AsyncClient, 'get', return_value=response) as get, TestClient(main.app) as api:
        result = api.get('/ready')
        get.assert_awaited_once_with('/rest/v1/rpc/respira_ready')
        assert result.status_code == (200 if healthy else 503)
        assert 'fixture' not in result.text
