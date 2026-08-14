# Build context is the repo root (see docker-compose.yml: context: .), not
# backend/, because this image needs both backend/ and the sibling webapp/
# directory — FastAPI serves the webapp itself (StaticFiles mounted on "/"),
# so both live in the same container.

FROM python:3.12-slim

WORKDIR /srv

COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/app backend/app
COPY webapp webapp

# app.main resolves webapp/ as ../../webapp relative to itself (parents[2]),
# so /srv/backend/app + /srv/webapp must keep this exact relative depth —
# same as project_root/backend/app + project_root/webapp locally.
WORKDIR /srv/backend

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
