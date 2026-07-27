"""Construcción de test instances y códigos de recuperación (puro)."""

from __future__ import annotations

import random
import uuid
from datetime import datetime
from typing import Any, Optional

from engine.constants import RECOVERY_CODE_LENGTH, TEST_INFO_DEFAULT_FIELDS


def recovery_code(test_id: str, length: int = RECOVERY_CODE_LENGTH) -> str:
    return str(test_id)[:length]


def build_test_instance(
    user_id: str,
    form_payload: dict[str, Any],
    *,
    test_id: Optional[str] = None,
    seed: Optional[int] = None,
    start_timestamp: Optional[str] = None,
) -> dict[str, Any]:
    """Arma el dict listo para insertar en `test_instances`."""
    tid = test_id or str(uuid.uuid4())
    return {
        "id": tid,
        "user_id": user_id,
        "seed": seed if seed is not None else random.randint(0, 1_000_000),
        "start_timestamp": start_timestamp or str(datetime.now()),
        **TEST_INFO_DEFAULT_FIELDS,
        **form_payload,
    }


def build_user_row(
    email: str,
    name: str,
    *,
    user_id: Optional[str] = None,
    is_data_fake: bool = False,
    role: str = "patient",
    now: Optional[str] = None,
) -> dict[str, Any]:
    ts = now or datetime.now().isoformat()
    return {
        "id": user_id or str(uuid.uuid4()),
        "email": email,
        "name": name,
        "role": role,
        "is_data_fake": is_data_fake,
        "created_at": ts,
        "updated_at": ts,
    }


def progress_reset_patch(paid_subtests: list[str]) -> dict[str, Any]:
    """Valores de sesión a aplicar al empezar un test nuevo."""
    return {
        "answers": {},
        "subtests_status": {s: "new" for s in paid_subtests},
        "section": "bienvenida",
        "subtest": paid_subtests[0] if paid_subtests else None,
        "subtests_order": None,  # caller puede pop
    }
