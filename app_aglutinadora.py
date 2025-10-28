import streamlit as st
import uuid
from datetime import datetime, timedelta
import json
import os
import random
from datetime import datetime, timedelta
import uuid
import random
import streamlit as st
from supabase import create_client, Client
from collections import defaultdict

from utils.questions.saving import save_test_data_to_supabase, save_answer

# load test_instance data from supabase
from utils.questions.display import load_test_data_from_supabase_by_code, load_answers_from_supabase_by_code

#load questions and input structures from supabase
from utils.questions.display import initialize_questions_order, show_input_structure_from_db, vspace

#---------------------------------------------------- App  ----------------------------------------------------

# Títulos de secciones
sections = [
    "bienvenida",
    #"consentimiento",
    #"criterios_diagnosticos",
    #"resultados de criterios diagnosticos",
    "factores_agudizantes_y_atenuantes",
    #"resultados de factores agudizantes y atenuantes",
    #"funciones_ejecutivas",
    #"resultados de funciones ejecutivas",
    "diagnostico_diferencial",
    #"resultados de diagnostico diferencial",
    #"comorbilidad_tp",
    #"resultados de comorbilidad_tp",
    "resultados globales",
    #"acciones_sugeridas"
]
if "sections" not in st.session_state:
    st.session_state["sections"] = sections

#conforme vayamos evolucionando los tests necesitaran trazabilidad, saber qué preguntas tienen, estadísticos, etc.
subtests_ids = {
    "criterios_diagnosticos": "cd_v1",
    "factores_agudizantes_y_atenuantes": "fa_agud_aten_v1",
    "funciones_ejecutivas": "fe_v1",
    "diagnostico_diferencial": "dd_v1",
    "comorbilidad_tp": "tp_v1",
}
sections_seo =  {
    "bienvenida": "",
    "consentimiento": "Consentimiento",
    "criterios_diagnosticos": "",
    "factores_agudizantes_y_atenuantes": "",
    "funciones_ejecutivas": "",
    "diagnostico_diferencial": "Diagnóstico diferencial",
    "comorbilidad_tp": "Personalidad",
    "resultados": "Resultados",
    "acciones_sugeridas": "Acciones sugeridas"
}

spanish_to_boolean = {
    "Sí": True,
    "No": False
}

if "section_index" not in st.session_state:
    st.session_state.section_index = 0

from utils.navigation import next_section, previous_section

# Renderizado dinámico por sección
section = st.session_state["sections"][st.session_state.section_index]
titulo_centrado ="""
<style>
#mi-titulo {
  text-align: center;
}
</style>
< id="mi-titulo">
"""
titulo_centrado += f"## {sections_seo[section]}" + "</h1>"
#st.markdown(titulo_centrado, unsafe_allow_html=True)
#st.markdown(f"## {sections_seo[section]}")

# Asegurar que test_id esté inicializado aunque se regrese manualmente
if "test_id" not in st.session_state:
    st.session_state["test_id"] = "anonimo"
if "test_info" not in st.session_state:
    st.session_state["test_info"] = {}
#if "seed" not in st.session_state.test_info:
#    st.session_state.test_info["seed"] = random.randint(0, 1000000)
if "answers" not in st.session_state:
    st.session_state["answers"] = {}

st.sidebar.header("Código de recuperación")
if "test_id" in st.session_state and st.session_state.test_id != "anonimo":
    st.sidebar.write(f"Tu código de recuperación es: `{st.session_state['test_id'][:6]}`")
else:
    st.sidebar.write("")

# -----------------------------------------------------------BIENVENIDA ------------------------------------------------------------
# -----------------------------------
# INICIO DE SECCIÓN
# -----------------------------------
#TODO: aquí ya no guardamos en answers sino que hagamso un nuevo campo test para ser congruentes con la base de datos
if section == "bienvenida":
    from utils.welcome.input_data import welcome_page
    welcome_page(st.session_state["sections"])
# -----------------------------------------------------------SECCIÓN CONSENTIMIENTO ------------------------------------------------------------
elif section == "consentimiento":
    st.markdown("### Consentimiento informado")
    st.write("Al continuar aceptas que esta es una herramienta orientativa y no sustituye a un diagnóstico médico.")
    if st.button("Acepto y continúo"):
        st.session_state["consent_given"] = True
        next_section()
        st.rerun()

# -----------------------------------------------------------SONDEO DE HÁBITOS ------------------------------------------------------------

# -----------------------------------------------------------SECCIÓN CRITERIOS DIAGNÓSTICOS ------------------------------------------------------------
elif section == "criterios_diagnosticos":
    if "question_index_cd" not in st.session_state:
        st.session_state.question_index_cd = 0  #es un contador que no tiene nada q ver con los ids en la BD
    
    #el set de preguntas ahorita se esta cargando desde session_state.questions
    questions_set = st.session_state[section]["questions_ids"]
    question_id = questions_set[st.session_state.question_index_cd] 
    
    #TODO:barra de progreso con las preguntas ya contestadas


    #posteriormente las preguntas van a estar guardadas junto con su estructura
    st.markdown(f"### ⭐️ **{st.session_state[section]['input_structures'][question_id]['text']}**")

    
    # 1. Recuperar respuesta previa si existe
    # diccionario que con las respuestas anteriores si existen, si no existen, se pone None
    answer_dict = {f"cd_{i}_v1": st.session_state.answers.get(question_id, {}).get(f"cd_{i}_v1", {}).get("response_text", None) for i in range(1, 5)}

    # 2. Mostrar preguntas y opciones     
    #lista de booleanos que indica si se debe guardar la respuesta inmediatamente
    save_immediately = [True, True, True, False]
    for i, input_id in enumerate(answer_dict.keys()):
        structure = st.session_state[section]["input_structures"][question_id][input_id]
        if structure["upper_markdown"] is not None:
            st.markdown(structure["upper_markdown"])
        if structure["lower_markdown"] is not None:
            st.markdown(structure["lower_markdown"])
        structure_response = show_input_structure_from_db(question_id, input_id, section, is_horizontal=True)
        if save_immediately[i]:
            answer_dict = save_answer(section, question_id, input_id, structure_response, answer_dict, response_value_function=None)

    col11, _, col12 = st.columns(3)
    with col12:
        if st.button(" Mandar comentario"):
            # Actualizamos solo el campo de comentarios sin tocar los demás
            if answer_dict["cd_4_v1"] is not None:
                answer_dict = save_answer(section, question_id, "cd_4_v1", answer_dict["cd_4_v1"], answer_dict, response_value_function=None)

    # Botones de navegación
    col21, col22 = st.columns(2)
    with col21:
        if st.session_state.question_index_cd > 0:
            if st.button("Atrás"):
                st.session_state.question_index_cd -= 1
                st.rerun()

    with col22:
        # Si es la última pregunta de la sección
        if st.session_state.question_index_cd == len(questions_set) - 1:
            if answer_dict.get("cd_1_v1") is not None and answer_dict.get("cd_2_v1") is not None:
                if st.button("Finalizar sección"):
                    next_section()
            else:
                st.button("Finalizar sección", disabled=True)
        else:
            if answer_dict.get("cd_1_v1") is not None and answer_dict.get("cd_2_v1") is not None:
                if st.button("Siguiente"):
                    st.session_state.question_index_cd += 1
                    st.rerun()
            else:
                st.button("Siguiente", disabled=True)
# -----------------------------------------------------------SECCIÓN FACTORES AGUDIZANTES Y ATENUANTES ------------------------------------------------------------
elif section == "factores_agudizantes_y_atenuantes":
    st.markdown("### Subtest 2: Factores agudizantes y atenuantes")
    questions_set = st.session_state[section]["questions_ids"]
    if "faa_batch_index" not in st.session_state:
        st.session_state.faa_batch_index = 0   
    if "question_index_faa" not in st.session_state:
        st.session_state.question_index_faa = 0
    
    # Inicializar estado si es necesario
    if "partial_result" not in st.session_state:
        st.session_state.partial_result = {}
    
    if "respuestas_faa" not in st.session_state:
        st.session_state.respuestas_faa = {}

    batch_size = 3
    total_preguntas = len(questions_set)
    start_idx = st.session_state.faa_batch_index * batch_size
    end_idx = start_idx + batch_size

    batch_actual = questions_set[start_idx:end_idx]

    batch_size = 3
    total_batches = (total_preguntas + batch_size - 1) // batch_size  # redondea hacia arriba

    current_batch = st.session_state.faa_batch_index + 1  # los humanos contamos desde 1
    progress_ratio = current_batch / total_batches

    #st.markdown(f"**Progreso:** {current_batch} de {total_batches} bloques de preguntas")
    st.progress(progress_ratio)


    # Mostrar preguntas de este batch
    for question_id in batch_actual:        
        answer_dict = {f"fassc_1_v1": st.session_state.answers.get(question_id, {}).get(f"fassc_1_v1", {}).get("response_text", None)}
        
        texto = st.session_state[section]["input_structures"][question_id]["text"]
        st.markdown(f"#### ⭐️ **{texto}**")
        structure_response = show_input_structure_from_db(
            question_id,
            "fassc_1_v1",
            section, 
            is_horizontal=True
            )

        answer_dict = save_answer(
            section,
            question_id, 
            "fassc_1_v1", 
            structure_response, 
            answer_dict, 
            response_value_function=None
            )
    
    # Navegación entre batches
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.session_state.faa_batch_index > 0:
            if st.button("Anterior"):
                st.session_state.faa_batch_index -= 1
                st.rerun()

    with col2:
        if end_idx < total_preguntas:
            if st.button("Siguiente"):
                st.session_state.faa_batch_index += 1
                st.rerun()
#--------------------------------------- FUNCIONES EJECUTIVAS ---------------------------------------
#TODO: COPIAR EL CÓDIGO DE LA SECCIÓN ANTERIOR
elif section == "funciones_ejecutivas":
    st.markdown("### Subtest 3: Habilidades ejecutivas")
    preguntas = st.session_state.questions["funciones_ejecutivas"]
    opciones = [
        "Para nada",
        "Pasó alguna vez",
        "Podría ser",
        "Frecuentemente así soy",
        "Me estas describiendo"
    ]
    # Inicializar estado si es necesario
    if "partial_result" not in st.session_state:
        st.session_state.partial_result = {}
    
    if "respuestas_fe" not in st.session_state:
        st.session_state.respuestas_fe = {}

    if "fe_batch_index" not in st.session_state:
        st.session_state.fe_batch_index = 0    

    batch_size = 3
    total_preguntas = len(preguntas)
    start_idx = st.session_state.fe_batch_index * batch_size
    end_idx = start_idx + batch_size

    batch_actual = preguntas[start_idx:end_idx]

    batch_size = 3
    total_preguntas = len(preguntas)
    total_batches = (total_preguntas + batch_size - 1) // batch_size  # redondea hacia arriba

    current_batch = st.session_state.fe_batch_index + 1  # los humanos contamos desde 1
    progress_ratio = current_batch / total_batches

    #st.markdown(f"**Progreso:** {current_batch} de {total_batches} bloques de preguntas")
    st.progress(progress_ratio)


    # Mostrar preguntas de este batch
    for pregunta in batch_actual:
        pregunta_id = pregunta["id"]
        texto = pregunta["text"]
       
        respuesta_anterior = st.session_state.respuestas_fe.get(pregunta_id, None)

        respuesta_nueva = st.radio(
            label=texto,
            options=opciones,
            index=opciones.index(respuesta_anterior) if respuesta_anterior in opciones else None,
            key=pregunta_id
        )

        if respuesta_nueva != respuesta_anterior:
            st.session_state.respuestas_fe[pregunta_id] = respuesta_nueva
            save_incremental_result(pregunta_id, respuesta_nueva, st.session_state["test_id"], section)
    
    
    # Navegación entre batches
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.session_state.fe_batch_index > 0:
            if st.button("Anterior"):
                st.session_state.fe_batch_index -= 1
                st.rerun()

    with col2:
        if end_idx < total_preguntas:
            if st.button("Siguiente"):
                st.session_state.fe_batch_index += 1
                st.rerun()

#--------------------------------------- DIAGNÓSTICO DIFERENCIAL ---------------------------------------
elif section == "diagnostico_diferencial":
    st.markdown(" ")

    #TODO: esta parte se puede generalizar para cualquier sección (por batch o por pregunta)
    #00. Inicializar estado de la sección si es necesario
    if "pregunta_index_dd" not in st.session_state:
        st.session_state.pregunta_index_dd = 0

    #0.  Traer la info para desplegar pregunta actual
    questions_set = st.session_state[section]["questions_ids"]
    question_id = questions_set[st.session_state.pregunta_index_dd] 
    text = st.session_state[section]["input_structures"][question_id]["text"]
    structures_in_question = {k: v for k, v in st.session_state[section]["input_structures"][question_id].items() if k not in ["text", "text_json"]}
    print("structures_in_question", structures_in_question.keys(), "question_id", question_id, "--------------------------------")
    #0.1. Desplegar el texto de la pregunta actual
    st.markdown(f"### ⭐️ **{text}**")


    #1. Recuperar respuesta previa si existe 
    # Este dic tiene formato {input_id: response_text} y su proposito es usarlo para:
    #          1. Recorrer el for de abajo
    #          2. Evaluar las dependencias lógicas
    #          3. Guardar la respuesta en un lugar rápidamente accesible 
    answer_dict = {structure: st.session_state.answers.get(question_id, {}).get(structure, {}).get("response_text", None) for structure in structures_in_question}
    answer_dict = dict(sorted(answer_dict.items()))
    #TODO: la opcion correspondiente a tdah y a dim (el trastorno a diferenciar) deben shuflearse 
    answer_dict_keys = list(answer_dict.keys())



    # 2. Mostrar preguntas y opciones     
    #lista de booleanos que indica si se debe guardar la respuesta inmediatamente  
    add_divider = [True, False, False, False]   #esto depende de la cantidad de imputs, cuidado si no va  atronar!!
    spaces_between_inputs = [25, 25, 15, 25]
    for i, input_id in enumerate(answer_dict_keys):
        print("input_id", input_id)
        #2.1. Recuperar la info para desplegar los input_structures de la pregunta
        structure = st.session_state[section]["input_structures"][question_id][input_id]
        
        #2.2. Recuperar las dependencias lógicas: son restrictivas, si no se indica, se asume que se debe mostrar
        condition = structure.get("logic_structure_dependencies", None)     
        if condition is not None:
            #concatenar las condiciones con 'and', el formato en la bd es {input_id del que depende:[relacion, valor]}
            condition = ' and '.join([f'(answer_dict["{k}"] {v[0]} "{v[1]}")' for k, v in condition.items()])
        else:
            condition = "True"
        print("--------------------------------")
        print("condition", condition)
        print("eval(condition)", eval(condition))
        print("value of answer for input_id", input_id, "is", answer_dict[input_id])
        print("answer_dict[dd_1_v1]", answer_dict["dd_1_v1"])
        print("--------------------------------")
        if eval(condition):
            #2.3. Desplegar los input_structures de la pregunta junto con sus textos
            
            if structure["upper_markdown"] is not None:
                if len(str(structure["upper_markdown"])) > 0:
                    st.markdown(structure["upper_markdown"])                

            # Este texto depende del par (question_id, input_id)
            question_structure_text = structure.get("question_structure_text", None)
            if question_structure_text is not None:
                if len(str(question_structure_text)) > 0:
                    st.markdown(question_structure_text, unsafe_allow_html=True)

            #2.4. Desplegar el input_structure y guardar la respuesta en answer_dict
            structure_response = show_input_structure_from_db(question_id, input_id, section, is_horizontal=True)
            answer_dict[input_id] = structure_response

            if structure["lower_markdown"] is not None:
                if len(str(structure["lower_markdown"])) > 0:
                    st.markdown(structure["lower_markdown"])            
            print("structure", structure)
            print("structure['save_immediately']", structure["save_immediately"])
            if structure["save_immediately"]:
                db_answer_dict = save_answer(section, question_id, input_id, structure_response, answer_dict, response_value_function=None)
            vspace(structure["vspace_size"])
            if structure["add_divider"]:
                st.divider()
    
    # Botones de navegación. 
    # TODO: (done pero hay q hacer general) dd1_v1 debe contestarse, si se contesta si al menos uno de los otros dos se debe mover tambien
    # TODO: meter la logica de las estructuras obligatorias en la BD y que la logica para avanzar a la siguiente pregunta sea que se cumplan todas las condiciones de las estructuras obligatorias
    col21, col22 = st.columns(2)
    with col21:
        if st.session_state.pregunta_index_dd > 0:
            if st.button("Atrás"):
                st.session_state.pregunta_index_dd -= 1
                st.rerun()

    with col22:
        # Si es la última pregunta de la sección
        if st.session_state.pregunta_index_dd == len(questions_set) - 1:
            if answer_dict.get("dd_1_v1") is not None:
                if st.button("Finalizar sección"):
                    next_section()
            else:
                st.button("Finalizar sección", disabled=True)
        else:
            if answer_dict.get("dd_1_v1") is not None:
                if st.button("Siguiente"):
                    st.session_state.pregunta_index_dd += 1
                    st.rerun()
            else:
                st.button("Siguiente", disabled=True)
#
#--------------------------------------- COMORBILIDAD TP ---------------------------------------
elif section == "comorbilidad_tp":
    st.markdown("### Subtest 5: Personalidad")
    questions_set = st.session_state[section]["questions_ids"]
    if "tp_batch_index" not in st.session_state:
        st.session_state.tp_batch_index = 0   
    if "question_index_tp" not in st.session_state:
        st.session_state.question_index_tp = 0
    
    # Inicializar estado si es necesario
    if "partial_result" not in st.session_state:
        st.session_state.partial_result = {}
    
    if "respuestas_tp" not in st.session_state:
        st.session_state.respuestas_tp = {}

    batch_size = 3
    total_preguntas = len(questions_set)
    start_idx = st.session_state.tp_batch_index * batch_size
    end_idx = start_idx + batch_size

    batch_actual = questions_set[start_idx:end_idx]

    batch_size = 3
    total_batches = (total_preguntas + batch_size - 1) // batch_size  # redondea hacia arriba

    current_batch = st.session_state.tp_batch_index + 1  # los humanos contamos desde 1
    progress_ratio = current_batch / total_batches

    #st.markdown(f"**Progreso:** {current_batch} de {total_batches} bloques de preguntas")
    st.progress(progress_ratio)


    # Mostrar preguntas de este batch
    for question_id in batch_actual:        
        answer_dict = {f"cm_tp_1_v1": st.session_state.answers.get(question_id, {}).get(f"cm_tp_1_v1", {}).get("response_text", None)}
        
        texto = st.session_state[section]["input_structures"][question_id]["text"]
        print("pregunta_id", question_id)
        st.markdown(f"#### ⭐️ **{texto}**")
        structure_response = show_input_structure_from_db(
            question_id,
            "cm_tp_1_v1",
            section, 
            is_horizontal=True
            )

        answer_dict = save_answer(
            section,
            question_id, 
            "cm_tp_1_v1", 
            structure_response, 
            answer_dict, 
            response_value_function=None
            )
    # Navegación entre batches
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.session_state.tp_batch_index > 0:
            if st.button("Anterior"):
                st.session_state.tp_batch_index -= 1
                st.rerun()

    with col2:
        if end_idx < total_preguntas:
            if st.button("Siguiente"):
                st.session_state.tp_batch_index += 1
                st.rerun()

#--------------------------------------- OTRAS COMORBILIDADES ---------------------------------------
elif section == "Otras comorbilidades":
    st.markdown("### Subtest 6: Comorbilidades comunes")
    st.write("Ansiedad, depresión, disautonomía, trauma, autismo, etc.")
    st.button("Siguiente", on_click=next_section)

#--------------------------------------- RESULTADOS ---------------------------------------
elif section == "Resultados":
    st.markdown("### Muchas gracias por tu tiempo. Los resultados están en proceso de elaboración.")
    #st.write("Aquí puedes mostrar orientación general según respuestas (sin diagnosticar).")
    st.button("Siguiente", on_click=next_section)

#--------------------------------------- ACCIONES SUGERIDAS ---------------------------------------
elif section == "Acciones sugeridas":
    st.markdown("### ¿Y ahora qué?")
    st.write("Descarga tu reporte, agenda con un profesional, comparte tu experiencia.")
    st.button("Volver al inicio", on_click=lambda: st.session_state.update({"section_index": 0}))

