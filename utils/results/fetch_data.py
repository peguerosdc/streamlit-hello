#from utils.db_utilities import connect_to_db
import streamlit as st
import supabase
from supabase import create_client, Client
import os
import dotenv
import pandas as pd
dotenv.load_dotenv()
url: str = st.secrets["SUPABASE_URL"]
key: str = st.secrets["SUPABASE_KEY"]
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
def fetch_patient_dimension_scores(id: str, subtest):
    data = supabase.table("demographics_and_dimensions_scores").select("dimension, avg_score").eq("id", id).eq("subtest", subtest).execute().data
    return {d["dimension"]: float(d["avg_score"]) for d in data}
#subdimensions scores
def fetch_patient_subdimensions_scores(id: str, subtest):
    data = supabase.table("demographics_and_subdimensions_scores").select("subdimension, avg_score").eq("id", id).eq("subtest", subtest).execute().data
    return {d["subdimension"]: float(d["avg_score"]) for d in data}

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
def fetch_population_dimension_scores(subtest, limit=1000):
    """
    Fetch population dimension scores with pagination to avoid timeouts.
    
    Args:
        subtest: The subtest to filter by
        limit: Maximum number of records to fetch (default: 1000)
    
    Returns:
        List of records from the database
    """
    try:
        select_str = f"id, {demographics_columns_str}, dimension, avg_score"
        response = supabase.table("demographics_and_dimensions_scores").select(select_str).eq("subtest", subtest).limit(limit).execute()
        return response.data
    except Exception as e:
        st.error(f"Error fetching population dimension scores: {str(e)}")
        st.warning("Using empty dataset due to database error. Some features may not work properly.")
        return []

#subdimensions scores
def fetch_population_subdimensions_scores(subtest, limit=1000):
    """
    Fetch population subdimension scores with pagination to avoid timeouts.
    
    Args:
        subtest: The subtest to filter by
        limit: Maximum number of records to fetch (default: 1000)
    
    Returns:
        List of records from the database
    """
    try:
        select_str = f"id, {demographics_columns_str}, subdimension, avg_score"
        response = supabase.table("demographics_and_subdimensions_scores").select(select_str).eq("subtest", subtest).limit(limit).execute()
        return response.data
    except Exception as e:
        st.error(f"Error fetching population subdimension scores: {str(e)}")
        st.warning("Using empty dataset due to database error. Some features may not work properly.")
        return []

#demographics
def fetch_population_demographics():
    #tal vez eventualmente la usemos para tener un count de los demograficos de la poblacion
    pass


#scores and population scores

def fetch_scores(subtest, id):
    if "scores" not in st.session_state[subtest]:
            st.session_state[subtest]["scores"] = {}
    if "dimension_scores" not in st.session_state[subtest]["scores"]:
        patient_dimension_scores = fetch_patient_dimension_scores(id, subtest)  
        st.session_state[subtest]["scores"]["dimension_scores"] = patient_dimension_scores
    if "subdimensions_scores" not in st.session_state[subtest]["scores"]:
        patient_subdimensions_scores = fetch_patient_subdimensions_scores(id, subtest)
        st.session_state[subtest]["scores"]["subdimensions_scores"] = patient_subdimensions_scores
    if "demographics" not in st.session_state[subtest]["scores"]:
        patient_demographics = fetch_patient_demographics(id)
        st.session_state[subtest]["scores"]["demographics"] = patient_demographics

def fetch_population_scores(subtest, limit=10000):
    if "population_scores" not in st.session_state[subtest]:
        st.session_state[subtest]["population_scores"] = {}
    if "dimension_scores" not in st.session_state[subtest]["population_scores"]:
        with st.spinner("Cargando datos poblacionales de dimensiones..."):
            dims_data = fetch_population_dimension_scores(subtest, limit)
            st.session_state[subtest]["population_scores"]["dimension_scores"] = pd.DataFrame(dims_data)
    if "subdimensions_scores" not in st.session_state[subtest]["population_scores"]:
        with st.spinner("Cargando datos poblacionales de subdimensiones..."):
            subdims_data = fetch_population_subdimensions_scores(subtest, limit)
            st.session_state[subtest]["population_scores"]["subdimensions_scores"] = pd.DataFrame(subdims_data)
   