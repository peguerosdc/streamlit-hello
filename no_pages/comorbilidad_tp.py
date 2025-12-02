import streamlit as st
from utils.initialize import begin_or_continue_subtest
from utils.questions.display import vspace
from utils.questions.display import translate_db_question_and_input_structures_logic_to_streamlit_logic
from utils.navigation import navigation_between_batches
from utils.layout import subtest_progress_bar, check_connection_error
from utils.alternate import show_alternate_content


def comorbilidad_tp():
    personality_facts = [
    "😊 La mayoría de las personas contestan tests de personalidad como *quisieran ser*, no necesariamente como son.",
    "🧠 La personalidad no es fija: puede cambiar a lo largo de la vida, especialmente después de los 30.",
    "🎭 La impresión inicial que damos a otros suele ser distinta a nuestra personalidad interna.",
    "📊 Tests como el MBTI son más útiles para reflexionar que para diagnosticar clínicamente.",
    "😅 Las personas con ansiedad social a menudo parecen tímidas, aunque en realidad tengan un mundo interno muy activo y sociable.",
    "🔍 La personalidad afecta cómo describimos nuestros síntomas, lo cual puede confundir el psicodiagnóstico.",
    "🧩 La gente tiende a identificarse con definiciones vagas y generales —efecto Forer.",
    "📚 Rasgos de personalidad pueden parecer síntomas de trastornos (ej. introversión ≠ depresión).",
    "🔥 La impulsividad puede venir del TDAH… o de un temperamento colérico… o de una etapa de estrés.",
    "😎 El narcisismo clínico es diferente a tener rasgos narcisistas ocasionales.",
    "🧬 Una parte de la personalidad es heredable, pero no determina todo.",
    "🪞 A veces confundimos nuestra *autoimagen aspiracional* con nuestra personalidad real.",
    "🙃 La gente puede ser extrovertida en ciertos contextos y muy introspectiva en otros.",
    "❤️ La personalidad influye cómo nos enamoramos, pero también cómo sufrimos el desamor.",
    "🧠 Personas muy racionales pueden minimizar sus emociones en tests sin darse cuenta.",
    "🦋 Un evento vital fuerte puede reorganizar ciertos rasgos de personalidad.",
    "🌗 La personalidad es estable a largo plazo, pero hay fluctuaciones diarias y estacionales.",
    "🤝 Muchas personas son más empáticas de lo que creen: sólo les cuesta expresarlo verbalmente.",
    "🕵️‍♀️ En el consultorio, la *presentación social* de la persona a veces oculta su funcionamiento interno.",
    "😈 Alguien asertivo puede percibirse como agresivo, y alguien pasivo como amable —dependiendo del observador.",
    "🎨 La creatividad suele correlacionar con rasgos de apertura y curiosidad.",
    "🧘‍♀️ Las personas con buena introspección suelen puntuar diferente si responden espontáneamente vs. reflexivamente.",
    "🪤 Las identidades de personalidad tipo “soy así y punto” a veces impiden el cambio terapéutico.",
    "🔄 Tests repetidos en distintos estados emocionales pueden arrojar resultados distintos.",
    "🧊 La frialdad emocional puede ser un rasgo… o una defensa… o agotamiento… o alexitimia.",
    "😭 Alguien muy sensible puede ser percibido como inestable, cuando en realidad tiene una emocionalidad profunda.",
    "🧭 La personalidad influye la (auto)percepción de los síntomas: cómo los interpretas y cómo los cuentas.",
    "🌱 No hay personalidad “mejor” o “peor”; hay ajustes más o menos funcionales a tu entorno.",
    "🐟 El contexto social —familia, cultura, trabajo— moldea la expresión de la personalidad.",
    "🎯 Ningún test captura toda la complejidad humana: sirven como *mapas*, no como la realidad misma."
]

    # Verificar errores de conexión ANTES de hacer cualquier cosa
    check_connection_error()
    
    st.title("Personalidad")
    begin_or_continue_subtest()
    vspace(40)
    st.write("--------------------------------")
    
    subtest = st.session_state["subtest"]
    
    # Inicializar flag de alternación
    if "alternate" not in st.session_state:
        st.session_state["alternate"] = True
    
    alternate = st.session_state.get("alternate", True)
    
    # Si acabamos de mostrar un collector, reactivar alternate para la siguiente iteración
    if not alternate:
        st.session_state["alternate"] = True
    
    # Calcular question_index para batches (batch_index * batch_size)
    batch_size = 3
    if "batch_index" not in st.session_state[subtest]:
        st.session_state[subtest]["batch_index"] = 0
    batch_index = st.session_state[subtest]["batch_index"]
    question_index = batch_index * batch_size
    
    # Mostrar alternate si está activado (solo cuando el usuario presiona "Siguiente")
    if alternate and st.session_state.get("show_alternate_now", False):
        alternate_shown = show_alternate_content(
            test_id=st.session_state["test_id"],
            subtest=subtest,
            question_index=question_index,
            alternate=True
        )
        # Si no se mostró ningún alternate, limpiar el flag
        if not alternate_shown:
            st.session_state["show_alternate_now"] = False
        return
    
    # Limpiar show_alternate_now si está activo pero no se mostró (evita que se muestre al interactuar con widgets)
    if alternate and st.session_state.get("show_alternate_now", False):
        st.session_state["show_alternate_now"] = False
    
    # Mostrar preguntas del test normal
    subtest_progress_bar(st.session_state[subtest]["questions_ids"], "cm_tp_1_v1")
    translate_db_question_and_input_structures_logic_to_streamlit_logic(
        subtest,
        "batch",
        qid = None,
        default_structure_id = "cm_tp_1_v1",
        batch_size = batch_size,
        horizontal = False,
        reinforce_with_curious_fact = True,
        probability_of_curious_fact = 0.66,
        different_curious_facts_list = personality_facts,
    )
    st.write("--------------------------------")
    navigation_between_batches(subtest)
