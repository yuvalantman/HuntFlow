"""Run Alembic migrations from code (design §4.3)."""

from pathlib import Path

from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parent.parent


def upgrade_head(db_path: Path | str) -> None:
    """Apply every migration to the database file at `db_path`."""
    cfg = Config()
    cfg.set_main_option("script_location", str(ROOT / "migrations"))
    cfg.attributes["db_path"] = str(db_path)
    command.upgrade(cfg, "head")
