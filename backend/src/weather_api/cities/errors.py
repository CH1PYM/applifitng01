from weather_api.core.errors import DomainError


class CityNotFound(DomainError):
    status_code = 404
    type = "city-not-found"
    title = "City not found"


class CityAlreadySaved(DomainError):
    status_code = 409
    type = "city-already-saved"
    title = "City already saved"
