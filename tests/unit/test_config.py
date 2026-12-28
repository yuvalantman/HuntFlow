"""tech.md (deployment): settings load from HUNTFLOW_* variables."""

from app.config import Settings


def test_defaults_and_env_override(monkeypatch):
    """tech.md (deployment): defaults load; a comma-separated host list is split."""
    monkeypatch.setenv("HUNTFLOW_ALLOWED_HOSTS", "a.local, b.local")
    s = Settings(_env_file=None)
    assert s.allowed_hosts == ["a.local", "b.local"]
    assert s.base_url == "http://localhost:8000"
