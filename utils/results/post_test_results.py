#TODO's
#obtener los percentiles fijos que se usarán oara los llms
#noramlización intra-paciente
#aqui movemos la llamada al LLM ya con los datos fijos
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
    # 1. Cargar datos del paciente
    patient_dimensions_scores, patient_subdimensions_scores, patient_dimensions_scores_by_spheres, patient_subdimensions_scores_by_spheres, patient_demographics = fetch_scores(subtest, id)
    patient_demographics = {k:normalize_string(v) for k, v in patient_demographics.items() if v is not None} #TODO desde el principio normalizar esta data (desde la entrada a la BD)

    
    # 2. Cargar datos poblacionales
    population_dims_df, population_subdims_df, population_dims_df_by_spheres, population_subdims_df_by_spheres = fetch_population_scores(subtest, limit=limit)
    
    # 3. Filtrar datos poblacionales con los filtros aplicados
    demographics_in_filters_total = {} #aqui poner le dict para que no filtre nada
    filtered_dims_df, filtered_subdims_df = filter_population_data_by_demographics_for_subtest(subtest, population_dims_df, population_subdims_df, demographics_in_filters_total)

    #4. Calcular percentiles vs. población total
    percentiles_total_dims = calculate_dims_percentiles_for_subtest(subtest, filtered_dims_df, demographics_in_filters_total, patient_demographics, patient_dimensions_scores)
    percentiles_total_subdims = calculate_subdims_percentiles_for_subtest(subtest, filtered_subdims_df, demographics_in_filters_total, patient_demographics, patient_subdimensions_scores)

    #5. Calcular percentiles vs. misma edad, sexo y pais
    demographics_in_filters_age_sex_country = {
        "age": patient_demographics["age"],
        "sex": patient_demographics["sex"],
        "country": patient_demographics["country"]
    }#TODO verificar este diccionario
    filtered_dims_df_age_sex_country, filtered_subdims_df_age_sex_country = filter_population_data_by_demographics_for_subtest(subtest, population_dims_df, population_subdims_df, demographics_in_filters_age_sex_country)
    percentiles_age_sex_country_dims = calculate_dims_percentiles_for_subtest(subtest, filtered_dims_df_age_sex_country, demographics_in_filters_age_sex_country, patient_demographics, patient_dimensions_scores)
    percentiles_age_sex_country_subdims = calculate_subdims_percentiles_for_subtest(subtest, filtered_subdims_df_age_sex_country, demographics_in_filters_age_sex_country, patient_demographics, patient_subdimensions_scores)

    #6. Guardar los percentiles en la base de datos
    supabase = get_supabase()
    supabase.table("subtest_percentiles").insert({
        "test_instance_id": id,
        "subtest": subtest,
        "percentiles_dimensions": percentiles_total_dims,
        "percentiles_subdimensions": percentiles_total_subdims,
    })
    #7. Guardar en session_state los percentiles

    #8. Retornar los percentiles
    return percentiles_total_dims, percentiles_total_subdims, percentiles_age_sex_country_dims, percentiles_age_sex_country_subdims