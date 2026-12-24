import os
import httpx
import asyncio

from typing import Optional
from pydantic import BaseModel

class EnvironmentalData(BaseModel):
    aqi: int
    pm25: float
    temperature: float
    humidity: int
    source: str  # 'api' or 'fallback' (or 'cached' in future)

class EnvironmentalService:
    def __init__(self):
        self.api_key = os.environ.get("OPENWEATHERMAP_API_KEY")
        self.base_url = "https://api.openweathermap.org"

    async def get_data(self, zip_code: str, country_code: str = "IN") -> Optional[EnvironmentalData]:
        # Load key from env (Rule 2 setup)
        if not self.api_key:
             self.api_key = os.environ.get("OPENWEATHERMAP_API_KEY")

        if not self.api_key:
            return None

        try:
            async with httpx.AsyncClient() as client:
                # 1. Geocoding API: Zip -> Lat/Lon
                geo_url = f"{self.base_url}/geo/1.0/zip?zip={zip_code},{country_code}&appid={self.api_key}"
                geo_resp = await client.get(geo_url)
                geo_resp.raise_for_status()
                geo_data = geo_resp.json()
                
                lat = geo_data['lat']
                lon = geo_data['lon']

                # 2. Parallel Fetch: Current Weather + Air Pollution
                weather_url = f"{self.base_url}/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={self.api_key}"
                pollution_url = f"{self.base_url}/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={self.api_key}"

                weather_resp, pollution_resp = await asyncio.gather(
                    client.get(weather_url),
                    client.get(pollution_url)
                )

                weather_resp.raise_for_status()
                pollution_resp.raise_for_status()

                w_data = weather_resp.json()
                p_data = pollution_resp.json()

                # Parse Data
                return EnvironmentalData(
                    aqi=p_data['list'][0]['main']['aqi'], # 1-5 scale usually from OWM
                    pm25=p_data['list'][0]['components']['pm2_5'],
                    temperature=w_data['main']['temp'],
                    humidity=w_data['main']['humidity'],
                    source="api"
                )
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            return None


env_service = EnvironmentalService()
