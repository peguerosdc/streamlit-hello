"""Constantes de dominio compartidas (sin UI)."""

DEFAULT_PAID_SUBTESTS = [
    "criterios_diagnosticos",
    "factores_agudizantes_y_atenuantes",
    "comorbilidad_tp",
]

SECTIONS = [
    "bienvenida",
    "criterios_diagnosticos",
    "resultados_de_criterios_diagnosticos",
    "factores_agudizantes_y_atenuantes",
    "resultados_de_factores_agudizantes_y_atenuantes",
    "funciones_ejecutivas",
    "resultados_de_funciones_ejecutivas",
    "diagnostico_diferencial",
    "resultados_de_diagnostico_diferencial",
    "comorbilidad_tp",
    "resultados_de_comorbilidad_tp",
    "resultados_globales",
    "acciones_sugeridas",
]

ALLOWED_PACKAGES = {"Premium", "Estándar", "Básico"}

TEST_INFO_DEFAULT_FIELDS = {
    "sex": None,
    "gender_identity": None,
    "education_level": None,
    "occupation": None,
    "country": None,
    "city": None,
    "zipcode": None,
    "neurodivergent_label": None,
    "diagnostic_history": None,
    "referral_code": None,
}

RECOVERY_CODE_LENGTH = 6
APP_SOURCE = "streamlit_with_supabase"  # conservar valor histórico en BD
