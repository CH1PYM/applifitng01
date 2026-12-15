from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx2 as httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from weather_api import health
from weather_api.cities import router as cities
from weather_api.cities.repository import init_schema
from weather_api.core.cache import InMemoryTTLCache
from weather_api.core.config import Settings
from weather_api.core.db import connect
from weather_api.core.errors import register_error_handlers
from weather_api.forecast import router as forecast
from weather_api.forecast.client import OpenWeatherForecastClient
from weather_api.forecast.service import ForecastService
from weather_api.weather import router as weather
from weather_api.weather.cache import InMemoryWeatherCache
from weather_api.weather.client import OpenWeatherClient
from weather_api.weather.service import WeatherService


def create_app(settings: Settings | None = None) -> FastAPI:
    """App factory; run with `uvicorn --factory weather_api.main:create_app`."""
    settings = settings or Settings()  # required values come from the environment

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        conn = connect(settings.db_path)
        try:
            init_schema(conn)
        finally:
            conn.close()

        api_key = settings.openweather_api_key.get_secret_value()
        async with httpx.AsyncClient(timeout=settings.openweather_timeout_seconds) as http:
            app.state.weather_service = WeatherService(
                OpenWeatherClient(http, settings.openweather_url, api_key),
                InMemoryWeatherCache(
                    ttl_seconds=settings.weather_cache_ttl_seconds,
                    max_size=settings.weather_cache_max_size,
                ),
            )
            app.state.forecast_service = ForecastService(
                OpenWeatherForecastClient(http, settings.openweather_forecast_url, api_key),
                InMemoryTTLCache(
                    ttl_seconds=settings.forecast_cache_ttl_seconds,
                    max_size=settings.weather_cache_max_size,
                ),
            )
            yield

    app = FastAPI(title="Weather API", lifespan=lifespan)
    app.state.settings = settings

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    register_error_handlers(app)

    app.include_router(health.router)
    app.include_router(weather.router, prefix="/api")
    app.include_router(forecast.router, prefix="/api")
    app.include_router(cities.router, prefix="/api")
    return app
