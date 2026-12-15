# Weather Dashboard

A dashboard showing current weather for a set of saved cities, backed by a weather API that proxies an upstream weather provider.

## Language

**City**:
A place the dashboard tracks, verified against the weather provider when saved and identified by the provider's city id. A name the provider doesn't recognise is never a City.
_Avoid_: Location, place, search

**Weather**:
The current conditions for a City as reported by the weather provider, always in metric units.
_Avoid_: Forecast, report, data

**Forecast**:
The expected Weather for a City over the next 5 days, one entry per local day (the City's own timezone). Derived by us from the weather provider's 3-hour steps, since the provider has no free daily forecast: min/max are the extremes of the day's 3-hourly temperatures, conditions are those closest to local noon. Today covers only its remaining hours.
_Avoid_: Prediction, outlook
