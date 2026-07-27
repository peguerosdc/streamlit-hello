"""Nombres de tablas/columnas alineados al schema vivo de Supabase."""

from __future__ import annotations

# --- Tablas base ---
TABLE_USERS = "users"
TABLE_TEST_INSTANCES = "test_instances"
TABLE_ANSWERS = "answers"
TABLE_QUESTIONS = "questions"
TABLE_INPUT_STRUCTURES = "input_structures"
TABLE_LLM_ANALYSIS = "llm_analysis"
TABLE_SUBTEST_PERCENTILES = "subtest_percentiles"
TABLE_INTELIGENCE_SCORES = "inteligence_scores"  # typo histórico en BD

# --- Views ---
VIEW_QUESTIONS_WITH_INPUTS = "questions_with_inputs"
VIEW_SUBTEST_COMPLETION = "subtest_completion"
VIEW_QUESTION_COMPLETION = "question_completion"
VIEW_DEMOGRAPHICS_DIMENSIONS = "demographics_and_dimensions_scores"
VIEW_SCORES_BY_DIMENSION = "scores_by_dimension"

# --- RPCs ---
RPC_FIND_TEST_BY_PREFIX = "find_test_instance_by_prefix"
RPC_FIND_ANSWERS_BY_PREFIX = "find_answers_by_test_instance_id_prefix"

# Columnas permitidas al insertar (PostgREST rechaza keys desconocidas)
USER_COLUMNS = frozenset(
    {"id", "email", "name", "role", "is_data_fake", "created_at", "updated_at"}
)

TEST_INSTANCE_COLUMNS = frozenset(
    {
        "id",
        "user_id",
        "seed",
        "start_timestamp",
        "paid_package",
        "email",
        "birthdate",
        "sex",
        "gender_identity",
        "education_level",
        "occupation",
        "country",
        "city",
        "state",
        "neurodivergent_label",
        "diagnostic_history",
        "created_at",
        "updated_at",
        "name",
        "zipcode",
        "referral_code",
        "is_data_fake",
    }
)

ANSWER_COLUMNS = frozenset(
    {
        "test_instance_id",
        "question_id",
        "input_id",
        "response_text",
        "response_value",
        "structure_version",
        "created_at",
        "updated_at",
        "app_input_key",
        "app_source",
        "subtest",
    }
)

ANSWERS_CONFLICT_TARGET = "test_instance_id,question_id,input_id"
