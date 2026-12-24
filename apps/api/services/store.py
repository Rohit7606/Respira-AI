import os
from uuid import UUID

import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


class History:
    def __init__(self, client, owner):
        self.client = client
        self.owner = owner

    async def recent(self):
        response = await self.client.get('/rest/v1/assessments', params={
            'owner_id': f'eq.{self.owner}', 'select': 'id,created_at,payload',
            'order': 'created_at.desc', 'limit': 100})
        response.raise_for_status()
        return [dict(row['payload'], id=row['id'], created_at=row['created_at'])
                for row in response.json()]

    async def append(self, payload):
        response = await self.client.post('/rest/v1/assessments',
                                          json=dict(owner_id=self.owner, payload=payload))
        response.raise_for_status()


def settings():
    url = os.getenv('SUPABASE_URL')
    key = os.getenv('SUPABASE_ANON_KEY') or os.getenv('SUPABASE_KEY')
    if not url or not key:
        raise HTTPException(503, 'Account service unavailable')
    return url, key


async def account(auth: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False))):
    if not auth:
        raise HTTPException(401, 'Sign in required')
    url, key = settings()
    headers = {'apikey': key, 'Authorization': 'Bearer ' + auth.credentials}
    async with httpx.AsyncClient(base_url=url, headers=headers, timeout=8) as client:
        response = await client.get('/auth/v1/user')
        if response.status_code in (400, 401, 403):
            raise HTTPException(401, 'Session expired')
        response.raise_for_status()
        owner = str(UUID(response.json()['id']))
        yield History(client, owner)
