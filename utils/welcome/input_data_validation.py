import re
from datetime import date, datetime
from supabase import create_client, Client
import os
import streamlit as st
import uuid
from utils.questions.display import _display_curious_fact
from utils.questions.save import update_test_data_to_supabase
import random

# Obtener datos del archivo .streamlit/secrets.toml
url: str = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
key: str = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(url, key)

#--------------------------------------- Funciones para pedir data de a poquito ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
curious_facts_for_info_collector = {
    "sex": [
        "🧬 Existen diferencias sutiles en cómo se manifiestan los síntomas según el sexo asignado al nacer; entender esto ayuda a evitar subdiagnósticos, especialmente en mujeres.",
        "📊 Históricamente el TDAH se diagnosticó más en hombres, lo que dejó a muchas mujeres sin detección — tu dato ayuda a equilibrar esa brecha.",
        "🧠 El sexo asignado influye en la expresión hormonal del estrés y la atención — esta información mejora la interpretación de patrones.",
        "🔬 Saber tu sexo asignado permite comprender variaciones en presentación clínica y apoyar análisis estadísticos más justos."
    ],
    "neurodivergent_label": [
        "🧩 Cuando hay otras condiciones acompañando al TDAH (como ansiedad, autismo o dislexia), el perfil cognitivo puede expresarse de formas muy distintas — entender estas combinaciones permite hacer interpretaciones más precisas.",
        "🔍 Las comorbilidades modifican cómo se manifiesta el TDAH: en algunas personas domina la impulsividad, en otras la atención divergente o el agotamiento — saber tu perfil ayuda a no generalizar.",
        "🧠 Cada neurodivergencia aporta estrategias cognitivas únicas; conocer las que te acompañan ayuda a ver fortalezas que muchas veces la evaluación tradicional pasa por alto.",
        "🎛️ El funcionamiento atencional no es binario — cuando conviven múltiples condiciones, se genera una arquitectura mental compleja; entenderla permite detectar patrones que no se ven de forma aislada."
    ],
    "gender_identity": [
        "🌈 La identidad de género puede influir en cómo el entorno interpreta o malinterpreta rasgos de neurodivergencia; conocer esto ayuda a entender experiencias particulares.",
        "💬 Algunas personas experimentan más presión social o invalidación por su identidad — saberlo ayuda a contextualizar la vivencia emocional asociada.",
        "🪞 La identidad de género influye en cómo una persona se percibe a sí misma y cómo se siente al ser percibida — este dato contribuye a entender esa interacción.",
        "🎭 La relación entre identidad interna y reconocimiento externo impacta en el estrés psicológico; conocer tu identidad ayuda a interpretar esa dinámica."
    ],
    "education_level": [
        "📚 Muchas personas con TDAH presentan trayectorias académicas no lineales — esto a menudo refleja creatividad e inteligencia divergente.",
        "🎓 La deserción escolar en perfiles con TDAH suele estar ligada a entornos rígidos, no a falta de capacidad — tu dato ayuda a visibilizarlo.",
        "🧾 Saber tu nivel de estudios ayuda a entender tus experiencias educativas y cómo influyeron en tu autopercepción y desempeño.",
        "🧩 Algunos perfiles con TDAH prosperan en entornos autodidactas — este dato ayuda a diferenciar estilos de aprendizaje."
    ],
    "occupation": [
        "🚀 Las personas con TDAH suelen destacar en trabajos dinámicos y creativos — tu ocupación ayuda a ver cómo usas tus fortalezas cognitivas.",
        "⚙️ Determinadas profesiones exigen multitarea, intuición y adaptabilidad — habilidades frecuentes en perfiles neurodivergentes.",
        "💼 Saber en qué campo trabajas ayuda a entender qué demandas cognitivas enfrentas día a día.",
        "🌱 Muchas personas con TDAH encuentran satisfacción laboral cuando tienen autonomía — este dato ayuda a correlacionar bienestar con entorno de trabajo."
    ],
    "country": [
        "🌍 Las tasas de detección del TDAH varían mucho por país — este dato ayuda a entender diferencias culturales y acceso a diagnóstico.",
        "🗺️ En algunos países, el TDAH todavía se estigmatiza como falta de voluntad — saber tu contexto ayuda a entender tus experiencias previas.",
        "📊 El país influye en políticas educativas, salud mental y apoyos disponibles — tu respuesta aporta a esa lectura contextual.",
        "💡 Las diferencias culturales influyen en cómo se percibe la impulsividad, creatividad y atención — este dato ayuda a entender esa lente cultural."
    ],
    "city": [
        "🏙️ En ciudades grandes suele haber mayor acceso a diagnóstico — tu ubicación nos ayuda a interpretar tus oportunidades de detección.",
        "🚦 El entorno urbano puede influir en la sobreestimulación sensorial — saber donde vives aporta a entender tu experiencia cognitiva.",
        "📌 Las dinámicas sociales y laborales varían según el tamaño de la ciudad — este dato ayuda a correlacionar estrés, apoyo y estructura.",
        "🧭 La ubicación urbana o rural puede influir en la percepción del TDAH y acceso a recursos — tu respuesta suma a esa comprensión."
    ],
    "neurodivergence": [
        "🧩 Cuando hay otras condiciones acompañando al TDAH (como ansiedad, autismo o dislexia), el perfil cognitivo puede expresarse de formas muy distintas — entender estas combinaciones permite hacer interpretaciones más precisas.",
        "🔍 Las comorbilidades modifican cómo se manifiesta el TDAH: en algunas personas domina la impulsividad, en otras la atención divergente o el agotamiento — saber tu perfil ayuda a no generalizar.",
        "🧠 Cada neurodivergencia aporta estrategias cognitivas únicas; conocer las que te acompañan ayuda a ver fortalezas que muchas veces la evaluación tradicional pasa por alto.",
        "🎛️ El funcionamiento atencional no es binario — cuando conviven múltiples condiciones, se genera una arquitectura mental compleja; entenderla permite detectar patrones que no se ven de forma aislada."
    ],
    "referral_code": [
        "🤝 Muchas personas con TDAH construyen redes de apoyo entre amistades neurodivergentes — saber cómo llegaste aquí ayuda a entender estas conexiones sociales.",
        "📨 Saber quién te recomendó este espacio nos ayuda a reconocer comunidades donde la información circula de forma orgánica y solidaria.",
        "🫂 Las redes sociales y personales influyen en el acceso a diagnóstico y recursos — indicar tu referencia suma a mapear ese camino.",
        "🔗 Tu código de invitación también ayuda a mejorar futuras recomendaciones para personas con perfiles cognitivos similares."
    ]
}


def _check_test_info_existence(test_instance_id):
    """
    Verifica si test_info existe, primero en session_state, luego en Supabase.
    IMPORTANTE: Siempre prioriza session_state porque puede tener datos más recientes.
    NUNCA sobrescribe valores no-None de session_state con valores de Supabase.
    NUNCA se debe llamar después de _save_info_to_db_and_session.
    """
    print(f"\n=== DEBUG _check_test_info_existence ===")
    print(f"test_instance_id: {test_instance_id}")
    
    # Asegurar que test_info existe en session_state
    if "test_info" not in st.session_state:
        st.session_state["test_info"] = {}
        print("DEBUG: test_info no existía, inicializado vacío")
    
    # PRIMERO: Usar session_state (más actualizado)
    test_info = st.session_state.get("test_info", {})
    print(f"DEBUG: test_info desde session_state: {test_info}")
    print(f"DEBUG: test_info keys: {list(test_info.keys()) if test_info else 'vacío'}")
    
    # Si test_info en session_state tiene datos (aunque algunos sean None), usarlo directamente
    # NO cargar desde BD si ya tenemos datos en session_state
    if test_info and isinstance(test_info, dict) and len(test_info) > 0:
        print("DEBUG: test_info tiene datos en session_state, NO cargando desde BD")
        print("DEBUG: Retornando test_info de session_state directamente")
        print("=== FIN DEBUG _check_test_info_existence ===\n")
        return test_info
    
    # Solo cargar desde Supabase si session_state está completamente vacío
    print("DEBUG: test_info vacío, cargando desde BD...")
    try:
        response = supabase.table("test_instances").select("*").eq("id", test_instance_id).execute()
        if response.data:
            test_info_from_db = response.data[0]
            print(f"DEBUG: Datos desde BD: {test_info_from_db}")
            # Actualizar session_state con los datos de Supabase
            # PERO NUNCA sobrescribir valores no-None que ya existen en session_state
            for key, value in test_info_from_db.items():
                current_value = test_info.get(key)
                # Solo actualizar si el campo no existe o es None en session_state
                if current_value is None or current_value == "":
                    test_info[key] = value
                    print(f"DEBUG: Actualizado {key} = {value} desde BD")
                else:
                    print(f"DEBUG: NO sobrescribiendo {key} = {current_value} (ya existe en session_state)")
            st.session_state["test_info"] = test_info
            print(f"DEBUG: test_info después de cargar desde BD: {test_info}")
            print("=== FIN DEBUG _check_test_info_existence ===\n")
            return test_info
        else:
            print("DEBUG: No se encontraron datos en BD")
            print("=== FIN DEBUG _check_test_info_existence ===\n")
            return test_info if test_info else None
    except Exception as e:
        print(f"DEBUG: Error al cargar test_info desde Supabase: {e}")
        print("=== FIN DEBUG _check_test_info_existence ===\n")
        # Si hay error, retornar lo que hay en session_state (aunque esté vacío)
        return test_info if test_info else {}
def find_next_missing_info_key(test_instance_id):
    """
    Encuentra el primer campo faltante en test_info en orden de prioridad.
    
    IMPORTANTE: 
    - Siempre usa session_state primero, que tiene los datos más recientes.
    - NUNCA carga desde BD si session_state ya tiene datos (aunque algunos campos sean None).
    - NUNCA se debe llamar después de _save_info_to_db_and_session sin verificar primero session_state.
    """
    print(f"\n=== DEBUG find_next_missing_info_key ===")
    print(f"test_instance_id: {test_instance_id}")
    
    # Asegurar que test_info existe en session_state
    if "test_info" not in st.session_state:
        st.session_state["test_info"] = {}
        print("DEBUG: test_info no existía, inicializado vacío")
    
    # PRIMERO: Usar directamente session_state (más actualizado)
    # IMPORTANTE: NO llamar a _check_test_info_existence aquí porque podría recargar desde BD
    # y sobrescribir valores recién guardados
    test_info = st.session_state.get("test_info", {})
    print(f"DEBUG: test_info desde session_state: {test_info}")
    print(f"DEBUG: test_info keys: {list(test_info.keys()) if test_info else 'vacío'}")
    
    # Si test_info está completamente vacío (sin ningún campo), cargar desde BD
    # Pero si ya tiene campos (aunque algunos sean None), NO cargar desde BD
    # porque session_state tiene los datos más recientes
    if not test_info or len(test_info) == 0:
        print("DEBUG: test_info completamente vacío, cargando desde BD...")
        test_info_from_db = _check_test_info_existence(test_instance_id)
        if test_info_from_db:
            test_info = test_info_from_db
            st.session_state["test_info"] = test_info
            print(f"DEBUG: test_info después de cargar desde BD: {test_info}")
    else:
        print("DEBUG: test_info ya tiene datos en session_state, NO cargando desde BD")
        # Asegurar que tenemos todos los campos esperados (inicializar como None si no existen)
        expected_fields = ["sex", "gender_identity", "education_level", "occupation", 
                          "country", "city", "zipcode", "neurodivergent_label", 
                          "diagnostic_history", "referral_code"]
        for field in expected_fields:
            if field not in test_info:
                test_info[field] = None
        # Actualizar session_state con los campos inicializados
        st.session_state["test_info"] = test_info
        print(f"DEBUG: test_info después de inicializar campos faltantes: {test_info}")
    
    if not test_info:
        print("DEBUG: test_info sigue vacío después de intentar cargar desde BD")
        return None
    
    # Lista de campos que esperamos en orden de prioridad
    expected_fields = ["sex", "gender_identity", "education_level", "occupation", 
                      "country", "city", "zipcode", "neurodivergent_label", 
                      "diagnostic_history", "referral_code"]
    
    print(f"DEBUG: Revisando campos en orden: {expected_fields}")
    for key in expected_fields:
        # Verificar si el campo no existe o es None o es string vacío
        value = test_info.get(key)
        print(f"DEBUG: Campo '{key}': value = {value} (type: {type(value)})")
        if value is None or value == "":
            print(f"DEBUG: ✓ Campo faltante encontrado: {key}")
            print("=== FIN DEBUG find_next_missing_info_key ===\n")
            return key
    
    print("DEBUG: No hay campos faltantes")
    print("=== FIN DEBUG find_next_missing_info_key ===\n")
    return None
def ask_for_next_missing_info(test_instance_id):
    """
    Muestra el info collector para el siguiente campo faltante.
    Incluye un dato curioso motivacional y el formulario correspondiente.
    
    IMPORTANTE: NO establecer show_alternate_now aquí. Ese flag solo debe establecerse
    en navigation_between_questions cuando el usuario presiona "Siguiente".
    """
    print(f"\n=== DEBUG ask_for_next_missing_info ===")
    print(f"test_instance_id: {test_instance_id}")
    key = find_next_missing_info_key(test_instance_id)
    print(f"DEBUG: Campo faltante encontrado: {key}")
    if key:
        # NO establecer show_alternate_now aquí - solo se establece cuando se presiona "Siguiente"
        # El flag ya debería estar en True si llegamos aquí desde show_alternate_content
        # Si no está en True, significa que no deberíamos estar mostrando el alternate
        
        if key in curious_facts_for_info_collector:
            # Selección determinista del dato curioso basada en test_id, subtest y question_index
            test_id = st.session_state.get("test_id", "anonimo")
            subtest = st.session_state.get("subtest", "unknown")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            # Crear RNG determinista para seleccionar el dato curioso
            deterministic_rng = random.Random(f"{test_id}_{subtest}_{question_index}_{key}_curious_fact")
            facts_list = curious_facts_for_info_collector[key]
            if facts_list:
                fact_index = deterministic_rng.randint(0, len(facts_list) - 1)
                curious_fact = facts_list[fact_index]
                # Usar la misma semilla base para el degradado, agregando "_gradient"
                gradient_seed = f"{test_id}_{subtest}_{question_index}_{key}_gradient"
                _display_curious_fact(curious_fact, gradient_seed=gradient_seed)
        if key in key_functions_dict:
            # Las funciones ask_for_* ya manejan su propio st.stop()
            key_functions_dict[key]()
            # NO llamar st.stop() aquí porque ask_for_* ya lo hace
        else:
            st.warning(f"No se encontró función para el campo: {key}")
            generical_ask()
            st.stop()
    else:
        st.info("✅ Toda la información está completa.")
        # Si no hay campos faltantes, limpiar show_alternate_now
        st.session_state["show_alternate_now"] = False

def _save_info_to_db_and_session(key, value, test_instance_id, subtest=None, question_index=None):
    """
    Guarda la información tanto en session_state como en la base de datos.
    
    IMPORTANTE: Esta función debe ser la ÚNICA fuente de verdad para actualizar test_info.
    NUNCA se debe cargar test_info desde Supabase después de guardar aquí.
    """
    print(f"\n=== DEBUG _save_info_to_db_and_session ===")
    print(f"key: {key}, value: {value}, test_instance_id: {test_instance_id}")
    
    # Asegurar que test_info existe en session_state
    if "test_info" not in st.session_state:
        st.session_state["test_info"] = {}
        print("DEBUG: test_info no existía, inicializado vacío")
    
    # Obtener test_info ANTES de modificar
    test_info_before = st.session_state.get("test_info", {}).copy()
    print(f"DEBUG: test_info ANTES de guardar: {test_info_before}")
    print(f"DEBUG: test_info['{key}'] ANTES: {test_info_before.get(key)}")
    
    # Validar que el valor no esté vacío antes de guardar
    if value is None:
        print(f"DEBUG: ✗ Valor None para {key}")
        st.warning(f"El valor para {key} está vacío. Por favor, completa el campo.")
        return False
    
    # Para strings, verificar que no estén vacíos (excepto para algunos campos opcionales)
    if isinstance(value, str) and value.strip() == "" and key not in ["referral_code"]:
        print(f"DEBUG: ✗ Valor string vacío para {key}")
        st.warning(f"El valor para {key} está vacío. Por favor, completa el campo.")
        return False
    
    # Guardar en session_state PRIMERO (antes de Supabase)
    # IMPORTANTE: Modificar directamente el diccionario en session_state
    if "test_info" not in st.session_state:
        st.session_state["test_info"] = {}
    
    st.session_state["test_info"][key] = value
    print(f"DEBUG: ✓ Guardado {key} = {value} en session_state['test_info']")
    
    # Verificar INMEDIATAMENTE que se guardó correctamente en session_state
    test_info_after = st.session_state.get("test_info", {})
    saved_value = test_info_after.get(key)
    print(f"DEBUG: test_info DESPUÉS de guardar: {test_info_after}")
    print(f"DEBUG: test_info['{key}'] DESPUÉS: {saved_value}")
    print(f"DEBUG: Verificación inmediata - saved_value: {saved_value}, esperado: {value}")
    
    if saved_value != value:
        print(f"DEBUG: ✗ ERROR CRÍTICO - No coinciden: esperado {value}, obtenido {saved_value}")
        print(f"DEBUG: test_info completo: {test_info_after}")
        st.error(f"Error crítico: No se pudo guardar {key} en session_state. Esperado: {value}, Obtenido: {saved_value}")
        return False
    
    # Actualizar en Supabase
    try:
        update_test_data_to_supabase(test_instance_id, {key: value})
        print(f"DEBUG: ✓ Guardado en Supabase exitosamente")
    except Exception as e:
        print(f"DEBUG: ⚠ Error al guardar en Supabase: {e}")
        st.warning(f"Se guardó en la sesión, pero hubo un error al guardar en la base de datos: {e}")
        # Continuar aunque haya error en Supabase, porque ya está en session_state
    
    # Marcar que se completó la información para esta pregunta
    if subtest is not None and question_index is not None:
        question_key = f"{test_instance_id}_{subtest}_{question_index}"
        if "display_test" not in st.session_state:
            st.session_state["display_test"] = {}
        st.session_state["display_test"][question_key] = True
    
    # Verificar que el campo ya no está faltante (usando session_state directamente)
    # NO llamar a _check_test_info_existence aquí porque podría recargar desde BD
    test_info_final = st.session_state.get("test_info", {})
    print(f"DEBUG: Verificación final - test_info_final: {test_info_final}")
    print(f"DEBUG: Verificación final - test_info_final.get('{key}'): {test_info_final.get(key)}")
    
    if test_info_final.get(key) != value:
        print(f"DEBUG: ✗ ERROR CRÍTICO - El campo no se guardó correctamente en verificación final")
        st.error(f"Error crítico: El campo {key} no se guardó correctamente en session_state")
        return False
    
    # Verificar que find_next_missing_info_key ya no encuentra este campo como faltante
    # PERO primero asegurar que find_next_missing_info_key usa session_state directamente
    print(f"DEBUG: Llamando a find_next_missing_info_key para verificar...")
    print(f"DEBUG: test_info en session_state antes de verificar: {st.session_state.get('test_info', {})}")
    next_missing = find_next_missing_info_key(test_instance_id)
    print(f"DEBUG: next_missing después de guardar: {next_missing}")
    
    if next_missing == key:
        print(f"DEBUG: ✗ ERROR - El campo {key} todavía aparece como faltante")
        print(f"DEBUG: test_info_final completo: {test_info_final}")
        print(f"DEBUG: test_info_final['{key}']: {test_info_final.get(key)}")
        st.error(f"Error: El campo {key} todavía aparece como faltante después de guardar. Valor en session_state: {test_info_final.get(key)}")
        return False
    
    print(f"DEBUG: ✓ Guardado exitoso, siguiente campo faltante: {next_missing}")
    print("=== FIN DEBUG _save_info_to_db_and_session ===\n")
    return True

def generical_ask():
    if st.button("Continuar", key="save_generical"):
        subtest = st.session_state.get("subtest")
        question_index = st.session_state.get(subtest, {}).get("question_index", 0)
        question_key = f"{st.session_state['test_id']}_{subtest}_{question_index}"
        st.session_state["display_test"][question_key] = True
        st.rerun()


def ask_for_sex():
    print(f"\n=== DEBUG ask_for_sex ===")
    print(f"DEBUG: test_info ANTES de mostrar formulario: {st.session_state.get('test_info', {})}")
    
    # Inicializar el valor del selectbox en session_state si no existe
    sex_key = "ask_for_sex_selected_value"
    if sex_key not in st.session_state:
        st.session_state[sex_key] = "Femenino"
    
    # Guardar el valor previo para detectar cambios
    previous_sex = st.session_state.get(sex_key, "Femenino")
    
    # Mostrar el selectbox (siempre se muestra)
    sex = st.selectbox(
        "¿Cual es tu sexo asignado al nacer?", 
        ["Femenino", "Masculino", "Prefiero no decir"],
        key="sex_selectbox",
        index=0 if st.session_state[sex_key] not in ["Femenino", "Masculino", "Prefiero no decir"] else ["Femenino", "Masculino", "Prefiero no decir"].index(st.session_state[sex_key])
    )
    # Guardar el valor seleccionado en session_state
    st.session_state[sex_key] = sex
    print(f"DEBUG: sex seleccionado: {sex} (previo: {previous_sex})")
    
    # Verificar si el botón fue presionado (DESPUÉS de renderizar el selectbox)
    button_pressed = st.button("Guardar", key="save_sex")
    print(f"DEBUG: button_pressed: {button_pressed} (type: {type(button_pressed)})")
    
    # Si el botón fue presionado, procesar el guardado
    if button_pressed:
        print(f"DEBUG: ✓✓✓ Botón Guardar presionado ✓✓✓")
        # Usar el valor del selectbox que acabamos de renderizar
        validated_sex = validate_sex(sex)
        print(f"DEBUG: validated_sex: {validated_sex}")
        if validated_sex is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            print(f"DEBUG: Llamando a _save_info_to_db_and_session con sex={validated_sex}")
            print(f"DEBUG: test_info ANTES de _save_info_to_db_and_session: {st.session_state.get('test_info', {})}")
            success = _save_info_to_db_and_session("sex", validated_sex, st.session_state["test_id"], subtest, question_index)
            print(f"DEBUG: _save_info_to_db_and_session retornó: {success}")
            print(f"DEBUG: test_info DESPUÉS de _save_info_to_db_and_session: {st.session_state.get('test_info', {})}")
            if success:
                print(f"DEBUG: ✓ Guardado exitoso, haciendo rerun...")
                # Limpiar el valor temporal
                if sex_key in st.session_state:
                    del st.session_state[sex_key]
                # Después de guardar exitosamente, desactivar alternate y limpiar show_alternate_now
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
            else:
                print(f"DEBUG: ✗ Guardado falló, NO haciendo rerun")
        else:
            print(f"DEBUG: ✗ validated_sex es None, no guardando")
        # NO llamar st.stop() aquí porque ya procesamos el botón
        return
    
    # Si el botón NO fue presionado, SIEMPRE llamar st.stop() para detener la ejecución
    # y mantener el formulario visible hasta que el usuario presione "Guardar"
    # IMPORTANTE: st.stop() debe llamarse SIEMPRE cuando el botón no está presionado,
    # incluso si el selectbox cambió, para evitar que la ejecución continúe
    print("DEBUG: Botón NO presionado, llamando st.stop() para mantener formulario visible")
    print(f"DEBUG: test_info cuando botón NO presionado: {st.session_state.get('test_info', {})}")
    print("=== FIN DEBUG ask_for_sex (botón NO presionado, llamando st.stop()) ===\n")
    st.stop()

def ask_for_gender_identity():
    gender_identity = st.selectbox("¿Cual es tu género?", ["Femenino", "Masculino", "No binario", "Otro", "Prefiero no decir"])
    if gender_identity == "Otro":
        gender_identity = st.text_input("¿Cual es tu género?", key="gender_other_input")
    button_pressed = st.button("Guardar", key="save_gender")
    if button_pressed:
        validated_gender = validate_gender_identity(gender_identity)
        if validated_gender is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("gender_identity", validated_gender, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()

def ask_for_education_level():
    education_level = st.selectbox("¿Cual es tu nivel educativo?", ["Sin estudios formales", "Primaria", "Secundaria", "Preparatoria o equivalente", "Licenciatura", "Maestría", "Doctorado", "Posgrado", "Especialización", "Diplomado"])
    button_pressed = st.button("Guardar", key="save_education")
    if button_pressed:
        validated_education = validate_education_level(education_level)
        if validated_education is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("education_level", validated_education, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()
def ask_for_occupation():
    occupation = st.text_input("¿Cual es tu ocupación?")
    button_pressed = st.button("Guardar", key="save_occupation")
    if button_pressed:
        validated_occupation = validate_occupation(occupation)
        if validated_occupation is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("occupation", validated_occupation, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()
def ask_for_country():
    country = st.selectbox("¿Cual es tu país?", ["México", "Argentina", "Colombia", "Chile", "Perú", "España", "Estados Unidos", "Otro"])
    button_pressed = st.button("Guardar", key="save_country")
    if button_pressed:
        validated_country = validate_country(country)
        if validated_country is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("country", validated_country, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()
def ask_for_city():
    city = st.text_input("¿Cual es tu ciudad?")
    button_pressed = st.button("Guardar", key="save_city")
    if button_pressed:
        validated_city = validate_city(city)
        if validated_city is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("city", validated_city, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()
def ask_for_zipcode():
    zipcode = st.text_input("¿Cual es tu código postal?")
    button_pressed = st.button("Guardar", key="save_zipcode")
    if button_pressed:
        validated_zipcode = validate_zipcode(zipcode)
        if validated_zipcode is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("zipcode", validated_zipcode, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()
def ask_for_neurodivergence():
    neurodivergence = st.selectbox("¿Tienes alguna condición de salud mental previamente diagnosticada?", ["Sí", "No"])
    diagnostic_history = None
    if spanish_to_boolean[neurodivergence]:
        diagnostic_history = st.text_input("¿Cuál? (si son varias, puedes ponerlas separadas por comas)")
    else:
        diagnostic_history = "No hay diagnóstico previo"
    #desactivar boton guardar si no hay diagnostic_history
    disabled = not diagnostic_history and spanish_to_boolean[neurodivergence]
    button_pressed = st.button("Guardar", key="save_neurodivergence", disabled=disabled)
    if button_pressed:
        validated_neurodivergence = validate_neurodivergence(spanish_to_boolean[neurodivergence])
        validated_history = validate_diagnostic_history(diagnostic_history)
        if validated_neurodivergence is not None and validated_history is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success1 = _save_info_to_db_and_session("neurodivergent_label", validated_neurodivergence, st.session_state["test_id"], subtest, question_index)
            success2 = _save_info_to_db_and_session("diagnostic_history", validated_history, st.session_state["test_id"], subtest, question_index)
            if success1 and success2:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()
def ask_for_referral_source():
    referral_source = st.text_input("Código de descuento (opcional)")
    button_pressed = st.button("Guardar", key="save_referral")
    if button_pressed:
        # Si está vacío, usar valor por defecto, sino validar
        if not referral_source or referral_source.strip() == "":
            validated_referral = "Sin codigo de referido"
        else:
            validated_referral = validate_referral_code(referral_source)
            if validated_referral is None:
                # Si la validación falla, usar el valor por defecto (es opcional)
                validated_referral = "Sin codigo de referido"
        
        if validated_referral is not None:
            subtest = st.session_state.get("subtest")
            question_index = st.session_state.get(subtest, {}).get("question_index", 0)
            success = _save_info_to_db_and_session("referral_code", validated_referral, st.session_state["test_id"], subtest, question_index)
            if success:
                st.session_state["alternate"] = False
                st.session_state["show_alternate_now"] = False  # Limpiar el flag para que no se muestre de nuevo
                st.rerun()
    else:
        st.stop()

key_functions_dict = {
    "sex": ask_for_sex,
    "gender_identity": ask_for_gender_identity,
    "education_level": ask_for_education_level,
    "occupation": ask_for_occupation,
    "country": ask_for_country,
    "city": ask_for_city,
    "zipcode": ask_for_zipcode,
    "neurodivergent_label": ask_for_neurodivergence,
    "referral_code": ask_for_referral_source,
    "diagnostic_history": ask_for_neurodivergence
}

#--------------------------------------- Funciones para validacion de inputs ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
def _strip_or_none(value):
    if value is None:
        return None
    if isinstance(value, str):
        trimmed = value.strip()
        return trimmed if trimmed else ""
    return value


def validate_name(name):
    """Validate the participant name."""
    if name is None:
        return None
    cleaned = _strip_or_none(name)
    if not cleaned:
        st.warning("Por favor escribe tu nombre completo.")
        return None
    if len(cleaned) < 2:
        st.warning("Tu nombre debe tener al menos 2 caracteres.")
        return None
    return cleaned


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def validate_email(email):
    """Validate email format."""
    if email is None:
        return None
    cleaned = _strip_or_none(email)
    if not cleaned:
        st.warning("Necesitamos un correo electrónico para enviarte tu código.")
        return None
    if not EMAIL_REGEX.match(cleaned):
        st.warning("Revisa tu correo electrónico, parece tener un formato inválido.")
        return None
    return cleaned.lower()


def validate_birthdate(birthdate):
    """Validate birthdate ensuring age between 18 and 120."""
    if birthdate is None:
        return None
    if not isinstance(birthdate, (date, datetime)):
        st.warning("Selecciona una fecha de nacimiento válida.")
        return None
    birth = birthdate.date() if isinstance(birthdate, datetime) else birthdate
    today = date.today()
    age = (today - birth).days / 365.25
    if age < 18:
        st.warning("Debes tener al menos 18 años para tomar este test.")
        return None
    if age > 120:
        st.warning("Por favor ingresa una fecha de nacimiento realista.")
        return None
    return birth.isoformat()


ALLOWED_SEX_OPTIONS = {"Femenino", "Masculino", "Prefiero no decir"}


def validate_sex(sex):
    """Validate sex selection."""
    if sex is None:
        return None
    if sex not in ALLOWED_SEX_OPTIONS:
        st.warning("Selecciona una opción válida en el campo de sexo.")
        return None
    return sex


ALLOWED_GENDER_OPTIONS = {"Femenino", "Masculino", "No binario", "Otro", "Prefiero no decir"}


def validate_gender_identity(gender_identity):
    """Validate gender identity."""
    if gender_identity is None:
        return None
    if gender_identity in ALLOWED_GENDER_OPTIONS:
        return gender_identity
    cleaned = _strip_or_none(gender_identity)
    if not cleaned:
        st.warning("Describe tu identidad de género o selecciona una opción.")
        return None
    return cleaned


ALLOWED_EDUCATION_LEVELS = {
    "Sin estudios formales",
    "Primaria",
    "Secundaria",
    "Preparatoria o equivalente",
    "Licenciatura",
    "Maestría",
    "Doctorado",
    "Posgrado",
    "Especialización",
    "Diplomado"    
}


def validate_education_level(level):
    if level is None:
        return None
    if level not in ALLOWED_EDUCATION_LEVELS:
        st.warning("Selecciona un nivel educativo válido.")
        return None
    return level


def validate_occupation(occupation):
    if occupation is None:
        return None
    cleaned = _strip_or_none(occupation)
    if not cleaned:
        st.warning("Cuéntanos a qué te dedicas.")
        return None
    return cleaned


ALLOWED_COUNTRIES = {
    "México",
    "Argentina",
    "Colombia",
    "Chile",
    "Perú",
    "España",
    "Estados Unidos",
    "Otro",
}


def validate_country(country):
    if country is None:
        return None
    if country not in ALLOWED_COUNTRIES:
        st.warning("Selecciona un país válido.")
        return None
    return country


def validate_city(city):
    if city is None:
        return None
    cleaned = _strip_or_none(city)
    if not cleaned:
        st.warning("Ingresa la ciudad donde resides.")
        return None
    return cleaned


ZIPCODE_REGEX = re.compile(r"^[A-Za-z0-9\-\s]{3,10}$")


def validate_zipcode(zipcode):
    if zipcode is None:
        return None
    cleaned = _strip_or_none(zipcode)
    if not cleaned:
        st.warning("Necesitamos tu código postal.")
        return None
    if not ZIPCODE_REGEX.match(cleaned):
        st.warning("Ingresa un código postal válido.")
        return None
    return cleaned.upper()


NEURO_OPTIONS = {"Sí", "No", True, False}


def validate_neurodivergence(neurodivergence):
    if neurodivergence is None:
        return None
    if neurodivergence not in NEURO_OPTIONS:
        st.warning("Selecciona si tienes una condición neurodivergente.")
        return None
    return neurodivergence


def validate_diagnostic_history(history):
    if history is None:
        return None
    cleaned = _strip_or_none(history)
    if not cleaned:
        st.warning("Cuéntanos tu diagnóstico previo o escribe 'sin información'.")
        return None
    return cleaned


def validate_referral_code(referral_code):
    if referral_code is None:
        return None
    cleaned = _strip_or_none(referral_code)
    if cleaned == "":
        return None
    if len(cleaned) < 3:
        st.warning("El código de descuento debe tener al menos 3 caracteres.")
        return None
    return cleaned


ALLOWED_PACKAGES = {"Premium", "Estándar", "Básico"}


def validate_paid_package(paid_package):
    if paid_package is None:
        return None
    if paid_package not in ALLOWED_PACKAGES:
        st.warning("Selecciona un paquete válido.")
        return None
    return paid_package



#--------------------------------------- Funciones para user_id y past tests ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
def load_user_id_and_past_tests_from_supabase_by_email(email):
    response = supabase.table("test_instances").select("id, user_id, start_timestamp").eq("email", email).execute()
    if response.data:
        user_id = response.data[0]["user_id"]
        past_tests = [{"test_id": test["id"], "start_timestamp": test["start_timestamp"]} for test in response.data]
        return user_id, past_tests
    return None, None
def create_user_in_supabase(email, name, user_id = None, is_data_fake = False):
    id = user_id if user_id else str(uuid.uuid4())
    user_data = {
        "id": id,
        "email": email,
        "name": name,
        "role": "patient",  # Cambiado de "user" a "patient" para cumplir con la restricción de la BD
        "is_data_fake": is_data_fake,
        "created_at": datetime.now().isoformat(),  
        "updated_at": datetime.now().isoformat(),
    }
    try:
        response = supabase.table("users").insert(user_data).execute()
        if response.data:
            user_id = response.data[0]["id"]
            return user_id
        return None
    except Exception as e:
        error_msg = str(e)
        # Si el error es por el role, intentar sin ese campo o con otro valor
        if "role" in error_msg.lower() or "23514" in error_msg:
            # Intentar sin el campo role (si es opcional)
            user_data_no_role = {k: v for k, v in user_data.items() if k != "role"}
            try:
                response = supabase.table("users").insert(user_data_no_role).execute()
                if response.data:
                    return response.data[0]["id"]
            except Exception:
                pass
            # Si falla, intentar con "client" como alternativa
            user_data["role"] = "client"
            try:
                response = supabase.table("users").insert(user_data).execute()
                if response.data:
                    return response.data[0]["id"]
            except Exception:
                pass
        # Si nada funciona, relanzar el error original
        raise
#--------------------------------------- Funciones para manejo de cadenas de texto ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
spanish_to_boolean = {
    "Si": True,
    "Sí": True,
    "si": True,
    "no": False,
    "No": False,
}