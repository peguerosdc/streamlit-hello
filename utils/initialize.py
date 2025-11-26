import streamlit as st
import re
from pathlib import Path
from utils.dependencies import get_supabase
from utils.navigation import initialize_sections
import random

curious_facts_list = [
    "🌀 Las personas con TDAH suelen detectar patrones más rápido en ambientes caóticos o ruidosos.",
    "🎯 El hiperfoco no es obsesión: es un estado neurológico real que permite avanzar semanas de trabajo en horas.",
    "💡 La creatividad divergente es más común en perfiles con TDAH, especialmente al generar muchas ideas rápidamente.",
    "⚡ Las personas con TDAH procesan estímulos emocionales más rápido, lo que las hace muy intuitivas socialmente.",
    "🔥 En situaciones de crisis, el cerebro con TDAH entra en rendimiento máximo gracias a la activación dopaminérgica.",
    "📸 Muchos adultos con TDAH tienen memoria episódica muy rica y detallada.",
    "🤸 Simone Biles cuenta que su TDAH la ayudó a perfeccionar movimientos a nivel microscópico mediante hiperfoco.",
    "📚 Emma Watson usa técnicas de organización típicas del TDAH como micro-metas y apoyos visuales.",
    "🏊‍♂️ Michael Phelps transformó su inquietud física en rutinas hiperenfocadas que lo llevaron a récords históricos.",
    "🎶 Justin Timberlake dice que su combinación de TDAH + ansiedad alimenta su creatividad desordenada pero productiva.",
    "📰 Lisa Ling explica que su TDAH la hacía sobresalir al procesar caos informativo rápidamente.",
    "🎭 Jim Carrey atribuye parte de su expresividad e improvisación a la energía de su TDAH.",
    "⏱️ El cerebro con TDAH responde mejor a tiempos que a tareas: 'trabaja 7 minutos' funciona mejor que 'termina esto'.",
    "👀 Los recordatorios visuales funcionan mejor si están a la altura de los ojos.",
    "🗣️ Leer listas en voz alta activa áreas de planificación, facilitando la organización.",
    "🧺 La regla del 2×2 reduce caos: 2 minutos para ordenar + 2 objetos por habitación.",
    "⏲️ Temporizadores con cuenta regresiva aumentan dopamina anticipatoria y facilitan iniciar tareas.",
    "🤝 El body doubling (trabajar acompañado) mejora la concentración gracias a la co-regulación neurológica.",
    "🧩 Objetos táctiles como anillos o llaveros ayudan a modular impulsos distractores.",
    "📘 Las tareas empiezan mejor con verbos concretos: 'abrir archivo' > 'organizar finanzas'.",
    "🧸 Tocar peluches o telas suaves activa presión profunda, ayudando a regular impulsividad y ansiedad.",
    "🐶 Los perros detectan cambios de ritmo en personas con TDAH y ajustan su energía para acompañarlas.",
    "🔗 Muchos usan 'objetos ancla' como piedras o dijes para estabilizar la atención.",
    "🌧️ El ruido blanco o de lluvia sincroniza ondas cerebrales y mejora la atención sostenida.",
    "🌱 Las plantas ayudan al TDAH con estímulos sensoriales suaves y constantes.",
    "🔄 El movimiento rítmico como mecerse o caminar mejora la autorregulación.",
    "💞 Después de un desacuerdo reparado, las parejas sienten mayor cercanía emocional.",
    "🧠 El cerebro recuerda mejor las correcciones suaves que los regaños fuertes.",
    "😴 Una siesta de 20 minutos mejora la función ejecutiva, especialmente en TDAH.",
    "🚶‍♀️ Caminar aumenta la creatividad durante 10–15 minutos por mayor flujo sanguíneo prefrontal.",
    "🎨 Las personas con TDAH suelen conectar ideas poco relacionadas entre sí, lo que favorece la innovación.",
    "🚀 El cerebro con TDAH responde mejor cuando hay novedad: cambiar de lugar de trabajo aumenta la motivación.",
    "🌈 Muchos adultos con TDAH desarrollan sentido del humor rápido como estrategia natural de conexión social.",
    "🧠 El TDAH está asociado a mayor pensamiento intuitivo, útil para decisiones rápidas.",
    "⚙️ Las personas con TDAH pueden cambiar de tarea con más flexibilidad que la población general.",
    "🔍 La atención 'expandida' del TDAH permite notar microdetalles que otros pasan por alto.",
    "💬 Personas con TDAH suelen ser excelentes contando historias por su memoria emocional intensa.",
    "🤖 La multitarea emocional (procesar varias señales sociales a la vez) es una fortaleza típica en adultos con TDAH.",
    "🏃‍♀️ Muchos con TDAH rinden más cuando alternan movimiento con trabajo intelectual.",
    "🌀 El pensamiento no lineal del TDAH ayuda a encontrar soluciones inesperadas en problemas complejos.",
    "📺 A veces los perfiles con TDAH pueden recordar diálogos enteros de series o películas como si fueran canciones.",
    "🌟 Las personas con TDAH suelen tener alta sensibilidad a la injusticia y fuerte sentido moral.",
    "🎧 Escuchar música con ritmo constante puede mejorar la atención al sincronizar el sistema motor.",
    "🕯️ Olores suaves (vainilla, lavanda, cítricos) pueden ayudar a modular la activación prefrontal en TDAH.",
    "🎯 Las metas micro-específicas funcionan mejor que las metas grandes: 'escribir una frase' > 'escribir un párrafo'.",
    "📅 Los calendarios visuales aumentan la percepción del tiempo en TDAH, que suele ser más abstracta.",
    "📍 Usar 'puntos de anclaje' (lugares fijos para llaves, cartera, etc.) reduce la carga ejecutiva diaria.",
    "📦 La técnica de 'sacar todo y volver a poner' ayuda mucho a ordenar para personas con TDAH.",
    "🔄 Hacer 'rondas' cortas de limpieza de 1 minuto previene acumulaciones y evita saturación sensorial.",
    "🪴 Regar plantas regularmente mejora la percepción temporal, porque crea un ritmo semanal estable.",
    "💤 Dormir con peso extra (cobija pesada) reduce inquietud nocturna por presión profunda.",
    "🧸 Muchos adultos con TDAH se regulan tocando texturas específicas como terciopelo, algodón o fieltro.",
    "🐈 Los gatos fomentan calma en perfiles con TDAH porque su ritmo es lento, predecible y suave.",
    "🎵 Canturrear o tararear estabiliza la respiración y mejora el enfoque prefrontal.",
    "🌤️ Ver luz solar 5 minutos por la mañana mejora el estado de alerta en personas con TDAH.",
    "💗 El afecto físico suave (abrazos, presiones breves) regula el sistema nervioso autónomo.",
    "💬 Hablarse a uno mismo activa redes ejecutivas y mejora la capacidad de sostener tareas.",
    "📖 Leer en voz alta puede aumentar la comprensión en personas con TDAH gracias al canal auditivo extra.",
    "🧩 Resolver rompecabezas breves aumenta dopamina y puede servir como 'precalentamiento' antes de trabajar.",
    "🌊 Mirar agua en movimiento (videos de ríos, acuarios) regula zonas sensoriales y reduce impulsividad."
]


def _initialize_subtests_status():
    if "subtests_status" not in st.session_state:
        st.session_state["subtests_status"] = {}
    
    # Solo consultar BD si tenemos un test_id válido (UUID, no "anonimo")
    test_id = st.session_state.get("test_id")
    if not test_id or test_id == "anonimo":
        # Usuario nuevo, no hay nada que cargar de BD
        return
    try:
        supabase = get_supabase()
        response = supabase.table("subtest_completion").select("*").eq("test_instance_id", test_id).execute()
        
        for row in response.data:
            subtest_name = row["subtest"]            
            if subtest_name in st.session_state["paid_subtests"]:
                if subtest_name not in st.session_state:
                    st.session_state[subtest_name] = {}
                if "question_index" not in st.session_state[subtest_name]:
                    st.session_state[subtest_name]["question_index"] = row["questions_completed"]
                if "incomplete_questions" not in st.session_state[subtest_name]:
                    st.session_state[subtest_name]["incomplete_questions"] = row["incomplete_questions"] #esto es una lista de qids
                if row["is_subtest_complete"] == True:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "complete"
                elif row["questions_completed"] < row["questions_total"]:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "in_progress"
                elif row["questions_completed"] is None:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "new"
                elif row["questions_completed"] == 0:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "new"
                else:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "new"
            else:
                print(f"Subtest {subtest_name} no está en paid_subtests")
                    
    except Exception as e:
        # Si hay error consultando BD (ej: UUID inválido), simplemente no cargar nada
        print(f"Error cargando status de subtests: {e}")
        return
    
def _set_subtests_order():
    in_progress_subtests = [subtest for subtest in st.session_state["paid_subtests"] if st.session_state["subtests_status"].get(subtest) == "in_progress"]
    new_subtests = [subtest for subtest in st.session_state["paid_subtests"] if st.session_state["subtests_status"].get(subtest) == "new"]
    st.session_state["subtests_order"] = in_progress_subtests + new_subtests

# Función pública para recargar status desde BD (ej: después de cargar sesión)
def initialize_subtests_status():
    """Recarga el status de los subtests desde la base de datos"""
    _initialize_subtests_status()
    _set_subtests_order()

def initialize_page(section_name):
    """Inicializa una página seteando su nombre y sección en session_state"""
    if "page_name" not in st.session_state:
        st.session_state["page_name"] = section_name
    if "section" not in st.session_state:
        st.session_state["section"] = section_name

def go_to_appropriate_section():
    """
    Determina la sección apropiada según el estado de los tests.
    Se llama DESPUÉS de pasar por bienvenida.
    """
    # Si hay subtests en progress, ir al primero
    in_progress_subtests = [subtest for subtest in st.session_state["paid_subtests"] 
                           if st.session_state["subtests_status"].get(subtest) == "in_progress"]
    if in_progress_subtests:
        st.session_state["section"] = in_progress_subtests[0]
        st.session_state["subtest"] = in_progress_subtests[0]
        return
    
    # Si no hay in_progress pero hay nuevos, ir al primero
    new_subtests = [subtest for subtest in st.session_state["paid_subtests"] 
                   if st.session_state["subtests_status"].get(subtest) == "new"]
    if new_subtests:
        st.session_state["section"] = new_subtests[0]
        st.session_state["subtest"] = new_subtests[0]
        return
    
    # Si todos están completos, ir a resultados globales
    all_complete = all(st.session_state["subtests_status"].get(subtest) == "complete" 
                      for subtest in st.session_state["paid_subtests"])
    if all_complete:
        st.session_state["section"] = "resultados_globales"
        return

def inicialize_app():    
    initialize_sections()
    _initialize_test_infoplaceholders()    
    # Inicializar paid_subtests ANTES de cargar subtests_status. TODO: esto se jala de la BD
    if "paid_subtests" not in st.session_state:
        st.session_state["paid_subtests"] = [
            "criterios_diagnosticos",
            "factores_agudizantes_y_atenuantes",
            #"diagnostico_diferencial",
            "comorbilidad_tp",
        ]     
    # SIEMPRE empezar en bienvenida (ahí obtienen/ingresan su código)
    if "section" not in st.session_state:
        st.session_state["section"] = "bienvenida"
    # estas se inicializan a nivel app porque no estamos seguros de en que casos van a ponerse
    if "curious_facts" not in st.session_state:
        st.session_state["curious_facts"] = curious_facts_list.copy()
    # Inicializar curious_fact con un elemento aleatorio (sin pop, solo para tenerlo listo)
    if "curious_fact" not in st.session_state or not st.session_state["curious_fact"]:
        if st.session_state.get("curious_facts"):
            random_index = random.randint(0, len(st.session_state["curious_facts"]) - 1)
            st.session_state["curious_fact"] = st.session_state["curious_facts"][random_index]
        else:
            st.session_state["curious_fact"] = ""
    if "info_collector" not in st.session_state:
        st.session_state["info_collector"] = {}
    if "inteligence_test_answers" not in st.session_state:
        st.session_state["inteligence_test_answers"] = {}

#------------------------------------------------------------- SUBTESTS-------------------------------------------------------
from utils.questions.load import load_subtest_structures_in_order

def _get_subtest_status():
    pass #aqui ya lo vamos a tomar de session_state

def _initialize_subtest():
    """
        - Ponemos el pointer de subtest en donde deberíamos de ir       
    """
    section_name = st.session_state["section"]
    subtest = re.sub(r"resultados_", " ", section_name)
    if "subtest" not in st.session_state:
        st.session_state["subtest"] = subtest
    
        

def begin_or_continue_subtest():
    _initialize_subtest()    
    #solo cargamos sino hay input structures
    subtest = st.session_state["subtest"]
    if "input_structures" not in st.session_state[subtest] or "questions_ids" not in st.session_state[subtest]:        
        # Verificar si el subtest ya está completo
        subtest = st.session_state["subtest"]
        if st.session_state["subtests_status"].get(subtest, "unpaid") in ["in_progress", "new"]:
            load_subtest_structures_in_order(st.session_state["subtest"])    
        elif st.session_state["subtests_status"].get(subtest, "unpaid") == "complete":
            st.markdown(f"El subtest '{subtest}' ya está completo.")
            # Si está completo, redirigir a la página de resultados
            results_section = f"resultados_de_{subtest}"
            if results_section in st.session_state["sections"]:
                st.session_state["section"] = results_section
                st.rerun()
            else:
                st.warning(f"El subtest '{subtest}' ya está completo. Ve a la página de resultados.")
                return
        else:
            st.markdown(f"El subtest '{subtest}' no ha sido adquirido.")
            st.warning(f"El subtest '{subtest}' no está en el estado correcto. Ve a la página de resultados.")
            return
    else:
        print(f"El subtest '{subtest}' ya tiene input structures y questions_ids.")

def _initialize_test_infoplaceholders(): 
    if "test_id" not in st.session_state:
        st.session_state["test_id"] = "anonimo"
    if "test_info" not in st.session_state:
        st.session_state["test_info"] = {}
    if "answers" not in st.session_state:
        st.session_state["answers"] = {}
