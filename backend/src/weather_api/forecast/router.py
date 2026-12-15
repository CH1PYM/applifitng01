from typing import Annotated

from fastapi import APIRouter, Path

from weather_api.forecast.dependencies import ForecastServiceDep
from weather_api.forecast.schemas import CityForecast

router = APIRouter(prefix="/forecast", tags=["forecast"])


@router.get("/{owm_id}", response_model=CityForecast)
async def get_forecast(
    owm_id: Annotated[int, Path(gt=0, description="The weather provider's city id.", examples=[3067696])],
    forecast: ForecastServiceDep,
) -> CityForecast:
    """Daily Forecast for the next 5 local days of a City, saved or not."""
    return await forecast.by_owm_id(owm_id)
