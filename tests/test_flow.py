"""Tests de flujo del motor (sin Streamlit ni red)."""

from __future__ import annotations

import pytest

from engine.domain.answers import format_answer_row, normalize_answers
from engine.domain.navigation import (
    build_subtests_status_from_rows,
    order_subtests,
    resolve_appropriate_section,
)
from engine.domain.welcome import build_test_instance, recovery_code
from engine.repositories.memory import InMemoryTestRepository
from engine.services.test_flow import TestFlowService
from engine.session import DictSessionStore


PAID = [
    "criterios_diagnosticos",
    "factores_agudizantes_y_atenuantes",
    "comorbilidad_tp",
]


@pytest.fixture
def repo():
    return InMemoryTestRepository()


@pytest.fixture
def service(repo):
    return TestFlowService(repo, DictSessionStore(), paid_subtests=PAID)


def test_recovery_code_is_prefix():
    tid = "8b355f01-e992-4f0b-b38a-08faa4f8e9e1"
    assert recovery_code(tid) == "8b355f"
    assert recovery_code(tid, 8) == "8b355f01"


def test_format_answer_row_applies_value_fn():
    row = format_answer_row(
        test_instance_id="t1",
        subtest="criterios_diagnosticos",
        question_id="q1",
        input_id="i1",
        response_text="A menudo",
        response_value_function=lambda t: {"A menudo": 3}.get(t),
    )
    assert row["response_value"] == 3
    assert row["app_input_key"] == "q1_i1"
    assert row["test_instance_id"] == "t1"


def test_normalize_answers_nested():
    rows = [
        {"question_id": "q1", "input_id": "a", "response_text": "x"},
        {"question_id": "q1", "input_id": "b", "response_text": "y"},
        {"question_id": "q2", "input_id": "a", "response_text": "z"},
    ]
    nested = normalize_answers(rows)
    assert nested["q1"]["a"]["response_text"] == "x"
    assert nested["q1"]["b"]["response_text"] == "y"
    assert nested["q2"]["a"]["response_text"] == "z"


def test_resolve_section_prefers_in_progress():
    status = {
        "criterios_diagnosticos": "complete",
        "factores_agudizantes_y_atenuantes": "in_progress",
        "comorbilidad_tp": "new",
    }
    section, subtest = resolve_appropriate_section(PAID, status)
    assert section == "factores_agudizantes_y_atenuantes"
    assert subtest == "factores_agudizantes_y_atenuantes"


def test_resolve_section_all_complete():
    status = {s: "complete" for s in PAID}
    section, subtest = resolve_appropriate_section(PAID, status)
    assert section == "resultados_globales"
    assert subtest is None


def test_order_subtests_in_progress_first():
    status = {
        "criterios_diagnosticos": "new",
        "factores_agudizantes_y_atenuantes": "in_progress",
        "comorbilidad_tp": "new",
    }
    assert order_subtests(PAID, status) == [
        "factores_agudizantes_y_atenuantes",
        "criterios_diagnosticos",
        "comorbilidad_tp",
    ]


def test_status_from_completion_rows():
    rows = [
        {
            "subtest": "criterios_diagnosticos",
            "is_subtest_complete": True,
            "questions_completed": 10,
            "questions_total": 10,
        },
        {
            "subtest": "comorbilidad_tp",
            "is_subtest_complete": False,
            "questions_completed": 2,
            "questions_total": 8,
        },
    ]
    status = build_subtests_status_from_rows(rows, PAID)
    assert status["criterios_diagnosticos"] == "complete"
    assert status["comorbilidad_tp"] == "in_progress"
    assert status["factores_agudizantes_y_atenuantes"] == "new"


def test_flow_start_new_test(service, repo):
    result = service.start_new_test(
        email="pacient@example.com",
        name="Ana",
        form_payload={
            "name": "Ana",
            "email": "pacient@example.com",
            "birthdate": "1990-01-15",
            "paid_package": "Premium",
        },
    )
    assert result.ok
    assert result.recovery_code
    assert len(result.recovery_code) == 6
    assert result.section == "criterios_diagnosticos"
    assert service.store["test_id"] != "anonimo"
    assert service.store["test_id"] in repo.test_instances
    assert service.store["subtests_status"]["criterios_diagnosticos"] == "new"


def test_flow_existing_user_requires_choice(service):
    first = service.start_new_test(
        email="dup@example.com",
        name="Dup",
        form_payload={
            "name": "Dup",
            "email": "dup@example.com",
            "birthdate": "1991-02-02",
            "paid_package": "Premium",
        },
    )
    assert first.ok

    second = service.start_new_test(
        email="dup@example.com",
        name="Dup",
        form_payload={
            "name": "Dup",
            "email": "dup@example.com",
            "birthdate": "1991-02-02",
            "paid_package": "Premium",
        },
    )
    assert not second.ok
    assert second.message == "existing_user_needs_choice"


def test_flow_existing_user_can_start_another_with_user_id(service):
    first = service.start_new_test(
        email="multi@example.com",
        name="Multi",
        form_payload={
            "name": "Multi",
            "email": "multi@example.com",
            "birthdate": "1988-03-03",
            "paid_package": "Premium",
        },
    )
    user_id = first.data["user_id"]
    second = service.start_new_test(
        email="multi@example.com",
        name="Multi",
        form_payload={
            "name": "Multi",
            "email": "multi@example.com",
            "birthdate": "1988-03-03",
            "paid_package": "Premium",
        },
        user_id=user_id,
    )
    assert second.ok
    assert second.data["test_id"] != first.data["test_id"]


def test_flow_resume_by_code_and_navigate(service, repo):
    started = service.start_new_test(
        email="resume@example.com",
        name="Res",
        form_payload={
            "name": "Res",
            "email": "resume@example.com",
            "birthdate": "1992-04-04",
            "paid_package": "Premium",
        },
    )
    test_id = started.data["test_id"]
    code = started.recovery_code

    repo.seed_completion(
        {
            "test_instance_id": test_id,
            "subtest": "criterios_diagnosticos",
            "is_subtest_complete": True,
            "questions_completed": 5,
            "questions_total": 5,
            "incomplete_questions": [],
        }
    )
    repo.seed_completion(
        {
            "test_instance_id": test_id,
            "subtest": "factores_agudizantes_y_atenuantes",
            "is_subtest_complete": False,
            "questions_completed": 1,
            "questions_total": 4,
            "incomplete_questions": ["q2"],
        }
    )

    # nueva sesión vacía simulando otro dispositivo
    other = TestFlowService(repo, DictSessionStore(), paid_subtests=PAID)
    resumed = other.resume_by_code(code)
    assert resumed.ok
    assert resumed.section == "factores_agudizantes_y_atenuantes"
    assert other.store["test_id"] == test_id
    assert other.store["subtests_status"]["criterios_diagnosticos"] == "complete"


def test_flow_resume_unknown_code(service):
    result = service.resume_by_code("zzzzzz")
    assert not result.ok
    assert result.message == "session_not_found"


def test_flow_save_answer_local_and_persist(service):
    started = service.start_new_test(
        email="ans@example.com",
        name="Ans",
        form_payload={
            "name": "Ans",
            "email": "ans@example.com",
            "birthdate": "1993-05-05",
            "paid_package": "Premium",
        },
    )
    assert started.ok

    updated, result = service.save_answer(
        subtest="criterios_diagnosticos",
        question_id="q_attn_1",
        input_id="likert",
        response_text="Frecuentemente",
        answer_dict={},
        response_value_function=lambda t: 2,
    )
    assert result.ok
    assert updated["likert"]["response_value"] == 2
    assert "q_attn_1" in service.store["answers"]
    assert len(service.repo.answers) == 1


def test_build_test_instance_merges_defaults():
    info = build_test_instance(
        "user-1",
        {"name": "X", "email": "x@y.z", "birthdate": "2000-01-01", "paid_package": "Premium"},
        test_id="fixed-id",
        seed=42,
        start_timestamp="2026-01-01",
    )
    assert info["id"] == "fixed-id"
    assert info["seed"] == 42
    assert info["sex"] is None
    assert info["paid_package"] == "Premium"
