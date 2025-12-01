"""
Módulo para manejar la alternancia entre preguntas del test y info collectors.

DEFINICIÓN DE ALTERNATE:
1. Siempre se muestra una pregunta del test normal primero
2. Después de cada pregunta del test normal, se echa un dado (30% probabilidad)
   para decidir si mostrar una función alternate
3. Siempre después de una función alternate se muestra de nuevo una pregunta del test normal

Sistema de prioridades:
- Prioridad 1: Se alternan con el test hasta terminar (ej: ask_missing_info)
- Prioridad 2: Se alternan con el test hasta terminar, después de que terminan los de prioridad 1
- Prioridad 3: Se alternan con el test hasta terminar, después de que terminan los de prioridad 2

Ejemplo con dos collectors de prioridad 2:
test, p1, test, test, test, p1, test, p1, test, test, p1, test, test, p2.1, test, test, p2.2, test, test, test, p2.2, test, p2.1
"""
import streamlit as st
import random
from typing import Callable, Optional, Dict, List, Tuple
from utils.welcome.input_data_validation import find_next_missing_info_key, ask_for_next_missing_info
from other_info_collectors.pseudo_raven import show_pseudo_raven_question, is_pseudo_raven_finished

# Tipo para definir un info collector
CollectorConfig = Dict[str, any]

# Registro de info collectors con sus configuraciones
# Formato: {
#     "nombre": {
#         "show_function": función que muestra el collector,
#         "is_finished_function": función que verifica si está terminado (opcional),
#         "priority": número de prioridad (menor = mayor prioridad),
#         "probability": probabilidad de mostrar (0.0 a 1.0),
#         "display_key_prefix": prefijo para la clave en display_test
#     }
# }
INFO_COLLECTORS_REGISTRY: Dict[str, CollectorConfig] = {
    "ask_missing_info": {
        "show_function": lambda test_id: ask_for_next_missing_info(test_id),
        "is_finished_function": lambda: find_next_missing_info_key(st.session_state.get("test_id", "anonimo")) is None,
        "priority": 1,
        "probability": 0.3,  # 30% de probabilidad de alternar (como todos los demás)
        "display_key_prefix": "info_collector"
    },
    "pseudo_raven": {
        "show_function": lambda test_id=None: show_pseudo_raven_question(),
        "is_finished_function": is_pseudo_raven_finished,
        "priority": 2,
        "probability": 0.3,  # 30% de probabilidad
        "display_key_prefix": "intelligence"
    }
}


def register_collector(
    name: str,
    show_function: Callable,
    priority: int,
    probability: float = 0.3,
    is_finished_function: Optional[Callable] = None,
    display_key_prefix: Optional[str] = None
):
    """
    Registra un nuevo info collector en el sistema.
    
    Args:
        name: Nombre único del collector
        show_function: Función que muestra el collector (debe aceptar test_id como parámetro opcional)
        priority: Prioridad del collector (menor = mayor prioridad)
        probability: Probabilidad de mostrar (0.0 a 1.0)
        is_finished_function: Función que retorna True si el collector está terminado (opcional)
        display_key_prefix: Prefijo para la clave en display_test (opcional, por defecto usa el nombre)
    """
    INFO_COLLECTORS_REGISTRY[name] = {
        "show_function": show_function,
        "is_finished_function": is_finished_function,
        "priority": priority,
        "probability": probability,
        "display_key_prefix": display_key_prefix or name
    }


def _get_collectors_by_priority(priority: int) -> List[Tuple[str, CollectorConfig]]:
    """Retorna todos los collectors de una prioridad específica."""
    return [(name, config) for name, config in INFO_COLLECTORS_REGISTRY.items() 
            if config["priority"] == priority]


def _is_collector_finished(name: str, config: CollectorConfig) -> bool:
    """Verifica si un collector está terminado."""
    if config.get("is_finished_function") is None:
        return False
    try:
        return config["is_finished_function"]()
    except Exception:
        return False


def _has_been_shown_for_question(collector_name: str, question_key: str, config: CollectorConfig) -> bool:
    """Verifica si un collector ya fue mostrado para esta pregunta."""
    display_test = st.session_state.get("display_test", {})
    if not display_test:
        return False
    display_key = f"{question_key}_{config['display_key_prefix']}"
    return display_test.get(display_key, False)


# Esta función ya no se usa directamente, la lógica está en _select_collector_from_priority
# Se mantiene por compatibilidad pero no se usa
def _should_show_collector(
    collector_name: str,
    config: CollectorConfig,
    question_key: str,
    test_id: str,
    subtest: str,
    question_index: int
) -> bool:
    """
    (Deprecated) Esta función ya no se usa directamente.
    La lógica de decisión está ahora en _select_collector_from_priority.
    """
    return False


def _get_current_active_priority(test_id: str) -> Optional[int]:
    """
    Determina qué prioridad está activa actualmente.
    Una prioridad está activa si tiene collectors disponibles que no han terminado.
    Se procesan secuencialmente: primero prioridad 1, luego 2, luego 3, etc.
    """
    priorities = sorted(set(config["priority"] for config in INFO_COLLECTORS_REGISTRY.values()))
    
    for priority in priorities:
        # Verificar si hay collectors de esta prioridad que no estén terminados
        collectors = _get_collectors_by_priority(priority)
        for name, config in collectors:
            if not _is_collector_finished(name, config):
                # Verificar condiciones específicas
                if name == "ask_missing_info":
                    missing_key = find_next_missing_info_key(test_id)
                    if missing_key is not None:
                        return priority
                else:
                    return priority
    
    return None


def _get_alternate_counter(test_id: str, subtest: str, question_index: int) -> int:
    """Obtiene un contador único para esta pregunta que incrementa cada vez que se muestra el test normal."""
    counter_key = f"alternate_counter_{test_id}_{subtest}_{question_index}"
    if counter_key not in st.session_state:
        st.session_state[counter_key] = 0
    return st.session_state[counter_key]


def _increment_alternate_counter(test_id: str, subtest: str, question_index: int):
    """Incrementa el contador de alternate para esta pregunta."""
    counter_key = f"alternate_counter_{test_id}_{subtest}_{question_index}"
    if counter_key not in st.session_state:
        st.session_state[counter_key] = 0
    st.session_state[counter_key] += 1


def _select_collector_from_priority(
    priority: int,
    question_key: str,
    test_id: str,
    subtest: str,
    question_index: int
) -> Optional[Tuple[str, CollectorConfig]]:
    """
    Selecciona un collector de una prioridad específica para mostrar.
    
    Lógica:
    1. Primero filtra collectors disponibles (no terminados)
    2. Si hay collectors disponibles, decide si mostrar algo de esta prioridad
       usando probabilidad 0.3 (30%)
    3. Si se decide mostrar, selecciona aleatoriamente entre los disponibles
    
    Returns:
        Tupla (nombre, config) del collector a mostrar, o None si no se debe mostrar ninguno
    """
    available_collectors = []
    
    # Filtrar collectors disponibles (solo verificar si están terminados)
    for name, config in _get_collectors_by_priority(priority):
        # Verificar si está terminado
        if _is_collector_finished(name, config):
            continue
        
        # Verificar condiciones específicas
        if name == "ask_missing_info":
            missing_key = find_next_missing_info_key(test_id)
            if missing_key is None:
                continue
        
        available_collectors.append((name, config))
    
    if not available_collectors:
        return None
    
    # Decidir si mostrar algo de esta prioridad (30% probabilidad)
    # Usar un contador para hacer el seed único cada vez que se muestra el test normal
    counter = _get_alternate_counter(test_id, subtest, question_index)
    seed = f"{test_id}_{subtest}_{question_index}_{counter}_priority_{priority}_show"
    deterministic_rng = random.Random(seed)
    should_show_priority = deterministic_rng.random() < 0.3
    if not should_show_priority:
        return None
    
    # Si se decide mostrar, seleccionar aleatoriamente entre los disponibles (determinista)
    if len(available_collectors) > 1:
        seed = f"{test_id}_{subtest}_{question_index}_{counter}_priority_{priority}_select"
        deterministic_rng = random.Random(seed)
        return deterministic_rng.choice(available_collectors)
    
    return available_collectors[0]


def get_collector_to_show(
    test_id: str,
    subtest: str,
    question_index: int,
    alternate: bool = True
) -> Optional[Tuple[str, CollectorConfig]]:
    """
    Determina qué collector mostrar basándose en el sistema de prioridades.
    
    Las prioridades funcionan secuencialmente: primero todos los de prioridad 1 hasta terminar,
    luego los de prioridad 2, etc.
    
    Args:
        test_id: ID del test
        subtest: Nombre del subtest
        question_index: Índice de la pregunta actual
        alternate: Si True, permite mostrar collectors; si False, siempre retorna None
        
    Returns:
        Tupla (nombre, config) del collector a mostrar, o None si no se debe mostrar ninguno
    """
    if not alternate:
        return None
    
    # Determinar qué prioridad está activa actualmente
    active_priority = _get_current_active_priority(test_id)
    if active_priority is None:
        return None
    
    question_key = f"{test_id}_{subtest}_{question_index}"
    
    # Solo buscar collectors de la prioridad activa
    collector = _select_collector_from_priority(active_priority, question_key, test_id, subtest, question_index)
    return collector


def should_show_alternate_after_question(
    test_id: str,
    subtest: str,
    question_index: int
) -> bool:
    """
    Decide si se debe mostrar un alternate después de mostrar una pregunta del test normal.
    Esta función se llama cuando el usuario presiona "Siguiente" en la navegación.
    
    Returns:
        True si se debe mostrar un alternate, False en caso contrario
    """
    # Determinar qué prioridad está activa
    active_priority = _get_current_active_priority(test_id)
    if active_priority is None:
        return False
    
    # Incrementar contador para hacer el seed único
    _increment_alternate_counter(test_id, subtest, question_index)
    
    # Obtener collectors disponibles de la prioridad activa
    available_collectors = []
    for name, config in _get_collectors_by_priority(active_priority):
        if _is_collector_finished(name, config):
            continue
        if name == "ask_missing_info":
            missing_key = find_next_missing_info_key(test_id)
            if missing_key is None:
                continue
        available_collectors.append((name, config))
    
    if not available_collectors:
        return False
    
    # Decidir si mostrar algo de esta prioridad (30% probabilidad)
    counter = _get_alternate_counter(test_id, subtest, question_index)
    seed = f"{test_id}_{subtest}_{question_index}_{counter}_priority_{active_priority}_show"
    deterministic_rng = random.Random(seed)
    return deterministic_rng.random() < 0.8


def show_alternate_content(
    test_id: str,
    subtest: str,
    question_index: int,
    alternate: bool = True
) -> bool:
    """
    Muestra el contenido alternado (info collector) si corresponde.
    Esta función se llama cuando show_alternate_now está en True.
    
    Args:
        test_id: ID del test
        subtest: Nombre del subtest
        question_index: Índice de la pregunta actual
        alternate: Si True, permite mostrar collectors
        
    Returns:
        True si se mostró un collector (y se detuvo la ejecución con st.stop()),
        False si no se mostró nada y se debe continuar con el test normal
    """
    if not alternate:
        return False
    
    # Obtener el collector de la prioridad activa usando la misma lógica
    active_priority = _get_current_active_priority(test_id)
    if active_priority is None:
        return False
    
    question_key = f"{test_id}_{subtest}_{question_index}"
    
    # Usar el mismo contador que se usó en should_show_alternate_after_question
    # (ya fue incrementado cuando se decidió mostrar)
    counter = _get_alternate_counter(test_id, subtest, question_index)
    
    # Obtener collectors disponibles
    available_collectors = []
    for name, config in _get_collectors_by_priority(active_priority):
        if _is_collector_finished(name, config):
            continue
        if name == "ask_missing_info":
            missing_key = find_next_missing_info_key(test_id)
            if missing_key is None:
                continue
        available_collectors.append((name, config))
    
    if not available_collectors:
        return False
    
    # Seleccionar el mismo collector que se decidió mostrar (determinista)
    if len(available_collectors) > 1:
        seed = f"{test_id}_{subtest}_{question_index}_{counter}_priority_{active_priority}_select"
        deterministic_rng = random.Random(seed)
        collector_info = deterministic_rng.choice(available_collectors)
    else:
        collector_info = available_collectors[0]
    
    collector_name, config = collector_info
    
    # Mostrar el collector
    try:
        show_function = config["show_function"]
        # Llamar la función con test_id (algunas pueden ignorarlo)
        # IMPORTANTE: Las funciones ask_for_* ya manejan su propio st.stop()
        # NO llamar st.stop() aquí porque interfiere con el procesamiento del botón
        show_function(test_id)
        # Si la función retorna sin llamar st.stop(), significa que procesó el botón
        # En ese caso, no necesitamos hacer nada más
    except Exception as e:
        st.error(f"Error al mostrar {collector_name}: {e}")
        # Si hay error, continuar con el test normal
        return False
    
    # Después de mostrar un collector, desactivar alternate para que la siguiente pregunta sea del test normal
    st.session_state["alternate"] = False
    
    # IMPORTANTE: NO llamar st.stop() aquí porque las funciones ask_for_* ya lo hacen
    # Si llegamos aquí, significa que la función no llamó st.stop(), lo cual es un error
    # Pero no debemos llamar st.stop() aquí porque interfiere con el procesamiento del botón
    return True

