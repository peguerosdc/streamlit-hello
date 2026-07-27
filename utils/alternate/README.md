# Sistema de Alternación (Alternate System)

## 📋 Índice
1. [¿Qué es el sistema de alternación?](#qué-es-el-sistema-de-alternación)
2. [¿Por qué existe?](#por-qué-existe)
3. [Cómo funciona](#cómo-funciona)
4. [Arquitectura del sistema](#arquitectura-del-sistema)
5. [Flujo de ejecución](#flujo-de-ejecución)
6. [Cómo agregar un nuevo collector](#cómo-agregar-un-nuevo-collector)
7. [Conceptos clave](#conceptos-clave)

---

## ¿Qué es el sistema de alternación?

El sistema de alternación permite intercalar **preguntas del test principal** con **info collectors** (como formularios de información faltante o tests de inteligencia) de forma automática y determinista.

### Ejemplo visual:
```
Test pregunta 1 → Info collector (sexo) → Test pregunta 2 → Test pregunta 3 → 
 Test pregunta 4 → Info collector (hasta última pregunta) → ... Test pregunta k → Test de inteligencia 
```

---

## ¿Por qué existe?

### Problema original:
- Necesitábamos recopilar información del usuario (sexo, género, educación, etc.) durante el test
- No queríamos interrumpir el flujo con un formulario largo al inicio
- Queríamos hacer el test más dinámico e interesante

### Solución:
- **Intercalar** la recopilación de información con las preguntas del test
- Usar un sistema de **prioridades** para decidir qué mostrar primero
- Implementar **probabilidades** para no ser demasiado intrusivo (30% de probabilidad)

---

## Cómo funciona

### 1. Flujo básico

```
Usuario responde pregunta del test
    ↓
Presiona "Siguiente"
    ↓
¿Se decide mostrar alternate? (30% probabilidad)
    ↓
SÍ → Mostrar alternate (info collector o test de inteligencia)
    ↓
Usuario completa alternate
    ↓
Volver a pregunta del test normal
```

### 2. Sistema de prioridades

Los collectors se organizan por **prioridad** (menor número = mayor prioridad):

- **Prioridad 1**: Info collectors (recopilación de datos faltantes)
  - Se muestran primero hasta completarse
  - Ejemplo: `ask_missing_info` (pregunta por sexo, género, educación, etc.)

- **Prioridad 2**: Tests de inteligencia
  - Se muestran después de que terminen los de prioridad 1
  - Ejemplo: `pseudo_raven` (test de secuencias numéricas)

- **Prioridad 3+**: Otros collectors futuros
  - Se muestran después de que terminen los de prioridad anterior

### 3. Probabilidad de mostrar

Cada vez que el usuario presiona "Siguiente", se lanza un "dado" con **30% de probabilidad** de mostrar un alternate. Esto evita ser demasiado intrusivo.

---

## Arquitectura del sistema

### Componentes principales

#### 1. `utils/alternate.py` - Motor central
- **`INFO_COLLECTORS_REGISTRY`**: Registro de todos los collectors disponibles
- **`should_show_alternate_after_question()`**: Decide si mostrar un alternate después de una pregunta
- **`show_alternate_content()`**: Muestra el alternate seleccionado
- **`_get_current_active_priority()`**: Determina qué prioridad está activa
- **`_select_collector_from_priority()`**: Selecciona un collector de una prioridad específica

#### 2. `no_pages/criterios_diagnosticos.py` - Punto de entrada
- Verifica si debe mostrar un alternate antes de mostrar la pregunta del test
- Maneja el flag `show_alternate_now` que activa la visualización del alternate

#### 3. `utils/navigation.py` - Decisión de alternación
- Cuando el usuario presiona "Siguiente", llama a `should_show_alternate_after_question()`
- Si retorna `True`, establece `show_alternate_now = True`

#### 4. Collectors individuales
- **`utils/welcome/input_data_validation.py`**: `ask_for_next_missing_info()` y funciones `ask_for_*`
- **`other_info_collectors/pseudo_raven.py`**: `show_pseudo_raven_question()`

---

## Flujo de ejecución

### Paso a paso detallado

#### 1. Usuario está en una pregunta del test
```python
# En criterios_diagnosticos.py
translate_db_question_and_input_structures_logic_to_streamlit_logic(...)
```

#### 2. Usuario presiona "Siguiente"
```python
# En navigation.py - navigation_between_questions()
if st.button("Siguiente"):
    st.session_state[subtest]["question_index"] += 1
    
    # Decidir si mostrar alternate
    if should_show_alternate_after_question(...):
        st.session_state["show_alternate_now"] = True
    
    st.rerun()
```

#### 3. En el siguiente rerun, se verifica `show_alternate_now`
```python
# En criterios_diagnosticos.py
if alternate and st.session_state.get("show_alternate_now", False):
    show_alternate_content(...)  # Muestra el alternate y usa st.stop()
    return
```

#### 4. `show_alternate_content()` selecciona y muestra el collector
```python
# En alternate.py
def show_alternate_content(...):
    # 1. Determinar prioridad activa
    active_priority = _get_current_active_priority(test_id)
    
    # 2. Obtener collectors disponibles de esa prioridad
    available_collectors = [...]
    
    # 3. Seleccionar collector determinísticamente
    collector_name, config = ...
    
    # 4. Mostrar el collector
    show_function = config["show_function"]
    show_function(test_id)  # Usa st.stop() internamente
```

#### 5. Usuario completa el alternate
```python
# En ask_for_sex() o show_pseudo_raven_question()
if st.button("Guardar"):
    # Guardar información
    _save_info_to_db_and_session(...)
    
    # Limpiar flags
    st.session_state["alternate"] = False
    st.session_state["show_alternate_now"] = False
    
    st.rerun()
```

#### 6. Vuelve a pregunta del test normal
```python
# En criterios_diagnosticos.py
# show_alternate_now está en False, así que se muestra la pregunta normal
translate_db_question_and_input_structures_logic_to_streamlit_logic(...)
```

---

## Cómo agregar un nuevo collector

### Paso 1: Crear la función que muestra el collector

```python
# En tu_archivo.py
def show_mi_nuevo_collector(test_id=None):
    """Muestra tu collector personalizado."""
    # Tu lógica aquí
    respuesta = st.text_input("Tu pregunta")
    
    if st.button("Guardar"):
        # Guardar información
        # ...
        
        # IMPORTANTE: Limpiar flags después de guardar
        st.session_state["alternate"] = False
        st.session_state["show_alternate_now"] = False
        st.rerun()
    else:
        st.stop()  # Detener ejecución hasta que el usuario interactúe
```

### Paso 2: Crear función que verifica si está terminado

```python
def is_mi_nuevo_collector_finished():
    """Retorna True si el collector está completado."""
    # Tu lógica aquí
    return st.session_state.get("mi_collector_completado", False)
```

### Paso 3: Registrar el collector

```python
# En alternate.py o en tu archivo de inicialización
from utils.alternate import register_collector

register_collector(
    name="mi_nuevo_collector",
    show_function=lambda test_id=None: show_mi_nuevo_collector(test_id),
    priority=2,  # Prioridad (1 = más alta, 2 = media, 3+ = baja)
    probability=0.3,  # 30% de probabilidad de mostrar
    is_finished_function=is_mi_nuevo_collector_finished,
    display_key_prefix="mi_collector"
)
```

### Ejemplo completo

Ver `other_info_collectors/pseudo_raven.py` como ejemplo real de collector.

---

## Conceptos clave

### Flags de estado

#### `alternate` (bool)
- **`True`**: Se puede mostrar un alternate (estado normal)
- **`False`**: Acabamos de mostrar un alternate, ahora mostrar pregunta del test

#### `show_alternate_now` (bool)
- **`True`**: Se decidió mostrar un alternate después de presionar "Siguiente"
- **`False`**: No mostrar alternate en este rerun

**IMPORTANTE**: `show_alternate_now` solo se establece cuando el usuario presiona "Siguiente", y se limpia cuando el usuario completa el alternate.

### Determinismo

El sistema usa **RNG determinista** (Random Number Generator) para:
- Decidir si mostrar un alternate (mismo resultado para el mismo contexto)
- Seleccionar qué collector mostrar (si hay múltiples disponibles)

Esto asegura que el comportamiento sea **consistente** y **reproducible**.

### `st.stop()` y `st.rerun()`

- **`st.stop()`**: Detiene la ejecución del script. Se usa en collectors para mantener el formulario visible hasta que el usuario interactúe.
- **`st.rerun()`**: Reinicia la ejecución del script. Se usa después de guardar información o avanzar preguntas.

**Flujo típico en un collector**:
```python
def show_collector():
    # Mostrar formulario
    respuesta = st.text_input("Pregunta")
    
    if st.button("Guardar"):
        # Guardar información
        # ...
        st.rerun()  # Reiniciar para mostrar siguiente contenido
    else:
        st.stop()  # Detener hasta que el usuario presione "Guardar"
```

---

## Preguntas frecuentes

### ¿Por qué a veces no se muestra el alternate aunque debería?

1. **Probabilidad**: Solo hay 30% de probabilidad de mostrar un alternate
2. **Prioridad**: Si hay collectors de prioridad 1 activos, los de prioridad 2 no se muestran
3. **Estado terminado**: Si el collector ya está completado, no se muestra

### ¿Por qué el alternate se muestra cuando selecciono un radio?

Esto puede pasar si `show_alternate_now` no se limpió correctamente. El sistema ahora limpia este flag automáticamente cuando se muestra la pregunta del test normal.

### ¿Cómo cambio la probabilidad de mostrar un alternate?

Modifica el parámetro `probability` en `register_collector()` o en `should_show_alternate_after_question()`.

### ¿Puedo tener múltiples collectors de la misma prioridad?

Sí. Si hay múltiples collectors disponibles de la misma prioridad, se selecciona uno aleatoriamente (pero determinísticamente) cuando se decide mostrar un alternate.

---

## Resumen

El sistema de alternación es un **motor flexible** que permite intercalar contenido adicional (formularios, tests, etc.) con las preguntas del test principal de forma **automática**, **determinista** y **no intrusiva**.

**Ventajas**:
- ✅ No interrumpe el flujo del test
- ✅ Recopila información de forma gradual
- ✅ Sistema extensible (fácil agregar nuevos collectors)
- ✅ Comportamiento determinista y reproducible
- ✅ Control de prioridades y probabilidades

**Desventajas**:
- ⚠️ Requiere entender el flujo de `st.stop()` y `st.rerun()`
- ⚠️ Los flags de estado deben manejarse cuidadosamente
- ⚠️ Debugging puede ser complejo debido a múltiples reruns

---

## Referencias

- `utils/alternate.py`: Implementación principal
- `other_info_collectors/pseudo_raven.py`: Ejemplo real de collector
- `no_pages/criterios_diagnosticos.py`: Punto de entrada del sistema
- `utils/navigation.py`: Lógica de decisión de alternación

