"""FastAPI app factory and lifespan."""

from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db import make_engine, make_session_factory
from app.migrate import upgrade_head


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the app; the lifespan migrates the database, then opens the engine."""
    cfg = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        upgrade_head(cfg.db_path)
        engine = make_engine(cfg.db_path)
        app.state.engine = engine
        app.state.session_factory = make_session_factory(engine)
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(lifespan=lifespan)
    app.state.settings = cfg
    return app


def get_db(request: Request) -> Iterator[Session]:
    """Dependency: one session per request, always closed."""
    with request.app.state.session_factory() as session:
        yield session


app = create_app()
