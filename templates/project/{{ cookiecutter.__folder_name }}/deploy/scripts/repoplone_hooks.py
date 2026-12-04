"""Repoplone release hooks used by the deploy directory.

The project release pipeline is configured in ``repository.toml`` and runs
``update_deploy_env`` after the built-in ``repository`` step.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any


def _upsert_env(path: Path, key: str, value: str) -> None:
    """Set ``key=value`` in a dotenv file, preserving every other line."""
    lines = path.read_text(encoding="utf-8").splitlines()
    prefix = f"{key}="
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            lines[index] = f"{prefix}{value}"
            break
    else:
        lines.insert(0, f"{prefix}{value}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def update_deploy_env(
    step_id: str,
    title: str,
    settings: Any,
    state: Any,
    **kwargs: Any,
) -> bool:
    """Keep ``deploy/.env`` ``VERSION`` aligned with the release version."""
    version = getattr(state, "next_version", "")
    if not version:
        raise RuntimeError("deploy.scripts.repoplone_hooks: next_version is empty")

    env_path = Path(settings.root_path) / "deploy" / ".env"
    if not env_path.is_file():
        raise RuntimeError(f"deploy.scripts.repoplone_hooks: {env_path} does not exist")

    if getattr(state, "dry_run", False):
        print(f"- Would update {env_path} (VERSION={version})")
        return True

    _upsert_env(env_path, "VERSION", version)
    print(f"- Updated {env_path} (VERSION={version})")
    return True
