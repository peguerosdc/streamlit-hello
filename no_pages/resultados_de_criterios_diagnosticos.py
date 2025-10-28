import streamlit as st
from utils.results.fetch_data import fetch_scores, fetch_population_scores
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
section_name = "resultados_de_criterios_diagnosticos"
def resultados_de_criterios_diagnosticos():
    st.set_page_config(layout="wide")
    initialize_page(section_name)
    st.session_state["subtest"] = "criterios_diagnosticos"
    supabase = get_supabase()
    id = st.session_state.test_id   
    subtest = st.session_state.subtest
    st.title("Resultados de Criterios Diagnosticos")
    # Traer los datos del paciente
    fetch_scores(subtest, id)
    patient_dimension_scores = st.session_state[subtest]["scores"]["dimension_scores"]
    patient_subdimensions_scores = st.session_state[subtest]["scores"]["subdimensions_scores"]
    patient_demographics = st.session_state[subtest]["scores"]["demographics"]   
    # traer los datos de la población
    fetch_population_scores(subtest, limit=10000)
    population_dims_df = st.session_state[subtest]["population_scores"]["dimension_scores"]
    population_subdims_df = st.session_state[subtest]["population_scores"]["subdimensions_scores"]
    # poner filtros por población
    # calcular percentiles para data filtrada

    #poner opción para desagregar por esferas vitales
    #4 pestañas:
    #1. puntuaciones totales por variedad (dimension) 2 distribuciones una en infancia y otra actual
    #2. puntuaciones totales por dimension desagregados por esferas 
    #3. puntuaciones desagregadas por subdimension agregados por esfera
    #4. puntuaciones desagregadas por subdimension desagregados por esfera

    #Nube de palabras de sus comentarios (pedirla al LLM)

    #analisis de LLM: