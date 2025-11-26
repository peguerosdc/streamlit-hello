import streamlit as st
import uuid
from datetime import datetime, timedelta
import json
import os
import random
import sys
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde
import dotenv
from supabase import create_client, Client
import psycopg2
from psycopg2.extras import RealDictCursor
from collections import defaultdict
from pathlib import Path
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
from utils.results.filters import show_boolean_filters_based_on_demographics_columns, show_advanced_filters, filter_by_demographics

# Load environment variables
dotenv.load_dotenv()

# Add project path to sys.path
sys.path.append("/Users/deni/Therapia/quick_monetization/diagnostic_tests/streamlit-therapia")
section_name = "resultados_factores_agudizantes_y_atenuantes"
#initialize_page(section_name)
def resultados_de_factores_agudizantes_y_atenuantes():
    # Initialize page using the proper function
    initialize_page(section_name)
    st.session_state["subtest"] = "factores_agudizantes_y_atenuantes"
    supabase = get_supabase()
    #from general_functions import show_and_save_questio
    # Obtener datos del archivo .streamlit/secrets.toml

    # Access session state inside the function, not at module level
    id = st.session_state.test_id   
    subtest = st.session_state.subtest

    #---------------------------------------------------------- BACKEND ----------------------------------------------------------
    #------------------------------------------------------------------------------------------------------------------------------
    #solo importar utilities si se va a usar, al parecer se tarda un monton en conectarse así
    from utils.results.graphics import  plot_polar_chart
    from utils.results.fetch_data import fetch_scores, fetch_population_scores

    #---------------------------------------------------------- FRONTEND ----------------------------------------------------------
    #------------------------------------------------------------------------------------------------------------------------------
    st.set_page_config(layout="wide")
    # ---- Título ----
    st.title(f"📊 Resultados del test: {subtest.replace('_', ' ').title()}")

    #DATA DEL PACIENTE PARA EL SUBTEST
    fetch_scores(subtest, id)
    patient_dimensions_scores = st.session_state[subtest]["scores"]["dimensions_scores"]
    patient_subdimensions_scores = st.session_state[subtest]["scores"]["subdimensions_scores"]
    patient_demographics = st.session_state[subtest]["scores"]["demographics"]   

    #DATA POBLACIONAL
    fetch_population_scores(subtest, limit=10000)
    population_dims_df = st.session_state[subtest]["population_scores"]["dimensions_scores"]
    population_subdims_df = st.session_state[subtest]["population_scores"]["subdimensions_scores"]

    # Check if we have data to work with
    if population_dims_df.empty:
        st.error("⚠️ No se pudieron cargar los datos poblacionales de dimensiones. Algunas funcionalidades pueden no estar disponibles.")
        st.stop()
    if population_subdims_df.empty:
        st.error("⚠️ No se pudieron cargar los datos poblacionales de subdimensiones. Algunas funcionalidades pueden no estar disponibles.")
        st.stop()

    st.subheader("Filtros")

    from utils.results.fetch_data import demographics_columns
    #filtros avanzados o booleanos
    advanced_filters = st.checkbox("Mostrar filtros avanzados")

    st.divider()
    if advanced_filters:
        demographics_in_filters = show_advanced_filters(population_dims_df)
    else:    
        demographics_in_filters = show_boolean_filters_based_on_demographics_columns(demographics_columns, 4, patient_demographics)

    print("demographics_in_filters", demographics_in_filters)
    #conservar los filtros para siempre mostrar durante la sesion la misma configuracion de filtros a menos q la cambie el usuario
    if "dashboard_state" not in st.session_state[subtest]:
        st.session_state[subtest]["dashboard_state"] = {}
    if "simple_filters_values" not in st.session_state[subtest]["dashboard_state"]:
        st.session_state[subtest]["dashboard_state"]["simple_filters_values"] = {}
    st.session_state[subtest]["dashboard_state"]["simple_filters_values"] = demographics_in_filters

    print("st.session_state[subtest]['dashboard_state']", st.session_state[subtest]["dashboard_state"]["simple_filters_values"])


    #filtrar los datos
    filtered_dims_df = filter_by_demographics(population_dims_df, st.session_state[subtest]["dashboard_state"]["simple_filters_values"])
    filtered_subdims_df = filter_by_demographics(population_subdims_df, st.session_state[subtest]["dashboard_state"]["simple_filters_values"])

    print("filtered_dims_df", filtered_dims_df.head())
    print("--------------------------------")
    print("filtered_subdims_df", filtered_subdims_df.head())

    #poner un divisor entre los filtros y las pestañas
    st.markdown("---")

    def calculate_percentil(population_data: list, patient_score: float):
        population_data = list(map(float, population_data))
        if len(population_data) == 0:
            return None  # Return None when there's no population data to compare against
        return len([score for score in population_data if score <= float(patient_score)]) / len(population_data) * 100

    
    #TODO  estos valores son temporales y es para ver como funciona el LLM
    dimensions = population_dims_df["dimension"].unique()
    dimention_percentiles_by_demographics_group = {dim: {} for dim in dimensions}
    demographics_keys = list(demographics_in_filters.keys())
    try:
        demographics_keys.remove("is_data_fake")
    except ValueError:
        pass
    try:
        demographics_keys.remove("zipcode")
    except ValueError:
        pass
    for dim in dimensions:
        for category in demographics_keys:               
            filtered = population_dims_df[(population_dims_df[category] == patient_demographics[category]) & (population_dims_df["dimension"] == dim)]
            key = f"user_percentil_in_{category}_({patient_demographics[category]})_group_{dim}"
            dimention_percentiles_by_demographics_group[dim][key] = calculate_percentil(filtered["avg_score"].values, patient_dimensions_scores[dim])
            print("-------------------------------- DIC DEMOGRAFICOS --------------------------------")
            print(f"dimention_percentiles_by_demographics_group[{dim}][{key}]", dimention_percentiles_by_demographics_group[dim][key])

    dict_percentiles_subdimensions = {}
    dict_percentiles_dimensions = {}

    for k, v in patient_subdimensions_scores.items():
        filtered_data = population_subdims_df[population_subdims_df["subdimension"] == k]["avg_score"].values
        print(f"Subdimension: {k}, Records: {len(filtered_data)}")
        dict_percentiles_subdimensions[k] = calculate_percentil(filtered_data, v)

    for k, v in patient_dimensions_scores.items():
        filtered_data = population_dims_df[population_dims_df["dimension"] == k]["avg_score"].values
        print(f"Dimension: {k}, Records: {len(filtered_data)}")
        dict_percentiles_dimensions[k] = calculate_percentil(filtered_data, v)



    from utils.results.llm_analysis import analyze_results, set_prompt_factores_agudizantes_y_atenuantes, remove_markdown_code_blocks

    # ---- Pestañas ----
    tab1, tab2, tab3 = st.tabs(["📊 Distribuciones", "🕸️ Telarañas", "❓ Detalle por pregunta"])

    # --- Contenido de la pestaña 1 ---
    with tab1:
        c1, c2 = st.columns(2)  # <-- ¡Aquí pones las gráficas lado a lado!

        with c1:
            dim = "agudizante"
            data = filtered_dims_df[filtered_dims_df["dimension"] == dim]
            population_data = [float(score) for score in data["avg_score"].values]
            percentil = calculate_percentil(population_data, patient_dimensions_scores[dim])
            
            if percentil is not None:
                title = f"Distribución de puntajes para {dim} con percentil: {percentil:.1f}%"
            else:
                title = f"Distribución de puntajes para {dim} (sin datos de población para comparar)"
                
            fig = px.histogram(
            data,
            x="avg_score",
            title=title
            )
            #st.markdown(f"Distribución de puntajes para {dim} con percentil: {percentil:.1f}%")

            # Línea vertical en,valor para usuario con percentil

            fig.add_vline(
                x=patient_dimensions_scores[dim],
                line_dash="dash",     # estilo de línea: "solid", "dash", "dot", ...
                line_color="red",
                annotation_text=f"Percentil: {percentil:.1f}%" if percentil is not None else "Sin datos de población",
                annotation_position="top"
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            dim = "atenuante"
            data = filtered_dims_df[filtered_dims_df["dimension"] == dim]
            population_data = [float(score) for score in data["avg_score"].values]
            percentil = calculate_percentil(population_data, patient_dimensions_scores[dim])
            
            if percentil is not None:
                title = f"Distribución de puntajes para {dim} con percentil: {percentil:.1f}%"
            else:
                title = f"Distribución de puntajes para {dim} (sin datos de población para comparar)"
                
            fig = px.histogram(
            data,
            x="avg_score",
            title=title
        )

            # Línea vertical en, por ejemplo, el promedio
            
            fig.add_vline(
                x=patient_dimensions_scores[dim],
                line_dash="dash",     # estilo de línea: "solid", "dash", "dot", ...
                line_color="red",
                annotation_text=f"Percentil: {percentil:.1f}%" if percentil is not None else "Sin datos de población",
                annotation_position="top"
            )
            st.plotly_chart(fig, use_container_width=True)

    # --- Contenido de la pestaña 2 ---
    from utils.results.graphics import plot_polar_chart
    import re
    with tab2:    
        c1, c2 = st.columns(2)
        atenuante_detail = filtered_subdims_df[(filtered_subdims_df["subdimension"].str.contains("atenuante") )]
        agudizante_detail = filtered_subdims_df[(filtered_subdims_df["subdimension"].str.contains("agudizante") )]
        with c1:
            dim = "agudizante"
            # Crear DataFrame pivotado correctamente
            df_agudizante = agudizante_detail.pivot(index="id", columns="subdimension", values="avg_score")
            # Limpiar nombres de columnas removiendo el prefijo de la dimensión
            df_agudizante.columns = [re.sub(dim + "_", "", col) for col in df_agudizante.columns]
            
            user_vals = {re.sub(dim + "_", "", k):v for k,v in patient_subdimensions_scores.items() if k.startswith(dim)}
            user_color = "blue"
            cmap = "Reds"
            plot_polar_chart(df_agudizante, dim, user_vals, user_color, cmap)
                
        with c2:
            dim = "atenuante"
            # Crear DataFrame pivotado correctamente
            df_atenuante = atenuante_detail.pivot(index="id", columns="subdimension", values="avg_score")
            # Limpiar nombres de columnas removiendo el prefijo de la dimensión
            df_atenuante.columns = [re.sub(dim + "_", "", col) for col in df_atenuante.columns]
            
            user_vals = {re.sub(dim + "_", "", k):v for k,v in patient_subdimensions_scores.items() if k.startswith(dim)}
            user_color = "red"
            cmap = "Blues"
            plot_polar_chart(df_atenuante, dim, user_vals, user_color, cmap)

    # --- Contenido de la pestaña 3 ---
    with tab3:
        st.write("Contenido de la pestaña 3")
        #eventualmete, quiza, dar detalle por pregunta

    from utils.results.fetch_data import fetch_patient_answers
    #TODO:organizarlas de acuerdo a relevancia
    if "patient_answers" not in st.session_state:
        patient_answers = fetch_patient_answers(id, subtest)
        st.session_state.patient_answers = patient_answers
    patient_answers = st.session_state.patient_answers

    prompt_factores_agudizantes_y_atenuantes = set_prompt_factores_agudizantes_y_atenuantes(
        dict_percentiles_dimensions,
        dict_percentiles_subdimensions,
        dimention_percentiles_by_demographics_group,
        patient_answers)
    print("-------------------------------- OPENAI --------------------------------")
    print("prompt_factores_agudizantes_y_atenuantes", prompt_factores_agudizantes_y_atenuantes)
    
    #Casso contemplados para no recalcular el LLM si ya existe el resultado
    # 1. Si ya existe el resultado en la base de datos, se carga
    # 2. Si no existe, se calcula y se guarda
    # 3. Si existe pero es None, se calcula y se guarda
    # 4. Si existe y no es None, se carga
    with st.spinner("Analizando resultados con LLM..."):
        if "interpretation" not in st.session_state[subtest] or st.session_state[subtest]["interpretation"] is None:
            # primero buscarlo en la tabla llm_analysis (cols: id(int4), test_instance_id, subtest, model_used, prompt, parameters, resultj (jsonb))
            supabase = get_supabase()
            test_instance_id = st.session_state.test_id
            response = supabase.table("llm_analysis").select("resultj").eq("test_instance_id", test_instance_id).eq("subtest", subtest).execute()
            if response.data:
                #TODO: ¿Cómo voy a parsear interpretation?
                st.session_state[subtest]["interpretation"] = json.loads(response.data[0]["resultj"])
            else:
                model = "gpt-5-2025-08-07"
                st.session_state[subtest]["interpretation"] = analyze_results(prompt_factores_agudizantes_y_atenuantes, model=model) #TODO: ¿Cómo voy a parsear interpretation?
                
                analysis_row = {
                    "test_instance_id": id,
                    "subtest": subtest, 
                    "resultj": json.dumps(st.session_state[subtest]["interpretation"]),
                    "model_used": model,
                    "prompt": prompt_factores_agudizantes_y_atenuantes,
                    "parameters": {},
                    "created_at": datetime.now().isoformat()
                }
                supabase.table("llm_analysis").insert(analysis_row).execute()
    print("st.session_state[subtest]['interpretation']", st.session_state[subtest]["interpretation"])
    print("interpretation type", type(st.session_state[subtest]["interpretation"]))
    interpretation_dict = json.loads(remove_markdown_code_blocks(st.session_state[subtest]["interpretation"]))
    
    for key, value in interpretation_dict.items():
        st.markdown(f"### {key.replace('_', ' ').title()}")
        st.markdown(value)
    