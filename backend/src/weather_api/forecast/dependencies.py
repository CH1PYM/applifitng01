from typing import Annotated

from fastapi import Depends, Request

from weather_api.forecast.service import ForecastService


def get_forecast_service(request: Request) -> ForecastService:
    service: ForecastService = request.app.state.forecast_service
    return service


ForecastServiceDep = Annotated[ForecastService, Depends(get_forecast_service)]
