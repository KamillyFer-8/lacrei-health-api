FROM python:3.13-slim AS dependencies
ENV POETRY_VIRTUALENVS_IN_PROJECT=true PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN pip install "poetry==2.5.2"
COPY pyproject.toml poetry.lock ./
RUN poetry sync --only main --no-interaction --no-ansi

FROM dependencies AS quality
ENV PATH="/app/.venv/bin:$PATH"
RUN poetry sync --no-interaction --no-ansi
COPY . .
CMD ["python", "manage.py", "test"]

FROM python:3.13-slim AS runtime
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
RUN useradd --create-home --uid 10001 app
COPY --from=dependencies /app/.venv /app/.venv
COPY . .
RUN DJANGO_SECRET_KEY=collectstatic-only POSTGRES_DB=unused POSTGRES_USER=unused \
    POSTGRES_PASSWORD=unused python manage.py collectstatic --noinput
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=6s --start-period=15s --retries=3 \
    CMD ["python", "deploy/smoke.py", "--health-only"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
