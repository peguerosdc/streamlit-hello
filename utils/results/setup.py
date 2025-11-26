import streamlit as st
import pandas as pd
from dataclasses import dataclass
from typing import Dict, Any
from utils.results.fetch_data import fetch_scores, fetch_population_scores, demographics_columns
from utils.results.filters import show_boolean_filters_based_on_demographics_columns, show_advanced_filters, filter_population_data_by_demographics_for_subtest
from utils.dependencies import get_supabase
from utils.results.post_test_results import (
    normalize_string,
    calculate_percentil,
    calculate_dims_percentiles_for_subtest,
    calculate_subdims_percentiles_for_subtest,
)
@dataclass
class ResultsData:
    """Contiene todos los datos procesados para una página de resultados."""
    patient_dimensions_scores: Dict[str, float]
    patient_subdimensions_scores: Dict[str, float]
    patient_dimensions_scores_by_spheres: Dict[str, Dict[str, float]]
    patient_subdimensions_scores_by_spheres: Dict[str, Dict[str, float]]
    patient_demographics: Dict[str, Any]
    filtered_dims_df: pd.DataFrame
    filtered_subdims_df: pd.DataFrame
    dict_percentiles_dimensions: Dict[str, float]
    dict_percentiles_subdimensions: Dict[str, float]
    dimensions_percentiles_by_demographics_group: Dict[str, Dict[str, float]]
    subdimension_percentiles_by_demographics_group: Dict[str, Dict[str, float]]



def dict_to_dataframe(nested_dict: Dict[str, Dict[str, float]]) -> pd.DataFrame:
    """Convierte un diccionario anidado en un DataFrame plano que muestra todas las entradas."""
    rows = []
    for outer_key, inner_dict in nested_dict.items():
        for inner_key, value in inner_dict.items():
            rows.append({
                "dimension/subdimension": outer_key,
                "clave": inner_key,
                "valor": value
            })
    return pd.DataFrame(rows)

def setup_results_data(subtest: str, id: str, limit: int = 10000) -> ResultsData:
    """
    Setup completo de datos para páginas de resultados.
    Incluye widgets de Streamlit, filtros, cálculos de percentiles, etc.
    """
    # 1. Cargar datos del paciente
    patient_dimensions_scores, patient_subdimensions_scores, patient_dimensions_scores_by_spheres, patient_subdimensions_scores_by_spheres, patient_demographics = fetch_scores(subtest, id)
    patient_demographics = {k:normalize_string(v) for k, v in patient_demographics.items() if v is not None} #TODO desde el principio normalizar esta data (desde la entrada a la BD)

    
    # 2. Cargar datos poblacionales
    population_dims_df, population_subdims_df, population_dims_df_by_spheres, population_subdims_df_by_spheres = fetch_population_scores(subtest, limit=limit)
   
    
    # 3. Validación
    if population_dims_df.empty:
        st.error("⚠️ No se pudieron cargar los datos poblacionales de dimensiones.")
        st.stop()
    if population_subdims_df.empty:
        st.error("⚠️ No se pudieron cargar los datos poblacionales de subdimensiones.")
        st.stop()
    
    # 4. WIDGETS DE STREAMLIT (se renderizan aquí)
    st.subheader("Filtros")
    advanced_filters = st.checkbox("Mostrar filtros avanzados")
    st.divider()
    
    if advanced_filters:
        demographics_in_filters = show_advanced_filters(population_dims_df)
    else:    
        demographics_in_filters = show_boolean_filters_based_on_demographics_columns(
            demographics_columns, 4, patient_demographics
        )
    
    # 5. Persistencia de filtros
    if "dashboard_state" not in st.session_state[subtest]:
        st.session_state[subtest]["dashboard_state"] = {}
    if "simple_filters_values" not in st.session_state[subtest]["dashboard_state"]:
        st.session_state[subtest]["dashboard_state"]["simple_filters_values"] = {}
    st.session_state[subtest]["dashboard_state"]["simple_filters_values"] = demographics_in_filters
    
    # 6. Filtrar datos poblacionales con los filtros aplicados # TODO: poner en una funcion que lo encapsule segun el subtest
    filtered_dims_df, filtered_subdims_df = filter_population_data_by_demographics_for_subtest(subtest, population_dims_df, population_subdims_df, demographics_in_filters)
    
    
    # 7. Calcular percentiles por demografía reutilizando funciones comunes
    dimensions_percentiles_by_demographics_group = calculate_dims_percentiles_for_subtest(
        subtest,
        population_dims_df,
        demographics_in_filters,
        patient_demographics,
        patient_dimensions_scores,
    )
    subdimension_percentiles_by_demographics_group = calculate_subdims_percentiles_for_subtest(
        subtest,
        population_subdims_df,
        demographics_in_filters,
        patient_demographics,
        patient_subdimensions_scores,
    )

    # 8. Calcular percentiles generales #TODO hacer con funcion general
    dict_percentiles_subdimensions = {}
    dict_percentiles_dimensions = {}
    
    for k, v in patient_subdimensions_scores.items():
        if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
            filtered_data = population_subdims_df[population_subdims_df["subdimension"] == k]["avg_score"].values
            dict_percentiles_subdimensions[k] = calculate_percentil(filtered_data, v)
        elif "criterios_diagnosticos" in subtest:
            casos = population_subdims_df["caso"].unique()
            for case in casos:
                filtered = population_subdims_df[
                    (population_subdims_df["subdimension"] == k) &
                    (population_subdims_df["caso"] == case)
                ]
                #print(" Paso 8.a de calculo de percentiles generales para subdimensiones")
                #print("filtered: ", filtered)
                #print("patient_subdimension_scores", patient_subdimensions_scores)
                if k not in dict_percentiles_subdimensions:
                    dict_percentiles_subdimensions[k] = {}
                dict_percentiles_subdimensions[k][case] = calculate_percentil(
                    filtered["avg_score"].values, patient_subdimensions_scores[k][case]
                )
        elif "diagnostico_diferencial" in subtest:
            pass
    
    for k, v in patient_dimensions_scores.items():
        if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
            filtered_data = population_dims_df[population_dims_df["dimension"] == k]["avg_score"].values
            dict_percentiles_dimensions[k] = calculate_percentil(filtered_data, v)
        elif "criterios_diagnosticos" in subtest:
            casos = population_dims_df["caso"].unique()
            for case in casos:
                filtered = population_dims_df[
                    (population_dims_df["dimension"] == k) &
                    (population_dims_df["caso"] == case)
                ]
                if k not in dict_percentiles_dimensions:
                    dict_percentiles_dimensions[k] = {}
                dict_percentiles_dimensions[k][case] = calculate_percentil(
                    filtered["avg_score"].values, patient_dimensions_scores[k][case]
                )
        elif "diagnostico_diferencial" in subtest:
            pass
    #9. Guardar en public.percentiles_results los percentiles obtenidos para este subtest #TODO: tambien ponerlos por edad y sexo, esto deberia ponerse al final del test
    supabase = get_supabase()
    supabase.table("subtest_percentiles").insert({
        "test_instance_id": id,
        "subtest": subtest,
        "percentiles_dimensions": dict_percentiles_dimensions,
        "percentiles_subdimensions": dict_percentiles_subdimensions,
        "filter_params": None
    })

    # 10. RETORNAR TODO EN UN OBJETO LIMPIO 
    return ResultsData(
        patient_dimensions_scores=patient_dimensions_scores,
        patient_subdimensions_scores=patient_subdimensions_scores,
        patient_dimensions_scores_by_spheres=patient_dimensions_scores_by_spheres,
        patient_subdimensions_scores_by_spheres=patient_subdimensions_scores_by_spheres,
        patient_demographics=patient_demographics,
        filtered_dims_df=filtered_dims_df,
        filtered_subdims_df=filtered_subdims_df,
        dict_percentiles_dimensions=dict_percentiles_dimensions,
        dict_percentiles_subdimensions=dict_percentiles_subdimensions, 
        dimensions_percentiles_by_demographics_group=dimensions_percentiles_by_demographics_group,
        subdimension_percentiles_by_demographics_group=subdimension_percentiles_by_demographics_group,
    )