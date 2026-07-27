"""Tests unitarios del repo Supabase (cliente mockeado)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

from engine.repositories.supabase_repo import SupabaseTestRepository


def _resp(data):
    return SimpleNamespace(data=data)


def test_find_user_prefers_users_table():
    client = MagicMock()
    client.table.return_value.select.return_value.eq.return_value.limit.return_value.execute.return_value = _resp(
        [{"id": "user-1"}]
    )
    # second chain for test_instances
    tests_chain = MagicMock()
    tests_chain.select.return_value.eq.return_value.execute.return_value = _resp(
        [
            {"id": "t1", "user_id": "user-1", "start_timestamp": "2026-01-01"},
            {"id": "t2", "user_id": "user-1", "start_timestamp": "2026-02-01"},
        ]
    )

    def table(name):
        if name == "users":
            return client.table.return_value
        return tests_chain

    client.table.side_effect = table
    # rebuild users chain properly
    users_chain = MagicMock()
    users_chain.select.return_value.eq.return_value.limit.return_value.execute.return_value = _resp(
        [{"id": "user-1"}]
    )

    def table2(name):
        if name == "users":
            return users_chain
        return tests_chain

    client.table.side_effect = table2
    repo = SupabaseTestRepository(client)
    user_id, past = repo.find_user_and_past_tests_by_email("a@b.com")
    assert user_id == "user-1"
    assert len(past) == 2


def test_insert_test_instance_filters_unknown_columns():
    client = MagicMock()
    chain = MagicMock()
    chain.insert.return_value.execute.return_value = _resp([{"id": "tid"}])
    client.table.return_value = chain
    repo = SupabaseTestRepository(client)
    repo.insert_test_instance(
        {
            "id": "tid",
            "user_id": "u1",
            "email": "a@b.com",
            "birthdate": "1990-01-15T00:00:00",
            "extra_should_drop": "nope",
        }
    )
    payload = chain.insert.call_args[0][0]
    assert "extra_should_drop" not in payload
    assert payload["birthdate"] == "1990-01-15"


def test_upsert_answer_uses_conflict_target():
    client = MagicMock()
    chain = MagicMock()
    chain.upsert.return_value.execute.return_value = _resp([])
    client.table.return_value = chain
    repo = SupabaseTestRepository(client)
    repo.upsert_answer(
        {
            "test_instance_id": "t",
            "question_id": "q",
            "input_id": "i",
            "response_text": "x",
            "subtest": "criterios_diagnosticos",
            "garbage": 1,
        }
    )
    kwargs = chain.upsert.call_args
    assert "garbage" not in kwargs[0][0]
    assert kwargs[1]["on_conflict"] == "test_instance_id,question_id,input_id"


def test_find_answers_by_prefix_falls_back_on_timeout():
    client = MagicMock()
    repo = SupabaseTestRepository(client)

    def rpc(name, params):
        m = MagicMock()
        if name == "find_answers_by_test_instance_id_prefix":
            m.execute.side_effect = Exception("timeout 57014")
        else:
            m.execute.return_value = _resp([{"id": "full-uuid-1234"}])
        return m

    client.rpc.side_effect = rpc
    answers_chain = MagicMock()
    answers_chain.select.return_value.eq.return_value.execute.return_value = _resp(
        [{"question_id": "q1", "input_id": "i1", "test_instance_id": "full-uuid-1234"}]
    )
    client.table.return_value = answers_chain

    rows = repo.find_answers_by_prefix("full")
    assert len(rows) == 1
    assert rows[0]["question_id"] == "q1"
