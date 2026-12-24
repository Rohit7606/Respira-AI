"""Loopback-only Supabase test double. Run directly, never as a deployment."""
import os
import time
from uuid import uuid4

if __name__ == '__main__':
    import uvicorn
    from fastapi import Request, Response
    os.environ.update(SUPABASE_URL='http://127.0.0.1:8765', SUPABASE_ANON_KEY='fixture',
                      WEB_ORIGIN='http://localhost:3000', GEMINI_API_KEY='', OPENWEATHERMAP_API_KEY='')
    from main import app

    user = dict(id=str(uuid4()), aud='authenticated', role='authenticated',
                email='fixture@example.invalid', app_metadata={}, user_metadata={})
    rows = []

    @app.post('/auth/v1/token')
    async def login():
        return dict(access_token='fixture', refresh_token='fixture', token_type='bearer',
                    expires_in=3600, expires_at=int(time.time())+3600, user=user)

    @app.get('/auth/v1/user')
    async def session(request: Request):
        if request.headers.get('authorization') != 'Bearer fixture':
            return Response(status_code=401)
        return user

    @app.get('/rest/v1/assessments')
    async def recent():
        return rows[:100]

    @app.post('/rest/v1/assessments')
    async def append(request: Request):
        from datetime import datetime, timezone, timedelta
        rows.insert(0, dict(id=str(uuid4()), created_at=(datetime.now(timezone.utc) - timedelta(days=max(0,4-len(rows)))).isoformat(),
                            payload=(await request.json())['payload']))
        return Response(status_code=201)

    uvicorn.run(app, host='127.0.0.1', port=8765, access_log=False)
