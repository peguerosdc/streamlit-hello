import streamlit as st
import random
pseudo_raven_questions = [
    {
        "id": "sequences_1",
        "text": "1, 2, 3, 4,...",
        "options": ["5", "6", "8", "3"],
        "correct_answer": "5",
        "difficulty_order": 1
    },
    {
        "id": "sequences_2",
        "text": "2, 4, 6, 8,...",
        "options": ["9", "10", "11", "7"],
        "correct_answer": "10",
        "difficulty_order": 2
    },
    {
        "id": "sequences_3",
        "text": "5, 10, 15, 20,...",
        "options": ["22", "23", "25", "30"],
        "correct_answer": "25",
        "difficulty_order": 3
    },
    {
        "id": "sequences_4",
        "text": "10, 20, 40, 80,...",
        "options": ["100", "120", "160", "200"],
        "correct_answer": "160",
        "difficulty_order": 4
    },
    {
        "id": "sequences_5",
        "text": "1, 1, 2, 3, 5,...",
        "options": ["7", "8", "9", "11"],
        "correct_answer": "8",
        "difficulty_order": 5
    },
    {
        "id": "sequences_6",
        "text": "9, 7, 5, 3,...",
        "options": ["1", "0", "2", "-1"],
        "correct_answer": "1",
        "difficulty_order": 6
    },
    {
        "id": "sequences_7",
        "text": "3, 9, 27, 81,...",
        "options": ["243", "162", "90", "225"],
        "correct_answer": "243",
        "difficulty_order": 7
    },
    {
        "id": "sequences_8",
        "text": "2, 5, 11, 23, 47,...",
        "options": ["95", "94", "92", "90"],
        "correct_answer": "95",
        "difficulty_order": 8
    },
    {
        "id": "sequences_9",
        "text": "4, 6, 9, 13, 18,...",
        "options": ["23", "24", "25", "27"],
        "correct_answer": "24",
        "difficulty_order": 9
    },
    {
        "id": "sequences_10",
        "text": "1, 4, 9, 16, 25,...",
        "options": ["30", "32", "35", "36"],
        "correct_answer": "36",
        "difficulty_order": 10
    },
    {
        "id": "sequences_11",
        "text": "11, 13, 17, 19, 23, 29,...",
        "options": ["31", "32", "33", "35"],
        "correct_answer": "31",
        "difficulty_order": 11
    },
    {
        "id": "sequences_12",
        "text": "2, 3, 5, 7, 11, 13,...",
        "options": ["14", "15", "17", "19"],
        "correct_answer": "17",
        "difficulty_order": 12
    },
    {
        "id": "sequences_13",
        "text": "1, 2, 4, 7, 11, 16,...",
        "options": ["20", "21", "22", "23"],
        "correct_answer": "22",
        "difficulty_order": 13
    },
    {
        "id": "sequences_14",
        "text": "1, 3, 7, 15, 31,...",
        "options": ["60", "62", "63", "64"],
        "correct_answer": "63",
        "difficulty_order": 14
    },
    {
        "id": "sequences_15",
        "text": "8, 5, 4, 9, 1, 7,... (pistas: se relaciona con cómo se escriben los números en inglés)",
        "options": ["8", "9", "10", "11"],
        "correct_answer": "6",
        "difficulty_order": 15
    }
]

def _select_next_ordered_question():
    """Selecciona la siguiente pregunta usando búsqueda binaria adaptativa."""
    pseudo_raven_state = st.session_state["pseudo_raven"]
    question_list = pseudo_raven_state["question_list"]
    current_is_correct = pseudo_raven_state.get("current_is_correct")
    last_question_index = pseudo_raven_state.get("last_question_index")
    last_question_id = pseudo_raven_state.get("last_question_id")

    print(f"DEBUG: current_is_correct={current_is_correct}, last_question_index={last_question_index}")
    print(f"DEBUG: question_list antes de recortar: {[q['id'] for q in question_list]}")

    # Primer paso: si no tenemos índice pero sí ID, lo calculamos
    if last_question_index is None and last_question_id is not None:
        for idx, q in enumerate(question_list):
            if q["id"] == last_question_id:
                last_question_index = idx
                pseudo_raven_state["last_question_index"] = idx
                break

    # Aún no hay preguntas respondidas -> tomar la pregunta del medio
    if current_is_correct is None or last_question_index is None:
        question_index = len(question_list) // 2
        question = question_list[question_index]
        pseudo_raven_state["last_question_index"] = question_index
        pseudo_raven_state["last_question_id"] = question["id"]
        # Guardar dificultad de la primera pregunta (se actualizará cuando el usuario responda)
        pseudo_raven_state["last_question_difficulty"] = question.get("difficulty_order", 0)
        print(f"DEBUG: Primera pregunta seleccionada: {question['id']} en índice {question_index}")
        return question

    # Guardar información de la última pregunta antes de recortar (necesario para calcular nivel final)
    last_question = question_list[last_question_index]
    pseudo_raven_state["last_question_difficulty"] = last_question.get("difficulty_order", 0)
    pseudo_raven_state["last_question_was_correct"] = current_is_correct
    
    # Recortar lista basándose en la respuesta anterior
    if current_is_correct:
        # Correcto -> nos quedamos con la mitad superior
        question_list = question_list[last_question_index + 1 :]
        print("DEBUG: Respuesta correcta - quedarse con preguntas más difíciles")
    else:
        # Incorrecto -> nos quedamos con la mitad inferior
        question_list = question_list[:last_question_index]
        print("DEBUG: Respuesta incorrecta - quedarse con preguntas más fáciles")

    print(f"DEBUG: question_list después de recortar: {[q['id'] for q in question_list]}")
    pseudo_raven_state["question_list"] = question_list

    if not question_list:
        print("DEBUG: Lista vacía - test terminado")
        raise IndexError("No hay más preguntas")

    question_index = len(question_list) // 2
    question = question_list[question_index]
    pseudo_raven_state["last_question_index"] = question_index
    pseudo_raven_state["last_question_id"] = question["id"]
    pseudo_raven_state["current_is_correct"] = None

    print(f"DEBUG: Siguiente pregunta seleccionada: {question['id']} en índice {question_index} de la lista recortada")
    return question
    
def is_pseudo_raven_finished():
    """Verifica si el test pseudo-raven está terminado."""
    if "pseudo_raven" not in st.session_state:
        return False
    if "result" in st.session_state["pseudo_raven"]:
        return True
    question_list = st.session_state["pseudo_raven"].get("question_list", [])
    return len(question_list) == 0

def show_pseudo_raven_question():
    """Muestra una pregunta del test pseudo-raven usando búsqueda binaria adaptativa."""
    # Inicializar estado si no existe
    if "pseudo_raven" not in st.session_state:
        st.session_state["pseudo_raven"] = {
            "question_list": pseudo_raven_questions.copy(),
            "last_question_index": None,
            "last_question_id": None,
            "current_is_correct": None
        }
    
    # Asegurar que question_list existe y es una copia de la lista original
    if "question_list" not in st.session_state["pseudo_raven"]:
        st.session_state["pseudo_raven"]["question_list"] = pseudo_raven_questions.copy()
    
    try:
        question = _select_next_ordered_question()
        st.write(f"### {question['text']}")
        respuesta = st.selectbox("¿Cuál es tu respuesta?", question["options"], key=f"raven_{question['id']}")
        
        if st.button("Guardar", key=f"save_raven_{question['id']}"):
            is_correct = respuesta == question.get("correct_answer")
            st.session_state["pseudo_raven"]["current_is_correct"] = is_correct
            # Limpiar flags para volver al test normal
            st.session_state["alternate"] = False
            st.session_state["show_alternate_now"] = False
            st.rerun()
        # Detener la ejecución aquí para evitar el parpadeo
        st.stop()
    except (IndexError, KeyError) as e:
        # Test terminado - calcular nivel final
        # Si última pregunta fue correcta: nivel = difficulty_order
        # Si última pregunta fue incorrecta: nivel = difficulty_order - 1
        last_question_difficulty = st.session_state["pseudo_raven"].get("last_question_difficulty", 0)
        last_question_was_correct = st.session_state["pseudo_raven"].get("last_question_was_correct", False)
        
        if last_question_was_correct:
            final_difficulty = last_question_difficulty
        else:
            final_difficulty = max(0, last_question_difficulty - 1)
        
        print(f"DEBUG: Última pregunta - difficulty: {last_question_difficulty}, correcta: {last_question_was_correct}")
        print(f"DEBUG: Nivel final calculado: {final_difficulty}")
        
        st.success(f"✅ Test de inteligencia completado. Nivel estimado: {final_difficulty}/15")
        if "result" not in st.session_state["pseudo_raven"]:
            st.session_state["pseudo_raven"]["result"] = final_difficulty
        
        # Guardar el score de inteligencia en la BD
        if "intelligence_score_saved" not in st.session_state["pseudo_raven"]:
            try:
                from utils.dependencies import get_supabase
                supabase = get_supabase()
                test_instance_id = st.session_state.get("test_id")
                
                if test_instance_id:
                    # Verificar si ya existe un registro para este test_instance_id
                    existing = supabase.table("inteligence_scores").select("*").eq("test_instance_id", test_instance_id).execute()
                    
                    if existing.data:
                        # Actualizar registro existente
                        supabase.table("inteligence_scores").update({
                            "absolute_score": float(final_difficulty),
                            "test_name": "pseudo_raven"
                        }).eq("test_instance_id", test_instance_id).execute()
                    else:
                        # Crear nuevo registro
                        supabase.table("inteligence_scores").insert({
                            "test_instance_id": test_instance_id,
                            "test_name": "pseudo_raven",
                            "absolute_score": float(final_difficulty)
                        }).execute()
                    
                    st.session_state["pseudo_raven"]["intelligence_score_saved"] = True
            except Exception as e:
                st.warning(f"⚠️ No se pudo guardar el score de inteligencia: {e}")
        
        # Botón para continuar con el test normal
        if st.button("Continuar con el test", key="continue_after_intelligence_test"):
            # Limpiar flags para volver al test normal
            st.session_state["alternate"] = False
            st.session_state["show_alternate_now"] = False
            st.rerun()
        
        # Detener la ejecución hasta que el usuario presione el botón
        st.stop()
