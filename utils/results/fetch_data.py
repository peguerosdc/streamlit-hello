#from utils.db_utilities import connect_to_db
import streamlit as st
import supabase
from supabase import create_client, Client
import os
import dotenv
import pandas as pd
dotenv.load_dotenv()
url: str = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
key: str = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]
supabase: Client = create_client(url, key)



#---------------------------------------------------------- auxiliars functions ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------
def _join_answers_and_questions(subtest: str, id: str):
    answers = pd.DataFrame(supabase.table("answers").select("question_id, input_id, response_text").eq("test_instance_id", id).eq("subtest", subtest).execute().data)
    questions = pd.DataFrame(supabase.table("questions").select("id, text").eq("subtest", subtest).execute().data)
   
    df = pd.merge(questions, answers, left_on="id", right_on="question_id", how="left")
    df = df[["text","input_id", "response_text"]]
    return df.to_dict(orient="records")

# ---------------------------------------------------------- Fetch patient data ----------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------------------

demographics_columns = [
    "age_group",
    "sex",
    "gender_identity",
    "education_level",
    "occupation",
    "country",
    "city",
    "zipcode",
    "neurodivergent_label",
    "is_data_fake"
]
demographics_columns_str = ", ".join(demographics_columns)

# dimension scores
def fetch_patient_dimensions_scores(id: str, subtest):
    data = supabase.table("demographics_and_dimensions_scores").select("dimension, caso,  avg_score").eq("id", id).eq("subtest", subtest).execute().data
    print("-------------------------------- DATA --------------------------------")
    print(data)
    if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
        return {d["dimension"]: float(d["avg_score"]) for d in data}
    elif "criterios_diagnosticos" in subtest:
        to_return = {}
        for d in data:
            if d["dimension"] not in to_return:
                to_return[d["dimension"]] = {}
            to_return[d["dimension"]][d["caso"]] = float(d["avg_score"])
        print("-------------------------------- Lo que estamos regresando --------------------------------")#TODO:NO ESTAMOS RECORRIENDO TODOS LOS CASOS
        print(to_return)
        return to_return   
    elif "diagnostico_diferencial" in subtest:
        pass
#subdimensions scores
def fetch_patient_subdimensions_scores(id: str, subtest):
    data = supabase.table("demographics_and_subdimensions_scores").select("subdimension, caso, avg_score").eq("id", id).eq("subtest", subtest).execute().data
    if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
        return {d["subdimension"]: float(d["avg_score"]) for d in data}
    elif "criterios_diagnosticos" in subtest:
        to_return = {}
        for d in data:
            if d["subdimension"] not in to_return:
                to_return[d["subdimension"]] = {}
            to_return[d["subdimension"]][d["caso"]] = float(d["avg_score"])
        return to_return
    elif "diagnostico_diferencial" in subtest:
        pass
#dimension scores by spheres #TODO asegurarnos de que no esta sobreescribiendo llaves (ahorita es un hecho que lo hace)
def fetch_patient_dimensions_scores_by_spheres(id: str, subtest):
    data = supabase.table("demographics_and_dimensions_scores_with_sphere").select("dimension, sphere, caso, avg_score").eq("id", id).eq("subtest", subtest).execute().data
    if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
        return {d["dimension"]: {d["sphere"]: float(d["avg_score"])} for d in data}
    else:
        return {d["dimension"]: {d["caso"]: {d["sphere"]: float(d["avg_score"])}} for d in data}
#subdimensions scores by spheres #TODO asegurarnos de que no esta sobreescribiendo llaves (ahorita es un hecho que lo hace)
def fetch_patient_subdimensions_scores_by_spheres(id: str, subtest):
    data = supabase.table("demographics_and_subdimensions_scores_with_sphere").select("subdimension, sphere, caso, avg_score").eq("id", id).eq("subtest", subtest).execute().data
    if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
        return {d["subdimension"]: {d["sphere"]: float(d["avg_score"])} for d in data}
    else:
        return {d["subdimension"]: {d["caso"]: {d["sphere"]: float(d["avg_score"])}} for d in data}

#demographics
def fetch_patient_demographics(id: str):    
    demo_data = supabase.table("demographics_and_dimensions_scores").select(demographics_columns_str).eq("id", id).limit(2).execute().data
    return demo_data[0]

#all answers
def fetch_patient_answers(id: str, subtest):
    #hay dos casos: los tests que tienen una estructura por pregunta y los que tienen varias
    one_strucure_subtest = ["factores_agudizantes_y_atenuantes", "comorbilidad_tp"]
    if subtest in one_strucure_subtest:
        data = _join_answers_and_questions(subtest, id)
        return {d["text"]: d["response_text"] for d in data}
    else:
        pass

#---------------------------------------------------------- Fetch population data ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------


#dimension scores
def fetch_population_dimensions_scores(subtest, limit=1000):
    """
    Fetch population dimension scores with pagination to avoid timeouts.
    
    Args:
        subtest: The subtest to filter by
        limit: Maximum number of records to fetch (default: 1000)
    
    Returns:
        List of records from the database
    """
    try:
        select_str = f"id, {demographics_columns_str}, caso, dimension, avg_score"
        response = supabase.table("demographics_and_dimensions_scores").select(select_str).eq("subtest", subtest).limit(limit).execute()
        return response.data
    except Exception as e:
        st.error(f"Error fetching population dimension scores: {str(e)}")
        st.warning("Using empty dataset due to database error. Some features may not work properly.")
        return []

#populationdimension scores by spheres
def fetch_population_dimensions_scores_by_spheres(subtest: str, limit: int = 1000) -> list[dict]:
    select_str = f"id, {demographics_columns_str}, dimension, caso, sphere, avg_score"
    try:
        response = supabase.table("demographics_and_dimensions_scores_with_sphere").select(select_str).eq("subtest", subtest).limit(limit).execute()
        return response.data
    except Exception as e:
        st.error(f"Error fetching population dimension scores by spheres: {str(e)}")
        st.warning("Using empty dataset due to database error. Some features may not work properly.")
        return []

#subdimensions scores
def fetch_population_subdimensions_scores(subtest: str, limit: int = 1000) -> list[dict]:
    """
    Fetch population subdimension scores with pagination to avoid timeouts.
    
    Args:
        subtest: The subtest to filter by
        limit: Maximum number of records to fetch (default: 1000)
    
    Returns:
        List of records from the database
    """
    try:
        select_str = f"id, {demographics_columns_str},caso, subdimension, avg_score"
        response = supabase.table("demographics_and_subdimensions_scores").select(select_str).eq("subtest", subtest).limit(limit).execute()
        return response.data
    except Exception as e:
        st.error(f"Error fetching population subdimension scores: {str(e)}")
        st.warning("Using empty dataset due to database error. Some features may not work properly.")
        return []
#subdimensions scores by spheres
def fetch_population_subdimensions_scores_by_spheres(subtest, limit=1000):
    select_str = f"id, {demographics_columns_str},caso, sphere, subdimension, avg_score"
    try:
        response = supabase.table("demographics_and_subdimensions_scores_with_sphere").select(select_str).eq("subtest", subtest).limit(limit).execute()
        return response.data
    except Exception as e:
        st.error(f"Error fetching population subdimension scores by spheres: {str(e)}")
        st.warning("Using empty dataset due to database error. Some features may not work properly.")
        return []

#demographics
def fetch_population_demographics():
    #tal vez eventualmente la usemos para tener un count de los demograficos de la poblacion
    pass


#scores and population scores

def fetch_scores(subtest: str, id: str) -> tuple[dict, dict, dict, dict, dict]:
    if "scores" not in st.session_state[subtest]:
        st.session_state[subtest]["scores"] = {}
    if "dimensions_scores" not in st.session_state[subtest]["scores"]:
        patient_dimensions_scores = fetch_patient_dimensions_scores(id, subtest)
        st.session_state[subtest]["scores"]["dimensions_scores"] = patient_dimensions_scores
    else:
        patient_dimensions_scores = st.session_state[subtest]["scores"]["dimensions_scores"]
    if "subdimensions_scores" not in st.session_state[subtest]["scores"]:
        patient_subdimensions_scores = fetch_patient_subdimensions_scores(id, subtest)
        st.session_state[subtest]["scores"]["subdimensions_scores"] = patient_subdimensions_scores
    else:
        patient_subdimensions_scores = st.session_state[subtest]["scores"]["subdimensions_scores"]
    if "dimensions_scores_by_spheres" not in st.session_state[subtest]["scores"]:
        patient_dimensions_scores_by_spheres = fetch_patient_dimensions_scores_by_spheres(id, subtest)
        st.session_state[subtest]["scores"]["dimensions_scores_by_spheres"] = patient_dimensions_scores_by_spheres
    else:
        patient_dimensions_scores_by_spheres = st.session_state[subtest]["scores"]["dimensions_scores_by_spheres"]
    if "subdimensions_scores_by_spheres" not in st.session_state[subtest]["scores"]:
        patient_subdimensions_scores_by_spheres = fetch_patient_subdimensions_scores_by_spheres(id, subtest)
        st.session_state[subtest]["scores"]["subdimensions_scores_by_spheres"] = patient_subdimensions_scores_by_spheres
    else:
        patient_subdimensions_scores_by_spheres = st.session_state[subtest]["scores"]["subdimensions_scores_by_spheres"]
    if "demographics" not in st.session_state[subtest]["scores"]:
        patient_demographics = fetch_patient_demographics(id)
        st.session_state[subtest]["scores"]["demographics"] = patient_demographics
    else:
        patient_demographics = st.session_state[subtest]["scores"]["demographics"]
    return patient_dimensions_scores, patient_subdimensions_scores, patient_dimensions_scores_by_spheres, patient_subdimensions_scores_by_spheres, patient_demographics



def fetch_population_scores(subtest: str, limit: int = 10000) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if "population_scores" not in st.session_state[subtest]:
        st.session_state[subtest]["population_scores"] = {}
    if "dimensions_scores" not in st.session_state[subtest]["population_scores"]:
        with st.spinner("Cargando datos poblacionales de dimensiones..."):
            dims_data = fetch_population_dimensions_scores(subtest, limit)
            st.session_state[subtest]["population_scores"]["dimensions_scores"] = pd.DataFrame(dims_data)
    dims_df = st.session_state[subtest]["population_scores"]["dimensions_scores"]
    if "subdimensions_scores" not in st.session_state[subtest]["population_scores"]:
        with st.spinner("Cargando datos poblacionales de subdimensiones..."):
            subdims_data = fetch_population_subdimensions_scores(subtest, limit)
            st.session_state[subtest]["population_scores"]["subdimensions_scores"] = pd.DataFrame(subdims_data)
    subdims_df = st.session_state[subtest]["population_scores"]["subdimensions_scores"]
    if "dimensions_scores_by_spheres" not in st.session_state[subtest]["population_scores"]:
        with st.spinner("Cargando datos poblacionales de dimensiones por esferas..."):
            dims_data_by_spheres = fetch_population_dimensions_scores_by_spheres(subtest, limit)
            st.session_state[subtest]["population_scores"]["dimensions_scores_by_spheres"] = pd.DataFrame(dims_data_by_spheres)
    dims_by_spheres_df = st.session_state[subtest]["population_scores"]["dimensions_scores_by_spheres"]
    if "subdimensions_scores_by_spheres" not in st.session_state[subtest]["population_scores"]:
        with st.spinner("Cargando datos poblacionales de subdimensiones por esferas..."):
            subdims_data_by_spheres = fetch_population_subdimensions_scores_by_spheres(subtest, limit)
            st.session_state[subtest]["population_scores"]["subdimensions_scores_by_spheres"] = pd.DataFrame(subdims_data_by_spheres)
    subdims_by_spheres_df = st.session_state[subtest]["population_scores"]["subdimensions_scores_by_spheres"]
    return dims_df, subdims_df, dims_by_spheres_df, subdims_by_spheres_df