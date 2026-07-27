"""Smoke de integración read-only contra Supabase real.

Se salta si no hay credenciales o red.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True)

pytestmark = pytest.mark.integration


def _can_connect() -> bool:
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_KEY"))


@pytest.fixture(scope="module")
def repo():
    if not _can_connect():
        pytest.skip("Sin SUPABASE_URL/KEY")
    from engine.repositories.factory import get_test_repository, reset_test_repository

    reset_test_repository()
    try:
        return get_test_repository(force_new=True)
    except Exception as e:
        pytest.skip(f"No se pudo crear repo: {e}")


def test_list_questions_for_active_subtest(repo):
    ids = repo.list_question_ids_for_subtest("criterios_diagnosticos")
    assert isinstance(ids, list)
    assert len(ids) > 0


def test_input_structures_for_sample_questions(repo):
    ids = repo.list_question_ids_for_subtest("criterios_diagnosticos")[:3]
    rows = repo.list_input_structures_for_questions(ids)
    assert isinstance(rows, list)
    assert len(rows) > 0
    assert "question_id" in rows[0]
    assert "input_id" in rows[0]


def test_find_existing_test_by_prefix(repo):
    # Tomar un id real vía listado mínimo de completion/questions no disponible;
    # usamos RPC con prefijo imposible + uno real si hay test_instances vía answers.
    missing = repo.find_test_instance_by_prefix("zzzzzzzz")
    assert missing is None

    # Si hay al menos un test, el prefijo de 6 chars debe resolver
    from supabase import create_client

    client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    sample = (
        client.table("test_instances").select("id").limit(1).execute()
    )
    if not sample.data:
        pytest.skip("Sin test_instances en BD")
    tid = sample.data[0]["id"]
    found = repo.find_test_instance_by_prefix(tid[:6])
    assert found is not None
    assert found["id"] == tid


def test_subtest_completion_shape(repo):
    from supabase import create_client

    client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    sample = client.table("test_instances").select("id").limit(1).execute()
    if not sample.data:
        pytest.skip("Sin test_instances")
    rows = repo.list_subtest_completion(sample.data[0]["id"])
    assert isinstance(rows, list)
    if rows:
        assert "subtest" in rows[0]
        assert "is_subtest_complete" in rows[0]
