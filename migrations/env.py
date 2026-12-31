"""Alembic environment: uses the same engine setup as the app."""

from alembic import context

from app.db import Base, make_engine

target_metadata = Base.metadata
config = context.config


def run_migrations() -> None:
    engine = make_engine(config.attributes["db_path"])
    with engine.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata, render_as_batch=True
        )
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run_migrations()
