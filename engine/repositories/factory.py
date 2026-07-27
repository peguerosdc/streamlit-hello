"""Factory de repositorio (singleton lazy)."""

from __future__ import annotations

from typing import Optional

from engine.config import load_settings
from engine.db.client import create_supabase_client, secrets_extra_from_streamlit
from engine.repositories.protocols import TestRepository
from engine.repositories.supabase_repo import SupabaseTestRepository

_repo: Optional[TestRepository] = None


def get_test_repository(*, force_new: bool = False) -> TestRepository:
    """Devuelve el repo Supabase configurado desde env (+ secrets UI si existen)."""
    global _repo
    if _repo is not None and not force_new:
        return _repo
    settings = load_settings(extra=secrets_extra_from_streamlit())
    client = create_supabase_client(settings)
    _repo = SupabaseTestRepository(client)
    return _repo


def reset_test_repository() -> None:
    global _repo
    _repo = None
