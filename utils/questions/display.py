import streamlit as st
import random
from collections import defaultdict
from utils.questions.save import save_answer

#--------------------------------------- Catálogo de Degradados Reutilizable ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
GRADIENT_CATALOG = [
    # Degradados morados/violetas
    {"colors": ("#667eea", "#764ba2"), "border": "#ffd700", "name": "purple_gold"},
    {"colors": ("#8B5CF6", "#EC4899"), "border": "#FCD34D", "name": "purple_pink"},
    {"colors": ("#6366F1", "#8B5CF6"), "border": "#FBBF24", "name": "indigo_purple"},
    
    # Degradados azules
    {"colors": ("#3B82F6", "#8B5CF6"), "border": "#10B981", "name": "blue_purple"},
    {"colors": ("#0EA5E9", "#06B6D4"), "border": "#F59E0B", "name": "sky_cyan"},
    {"colors": ("#1E40AF", "#3B82F6"), "border": "#FCD34D", "name": "deep_blue"},
    
    # Degradados verdes
    {"colors": ("#10B981", "#059669"), "border": "#F59E0B", "name": "emerald"},
    {"colors": ("#14B8A6", "#0D9488"), "border": "#F97316", "name": "teal"},
    {"colors": ("#22C55E", "#16A34A"), "border": "#EC4899", "name": "green_pink"},
    
    # Degradados naranjas/rojos
    {"colors": ("#F59E0B", "#EF4444"), "border": "#3B82F6", "name": "orange_red"},
    {"colors": ("#FB923C", "#F97316"), "border": "#8B5CF6", "name": "warm_orange"},
    {"colors": ("#EF4444", "#DC2626"), "border": "#FCD34D", "name": "red_gold"},
    
    # Degradados rosas
    {"colors": ("#EC4899", "#DB2777"), "border": "#10B981", "name": "pink_green"},
    {"colors": ("#F472B6", "#EC4899"), "border": "#3B82F6", "name": "pink_blue"},
    
    # Degradados especiales
    {"colors": ("#6366F1", "#EC4899"), "border": "#FCD34D", "name": "indigo_pink_gold"},
    {"colors": ("#8B5CF6", "#10B981"), "border": "#F59E0B", "name": "purple_emerald"},
    {"colors": ("#0EA5E9", "#EC4899"), "border": "#FCD34D", "name": "sky_pink_gold"},
]

def get_deterministic_gradient(seed_string):
    """
    Selecciona un degradado de forma determinista basado en una semilla.
    
    Args:
        seed_string: String único que determina qué degradado se selecciona
        
    Returns:
        dict con 'colors' (tupla de dos colores), 'border' (color del borde), 'name' (nombre del degradado)
    """
    rng = random.Random(seed_string)
    gradient = rng.choice(GRADIENT_CATALOG)
    return gradient

def set_subtest_format(subtest):
    subtest_to_format = {
    "criterios_diagnosticos": "question_per_page",
    "factores_agudizantes_y_atenuantes": "batch",
    "funciones_ejecutivas": "all_in_one_page",
    "diagnostico_diferencial": "question_per_page",
    "comorbilidad_tp": "batch",
    "resultados_globales": "all_in_one_page",
    "acciones_sugeridas": "question_per_page",
}   
    return subtest_to_format.get(subtest, "all_in_one_page")

#🥪 --------------------------------------------------------------    

#safe dbstructure to streamblit translation
def _sanitize_label(raw):
    """
    Devuelve (label_str, label_visibility) siempre válidos para Streamlit.
    - Si raw es None o vacío => " " y label_visibility="collapsed"
    - Si raw no es str => lo castea a str
    """
    if raw is None:
        return " ", "collapsed"
    if not isinstance(raw, str):
        try:
            raw = str(raw)
        except Exception:
            return " ", "collapsed"
    if raw.strip() == "":
        return " ", "collapsed"
    return raw, "visible"

def _safe_index(options, value, default=0):
    try:
        return options.index(value)
    except Exception:
        return default

def _safe_select_value(options, value):
    return value if value in options else (options[0] if options else None)

def _safe_float(x, fallback=0.0):
    try:
        return float(x)
    except Exception:
        return fallback

def _clamp(v, lo, hi):
    return max(lo, min(hi, v))

#Crear inputs desde database (dumb app) 
def show_input_structure_from_db(
    question_id,
    input_id,
    section, 
    is_horizontal=True,
    safe_index_default = None):
    structure = st.session_state[section]["input_structures"][question_id][input_id]
    previous_response = st.session_state.answers.get(question_id, {}).get(input_id, {}).get("response_text", None)
    label, label_vis = _sanitize_label(structure.get("input_text"))

    response = None
    if structure["input_type"] == "radio":
        idx = _safe_index(structure["options"], previous_response, default=safe_index_default)
        response = st.radio(
            label,
            structure["options"],
            horizontal=is_horizontal,
            index=idx,
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )

    elif structure["input_type"] == "selectbox":
        idx = _safe_index(structure["options"], previous_response, default=0)
        response = st.selectbox(
            label,
            structure["options"],
            index=idx,
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )

    elif structure["input_type"] == "checkbox":
        val = bool(previous_response) if previous_response is not None else False
        response = st.checkbox(
            label,
            value=val,
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )

    elif structure["input_type"] == "text_input":
        response = st.text_input(
            label,
            value=previous_response if previous_response is not None else "",
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )

    elif structure["input_type"] == "text_area":
        response = st.text_area(
            label,
            value=previous_response if previous_response is not None else "",
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )

    elif structure["input_type"] == "select_slider":
        val = _safe_select_value(structure["options"], previous_response)
        response = st.select_slider(
            label,
            options=structure["options"],
            value=val,
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )

    elif structure["input_type"] == "slider":
        lo = _safe_float(structure["options"][0], 0.0)
        hi = _safe_float(structure["options"][-1], 1.0)
        if lo > hi:
            lo, hi = hi, lo  # por si vienen invertidos
        prev = _safe_float(previous_response, lo) if previous_response is not None else lo
        prev = _clamp(prev, lo, hi)
        response = st.slider(
            label,
            min_value=lo,
            max_value=hi,
            value=prev,
            step=0.01,  # o None si quieres step automático
            key=f"{question_id}_{input_id}",
            label_visibility=label_vis,
        )
    elif structure["input_type"] == "no_input":
        response = None #al ser None no se guarda en la base de datos ni en session_state
    else:
        st.error(f"Tipo de input no soportado: {structure['input_type']}")
    return response

def vspace(px=12):
    st.markdown(f"<div style='height:{px}px'></div>", unsafe_allow_html=True)

def _display_question_per_page(qid, subtest):
    #0.0 Recuperar texto y estructuras
    text = st.session_state[subtest]["input_structures"][qid]["text"]
    structures_in_question = {k: v for k, v in st.session_state[subtest]["input_structures"][qid].items() if k not in ["text"]}
    # print("structures_in_question", structures_in_question.keys(), "question_id", qid, "--------------------------------")

    #0.1. Desplegar el texto de la pregunta actual
    st.markdown(f"### ⭐️ **{text}**")


    #1. Recuperar respuesta previa si existe 
    # Este dic tiene formato {input_id: response_text} y su proposito es usarlo para:
    #          1. Recorrer el for de abajo
    #          2. Evaluar las dependencias lógicas
    #          3. Guardar la respuesta en un lugar rápidamente accesible 

    #1.1. Shuffle de las estructuras (solo si son varias con el mismo numero en "orden en la BD ")
    #agrupar por orden, si hay mas de un orden en una categoría, se shoufleen
    try:
        grouped_structures_in_question = defaultdict(list)
        for structure, structure_data in structures_in_question.items():
            grouped_structures_in_question[structure_data["input_order"]].append(structure)
        for input_order, structures in grouped_structures_in_question.items():
            if len(structures) > 1:
                for structure in structures:
                    structures_in_question[structure]["new_input_order"] = float(f"{input_order}.{random.random()}")
            else:
                for structure in structures:
                    structures_in_question[structure]["new_input_order"] = float(input_order)
        # print("structures_in_question", structures_in_question)
        sorted_structures_in_question = dict(sorted(structures_in_question.items(), key=lambda x: x[1]["new_input_order"])) 
        # print("structures successfully shuffled")
    except:
        # print("structures not shuffled")
        sorted_structures_in_question = dict(sorted(structures_in_question.items(), key=lambda x: x[1]["input_order"], reverse=False))
    #1.2 Recuperar la respuesta previa
    text_answer_dict = {structure: st.session_state.answers.get(qid, {}).get(structure, {}).get("response_text", None) for structure in sorted_structures_in_question}
    
    # 2. Mostrar preguntas y opciones     
    #lista de booleanos que indica si se debe guardar la respuesta inmediatamente  
    for input_id, structure in sorted_structures_in_question.items():
        # print("input_id", input_id)
        # print("strucure")
        
        #2.2. Recuperar las dependencias lógicas: son restrictivas, si no se indica, se asume que se debe mostrar
        condition = structure.get("logic_structure_dependencies", None)     
        if condition is not None:
            #concatenar las condiciones con 'and', el formato en la bd es {input_id del que depende:[relacion, valor]}
            condition = ' and '.join([f'(text_answer_dict["{k}"] {v[0]} "{v[1]}")' for k, v in condition.items()])
        else:
            condition = "True"
        # print("--------------------------------")
        # print("condition", condition)
        # print("eval(condition)", eval(condition))
        # print("value of answer for input_id", input_id, "is", text_answer_dict[input_id])
        # print("ahorita se esta evaluando el structure ", input_id)
        # for structure_id, text in text_answer_dict.items():
        #     print(f"text_answer_dict[{structure_id}]", text)
        # print("--------------------------------")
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
            structure_response = show_input_structure_from_db(qid, input_id, subtest, is_horizontal=True)
            text_answer_dict[input_id] = structure_response

            if structure["lower_markdown"] is not None:
                if len(str(structure["lower_markdown"])) > 0:
                    st.markdown(structure["lower_markdown"])            
            # print("structure", structure)
            # print("structure['save_immediately']", structure["save_immediately"])
            if structure["save_immediately"]:
                db_answer_dict = save_answer(subtest, qid, input_id, structure_response, text_answer_dict, response_value_function=None)
            vspace(structure["vspace_size"])
            if structure["add_divider"]:
                st.divider() 

def _display_qusetions_in_batch(subtest, default_structure_id, batch_size = 3, horizontal = True):
    # Inicializar batch_index solo si NO existe
    if "batch_index" not in st.session_state[subtest]:
        # Si question_index existe (test in_progress), calcular batch_index desde ahí
        if "question_index" in st.session_state[subtest]:
            st.session_state[subtest]["batch_index"] = st.session_state[subtest]["question_index"] // batch_size
        else:
            # Tests nuevos: empezar en 0
            st.session_state[subtest]["batch_index"] = 0
    
    if "batches_info" not in st.session_state[subtest]:
        st.session_state[subtest]["batches_info"] = {}
    if "is_batch_finished" not in st.session_state[subtest]["batches_info"]:
        st.session_state[subtest]["batches_info"]["is_batch_finished"] = False
    
    # Solo inicializar question_index si no existe (no sobrescribir el calculado)
    if "question_index" not in st.session_state[subtest]:
        st.session_state[subtest]["question_index"] = 0
    
    if "respuestas" not in st.session_state:
        st.session_state[subtest]["respuestas"] = {}

    questions_set = st.session_state[subtest]["questions_ids"] #este se inicializa en begin_or_continue_subtest

    start_idx = st.session_state[subtest]["batch_index"] * batch_size
    end_idx = start_idx + batch_size

    st.session_state[subtest]["start_idx"] = start_idx
    st.session_state[subtest]["end_idx"] = end_idx

    # DEBUG COMPLETO (comentado)
    # print(f"=== DISPLAY DEBUG ===")
    # print(f"subtest: {subtest}")
    # print(f"batch_index: {st.session_state[subtest]['batch_index']}")
    # print(f"question_index: {st.session_state[subtest].get('question_index', 'NO EXISTE')}")
    # print(f"batch_size: {batch_size}")
    # print(f"start_idx: {start_idx}")
    # print(f"end_idx: {end_idx}")
    # print(f"questions_set length: {len(questions_set)}")
    # print(f"showing questions: {questions_set[start_idx:end_idx] if start_idx < len(questions_set) else 'OUT OF RANGE'}")
    # print(f"incomplete_questions: {st.session_state[subtest].get('incomplete_questions', 'NO EXISTE')}")
    # print("====================")

    current_batch = questions_set[start_idx:end_idx]

    # Mostrar preguntas de este batch
    answered_questions_in_batch = []
    for question_id in current_batch:        
        answer_dict = {default_structure_id: st.session_state["answers"].get(question_id, {}).get(default_structure_id, {}).get("response_text", None)}
        
        texto = st.session_state[subtest]["input_structures"][question_id]["text"]
        # print("pregunta_id", question_id)
        st.markdown(f"#### ⭐️ **{texto}**")
        structure_response = show_input_structure_from_db(
            question_id,
            default_structure_id,
            subtest, 
            is_horizontal=horizontal
            )
        if structure_response is not None:
            answered_questions_in_batch.append(question_id) 
        answer_dict = save_answer(
            subtest,
            question_id, 
            default_structure_id, 
            structure_response, 
            answer_dict, 
            response_value_function=None
            )
    
    # Verificar si el batch está terminado: todas las preguntas del batch actual deben estar respondidas
    # Esto funciona incluso si el último batch tiene menos preguntas que batch_size
    is_batch_finished = len(answered_questions_in_batch) == len(current_batch)
    st.session_state[subtest]["batches_info"]["is_batch_finished"] = is_batch_finished

def _display_all_in_one_page(subtest):
    pass

def _display_info_collector():
    """
    Para desplegar los forms que van ir completando la información de test_instance
    1. revisa que info falta
    2. toma ese pedazo del form 
    3. verifica la información
    4. actualiza test_instance en ss
    5. actualiza test_instance en  la BD
    """
    #mock
    important_info = st.text_input("Mete información importante")

def _prepare_next_custom_curious_fact(subtest, test_id, next_question_index):
    """
    Prepara el siguiente curious fact de una lista personalizada para un subtest específico.
    Solo se ejecuta si existe una lista personalizada para ese subtest.
    """
    custom_facts_key = f"curious_facts_{subtest}_{test_id}"
    custom_fact_key = f"curious_fact_{subtest}_{test_id}"
    
    if custom_facts_key in st.session_state and st.session_state.get(custom_facts_key):
        if st.session_state[custom_facts_key]:  # Si aún hay facts disponibles
            next_deterministic_rng = random.Random(f"{test_id}_{subtest}_{next_question_index}_next_custom_curious_fact")
            random_index = next_deterministic_rng.randint(0, len(st.session_state[custom_facts_key]) - 1)
            st.session_state[custom_fact_key] = st.session_state[custom_facts_key][random_index]
        else:
            st.session_state[custom_fact_key] = ""

def _display_curious_fact(curious_fact = None, gradient_seed = None):
    """
    Muestra un dato curioso en un cuadrito destacado con degradado aleatorio pero determinista.
    
    Args:
        curious_fact: El texto del dato curioso a mostrar. Si es None, se toma de session_state.
        gradient_seed: String único para seleccionar el degradado de forma determinista.
                       Si es None, se genera basado en el contexto actual.
    """
    if curious_fact is None:
        next_curious_fact = st.session_state["curious_fact"]
    else:
        next_curious_fact = curious_fact
    
    # Generar semilla para el degradado si no se proporciona
    if gradient_seed is None:
        test_id = st.session_state.get("test_id", "anonimo")
        subtest = st.session_state.get("subtest", "unknown")
        question_index = st.session_state.get(subtest, {}).get("question_index", 0)
        gradient_seed = f"{test_id}_{subtest}_{question_index}_gradient"
    
    # Obtener degradado determinista
    gradient = get_deterministic_gradient(gradient_seed)
    color1, color2 = gradient["colors"]
    border_color = gradient["border"]
    
    # Renderizar el cuadro con el degradado seleccionado
    st.markdown(
        f"""
        <div style='
            background: linear-gradient(135deg, {color1} 0%, {color2} 100%);
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            border-left: 5px solid {border_color};
        '>
            <h3 style='color: white; margin-top: 0;'>💡 Dato Curioso</h3>
            <p style='color: white; font-size: 16px; line-height: 1.6; margin-bottom: 0;'>{next_curious_fact}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def _display_intelgence_test():
    """
    toma el item a desplegar en el test de inteligencia
    lo borra para evitar repetir
    lo despliega bonito
    define cual es el siguiente item a desplegar
    """
    st.markdown(f"###**Esto es una pregunta de inteligencia**")

def translate_db_question_and_input_structures_logic_to_streamlit_logic(
    subtest,
    format,
    qid = None,
    default_structure_id = None,
    batch_size = None,
    horizontal = True,
    reinforce_with_curious_fact = True,
    probability_of_curious_fact = 0.33,
    different_curious_facts_list = None,
        ):
    """
    qid: es el question_id que en el view de questions_with_inputs tiene un renglon por input_id
    format: es la forma como vamos a desplegar [question_per_page|batch|all_in_one_page]
    """
    if reinforce_with_curious_fact:
        question_index = st.session_state.get(subtest, {}).get("question_index", 0)
        test_id = st.session_state.get("test_id", "anonimo")
        deterministic_rng = random.Random(f"{subtest}-{question_index}-{test_id}")
        show_curious_fact = deterministic_rng.random() < probability_of_curious_fact
        
        # Determinar qué lista de facts usar
        if different_curious_facts_list is not None:
            # Usar lista personalizada - crear claves únicas por subtest para no interferir con la lista principal
            custom_facts_key = f"curious_facts_{subtest}_{test_id}"
            custom_fact_key = f"curious_fact_{subtest}_{test_id}"
            
            # Inicializar la lista personalizada si no existe
            if custom_facts_key not in st.session_state:
                st.session_state[custom_facts_key] = different_curious_facts_list.copy()
            
            # Inicializar el fact actual si no existe o está vacío
            if custom_fact_key not in st.session_state or not st.session_state[custom_fact_key]:
                if st.session_state.get(custom_facts_key):
                    # Seleccionar fact determinísticamente basado en question_index para variar por pregunta
                    custom_rng = random.Random(f"{test_id}_{subtest}_{question_index}_custom_fact_init")
                    random_index = custom_rng.randint(0, len(st.session_state[custom_facts_key]) - 1)
                    st.session_state[custom_fact_key] = st.session_state[custom_facts_key][random_index]
                else:
                    st.session_state[custom_fact_key] = ""
            
            # Mostrar el fact si corresponde
            if show_curious_fact and st.session_state.get(custom_fact_key):
                current_fact = st.session_state[custom_fact_key]
                gradient_seed = f"{test_id}_{subtest}_{question_index}_gradient"
                _display_curious_fact(curious_fact=current_fact, gradient_seed=gradient_seed)
                
                # Remover el fact mostrado de la lista personalizada (solo una vez por pregunta)
                question_custom_fact_key = f"{test_id}_{subtest}_{question_index}_custom_curious_fact_removed"
                if question_custom_fact_key not in st.session_state:
                    if custom_facts_key in st.session_state:
                        try:
                            st.session_state[custom_facts_key].remove(current_fact)
                            st.session_state[question_custom_fact_key] = True
                        except ValueError:
                            pass
        else:
            # Usar la lista principal (comportamiento original)
            if show_curious_fact and "curious_fact" in st.session_state and st.session_state["curious_fact"]:
                current_fact = st.session_state["curious_fact"]
                gradient_seed = f"{test_id}_{subtest}_{question_index}_gradient"
                _display_curious_fact(gradient_seed=gradient_seed)
                
                # Solo remover el elemento que se mostró de la lista (si está en la lista)
                question_curious_fact_key = f"{test_id}_{subtest}_{question_index}_curious_fact_removed"
                if "curious_facts" in st.session_state and question_curious_fact_key not in st.session_state:
                    try:
                        st.session_state["curious_facts"].remove(current_fact)
                        st.session_state[question_curious_fact_key] = True
                    except ValueError:
                        pass
    if format == "question_per_page":
        _display_question_per_page(qid, subtest)
    elif format == "batch": #preguntas con una sola estructura
        _display_qusetions_in_batch(subtest, default_structure_id, batch_size, horizontal)
    elif format == "all_in_one_page": #(para preguntas con una sola estructura)
        _display_all_in_one_page(subtest)
