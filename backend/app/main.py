import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import config
from .db import init_db
from .routers import orders

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app.main")

# .../backend/app/main.py -> parents[2] is the project root, sibling to webapp/.
# The Docker image mirrors this same depth (see backend/Dockerfile) so the
# path works unchanged both locally and in the container.
WEBAPP_DIR = Path(__file__).resolve().parents[2] / "webapp"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Brew & Co API", lifespan=lifespan)

# In dev mode also allow any localhost/127.0.0.1 port via regex, since the
# webapp's static-server port varies (python -m http.server, live-server, ...)
# and forcing users to hardcode it in ALLOWED_ORIGINS just to test locally
# would be friction for no real security benefit in dev.
dev_origin_regex = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$" if config.ALLOW_INSECURE_DEV else None

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_origin_regex=dev_origin_regex,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(orders.router)

# Mounted last (and matched last) so it never shadows /api/*: Starlette tries
# routes in registration order, and this is a catch-all on "/". Serving the
# webapp from the same FastAPI process means webapp and API share one origin
# and one port — no CORS preflight, and one ngrok tunnel covers both.
if WEBAPP_DIR.exists():
    app.mount("/", StaticFiles(directory=WEBAPP_DIR, html=True), name="webapp")
else:
    logger.warning("webapp/ not found at %s — static files won't be served", WEBAPP_DIR)
