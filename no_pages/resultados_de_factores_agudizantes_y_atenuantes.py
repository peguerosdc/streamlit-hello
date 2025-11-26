import streamlit as st
import json
import pandas as pd
import plotly.express as px
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, Any
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
from utils.results.fetch_data import fetch_scores, fetch_population_scores, demographics_columns, fetch_patient_answers
from utils.results.filters import show_boolean_filters_based_on_demographics_columns, show_advanced_filters, filter_by_demographics
from utils.results.graphics import plot_polar_chart
from utils.results.llm_analysis import analyze_results, set_prompt_factores_agudizantes_y_atenuantes
import re
from wordcloud import WordCloud
from utils.results.llm_analysis import show_llm_response
section_name = "resultados_factores_agudizantes_y_atenuantes"

#---------------------------------------------------------- DATACLASS Y FUNCIONES AUXILIARES ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------------------
from utils.results.setup import setup_results_data, calculate_percentil
def resultados_de_factores_agudizantes_y_atenuantes():
    # Initialize page using the proper function
    st.set_page_config(layout="wide")
    initialize_page(section_name)
    st.session_state["subtest"] = "factores_agudizantes_y_atenuantes"
    
    # Access session state inside the function, not at module level
    id = st.session_state.test_id   
    subtest = st.session_state.subtest
    supabase = get_supabase()
    
    st.title(f"📊 Resultados del test: {subtest.replace('_', ' ').title()}")
    
    # UNA SOLA LINEA - obtiene TODO
    data = setup_results_data(subtest, id)
        
    # ---- Pestañas ----
    tab1, tab2, tab3 = st.tabs(["📊 Distribuciones", "🕸️ Telarañas", "❓ Detalle por pregunta"])

    # --- Contenido de la pestaña 1 ---
    with tab1:
        c1, c2 = st.columns(2)  # <-- ¡Aquí pones las gráficas lado a lado!

        with c1:
            dim = "agudizante"
            dims_data = data.filtered_dims_df[data.filtered_dims_df["dimension"] == dim]
            population_data = [float(score) for score in dims_data["avg_score"].values]
            percentil = calculate_percentil(population_data, data.patient_dimensions_scores[dim])
            
            if percentil is not None:
                title = f"Distribución de puntajes para {dim} con percentil: {percentil:.1f}%"
            else:
                title = f"Distribución de puntajes para {dim} (sin datos de población para comparar)"
                
            fig = px.histogram(
            dims_data,
            x="avg_score",
            title=title
            )

            # Línea vertical para usuario con percentil
            fig.add_vline(
                x=data.patient_dimensions_scores[dim],
                line_dash="dash",
                line_color="red",
                annotation_text=f"Percentil: {percentil:.1f}%" if percentil is not None else "Sin datos de población",
                annotation_position="top"
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            dim = "atenuante"
            dims_data = data.filtered_dims_df[data.filtered_dims_df["dimension"] == dim]
            population_data = [float(score) for score in dims_data["avg_score"].values]
            percentil = calculate_percentil(population_data, data.patient_dimensions_scores[dim])
            
            if percentil is not None:
                title = f"Distribución de puntajes para {dim} con percentil: {percentil:.1f}%"
            else:
                title = f"Distribución de puntajes para {dim} (sin datos de población para comparar)"
                
            fig = px.histogram(
            dims_data,
            x="avg_score",
            title=title
        )

            # Línea vertical para usuario
            fig.add_vline(
                x=data.patient_dimensions_scores[dim],
                line_dash="dash",
                line_color="red",
                annotation_text=f"Percentil: {percentil:.1f}%" if percentil is not None else "Sin datos de población",
                annotation_position="top"
            )
            st.plotly_chart(fig, use_container_width=True)

    # --- Contenido de la pestaña 2 ---
    with tab2:    
        c1, c2 = st.columns(2)
        atenuante_detail = data.filtered_subdims_df[(data.filtered_subdims_df["subdimension"].str.contains("atenuante") )]
        agudizante_detail = data.filtered_subdims_df[(data.filtered_subdims_df["subdimension"].str.contains("agudizante") )]
        with c1:
            dim = "agudizante"
            # Crear DataFrame pivotado correctamente
            df_agudizante = agudizante_detail.pivot(index="id", columns="subdimension", values="avg_score")
            # Limpiar nombres de columnas removiendo el prefijo de la dimensión
            df_agudizante.columns = [re.sub(dim + "_", "", col) for col in df_agudizante.columns]
            
            user_vals = {re.sub(dim + "_", "", k):v for k,v in data.patient_subdimensions_scores.items() if k.startswith(dim)}
            user_color = "blue"
            cmap = "Reds"
            plot_polar_chart(df_agudizante, dim, user_vals, user_color, cmap)
                
        with c2:
            dim = "atenuante"
            # Crear DataFrame pivotado correctamente
            df_atenuante = atenuante_detail.pivot(index="id", columns="subdimension", values="avg_score")
            # Limpiar nombres de columnas removiendo el prefijo de la dimensión
            df_atenuante.columns = [re.sub(dim + "_", "", col) for col in df_atenuante.columns]
            
            user_vals = {re.sub(dim + "_", "", k):v for k,v in data.patient_subdimensions_scores.items() if k.startswith(dim)}
            user_color = "red"
            cmap = "Blues"
            plot_polar_chart(df_atenuante, dim, user_vals, user_color, cmap)

    # --- Contenido de la pestaña 3 ---
    with tab3:
        st.write("Contenido de la pestaña 3")
        #eventualmente, quizá, dar detalle por pregunta

    
    #TODO:organizarlas de acuerdo a relevancia
    if "patient_answers" not in st.session_state:
        patient_answers = fetch_patient_answers(id, subtest)
        st.session_state.patient_answers = patient_answers
    patient_answers = st.session_state.patient_answers

    subtest_prompt_for_llm = set_prompt_factores_agudizantes_y_atenuantes(
        data.dict_percentiles_dimensions,
        data.dict_percentiles_subdimensions,
        data.dimensions_percentiles_by_demographics_group,
        patient_answers,
        data.patient_demographics)

    show_llm_response(subtest, id, data, subtest_prompt_for_llm)