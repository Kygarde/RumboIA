# Contexto de construcción: raíz del repositorio (ver infra/docker-compose.yml)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY packages/rumbo_common /packages/rumbo_common
RUN pip install --no-cache-dir "/packages/rumbo_common[fastapi]"
COPY services/marketplace /app
RUN pip install --no-cache-dir .
RUN useradd -m rumbo && chown -R rumbo /app
USER rumbo
EXPOSE 8004
CMD ["sh", "-c", "alembic upgrade head && python -m seeds.seed && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8004}"]
