"""Repositorio en memoria para tests de flujo."""

from __future__ import annotations

from typing import Any, Optional
from uuid import uuid4


class InMemoryTestRepository:
    def __init__(self):
        self.users: dict[str, dict] = {}  # id -> row
        self.users_by_email: dict[str, str] = {}
        self.test_instances: dict[str, dict] = {}
        self.answers: list[dict] = []
        self.subtest_completion: list[dict] = []
        self.questions_by_subtest: dict[str, list[str]] = {}
        self.input_structures: list[dict] = []

    def find_user_and_past_tests_by_email(
        self, email: str
    ) -> tuple[Optional[str], list[dict]]:
        user_id = self.users_by_email.get(email.strip().lower())
        if not user_id:
            return None, None
        past = [
            {"test_id": t["id"], "start_timestamp": t.get("start_timestamp")}
            for t in self.test_instances.values()
            if t.get("email") == email
        ]
        return user_id, past

    def create_user(self, user_data: dict) -> Optional[str]:
        uid = user_data.get("id") or str(uuid4())
        row = {**user_data, "id": uid}
        self.users[uid] = row
        self.users_by_email[row["email"].strip().lower()] = uid
        return uid

    def insert_test_instance(self, test_data: dict) -> None:
        self.test_instances[test_data["id"]] = dict(test_data)

    def get_test_instance(self, test_instance_id: str) -> Optional[dict]:
        row = self.test_instances.get(test_instance_id)
        return dict(row) if row else None

    def update_test_instance(self, test_instance_id: str, updates: dict) -> None:
        if test_instance_id in self.test_instances:
            self.test_instances[test_instance_id].update(updates)

    def find_test_instance_by_prefix(self, prefix: str) -> Optional[dict]:
        prefix_l = prefix.lower()
        for tid, row in self.test_instances.items():
            if tid.lower().startswith(prefix_l):
                return dict(row)
        return None

    def find_answers_by_prefix(self, prefix: str) -> list[dict]:
        prefix_l = prefix.lower()
        return [
            dict(a)
            for a in self.answers
            if str(a.get("test_instance_id", "")).lower().startswith(prefix_l)
        ]

    def find_answers_by_test_id(self, test_instance_id: str) -> list[dict]:
        return [
            dict(a)
            for a in self.answers
            if a.get("test_instance_id") == test_instance_id
        ]

    def upsert_answer(self, formatted_answer: dict) -> Any:
        key = (
            formatted_answer["test_instance_id"],
            formatted_answer["question_id"],
            formatted_answer["input_id"],
        )
        for i, existing in enumerate(self.answers):
            ek = (
                existing["test_instance_id"],
                existing["question_id"],
                existing["input_id"],
            )
            if ek == key:
                self.answers[i] = dict(formatted_answer)
                return self.answers[i]
        self.answers.append(dict(formatted_answer))
        return formatted_answer

    def list_subtest_completion(self, test_instance_id: str) -> list[dict]:
        return [
            dict(r)
            for r in self.subtest_completion
            if r.get("test_instance_id") == test_instance_id
        ]

    def list_question_ids_for_subtest(self, subtest: str) -> list[str]:
        return list(self.questions_by_subtest.get(subtest, []))

    def list_input_structures_for_questions(self, question_ids: list[str]) -> list[dict]:
        return [
            dict(row)
            for row in getattr(self, "input_structures", [])
            if row.get("question_id") in question_ids
        ]

    # --- helpers de fixture ---
    def seed_questions(self, subtest: str, ids: list[str]) -> None:
        self.questions_by_subtest[subtest] = list(ids)

    def seed_completion(self, row: dict) -> None:
        self.subtest_completion.append(dict(row))

    def seed_input_structures(self, rows: list[dict]) -> None:
        self.input_structures = [dict(r) for r in rows]
