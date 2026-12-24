DC := "docker compose"
LOGS := "docker logs"
EXEC := "docker exec -it"
APP_DEV_FILE := "docker_compose/backend.yaml"
OBSERVABILITY_FILE := "docker_compose/observability/observability.yaml"
STORAGES_FILE := "docker_compose/storages.yaml"
APP_CONTAINER := "fastapi-yt-backend-dev"
TASKIQ_CONTAINER := "fastapi-yt-taskiq-dev"
DATABASE_CONTAINER := "fastapi-yt-postgres-dev"
ALEMBIC_CONFIG := "-c app/infrastructure/sqlalchemy/alembic/alembic.ini"
ENV := "--env-file .env"

help:
  just -l

u:
	{{DC}} -f {{APP_DEV_FILE}} {{ENV}} -f {{STORAGES_FILE}} {{ENV}} up --build -d

l:
	{{LOGS}} {{APP_CONTAINER}} -f

d:
	{{DC}} -f {{APP_DEV_FILE}} {{ENV}} -f {{STORAGES_FILE}} {{ENV}} down

r:
	{{DC}} -f {{APP_DEV_FILE}} {{ENV}} -f {{STORAGES_FILE}} {{ENV}} down && {{DC}} -f {{APP_DEV_FILE}} {{ENV}} -f {{STORAGES_FILE}} {{ENV}} up --build -d

taskiq-l:
	{{LOGS}} {{TASKIQ_CONTAINER}} -f

obs-u:
	{{DC}} -f {{OBSERVABILITY_FILE}} {{ENV}} up --build -d

obs-d:
	{{DC}} -f {{OBSERVABILITY_FILE}} {{ENV}} down

obs-r:
	{{DC}} -f {{OBSERVABILITY_FILE}} {{ENV}} down && {{DC}} -f {{OBSERVABILITY_FILE}} {{ENV}} up --build -d

makemigration m:
	{{EXEC}} {{APP_CONTAINER}} alembic {{ALEMBIC_CONFIG}} revision --autogenerate -m "{{m}}"

migrate:
	{{EXEC}} {{APP_CONTAINER}} alembic {{ALEMBIC_CONFIG}} upgrade head

migration-current:
	{{EXEC}} {{APP_CONTAINER}} alembic {{ALEMBIC_CONFIG}} current

migration-history:
	{{EXEC}} {{APP_CONTAINER}} alembic {{ALEMBIC_CONFIG}} history

downgrade:
	{{EXEC}} {{APP_CONTAINER}} alembic {{ALEMBIC_CONFIG}} downgrade -1

shell:
	{{EXEC}} {{APP_CONTAINER}} python -m asyncio

test *args:
	uv run pytest -s {{args}}
