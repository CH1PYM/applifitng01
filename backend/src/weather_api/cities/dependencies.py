from typing import Annotated

from fastapi import Depends

from weather_api.cities.repository import CityRepository
from weather_api.cities.service import CityService
from weather_api.core.dependencies import DbDep
from weather_api.weather.dependencies import WeatherServiceDep


def get_city_service(conn: DbDep, weather: WeatherServiceDep) -> CityService:
    return CityService(CityRepository(conn), weather)


CityServiceDep = Annotated[CityService, Depends(get_city_service)]
