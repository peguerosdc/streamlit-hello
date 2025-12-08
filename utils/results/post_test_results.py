#TODO's
#obtener los percentiles fijos que se usarán oara los llms
#noramlización intra-paciente
#aqui movemos la llamada al LLM ya con los datos fijos
import streamlit as st
from utils.dependencies import get_supabase


#-----------------------------------------------FUNCIONES PARA CALCULAR PERCENTILES DE SUBDIMENSIONES EN GENERAL
import unicodedata
from utils.results.fetch_data import fetch_population_dimensions_scores, fetch_population_subdimensions_scores
def normalize_string(text: str) -> str:
    """Normaliza una cadena: quita acentos y convierte a minúsculas."""
    if not isinstance(text, str):
        text = str(text)
    # Normalizar a NFD (Normalization Form Decomposed) para separar caracteres y diacríticos
    text = unicodedata.normalize('NFD', text)
    # Filtrar solo caracteres que no sean marcas diacríticas (acentos)
    text = ''.join(char for char in text if unicodedata.category(char) != 'Mn')
    # Convertir a minúsculas
    return text.lower()

def calculate_percentil(population_data: list, patient_score: float) -> float:
    """Calcula el percentil de un score vs población."""
    #print("population_data_inside_calculate_percentil: ", population_data)
    population_data = list(map(float, population_data))
    if len(population_data) == 0:
        return None
    #print("patient_score_inside_calculate_percentil: ", patient_score)
    
    return len([score for score in population_data if score <= float(patient_score)]) / len(population_data) * 100

#funcion que con una lista de demograficos obtiene percentiles de DIMS segun el subtest
#1.le damos demographics_in_filters(dict)--patient_demographics?
#2. le damos population data
#3. patient_dimensions_scores
def calculate_dims_percentiles_for_subtest(subtest, population_dims_df, demographics_in_filters, patient_demographics, patient_dimensions_scores ):
    dimensions = population_dims_df["dimension"].unique()
    dimention_percentiles_by_demographics_group = {dim: {} for dim in dimensions}
    demographics_keys = [k for k in demographics_in_filters.keys() if k in set(patient_demographics.keys())-set(["is_data_fake", "zipcode"])]
    #print("el dataframe que estamos recibiendo antes de filtrar en criterios diagnosticos es: ", population_dims_df)
    if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
        for dim in dimensions:
            for category in demographics_keys:               
                filtered = population_dims_df[
                    (population_dims_df[category] == patient_demographics[category]) & 
                    (population_dims_df["dimension"] == dim)
                ]
                key = f"user_percentil_in_{category}_({patient_demographics[category]})_group_{dim}"
                dimention_percentiles_by_demographics_group[dim][key] = calculate_percentil(
                    filtered["avg_score"].values, patient_dimensions_scores[dim]
                )
                print("-------------------------------- SETUP de datos para el dashboard --------------------------------")
                print("key: ", key)
                print(f"Despues de filtrado en {subtest} para la dimension: ", dim, "category: ", category)
                print("filtered: ", filtered)
                print(f"patient_dimensions_scores[{dim}]: ", patient_dimensions_scores[dim])
        
    elif "criterios_diagnosticos" in subtest: #TODO: asegurarnos de que 
        #st.write("--------------------------------")
        #st.write("population_dims_df (el dataframe original): ")
        #st.dataframe(population_dims_df)
        casos = population_dims_df["caso"].unique()
        for dim in dimensions:
            for category in demographics_keys:
                for case in casos:
                    filtered = population_dims_df[
                            (population_dims_df[category] == patient_demographics[category]) & 
                            (population_dims_df["dimension"] == dim) &
                            (population_dims_df["caso"] == case)
                        ]
                    key = f"user_percentil_in_{category}_({patient_demographics[category]})_group_{dim}_(case_{case})"
                    #print("-------------------------------- SETUP de datos para el dashboard --------------------------------")
                    #print("key: ", key)
                    #print("Despues de filtrado en criterios diagnosticos para la dimension: ", dim, "y el caso: ", case, "category: ", category)
                    #print("filtered: ", filtered)
                    #print(f"patient_dimensions_scores[{dim}][{case}]: ", patient_dimensions_scores[dim][case])
                    #print("--------------------------------")
                    #print("patient_dimensions_scores: ", patient_dimensions_scores)
                    dimention_percentiles_by_demographics_group[dim][key] = calculate_percentil(
                        filtered["avg_score"].values, patient_dimensions_scores[dim][case]
                    )
    elif "diagnostico_diferencial" in subtest:
        #aqui el caso debieramos distinguirlo (dim, la_columna_que_hace_el_diagnostico_diferencial)
        pass
    return dimention_percentiles_by_demographics_group


#funcion que con una lista de demograficos obtiene percentiles de SUBDIMS segun el subtest
def calculate_subdims_percentiles_for_subtest(subtest, population_subdims_df, demographics_in_filters, patient_demographics, patient_subdimensions_scores ):
    subdimensions = population_subdims_df["subdimension"].unique()
    subdimension_percentiles_by_demographics_group = {subdim: {} for subdim in subdimensions}
    demographics_keys = [k for k in demographics_in_filters.keys() if k in set(patient_demographics.keys())-set(["is_data_fake", "zipcode"])]
    if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
        for subdim in subdimensions:
            for category in demographics_keys:
                filtered = population_subdims_df[
                    (population_subdims_df[category] == patient_demographics[category]) & 
                    (population_subdims_df["subdimension"] == subdim)
                ]
                key = f"user_percentil_in_{category}_({patient_demographics[category]})_group_{subdim}"
                subdimension_percentiles_by_demographics_group[subdim][key] = calculate_percentil(
                    filtered["avg_score"].values, patient_subdimensions_scores[subdim]
                )
                #print("-------------------------------- SETUP de datos para el dashboard --------------------------------")
                #print("key: ", key)
                #print(f"Despues de filtrado en {subtest} para la subdimension: ", subdim, "category: ", category)
                #print("filtered: ", filtered)
                #print(f"patient_subdimensions_scores[{subdim}]: ", patient_subdimensions_scores[subdim])
                #print("--------------------------------")
                #print("patient_subdimensions_scores: ", patient_subdimensions_scores)
    elif "criterios_diagnosticos" in subtest:
        for subdim in subdimensions:
            for category in demographics_keys:
                casos = population_subdims_df["caso"].unique()
                for case in casos:
                    filtered = population_subdims_df[
                        (population_subdims_df[category] == patient_demographics[category]) & 
                        (population_subdims_df["subdimension"] == subdim) &
                        (population_subdims_df["caso"] == case)
                    ]
                    key = f"user_percentil_in_{category}_({patient_demographics[category]})_group_{subdim}_(case_{case})"
                    subdimension_percentiles_by_demographics_group[subdim][key] = calculate_percentil(
                        filtered["avg_score"].values, patient_subdimensions_scores[subdim][case]
                    )
    elif "diagnostico_diferencial" in subtest:
        pass
    return subdimension_percentiles_by_demographics_group



#---------------------------------------------------- CALCULO DE PERCENTILES PARTICULARES PARA ALMACENAR Y DAR RESULTADOS-----------------

#aplicar las funciones para obtener:
#percentiles vs la población total
#percentiles vs. misma edad, sexo y pais


#OBJETIVO: FUNCION QUE CALCULA DATOS DE PERCENTILES FIJOS POR SUBTEST
#EN EL CAMINO DEFINIMOS AQUI LAS FUNCIONES QUE CALCULAN ESE NUMER OPARA DATOS FILTRADOS (YA ESTAN DEFINIDAS SOLO HAY QE PEGARLAS)
#PASOS FUNCION OBJETIVO: TRAER DATA PACIENTE, TRAER DATA POBLACION, APLICAR FUNCIONES DE FILTRO, CALCULAR PERCENTILES POBLACION TOTAL Y EDAD SEXO PAIS
from utils.results.fetch_data import fetch_scores, fetch_population_scores
from utils.results.filters import filter_population_data_by_demographics_for_subtest
def postsubtest_fixed_percentiles_calculations(subtest: str, id: str, limit: int = 10000):
    """
    Calcula y guarda los percentiles simples (vs población total) para un subtest.
    Estos son los percentiles que se guardan en la BD y se usan en resultados_globales.
    """
    # 1. Cargar datos del paciente (sin depender de session_state)
    # Inicializar session_state[subtest] si no existe
    if subtest not in st.session_state:
        st.session_state[subtest] = {}
    if "scores" not in st.session_state[subtest]:
        st.session_state[subtest]["scores"] = {}
    
    # Cargar scores directamente desde la BD sin usar cache de session_state
    from utils.results.fetch_data import (
        fetch_patient_dimensions_scores,
        fetch_patient_subdimensions_scores,
        fetch_patient_dimensions_scores_by_spheres,
        fetch_patient_subdimensions_scores_by_spheres,
        fetch_patient_demographics
    )
    
    patient_dimensions_scores = fetch_patient_dimensions_scores(id, subtest)
    patient_subdimensions_scores = fetch_patient_subdimensions_scores(id, subtest)
    patient_dimensions_scores_by_spheres = fetch_patient_dimensions_scores_by_spheres(id, subtest)
    patient_subdimensions_scores_by_spheres = fetch_patient_subdimensions_scores_by_spheres(id, subtest)
    patient_demographics = fetch_patient_demographics(id)
    patient_demographics = {k:normalize_string(v) for k, v in patient_demographics.items() if v is not None} #TODO desde el principio normalizar esta data (desde la entrada a la BD)

    
    # 2. Cargar datos poblacionales
    population_dims_df, population_subdims_df, population_dims_df_by_spheres, population_subdims_df_by_spheres = fetch_population_scores(subtest, limit=limit)
    
    # 3. Calcular percentiles simples vs. población total (sin filtros demográficos)
    # Estos son los percentiles que se guardan en la BD
    percentiles_total_dims = {}
    percentiles_total_subdims = {}
    
    # Validar que tenemos datos válidos
    if patient_dimensions_scores is None:
        print(f"Warning: patient_dimensions_scores es None para {subtest}")
        patient_dimensions_scores = {}
    if patient_subdimensions_scores is None:
        print(f"Warning: patient_subdimensions_scores es None para {subtest}")
        patient_subdimensions_scores = {}
    
    # Calcular percentiles de dimensiones
    for dim, score in patient_dimensions_scores.items():
        if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
            filtered_data = population_dims_df[population_dims_df["dimension"] == dim]["avg_score"].values
            percentiles_total_dims[dim] = calculate_percentil(filtered_data, score)
        elif "criterios_diagnosticos" in subtest:
            casos = population_dims_df["caso"].unique()
            percentiles_total_dims[dim] = {}
            for case in casos:
                filtered = population_dims_df[
                    (population_dims_df["dimension"] == dim) &
                    (population_dims_df["caso"] == case)
                ]
                percentiles_total_dims[dim][case] = calculate_percentil(
                    filtered["avg_score"].values, score[case]
                )
    
    # Calcular percentiles de subdimensiones
    for subdim, score in patient_subdimensions_scores.items():
        if subtest not in ["criterios_diagnosticos", "diagnostico_diferencial"]:
            filtered_data = population_subdims_df[population_subdims_df["subdimension"] == subdim]["avg_score"].values
            percentiles_total_subdims[subdim] = calculate_percentil(filtered_data, score)
        elif "criterios_diagnosticos" in subtest:
            casos = population_subdims_df["caso"].unique()
            percentiles_total_subdims[subdim] = {}
            for case in casos:
                filtered = population_subdims_df[
                    (population_subdims_df["subdimension"] == subdim) &
                    (population_subdims_df["caso"] == case)
                ]
                percentiles_total_subdims[subdim][case] = calculate_percentil(
                    filtered["avg_score"].values, score[case]
                )

    #4. Guardar los percentiles en la base de datos (solo si no existen ya)
    try:
        supabase = get_supabase()
        
        # Verificar si ya existen percentiles para este subtest (usar test_instance_id y subtest como clave)
        existing = supabase.table("subtest_percentiles").select("test_instance_id").eq("test_instance_id", id).eq("subtest", subtest).execute()
        
        if not existing.data:
            # Solo insertar si no existen
            # Usar los nombres de columnas correctos según la estructura de la BD
            print(f"Insertando percentiles para {subtest} (test_instance_id: {id})")
            print(f"Dimensiones: {list(percentiles_total_dims.keys())}")
            print(f"Subdimensiones: {list(percentiles_total_subdims.keys())}")
            supabase.table("subtest_percentiles").insert({
                "test_instance_id": id,
                "subtest": subtest,
                "dimension_percentiles": percentiles_total_dims,
                "subdimension_percentiles": percentiles_total_subdims,
            }).execute()
            print(f"✅ Percentiles insertados exitosamente para {subtest}")
        else:
            # Actualizar si ya existen
            print(f"Actualizando percentiles para {subtest} (test_instance_id: {id})")
            supabase.table("subtest_percentiles").update({
                "dimension_percentiles": percentiles_total_dims,
                "subdimension_percentiles": percentiles_total_subdims,
            }).eq("test_instance_id", id).eq("subtest", subtest).execute()
            print(f"✅ Percentiles actualizados exitosamente para {subtest}")
    except Exception as e:
        print(f"❌ Error al guardar percentiles para {subtest}: {e}")
        import traceback
        traceback.print_exc()
        raise

    #5. Retornar los percentiles calculados
    return percentiles_total_dims, percentiles_total_subdims

def ensure_percentiles_calculated_for_subtest(subtest: str, test_instance_id: str, limit: int = 10000):
    """
    Calcula y guarda los percentiles para un subtest si no existen.
    Esta función es idempotente: solo calcula si no existen percentiles guardados.
    
    Args:
        subtest: Nombre del subtest
        test_instance_id: ID de la instancia del test
        limit: Límite de datos poblacionales a cargar
        
    Returns:
        bool: True si se calcularon/actualizaron percentiles, False si ya existían y no se modificaron
    """
    try:
        supabase = get_supabase()
        
        # Verificar si ya existen percentiles
        existing = supabase.table("subtest_percentiles").select("*").eq("test_instance_id", test_instance_id).eq("subtest", subtest).execute()
        
        if existing.data:
            # Ya existen percentiles, verificar que tengan datos válidos
            row = existing.data[0]
            dims = row.get("dimension_percentiles") or row.get("percentiles_dimensions")
            subdims = row.get("subdimension_percentiles") or row.get("percentiles_subdimensions")
            
            # Si tienen datos válidos (no None y no vacío), no recalcular
            if (dims and (isinstance(dims, dict) and len(dims) > 0)) or (subdims and (isinstance(subdims, dict) and len(subdims) > 0)):
                print(f"Percentiles ya existen para {subtest}, no se recalcularán")
                return False
            else:
                print(f"Percentiles existen pero están vacíos para {subtest}, se recalcularán")
        
        # No existen o están vacíos, calcularlos
        postsubtest_fixed_percentiles_calculations(subtest, test_instance_id, limit)
        return True
        
    except Exception as e:
        print(f"Error al calcular percentiles para {subtest}: {e}")
        import traceback
        traceback.print_exc()
        return False

def ensure_percentiles_calculated_for_all_completed_subtests(test_instance_id: str, limit: int = 10000):
    """
    Calcula y guarda los percentiles para todos los subtests completados que no tengan percentiles guardados.
    
    Args:
        test_instance_id: ID de la instancia del test
        limit: Límite de datos poblacionales a cargar
        
    Returns:
        dict: Diccionario con el estado de cada subtest procesado
    """
    try:
        supabase = get_supabase()
        
        # Obtener subtests completados desde subtest_completion
        response = supabase.table("subtest_completion").select("subtest").eq("test_instance_id", test_instance_id).eq("is_subtest_complete", True).execute()
        
        completed_subtests = [row["subtest"] for row in response.data]
        
        results = {}
        for subtest in completed_subtests:
            results[subtest] = ensure_percentiles_calculated_for_subtest(subtest, test_instance_id, limit)
        
        return results
        
    except Exception as e:
        print(f"Error al calcular percentiles para todos los subtests: {e}")
        import traceback
        traceback.print_exc()
        return {}