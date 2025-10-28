import streamlit as st
import pandas as pd


#---------------------------------------------------------- Filtros que incluyen todos los casos ------------------------------
#------------------------------------------------------------------------------------------------------------------------------
# --- Localización ---
def localization_filter(df):
    with st.expander("📍 Localización", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            country = st.multiselect("País", df["country"].unique(), default=df["country"].unique())
        with col2:
            city = st.multiselect("Ciudad", df["city"].unique(), default=df["city"].unique())
        return country, city

# --- Demográficos ---
def demographics_filter(df):
    with st.expander("👤 Demográficos", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            age_group = st.multiselect("Grupo de edad", df["age_group"].unique(), default=df["age_group"].unique())
        with col2:
            sex = st.multiselect("Sexo", df["sex"].unique(), default=df["sex"].unique())
        with col3:
            gender_identity = st.multiselect("Género", df["gender_identity"].unique(), default=df["gender_identity"].unique())
        with col4:
            neurodivergent_label = st.multiselect("Neurodivergencia", df["neurodivergent_label"].unique(), default=df["neurodivergent_label"].unique())
        return age_group, sex, gender_identity, neurodivergent_label

# --- Otros ---
def others_filter(df):
    with st.expander("🎓 Educación y NSE", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            education_level = st.multiselect("Educación", df["education_level"].unique(), default=df["education_level"].unique())
        with col2:
            occupation = st.multiselect("Ocupación", df["occupation"].unique(), default=df["occupation"].unique())
        with col3:
            zipcode = st.multiselect("Código postal", df["zipcode"].unique(), default=df["zipcode"].unique())
        return education_level, occupation, zipcode

def show_advanced_filters(population_dims_df):
        country, city = localization_filter(population_dims_df)
        age_group, sex, gender_identity, neurodivergent_label = demographics_filter(population_dims_df)
        education_level, occupation, zipcode = others_filter(population_dims_df)
        demographics_in_filters = {
            "age_group": age_group,
            "sex": sex,
            "gender_identity": gender_identity,
            "neurodivergent_label": neurodivergent_label,
            "education_level": education_level,
            "occupation": occupation,
            "zipcode": zipcode
        }
        return demographics_in_filters

#---------------------------------------------------------- Filtros que permiten caso total y el del usuario ------------------------------
#------------------------------------------------------------------------------------------------------------------------------------------
#son selectboxes: si la caja se selecciona se aplica el filtro columna = mismo_valor_del_usuario
# --- Localización ---

def show_boolean_filters_based_on_demographics_columns(demographics_columns, n_cols, patient_demographics):
        cols = st.columns(n_cols)
        demographics_in_filters = {}
        for i, filtro in enumerate(demographics_columns):
            col = cols[i % n_cols]
            is_selected = col.checkbox(f"Filtrar por {filtro}")
            if is_selected:
                demographics_in_filters[filtro] = [patient_demographics[filtro]]
            else:
                demographics_in_filters[filtro] = None
        return demographics_in_filters

#---------------------------------------------------------- Estados de los filtros ------------------------------


#---------------------------------------------------------- Funciones de filtrado  ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------------------
def filter_by_demographics(df: pd.DataFrame, demographics: dict):
    """ 
        "column_name": list_of_values
        "df es un dataframe con los scores de cada test_instance_id ya sea para dims o subdims
        demographics es un diccionario con keys las columnas de df y values los valores de las columnas que se quieren filtrar
    """
    for key, value in demographics.items():
        if value is not None:
            df = df[df[key].isin(value)]
    return df
