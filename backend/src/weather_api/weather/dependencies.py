from typing import Annotated

from fastapi import Depends, Request

from weather_api.weather.service import WeatherService


def get_weather_service(request: Request) -> WeatherService:
    service: WeatherService = request.app.state.weather_service
    return service


WeatherServiceDep = Annotated[WeatherService, Depends(get_weather_service)]
