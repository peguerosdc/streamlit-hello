"""Servicio de flujo del test: bienvenida → respuestas → navegación."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Optional

from engine.constants import DEFAULT_PAID_SUBTESTS
from engine.domain.answers import (
    apply_answer_to_local,
    format_answer_row,
    normalize_answers,
)
from engine.domain.navigation import (
    build_subtests_status_from_rows,
    order_subtests,
    resolve_appropriate_section,
)
from engine.domain.welcome import (
    build_test_instance,
    build_user_row,
    progress_reset_patch,
    recovery_code,
)
from engine.repositories.protocols import TestRepository
from engine.session import DictSessionStore, SessionStore


@dataclass
class FlowResult:
    ok: bool
    message: str = ""
    recovery_code: Optional[str] = None
    section: Optional[str] = None
    data: Optional[dict] = None


class TestFlowService:
    """Orquesta el flujo de negocio sin tocar Streamlit/NiceGUI."""

    __test__ = False  # no es un test de pytest

    def __init__(
        self,
        repo: TestRepository,
        store: Optional[SessionStore] = None,
        *,
        paid_subtests: Optional[list[str]] = None,
    ):
        self.repo = repo
        self.store: SessionStore = store or DictSessionStore()
        self.paid_subtests = list(paid_subtests or DEFAULT_PAID_SUBTESTS)
        self._ensure_base_state()

    def _ensure_base_state(self) -> None:
        if "paid_subtests" not in self.store:
            self.store["paid_subtests"] = list(self.paid_subtests)
        if "test_id" not in self.store:
            self.store["test_id"] = "anonimo"
        if "test_info" not in self.store:
            self.store["test_info"] = {}
        if "answers" not in self.store:
            self.store["answers"] = {}
        if "section" not in self.store:
            self.store["section"] = "bienvenida"
        if "subtests_status" not in self.store:
            self.store["subtests_status"] = {s: "new" for s in self.paid_subtests}

    def lookup_existing_user(self, email: str) -> FlowResult:
        user_id, past_tests = self.repo.find_user_and_past_tests_by_email(email)
        if not user_id:
            return FlowResult(ok=False, message="user_not_found")
        return FlowResult(
            ok=True,
            message="existing_user",
            data={"user_id": user_id, "past_tests": past_tests or []},
        )

    def start_new_test(
        self,
        *,
        email: str,
        name: str,
        form_payload: dict[str, Any],
        user_id: Optional[str] = None,
        is_data_fake: bool = False,
    ) -> FlowResult:
        """Crea usuario si hace falta + test_instance y deja la sesión lista."""
        if not name or not email or not form_payload.get("birthdate"):
            return FlowResult(ok=False, message="missing_required_fields")

        if user_id is None:
            existing_id, _ = self.repo.find_user_and_past_tests_by_email(email)
            if existing_id:
                return FlowResult(
                    ok=False,
                    message="existing_user_needs_choice",
                    data={"user_id": existing_id},
                )
            user_row = build_user_row(email, name, is_data_fake=is_data_fake)
            user_id = self.repo.create_user(user_row)
            if not user_id:
                return FlowResult(ok=False, message="user_create_failed")

        test_info = build_test_instance(user_id, form_payload)
        self.repo.insert_test_instance(test_info)

        patch = progress_reset_patch(self.paid_subtests)
        for key, value in patch.items():
            if key == "subtests_order":
                self.store.pop("subtests_order", None)
            else:
                self.store[key] = value
        # limpiar estructuras por subtest
        for subtest in self.paid_subtests:
            self.store.pop(subtest, None)

        self.store["user_id"] = user_id
        self.store["test_id"] = test_info["id"]
        self.store["test_info"] = test_info
        self.store["answers"] = {}
        self.store["subtests_status"] = {s: "new" for s in self.paid_subtests}
        self.store["subtests_order"] = order_subtests(
            self.paid_subtests, self.store["subtests_status"]
        )

        section, subtest = resolve_appropriate_section(
            self.paid_subtests, self.store["subtests_status"]
        )
        self.store["section"] = section
        if subtest:
            self.store["subtest"] = subtest

        code = recovery_code(test_info["id"])
        return FlowResult(
            ok=True,
            message="test_started",
            recovery_code=code,
            section=section,
            data={"test_id": test_info["id"], "user_id": user_id},
        )

    def resume_by_code(self, code_input: str) -> FlowResult:
        if not code_input or not code_input.strip():
            return FlowResult(ok=False, message="empty_code")

        record = self.repo.find_test_instance_by_prefix(code_input.strip())
        if not record:
            return FlowResult(ok=False, message="session_not_found")

        answers_rows = self.repo.find_answers_by_prefix(code_input.strip())
        if not answers_rows and record.get("id"):
            answers_rows = self.repo.find_answers_by_test_id(record["id"])

        completion_rows = self.repo.list_subtest_completion(record["id"])
        status = build_subtests_status_from_rows(completion_rows, self.paid_subtests)

        self.store["test_id"] = record["id"]
        self.store["test_info"] = record
        self.store["answers"] = normalize_answers(answers_rows)
        self.store["subtests_status"] = status
        self.store["subtests_order"] = order_subtests(self.paid_subtests, status)
        self.store["paid_subtests"] = list(self.paid_subtests)

        section, subtest = resolve_appropriate_section(self.paid_subtests, status)
        self.store["section"] = section
        if subtest:
            self.store["subtest"] = subtest

        return FlowResult(
            ok=True,
            message="session_loaded",
            recovery_code=recovery_code(record["id"]),
            section=section,
            data={"test_id": record["id"]},
        )

    def save_answer(
        self,
        *,
        subtest: str,
        question_id: str,
        input_id: str,
        response_text: Any,
        answer_dict: Optional[dict] = None,
        response_value_function: Optional[Callable[[Any], Any]] = None,
        persist: bool = True,
    ) -> tuple[dict, FlowResult]:
        """Guarda local-first; opcionalmente upsert a DB."""
        test_id = self.store.get("test_id")
        if not test_id or test_id == "anonimo":
            return answer_dict or {}, FlowResult(ok=False, message="no_active_test")

        formatted = format_answer_row(
            test_instance_id=test_id,
            subtest=subtest,
            question_id=question_id,
            input_id=input_id,
            response_text=response_text,
            response_value_function=response_value_function,
        )

        local_answers = self.store.get("answers") or {}
        apply_answer_to_local(local_answers, question_id, input_id, formatted)
        self.store["answers"] = local_answers

        updated_dict = dict(answer_dict or {})
        if response_text is not None:
            updated_dict[input_id] = formatted

        if persist and response_text is not None:
            try:
                self.repo.upsert_answer(formatted)
            except Exception as e:
                return updated_dict, FlowResult(
                    ok=False,
                    message="persist_failed",
                    data={"error": str(e), "saved_locally": True},
                )

        return updated_dict, FlowResult(ok=True, message="answer_saved")

    def go_to_appropriate_section(self) -> FlowResult:
        status = self.store.get("subtests_status") or {}
        section, subtest = resolve_appropriate_section(self.paid_subtests, status)
        self.store["section"] = section
        if subtest:
            self.store["subtest"] = subtest
        return FlowResult(ok=True, section=section, message="navigated")
