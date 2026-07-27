"""Repositorio Supabase alineado al schema vivo."""

from __future__ import annotations

from typing import Any, Optional
from uuid import uuid4

from supabase import Client

from engine.schema import (
    ANSWER_COLUMNS,
    ANSWERS_CONFLICT_TARGET,
    RPC_FIND_ANSWERS_BY_PREFIX,
    RPC_FIND_TEST_BY_PREFIX,
    TABLE_ANSWERS,
    TABLE_QUESTIONS,
    TABLE_TEST_INSTANCES,
    TABLE_USERS,
    TEST_INSTANCE_COLUMNS,
    USER_COLUMNS,
    VIEW_QUESTIONS_WITH_INPUTS,
    VIEW_SUBTEST_COMPLETION,
)


def _pick(data: dict, allowed: frozenset) -> dict:
    return {k: v for k, v in data.items() if k in allowed}


class SupabaseTestRepository:
    def __init__(self, client: Client):
        self.client = client

    def find_user_and_past_tests_by_email(
        self, email: str
    ) -> tuple[Optional[str], Optional[list]]:
        email = (email or "").strip()
        if not email:
            return None, None

        user_id: Optional[str] = None
        users = (
            self.client.table(TABLE_USERS)
            .select("id")
            .eq("email", email)
            .limit(1)
            .execute()
        )
        if users.data:
            user_id = users.data[0]["id"]

        tests = (
            self.client.table(TABLE_TEST_INSTANCES)
            .select("id, user_id, start_timestamp")
            .eq("email", email)
            .execute()
        )
        if not user_id and tests.data:
            user_id = tests.data[0]["user_id"]
        if not user_id:
            return None, None

        past = [
            {"test_id": row["id"], "start_timestamp": row.get("start_timestamp")}
            for row in (tests.data or [])
        ]
        return user_id, past

    def create_user(self, user_data: dict) -> Optional[str]:
        payload = _pick(user_data, USER_COLUMNS)
        if "id" not in payload:
            payload["id"] = str(uuid4())
        if "role" not in payload:
            payload["role"] = "patient"

        try:
            response = self.client.table(TABLE_USERS).insert(payload).execute()
            if response.data:
                return response.data[0]["id"]
            return payload["id"]
        except Exception as e:
            msg = str(e).lower()
            if "role" in msg or "23514" in msg:
                payload_no_role = {k: v for k, v in payload.items() if k != "role"}
                try:
                    response = (
                        self.client.table(TABLE_USERS).insert(payload_no_role).execute()
                    )
                    if response.data:
                        return response.data[0]["id"]
                except Exception:
                    pass
                payload["role"] = "client"
                response = self.client.table(TABLE_USERS).insert(payload).execute()
                if response.data:
                    return response.data[0]["id"]
            raise

    def insert_test_instance(self, test_data: dict) -> None:
        payload = _pick(test_data, TEST_INSTANCE_COLUMNS)
        if "birthdate" in payload and payload["birthdate"] is not None:
            payload["birthdate"] = str(payload["birthdate"])[:10]
        if "start_timestamp" in payload and payload["start_timestamp"] is not None:
            payload["start_timestamp"] = str(payload["start_timestamp"])
        self.client.table(TABLE_TEST_INSTANCES).insert(payload).execute()

    def get_test_instance(self, test_instance_id: str) -> Optional[dict]:
        response = (
            self.client.table(TABLE_TEST_INSTANCES)
            .select("*")
            .eq("id", test_instance_id)
            .limit(1)
            .execute()
        )
        if response.data:
            return dict(response.data[0])
        return None

    def update_test_instance(self, test_instance_id: str, updates: dict) -> None:
        payload = _pick(updates, TEST_INSTANCE_COLUMNS)
        if not payload:
            return
        if "birthdate" in payload and payload["birthdate"] is not None:
            payload["birthdate"] = str(payload["birthdate"])[:10]
        (
            self.client.table(TABLE_TEST_INSTANCES)
            .update(payload)
            .eq("id", test_instance_id)
            .execute()
        )

    def find_test_instance_by_prefix(self, prefix: str) -> Optional[dict]:
        response = self.client.rpc(
            RPC_FIND_TEST_BY_PREFIX, {"prefix": prefix}
        ).execute()
        if response.data:
            return dict(response.data[0])
        return None

    def find_answers_by_prefix(self, prefix: str) -> list:
        try:
            response = self.client.rpc(
                RPC_FIND_ANSWERS_BY_PREFIX, {"prefix": prefix}
            ).execute()
            return [dict(row) for row in (response.data or [])]
        except Exception as e:
            msg = str(e).lower()
            if "timeout" in msg or "57014" in msg:
                record = self.find_test_instance_by_prefix(prefix)
                if record and record.get("id"):
                    return self.find_answers_by_test_id(record["id"])
                return []
            raise

    def find_answers_by_test_id(self, test_instance_id: str) -> list:
        response = (
            self.client.table(TABLE_ANSWERS)
            .select("*")
            .eq("test_instance_id", test_instance_id)
            .execute()
        )
        return [dict(row) for row in (response.data or [])]

    def upsert_answer(self, formatted_answer: dict) -> Any:
        payload = _pick(formatted_answer, ANSWER_COLUMNS)
        return (
            self.client.table(TABLE_ANSWERS)
            .upsert(payload, on_conflict=ANSWERS_CONFLICT_TARGET)
            .execute()
        )

    def list_subtest_completion(self, test_instance_id: str) -> list:
        response = (
            self.client.table(VIEW_SUBTEST_COMPLETION)
            .select("*")
            .eq("test_instance_id", test_instance_id)
            .execute()
        )
        return [dict(row) for row in (response.data or [])]

    def list_question_ids_for_subtest(self, subtest: str) -> list:
        response = (
            self.client.table(TABLE_QUESTIONS)
            .select("id")
            .eq("subtest", subtest)
            .execute()
        )
        if not response.data:
            return []
        return [row["id"] for row in response.data]

    def list_input_structures_for_questions(self, question_ids: list) -> list:
        if not question_ids:
            return []
        response = (
            self.client.table(VIEW_QUESTIONS_WITH_INPUTS)
            .select("*")
            .in_("question_id", question_ids)
            .execute()
        )
        return [dict(row) for row in (response.data or [])]
