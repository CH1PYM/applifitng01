FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /uvx /bin/

ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    PATH="/opt/venv/bin:$PATH" \
    DB_PATH=/data/weather.db

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project --no-dev

COPY . .
RUN uv sync --locked --no-dev

RUN useradd --system --uid 1000 app && mkdir /data && chown app /data
USER app

EXPOSE 8000

CMD ["uvicorn", "--factory", "weather_api.main:create_app", "--host", "0.0.0.0", "--port", "8000"]
