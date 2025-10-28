import openai
import os
import dotenv
from openai import OpenAI
import json
dotenv.load_dotenv()
import streamlit as st

def format_dict_to_string(dict: dict):
    return "\n".join([f"- {k}: {v}" for k, v in dict.items()])

#---------------------------------------------------------- PROMPTS POR SUBTEST ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------
def set_prompt_factores_agudizantes_y_atenuantes(
    dict_percentiles_dimensions: dict,
    dict_percentiles_subdimensions: dict, 
    dimention_percentiles_by_demographics_group: dict,
    patient_answers: dict,
    patient_demographics: dict):
    prompt_factores_agudizantes_y_atenuantes = f"""
        <Contexto>
        El test de factores agudizantes y atenuantes es un test de personalidad que busca identificar  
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
        (Pondremos aquí la comparación con mismo grupo de edad y sexo y de ser posible (por cantidad de datos mismo NSE))

        Percentiles para riesgo de falso positivo:
        {format_dict_to_string(dimention_percentiles_by_demographics_group["agudizante"])}
        
        Percentiles para riesgo de falso negativo:    
        {format_dict_to_string(dimention_percentiles_by_demographics_group["atenuante"])}

        Demograficos del paciente:
        {format_dict_to_string(patient_demographics)}
        </Paciente>
        """
    return prompt_factores_agudizantes_y_atenuantes

def set_prompt_criterios_diagnosticos(
    dict_percentiles_dimensions: dict,
    dict_percentiles_subdimensions: dict, 
    dimention_percentiles_by_demographics_group: dict,
    patient_answers: dict,
    patient_demographics: dict):
    prompt_criterios_diagnosticos = f"""
        <Contexto>
        El test de criterios diagnosticos investiga cada uno de los criterios diagnósticos del DSM-5.
        </Contexto>
        <Respuesta>

        </Respuesta>

         <wordcloud hiperactividad>
        Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
        por ejemplo:
        {{
            "dificultad para esperar": 30, 
            "fidgeting": 80,
        }}
        incluye aproximadamente 45 palabras o conceptos.
        </wordcloud hiperactividad>

        <wordcloud inatención>
        Usando las conclusiones y tambien los percentiles, genera un dict donde el key sea la palabra o concepto y el value un valor subjetivo de 1 al 100 pero aproximado con la info que te danlos percentiles
        por ejemplo:
        {{
            "dificultad al seguir conversaciones": 30, 
            "falta de concentracion": 80,
        }}
        incluye aproximadamente 45 palabras o conceptos.
        </wordcloud inatención>

        <Formato de respuesta>
        Devuelve un json.
        El json debe tener las siguientes claves:
        - "comentario_para_hiperactividad":str
        - "comentario_para_inatencion": str
        - "comentario_para_hiperactividad_por_area_de_vida": str
        - "comentario_para_inatencion_por_area_de_vida": str
        - "comentario_para_sintomas_que_estan_presentes_desde_la_infancia": str
        - "comentario_para_sintomas_que_estan_presentes_actualmente": str
        - "conclusiones_contrastando_lo_que_pasaba_en_infancia_y_actualmente": str
        - "conclusiones": str
        - "recomendaciones": str
        - "Informe para el especialista": str
        - "wordcloud": dict[str, int]
        </Formato de respuesta>

        <Info del paciente>
        RESPUESTAS DEL PACIENTE A LAS PREGUNTAS DEL TEST:
        {format_dict_to_string(patient_answers)}
        
        <Criterios diagnosticos>        
        SITUACION DEL PACIENTE CON RESPECTO A SU MISMO GRUPO POBLACIONAL:
        (Pondremos aquí la comparación con mismo grupo de edad y sexo y de ser posible (por cantidad de datos mismo NSE))
        Percentiles para inatención:
        {format_dict_to_string(dimention_percentiles_by_demographics_group["inatencion"])}
        
        Percentiles para hiperactividad:    
        {format_dict_to_string(dimention_percentiles_by_demographics_group["hiperactividad"])}

        Demograficos del paciente:
        {format_dict_to_string(patient_demographics)}
        </Info del paciente>
    """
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