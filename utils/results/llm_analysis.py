import openai
import os
import dotenv
from openai import OpenAI
import json
dotenv.load_dotenv()
import streamlit as st
from utils.db_utilities import run_query_with_params
from utils.dependencies import get_supabase
from wordcloud import WordCloud
from datetime import datetime
def get_dict_depth(d, current_depth: int = 0) -> int:
    """
    Calcula la profundidad máxima de un diccionario anidado.
    Maneja casos donde el input puede no ser un diccionario.
    """
    if not isinstance(d, dict) or not d:
        return current_depth
    
    max_depth = current_depth
    for v in d.values():
        if isinstance(v, dict) and v:  # Solo procesar dicts no vacíos
            depth = get_dict_depth(v, current_depth + 1)
            max_depth = max(max_depth, depth)
    
    return max_depth

def format_value_to_string(value):
    """
    Convierte un valor a string de forma segura.
    Maneja None, float, int, str, list, dict, etc.
    """
    if value is None:
        return "N/A"
    elif isinstance(value, (float, int)):
        # Formatear números de forma legible
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)
    elif isinstance(value, bool):
        return str(value)
    elif isinstance(value, (list, tuple)):
        # Formatear listas como texto separado por comas
        return ", ".join(str(format_value_to_string(item)) for item in value)
    elif isinstance(value, dict):
        # Si es un dict, formatearlo recursivamente
        return format_dict_to_string(value)
    else:
        return str(value)

def format_dict_to_string(data_dict, depth: int = 0, max_depth: int = None):
    """
    Formatea un diccionario a string, manejando estructuras anidadas de forma robusta.
    - Verifica que el input sea un diccionario
    - Si un valor es otro dict, lo formatea recursivamente como parte de un párrafo
    - Detecta automáticamente la profundidad máxima del diccionario
    - Si la profundidad máxima es > 3, reemplaza llaves por paréntesis
    - Al final, elimina todas las llaves del resultado
    - Maneja valores None, float, int, str, list, etc.
    """
    # Verificar que el input sea un diccionario
    if not isinstance(data_dict, dict):
        # Si no es un dict, formatearlo como valor simple
        return format_value_to_string(data_dict)
    
    # Si el diccionario está vacío, retornar string vacío
    if not data_dict:
        return ""
    
    # Detectar profundidad máxima solo en la primera llamada
    if max_depth is None:
        max_depth = get_dict_depth(data_dict)
    
    result_lines = []
    
    for k, v in data_dict.items():
        # Formatear la clave de forma segura
        key_str = str(k) if k is not None else "N/A"
        
        if isinstance(v, dict) and v:  # Solo procesar dicts no vacíos
            # Si el valor es un dict, formatearlo recursivamente
            nested_str = format_dict_to_string(v, depth + 1, max_depth)
            result_lines.append(f"- {key_str}:")
            # Indentar el contenido anidado
            if nested_str:  # Solo agregar si hay contenido
                indented_nested = "\n".join([f"  {line}" for line in nested_str.split("\n") if line.strip()])
                if indented_nested:
                    result_lines.append(indented_nested)
        elif isinstance(v, dict) and not v:
            # Dict vacío
            result_lines.append(f"- {key_str}: (vacío)")
        else:
            # Formatear el valor de forma segura
            value_str = format_value_to_string(v)
            result_lines.append(f"- {key_str}: {value_str}")
    
    result = "\n".join(result_lines)
    
    # Si la profundidad máxima detectada es > 3, reemplazar llaves por paréntesis
    if max_depth > 3:
        result = result.replace("{", "(").replace("}", ")")
    
    # Al final, eliminar todas las llaves que puedan quedar
    result = result.replace("{", "").replace("}", "")
    
    return result

def fetch_commented_questions_cd(subtest: str, test_instance_id: str, input_id = 'cd_4_v1')->dict:
    #nos conviene tomar el texto y la respuesta de la base de datos por si se quiere calcular y no esta en session_state
    #Primero vemos qué preguntas tienen respuesta y solo jalamos esas: juntamos pregunta con los comentario
    commented_questions_df = run_query_with_params(
        "SELECT q.text, a.response_text FROM questions q JOIN answers a ON q.id = a.question_id WHERE q.subtest = %s AND a.test_instance_id = %s AND a.input_id = %s AND a.response_text IS NOT NULL",
        {"subtest": subtest, "test_instance_id": test_instance_id, "input_id": input_id}
    )
    # Convertir DataFrame a lista de diccionarios
    commented_questions = commented_questions_df.to_dict('records')
    return {d["text"]: d["response_text"] for d in commented_questions}
#---------------------------------------------------------- PROMPTS POR SUBTEST ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------

#estructura de la respuesta del llm
prompt_output_structure = {
    "dims_analysis":{
        "criterios_diagnosticos":{ 
            "caso_infancia": str, 
            "caso_actual": str 
            },
        "factores_agudizantes_y_atenuantes": { 
            "comentario_para_atenuantes_en_general": str, 
            "comentario_para_agudizantes_en_general": str
            },
        "resultados_globales": { 
            "hiperactividad_actual_y_agudizantes": str,
            "hiperactividad_actual_y_atenuantes": str,
            "inatencion_actual_y_agudizantes": str,
            "inatencion_actual_y_atenuantes": str
        }
    },
    "subdimensions_analysis":{
        "criterios_diagnosticos":{ "caso_infancia": str, "caso_actual": str },
        "factores_agudizantes_y_atenuantes": { 
            "comentario_para_factores_agudizantes_relevantes": str, 
            "comentario_para_factores_atenuantes_relevantes": str
        },
        "resultados_globales": { 
            "criterios_positivos_actual_y_agudizantes": str,
            "criterios_positivos_actual_y_atenuantes": str,
            "criterios_negativos_actual_y_agudizantes": str,
            "criterios_negativos_actual_y_atenuantes": str
        }
    },
    "individual_answers_analysis":{
        "criterios_diagnosticos":{ "caso_infancia": str, "caso_actual": str },
        "factores_agudizantes_y_atenuantes": { "comentario_para_atenuantes_en_general": str, "comentario_para_agudizantes_en_general": str, "comentario_para_atenuantes_por_subdimension": str, "comentario_para_agudizantes_por_subdimension": str, "comentario_de_conclusiones_y_recomendaciones_para_el_paciente": str, "informe_para_el_especialista": str, "wordcloud": dict[str, int] }
    },
    "conclusion":{
        "comentario_para_atenuantes_en_general": str,
        "comentario_para_agudizantes_en_general": str,
    },
    "explanation_for_the_patient": str,
    "explanation_for_the_specialist": str,
    "recommendations_for_the_patient": str,
    "recommendations_for_the_specialist": str,
    "three_questions_for_the_patient": list[str],
    "subtest_wordclouds": {
        "criterios_diagnosticos": {
            "wordcloud__comentarios_del_paciente": dict[str, int],
            "wordcloud_infancia": dict[str, int],
            "wordcloud_actual": dict[str, int],
        },
        "factores_agudizantes_y_atenuantes": {
            "wordcloud_agudizantes": dict[str, int],
            "wordcloud_atenuantes": dict[str, int],
            "wordcloud_general": dict[str, int],
        },
    }

}

#---------------------------------------------------------- FUNCIONES PARA SETUPEAR PROMPTS ----------------------------------------------------------
def set_prompt_factores_agudizantes_y_atenuantes(
    dict_percentiles_dimensions: dict,
    dict_percentiles_subdimensions: dict, 
    dimensions_percentiles_by_demographics_group: dict,
    patient_answers: dict, #TODO: a poco si puse el texto de la pregunta y la respusta juntos?
    patient_demographics: dict):
    prompt_factores_agudizantes_y_atenuantes = f"""
        <Contexto>
        El test de factores agudizantes y atenuantes es un test que busca identificar  
        si una persona este en una situación done el tdah se puede estar escondiendo (alto en atenuantes = alta probabilidad de falsos negativos)
        o si mas bien está en una situación donde las dificultades, el contexto o como se siente actualmente le dificultan el funcionamiento
        al grado que puede pensar equivocadamente que tiene tdah (alto en agudizantes = alta probabilidad de falsos positivos).
        El test hace preguntas que no solo miden si se esta en riesgo de falso positivo o en riesgo de falso negativo, sino también
        segmenta por causas.
        
        </Contexto>

        <Respuesta>
        Comentarios:
        Analiza la situación del paciente y orienta acerca de si es más probable que tenga tdah o no. NO DES UN DIAGNÓSTICO!!!!
        Comenta acerca de sus resultados por subdimensiones.
        Recuerdale que para que estemos hablando de TDAH las dificultades deben presentarse desde la infancia y estar presentes en varias áreas de la vida.
        - No uses la palabra "agudizantes" ni "atenuantes" en la respuesta.
        - Si puedes decir "[factores|comorbilidades|situaciones|condiciones|etc.] que agravan síntomas", "[factores|comorbilidades|situaciones|condiciones|etc.] factores que enmascaran síntomas"
        - Responde en español
        - Dirigete al paciente, usa lenguaje coloquial y amigable.
        - Comenta las dimensiones y subdimensiones mas relevantes en percentiles sin mencionar los percentiles, en su lugar puedes decir "puntaje alto en [dimension|subdimension]" o "puntaje bajo en [dimension|subdimension]"
        - Te estoy dando las respuestas especificas del paciente, usa las respuestas del paciente para contextualizar la respuesta.
        - Cuando menciones un factor, situación o condición menciona porque suele confundir el diagnóstico de TDAH.
        Por ejemplo: 
                - "Un entorno poco exigente no genera malestar por lo que las personas que día a día realizan trabajos que consideran fáciles pueden enmascarar la presencia de TDAH."
                - "Si la persona sufre burnout, puede que su desmotivación o falta de energía no sean síntomas de TDAH, aquí principalmente los síntomas se presentan en el trabajo o la escuela."
                - "Si la persona tiene una inteligencia alta, puede que sus dificultades de atención no sean síntomas de TDAH, sino que el entorno no es estimulante por otro lado, la inteligencia puede enmascarar el TDAH"
                - "Si la persona pasa por periodos de hiperfoco muchos pensarán que para cosas que no le gustan también puede concentrarse"
                - "Si la persona es asertiva, puede estar enmascarando impulsividad o cambios de humor típicos del TDAH"
                - "Si la persona consume mucho contenido altamente dopaminergico puede presentar varios síntomas de TDAH que podrían estar dandonos un diagnóstico equivocado"
        Informe para el especialista:
        - Aqui si puedes hablar de percentiles pero mas como parte complementaria del texto.
        - Usa los factores con percentiles altos para sacar conclusiones y dar recomendaciones.
        - Resalta los factores que pueden causar confusión hacia un falso positivo o un falso negativo y propon criterios para hacer la distinción.
        </Respuesta>
        <wordcloud>
        Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
        por ejemplo:
        {{
            "baja autoestima": 30, 
            "entorno caotico": 80,
        }}
        incluye aproximadamente 45 palabras o conceptos.

        <Formato de respuesta>
        Devuelve un json.
        El json debe tener las siguientes claves:
        - "comentario_para_atenuantes_en_general":str
        - "comentario_para_agudizantes_en_general": str
        - "comentario_para_atenuantes_por_subdimension": str
        - "comentario_para_agudizantes_por_subdimension": str
        - "comentario_de_conclusiones_y recomendaciones_para_el_paciente": str
        - "Informe para el especialista": str
        - "wordcloud": dict[str, int]
        </Formato de respuesta>

        <Paciente>
        RESPUESTAS DEL PACIENTE A LAS PREGUNTAS DEL TEST:
        {format_dict_to_string(patient_answers)}

        <Factores agudizantes y atenuantes>
        SITUACION DEL PACIENTECON RESPECTO A LA POBLACIÓN GENERAL:
        {format_dict_to_string(dict_percentiles_dimensions)}
        {format_dict_to_string(dict_percentiles_subdimensions)}

        SITUACION DEL PACIENTE CON RESPECTO A SU MISMO GRUPO POBLACIONAL:      
        (Pondremos aquí la comparación con mismo grupo de edad y sexo.

        Percentiles para riesgo de falso positivo:
        {format_dict_to_string(dimensions_percentiles_by_demographics_group["agudizante"])}
        
        Percentiles para riesgo de falso negativo:    
        {format_dict_to_string(dimensions_percentiles_by_demographics_group["atenuante"])}

        Demograficos del paciente:
        {format_dict_to_string(patient_demographics)}
        </Paciente>
        """
    return prompt_factores_agudizantes_y_atenuantes

def set_prompt_comorbilidad_tp(
    dict_percentiles_dimensions: dict,
    dict_percentiles_subdimensions: dict, 
    dimensions_percentiles_by_demographics_group: dict,
    patient_answers: dict,
    patient_demographics: dict):
    """
    Función sencilla para crear el prompt de análisis LLM para comorbilidad_tp.
    Por ahora es básica, se puede expandir después.
    """
    prompt_comorbilidad_tp = f"""
        <Contexto>
        El test de comorbilidad de trastornos de personalidad evalúa la presencia de rasgos de personalidad
        que pueden estar relacionados con diferentes trastornos de personalidad. Este test ayuda a identificar
        patrones de personalidad que pueden influir en la presentación de síntomas y en el diagnóstico diferencial.
        </Contexto>

        <Respuesta>
        Analiza los resultados del paciente en las diferentes dimensiones de personalidad.
        - Responde en español
        - Dirígete al paciente, usa lenguaje coloquial y amigable
        - Comenta las dimensiones más relevantes sin mencionar percentiles directamente
        - Usa las respuestas del paciente para contextualizar
        - NO des un diagnóstico, solo proporciona información orientativa
        </Respuesta>

        <Formato de respuesta>
        Devuelve un json con las siguientes claves:
        - "resumen_general": str - Resumen general de los resultados
        - "dimensiones_relevantes": str - Comentario sobre las dimensiones más relevantes
        - "recomendaciones": str - Recomendaciones generales para el paciente
        - "informe_especialista": str - Informe técnico para el especialista (puede incluir percentiles)
        </Formato de respuesta>

        <Paciente>
        RESPUESTAS DEL PACIENTE:
        {format_dict_to_string(patient_answers)}

        PERCENTILES DE DIMENSIONES:
        {format_dict_to_string(dict_percentiles_dimensions)}

        PERCENTILES DE SUBDIMENSIONES:
        {format_dict_to_string(dict_percentiles_subdimensions)}

        DEMOGRÁFICOS:
        {format_dict_to_string(patient_demographics)}
        </Paciente>
        """
    return prompt_comorbilidad_tp

def set_prompt_criterios_diagnosticos( #TODO: despues poner los percentiles para sexo y grupo de edad
    id, 
    subtest,
    dict_percentiles_dimensions: dict,
    dict_percentiles_subdimensions: dict, 
    patient_demographics: dict,
    comments_structure_input_id: str = 'cd_4_v1'):
    prompt_criterios_diagnosticos = f"""
        <Contexto>
        El test de criterios diagnosticos investiga cada uno de los criterios diagnósticos del DSM-5. Cada reactivo se investiga para el momento actual y para la infancia y se puntua de manera independiente.
        Puntajes tanto para actual como para infancia:
        - Nunca: 0
        - Raramente: 1
        - A veces: 2
        - Frecuentemente: 3
        - Muy frecuentemente: 4
        En ocaciones el usuario no recuerda si hacia algo en la infancia, en ese caso se le da valor de 1.
        Tambien, dentro de cada reactivo se le da espacio al paciente para que comente en texto libre sobre el tema.
        </Contexto>
        <Respuesta>
        La respuesta debe ser en español. NO DES UN DIAGNÓSTICO!!!! Todo dilo en terminos de percentiles y probabilidad. Recuerda que el TDAH tiene una prevalencia de 5-10% en la población general.
        Así que si los percentiles estan en el 90-100 de la población general, es muy probable que el paciente tenga TDAH. Por otro lado, la poblacion que analizamos puede tener una prevalencia mayor, 
        por tanto si alguien esta por debajo del percentil 90 no significa que no tenga TDAH.
        Al paciente no le hables de percentiles a menos que su nivel de estudios sea universitario o superior. De lo contrario di "por arriba de la media", "muy por arriba de la media", etc
        Destaca los rasgos que mas se presentan siempre contrastando con los comentarios del paciente.
        Todas las secciones deben de ser dirigidas al paciente con un lenguaje coloquial, amigable y empatico.
        Todo lo que sea tecnico va en reporte para el especialista, aqui si hablas del paciente en tercera persona.
        Incluyo los demograficos del paciente para que puedas dar ejemplos que vayan de acuerdo a su demografía y a su ocupación.
        </Respuesta>

        <wordcloud_experiencia_del_usuario>
        Para esta parte quiero que tomes los comentarios del paciente dentro del reactivo pero que trates de ir mas allá.
        Usando los comentarios del paciente a cada reactivo, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
        por ejemplo:
        {{
            "Sentimiento de incomprensión": 30, 
            "Frustración en la escuela": 80,
            "Bueno para los deportes": 50,
        }}
        incluye aproximadamente 45 palabras o conceptos.
        </wordcloud_experiencia_del_usuario>

        <wordcloud_conclusiones_de_inatención_e_hiperactividad_para_momento_actual>
        Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
        por ejemplo:
        {{
            "dificultad al seguir conversaciones": 30, 
            "falta de concentracion": 80,
        }}
        incluye aproximadamente 45 palabras o conceptos.
        </wordcloud_conclusiones_de_inatención_e_hiperactividad_para_momento_actual>

        <wordcloud_conclusiones_de_inatención_e_hiperactividad_para_infancia>
        Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
        por ejemplo:
        {{
            "dificultad al seguir conversaciones": 30, 
            "falta de concentracion": 80,
        }}
        incluye aproximadamente 45 palabras o conceptos.
        </wordcloud_conclusiones_de_inatención_e_hiperactividad_para_infancia>

        <Formato de respuesta>
        Devuelve un json.
        El json debe tener las siguientes claves:
        - "comentario_para_hiperactividad":str
        - "comentario_para_inatencion": str
        - "comentario_para_sintomas_que_estan_presentes_desde_la_infancia": str
        - "comentario_para_sintomas_que_estan_presentes_actualmente": str
        - "conclusiones_contrastando_lo_que_pasaba_en_infancia_y_actualmente": str
        - "conclusiones": str
        - "recomendaciones": str
        - "Informe para el especialista": str
        - "wordcloud_experiencia_del_usuario": dict[str, int]
        - "wordcloud_conclusiones_de_inatención_e_hiperactividad_para_momento_actual": dict[str, int]
        - "wordcloud_conclusiones_de_inatención_e_hiperactividad_para_infancia": dict[str, int]
        </Formato de respuesta>

        <Info del paciente>
        RESPUESTAS DEL PACIENTE A LAS PREGUNTAS DEL TEST:
        {format_dict_to_string(fetch_commented_questions_cd(subtest, id, input_id = comments_structure_input_id))}
        
        <Criterios diagnosticos>        
        SITUACION DEL PACIENTE CON RESPECTO A EL TOTAL DE LA POBLACIÓN:
        
        {format_dict_to_string(dict_percentiles_dimensions)}  
        {format_dict_to_string(dict_percentiles_subdimensions)}  

        Demograficos del paciente:
        {format_dict_to_string(patient_demographics)}
        </Info del paciente>
    """
    return prompt_criterios_diagnosticos
#-------------------------------------------------------- POMPTS PARA ANÁLSIIS GENERAL ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------
def set_prompt_analysis_general(
    id, 
    subtests = ["criterios_diagnosticos", "factores_agudizantes_y_atenuantes"],
    patient_demographics = {},
    patient_habits = {},
    patient_history = {},
    patient_comorbilities = {}):
    supabase = get_supabase()
    percentiles_results = supabase.table("subtest_percentiles").select("subtest, dimension_percentiles, subdimension_percentiles").eq("test_instance_id", id).execute().data
    percentiles_results_dict = {d["subtest"]: {"dimension_percentiles":d["dimension_percentiles"], "subdimension_percentiles": d["subdimension_percentiles"]} for d in percentiles_results}
    
    llm_analysis = {}
    all_wordclouds = {}
    #juntar todos los analisis de los subtests y los wordclouds de los subtest pero en diccionarios diferentes
    for subtest in subtests:
        llm_analysis[subtest] = supabase.table("llm_analysis").select("subtest, resultj").eq("test_instance_id", id).eq("subtest", subtest).execute().data
        resultj = llm_analysis[subtest][0]["resultj"]
        resultj = resultj.replace("```json", "").replace("```", "")
        resultj = json.loads(resultj)
        wordcloud_keys = [key for key in resultj.keys() if key.startswith("wordcloud_")]
        llm_analysis[subtest] = {key: resultj[key] for key in resultj.keys() if key not in wordcloud_keys}
        all_wordclouds.update({key: resultj[key] for key in wordcloud_keys})
    prompt_analysis_general = f"""
    <Contexto>
    Te estoy proporcionando las conclusiones de dos tests realizados a un paciente. El primero explora que tanto cumple cada uno de los criterios diagnósticos del DSM-5.
    Tanto para inatención
    Inatención:
    A: Falta de atención al detalle
    B: Dificultad para mantener la atención"
    C: Parece no escuchar
    D: No sigue instrucciones o no termina tareas
    E: Dificultad para organizar tareas y actividades
    F: Desorganización
    G: Pérdida de objetos
    H: Inatención por estímulos externos
    I: Olvida actividades cotidianas

    Como hiperactividad / impulsividad:
    A: Movimiento excesivo en su lugar
    B: Se levanta cuando debería permanecer sentado
    C: Inquietud física inapropiada
    D: Dificultad para seguir actividades recreativas
    E: Actúa como si tuviera un motor
    F: Habla en exceso
    G: Responde antes de que se terminen las preguntas
    H: Dificultad para esperar turno
    I: Interrumpe o se inmiscuye
    El segundo explora el contexto del paciente dividiento en factores agudizantes (que aumentan el riesgo de falso positivo o hacen los síntomas de TDAH mas visibles) y atenuantes (que disminuyen el riesgo de falso negativo o hacen los síntomas de TDAH mas difíciles de identificar).
    Estos estan segmentados en las siguientes dimensiones:
    Agudizantes: Dificultades de aprendizaje, Estructura de crianza, Alta emocionalidad, Trastornos afectivos, Baja autoestima, malos habitos o falta de disciplina, hiperfoco orientado desfavorablemente,,
    falta de apoyos, ansiedad, ambiente desfavorable o caotico, trauma, malos habitos o condiciones de salud, ambiente altamente exigente, consumo de sustancias, falta de motivación.
    Atenuantes: Buena estructura en la crianza, disciplina y buenos habitos, hiperfoco orientado favorablemente, apoyo del entorno, persona perfeccionista o autoexigente, motivado, habilidades para masking social, 
    alta inteligencia.
    </Contexto>
    <Respuesta>
    La respuesta debe ser en español. NO DES UN DIAGNÓSTICO EXPLICITO AL PACIENTE PERO TU SI OBTEN UNO!!!! 
    Para tu saber si el paciente adulto tiene TDAH necesita cumplir con al menos 5 criterios de inatención O 5 criterios de hiperactividad / impulsividad (y estos últimos deben diferenciarse 
    de un comportamiento opositor).
    Si un criterio tiene un percentil por arriba de 60% da ese criterio como positivo pero tambien tiene que estar presente desde la infancia (al menos percentil 50).
    Concluye si su TDAH es inatento, hiperactivo o combinado.
    - Di que tipo de TDAH podría ser mas probable en su caso y que información de la sintomatología del paciente ayuda a confirmar o descartar el diagnóstico.
    - Tomando en cuenta como se ven en esta persona lso agudizantes y los atenuantes menciona como se ve esta afeccion en adultos de su edad y sexo.
    - Recuerda que las mujeres tienden a tener mas estrategias de enmascaramiento pero no caigas en estereotipos de género.
    - Si consideras que tiene TDAH recomiendo de forma prioritaria evaluarlo con un especialista.
    - Si puede que tenga TDAH por lo que reporta en la infancia pero actualmente no presenta los síntomas propon quedar al pendiente de en que situaciones se manifiesta.
    - Si la persona presenta muchos síntoma de TDAH pero los criterios no estan desde la infancia propon verificar con padres o cuidadores y evaluar otros diagnosticos: menciona los 4 mas probables segun
    la sintomatología particular del paciente.
    - Si la persona tiene muchos síntomas, no estan en la infancia y tiene muchos factores agudizantes en percentiles altos explica como estos factores producen esos síntomas.
     
    Al paciente no le hables de percentiles a menos que su nivel de estudios sea universitario o superior e incluso en ese caso usalos poco. De lo contrario di "por arriba de la media", "muy por arriba de la media", etc
    Destaca los rasgos que mas se presentan siempre contrastando con los comentarios del paciente.
    Aporta datos curiosos e interesantes que ayuden a contextualizar la respuesta o que sean de útilidad para el paciente como forma de mantener su atención.
    Todas las secciones deben de ser dirigidas al paciente con un lenguaje coloquial, amigable y empatico.
    Todo lo que sea tecnico va en reporte para el especialista, aqui si habras del paciente en tercera persona.
    </Respuesta>
    <wordcloud_relacion_entre_criterios_diagnosticos_y_factores_agudizantes_y_atenuantes>
    Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
    por ejemplo:
    {{
        "dificultad al seguir conversaciones": 30, 
        "falta de concentracion": 80,
    }}
    incluye aproximadamente 45 palabras o conceptos.
    Aqui te dejo los wordclouds anteriores para que tengas mas contexto:
    {format_dict_to_string(all_wordclouds)}
    </wordcloud_relacion_entre_criterios_diagnosticos_y_factores_agudizantes_y_atenuantes>  
    <wordcloud_conclusiones_y_recomendaciones_para_el_paciente>
    Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
    por ejemplo:
    {{
        "dificultad al seguir conversaciones": 30, 
        "falta de concentracion": 80,
    }}
    incluye aproximadamente 45 palabras o conceptos.
     Aqui te dejo los wordclouds anteriores para que te inspires
    {format_dict_to_string(all_wordclouds)}
    </wordcloud_conclusiones_y_recomendaciones_para_el_paciente>
    <wordcloud_informe_para_el_especialista>
    Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
    por ejemplo:
    {{
        "dificultad al seguir conversaciones": 30, 
        "falta de concentracion": 80,
    }}
    incluye aproximadamente 45 palabras o conceptos.
    </wordcloud_informe_para_el_especialista>
    <Formato de respuesta>
    Devuelve un json.
    El json debe tener las siguientes claves:
    - criterios_positivos: list[str]
    - criterios_negativos: list[str]
   - relacion_entre_criterios_diagnosticos_y_factores_agudizantes_y_atenuantes: str
   - conclusiones_y_recomendaciones_para_el_paciente: str
   - informe_para_el_especialista: str
   - unanswered_questions: list[str]
   - wordcloud_relacion_entre_criterios_diagnosticos_y_factores_agudizantes_y_atenuantes: dict[str, int]
   - wordcloud_conclusiones_y_recomendaciones_para_el_paciente: dict[str, int]
   - wordcloud_informe_para_el_especialista: dict[str, int]
    </Formato de respuesta>

    <Resultados en texto de los subtests>
    {format_dict_to_string(llm_analysis)}
    </Resultados en texto de los subtests>
    
    <Info del paciente>
    Resultados de los tests en percentiles:
    {format_dict_to_string(percentiles_results_dict)}
    Demograficos del paciente:
    {format_dict_to_string(patient_demographics)}
    </Info del paciente>
    <Habitos del paciente>
    Habitos del paciente:
    {format_dict_to_string(patient_habits)}
    </Habitos del paciente>
    <Historia del paciente>
    Historia del paciente:
    {format_dict_to_string(patient_history)}
    </Historia del paciente>
    <Comorbilidades del paciente>
    Comorbilidades del paciente:
    {format_dict_to_string(patient_comorbilities)}
    """
    return prompt_analysis_general



#---------------------------------------------------------- FUNCIONES GENERALES PARA LLM ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

def analyze_results_with_stream(prompt: str, model: str = "gpt-5-2025-08-07", params = {}):
    #prompt = prompt.format(**params)
    response = client.chat.completions.create(
        stream=True,
        model=model,
        messages=[
            {"role": "system", "content": prompt}
        ]
    )
    
    full_response = ""
    message_placeholder = st.empty()
    
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            full_response += chunk.choices[0].delta.content
            message_placeholder.write(full_response)
    
    return full_response

def analyze_results(prompt: str, model: str = "gpt-5-2025-08-07", params = {}):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )
    
    content = remove_markdown_code_blocks(response.choices[0].message.content)
    
    return json.loads(content)

def remove_markdown_code_blocks(content: str):
    if content.startswith("```"):
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]  # Remove ```json
        elif content.startswith("```"):
            content = content[3:]  # Remove ```
        
        if content.endswith("```"):
            content = content[:-3]  # Remove trailing ```
    return content

def show_llm_response(subtest: str, id: str, parameters: dict, prompt_for_llm: str):    
    with st.spinner("Analizando resultados con LLM..."):
        if "interpretation" not in st.session_state[subtest] or st.session_state[subtest]["interpretation"] is None:
            # primero buscarlo en la tabla llm_analysis
            supabase = get_supabase()
            test_instance_id = id
            response = supabase.table("llm_analysis").select("resultj").eq("test_instance_id", test_instance_id).eq("subtest", subtest).execute()
            if response.data:
                st.session_state[subtest]["interpretation"] = json.loads(response.data[0]["resultj"])
            else:
                model = "gpt-5-2025-08-07"
                st.session_state[subtest]["interpretation"] = analyze_results(prompt_for_llm, model=model)
                
                analysis_row = {
                    "test_instance_id": id,
                    "subtest": subtest, 
                    "resultj": json.dumps(st.session_state[subtest]["interpretation"]),
                    "model_used": model,
                    "prompt": prompt_for_llm,
                    "parameters": {},
                    "created_at": datetime.now().isoformat()
                }
                supabase.table("llm_analysis").insert(analysis_row).execute()
    
    # Mostrar la interpretación (ya viene como dict)
    if st.session_state[subtest].get("interpretation"):
        for key, value in st.session_state[subtest]["interpretation"].items():
            if "wordcloud" not in key:
                st.markdown(f"### {key.replace('_', ' ').title()}")
                st.markdown(value)
            else:
                st.markdown("---")
                wc_dict = value
                wc = WordCloud(width=800, height=400, background_color='white').fit_words(wc_dict)
                st.image(wc.to_array(), use_container_width=True)

def fetch_intelligence_score(test_instance_id: str):
    """Obtiene el score de inteligencia desde la BD."""
    try:
        supabase = get_supabase()
        response = supabase.table("inteligence_scores").select("*").eq("test_instance_id", test_instance_id).execute()
        if response.data:
            return response.data[0].get("absolute_score")
        return None
    except Exception as e:
        print(f"Error al obtener score de inteligencia: {e}")
        return None

def fetch_all_subtest_results_from_db(test_instance_id: str):
    """Obtiene todos los resultados de análisis LLM de los subtests desde la BD."""
    try:
        supabase = get_supabase()
        response = supabase.table("llm_analysis").select("*").eq("test_instance_id", test_instance_id).execute()
        results = {}
        for row in response.data:
            subtest = row.get("subtest")
            if subtest and subtest != "global_result":  # Excluir el resultado global
                try:
                    results[subtest] = json.loads(row.get("resultj", "{}"))
                except:
                    results[subtest] = row.get("resultj", {})
        return results
    except Exception as e:
        print(f"Error al obtener resultados de subtests: {e}")
        return {}

def fetch_all_percentiles_from_db(test_instance_id: str):
    """Obtiene todos los percentiles de los subtests desde la BD."""
    try:
        supabase = get_supabase()
        response = supabase.table("subtest_percentiles").select("*").eq("test_instance_id", test_instance_id).execute()
        percentiles = {}
        for row in response.data:
            subtest = row.get("subtest")
            if subtest:
                # Usar los nombres correctos de las columnas (dimension_percentiles y subdimension_percentiles)
                # con fallback para compatibilidad hacia atrás
                dim_percentiles = row.get("dimension_percentiles") or row.get("percentiles_dimensions", {})
                subdim_percentiles = row.get("subdimension_percentiles") or row.get("percentiles_subdimensions", {})
                
                # Solo agregar si hay datos válidos
                if dim_percentiles or subdim_percentiles:
                    percentiles[subtest] = {
                        "dimensions": dim_percentiles,
                        "subdimensions": subdim_percentiles
                    }
        return percentiles
    except Exception as e:
        print(f"Error al obtener percentiles: {e}")
        import traceback
        traceback.print_exc()
        return {}

def set_prompt_global_result(test_instance_id: str):
    """
    Crea un prompt para análisis global usando datos de todos los tests desde la BD.
    Incluye el score de inteligencia y resultados de todos los subtests.
    """
    # Obtener datos desde la BD
    intelligence_score = fetch_intelligence_score(test_instance_id)
    subtest_results = fetch_all_subtest_results_from_db(test_instance_id)
    percentiles = fetch_all_percentiles_from_db(test_instance_id)
    
    # Obtener demográficos
    from utils.results.fetch_data import fetch_patient_demographics
    try:
        demographics = fetch_patient_demographics(test_instance_id)
    except:
        demographics = {}
    
    prompt_global = f"""
        <Contexto>
        Eres un especialista en psicología clínica que está analizando los resultados completos de una evaluación diagnóstica.
        Tienes acceso a los resultados de múltiples tests y subtests que evalúan diferentes aspectos del funcionamiento cognitivo,
        emocional y de personalidad. Tu tarea es hacer una conclusión general integrando toda esta información.
        </Contexto>

        <Datos del Paciente>
        DEMOGRÁFICOS:
        {format_dict_to_string(demographics)}
        </Datos del Paciente>

        <Score de Inteligencia>
        {"Score de inteligencia estimado: " + str(intelligence_score) + "/15" if intelligence_score is not None else "No se realizó test de inteligencia"}
        </Score de Inteligencia>

        <Resultados de Subtests>
        A continuación se presentan los resultados y análisis de cada subtest realizado:
        {format_dict_to_string(subtest_results)}
        </Resultados de Subtests>

        <Percentiles>
        Percentiles del paciente en diferentes dimensiones y subdimensiones:
        {format_dict_to_string(percentiles)}
        </Percentiles>

        <Instrucciones>
        Basándote en toda la información proporcionada:
        1. Haz una conclusión general sobre el perfil del paciente
        2. Integra los resultados de todos los tests de manera coherente
        3. Considera el score de inteligencia en el contexto de los otros resultados
        4. Identifica patrones consistentes o contradicciones entre los diferentes tests
        5. Proporciona recomendaciones generales basadas en el perfil completo
        6. NO des un diagnóstico definitivo, pero sí orientación clínica
        7. Responde en español, con lenguaje profesional pero accesible
        </Instrucciones>

        <Formato de Respuesta>
        Devuelve un JSON con las siguientes claves:
        - "resumen_ejecutivo": str - Resumen breve de los hallazgos principales
        - "perfil_completo": str - Descripción detallada del perfil del paciente integrando todos los tests
        - "patrones_identificados": str - Patrones consistentes o contradicciones encontradas
        - "consideraciones_clinicas": str - Consideraciones importantes para el diagnóstico diferencial
        - "recomendaciones_generales": str - Recomendaciones basadas en el perfil completo
        - "recomendaciones_para_especialista": str - Información técnica para el especialista
        </Formato de Respuesta>
        """
    return prompt_global

def generate_and_save_global_result(test_instance_id: str):
    """
    Genera el análisis global y lo guarda en la BD con subtest = "global_result".
    Retorna el prompt generado.
    """
    prompt = set_prompt_global_result(test_instance_id)
    
    # Generar análisis con LLM
    model = "gpt-5-2025-08-07"
    result = analyze_results(prompt, model=model)
    
    # Guardar en BD
    try:
        supabase = get_supabase()
        analysis_row = {
            "test_instance_id": test_instance_id,
            "subtest": "global_result",
            "resultj": json.dumps(result),
            "model_used": model,
            "prompt": prompt,
            "parameters": {},
            "created_at": datetime.now().isoformat()
        }
        supabase.table("llm_analysis").insert(analysis_row).execute()
        return result, prompt
    except Exception as e:
        print(f"Error al guardar resultado global: {e}")
        return result, prompt

def show_global_llm_response(id: str, parameters: dict = None, prompt_for_llm: str = None):
    """
    Muestra el análisis global. Si no existe, lo genera y guarda.
    """
    with st.spinner("Analizando resultados globales con LLM..."):
        if "global_result" not in st.session_state:
            st.session_state["global_result"] = {}
        if "interpretation" not in st.session_state["global_result"] or st.session_state["global_result"]["interpretation"] is None:
            # primero buscarlo en la tabla llm_analysis
            supabase = get_supabase()
            test_instance_id = id
            response = supabase.table("llm_analysis").select("resultj").eq("test_instance_id", test_instance_id).eq("subtest", "global_result").execute()
            if response.data:
                st.session_state["global_result"]["interpretation"] = json.loads(response.data[0]["resultj"])
            else:
                # Generar nuevo análisis
                if prompt_for_llm:
                    model = "gpt-5-2025-08-07"
                    st.session_state["global_result"]["interpretation"] = analyze_results(prompt_for_llm, model=model)
                else:
                    # Generar prompt automáticamente
                    result, prompt = generate_and_save_global_result(test_instance_id)
                    st.session_state["global_result"]["interpretation"] = result
                    prompt_for_llm = prompt
                
                # Guardar en BD si no se guardó ya
                if prompt_for_llm:
                    try:
                        analysis_row = {
                            "test_instance_id": id,
                            "subtest": "global_result", 
                            "resultj": json.dumps(st.session_state["global_result"]["interpretation"]),
                            "model_used": "gpt-5-2025-08-07",
                            "prompt": prompt_for_llm,
                            "parameters": {},
                            "created_at": datetime.now().isoformat()
                        }
                        supabase.table("llm_analysis").insert(analysis_row).execute()
                    except Exception as e:
                        print(f"Error al guardar: {e}")
    
    # Mostrar la interpretación (ya viene como dict)
    if st.session_state["global_result"].get("interpretation"):
        for key, value in st.session_state["global_result"]["interpretation"].items():
            if "wordcloud" not in key.lower():
                st.markdown(f"### {key.replace('_', ' ').title()}")
                st.markdown(value)
            else:
                st.markdown("---")
                wc_dict = value
                wc = WordCloud(width=800, height=400, background_color='white').fit_words(wc_dict)
                st.image(wc.to_array(), use_container_width=True)