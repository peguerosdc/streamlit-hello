# Arquitectura del Info Collector Intercalado

## 📋 Resumen de la Funcionalidad

Se implementó un sistema que **intercala preguntas del cuestionario principal con solicitudes de información demográfica adicional** (sexo, género, educación, ocupación, etc.) de forma aleatoria pero determinista, para no saturar al usuario con formularios largos al inicio.

---

## 🏗️ Componentes Construidos

### 1. **Sistema de Detección de Campos Faltantes**
**Archivo:** `utils/welcome/input_data_validation.py`

- **`find_next_missing_info_key(test_instance_id)`**: 
  - Busca el primer campo faltante en `test_info` en orden de prioridad
  - Retorna `None` si todos los campos están completos
  - **Orden de prioridad:** sex → gender_identity → education_level → occupation → country → city → zipcode → neurodivergent_label → diagnostic_history → referral_code

- **`_check_test_info_existence(test_instance_id)`**:
  - Primero busca en `session_state`, si no existe, consulta Supabase
  - Cachea el resultado en `session_state` para evitar consultas repetidas

### 2. **Sistema de Mostrado Aleatorio Determinista**
**Archivo:** `no_pages/criterios_diagnosticos.py`

- **Decisión aleatoria basada en pregunta específica:**
  ```python
  deterministic_rng = random.Random(f"{test_id}_{subtest}_{question_index}_info_collector")
  show_info_collector = deterministic_rng.random() < 0.3  # 30% de probabilidad
  ```
  - **Determinista:** La misma pregunta siempre toma la misma decisión
  - **Aleatorio:** Diferentes preguntas pueden mostrar o no el info collector
  - **Probabilidad:** 30% (configurable)

### 3. **Sistema de Prevención de Repetición**
**Archivo:** `no_pages/criterios_diagnosticos.py`

- **`display_test` como diccionario:**
  ```python
  question_key = f"{test_id}_{subtest}_{question_index}"
  st.session_state["display_test"][question_key] = True  # Después de completar
  ```
  - Rastrea qué preguntas ya mostraron el info collector
  - Evita mostrar el mismo info collector múltiples veces en la misma pregunta
  - Se marca como `True` **solo cuando el usuario completa la información**, no cuando se muestra

### 4. **Sistema de Datos Curiosos Deterministas**
**Archivo:** `utils/welcome/input_data_validation.py`

- **`curious_facts_for_info_collector`**: Diccionario con datos curiosos por tipo de campo
- **Selección determinista:**
  ```python
  deterministic_rng = random.Random(f"{test_id}_{subtest}_{question_index}_{key}_curious_fact")
  fact_index = deterministic_rng.randint(0, len(facts_list) - 1)
  ```
  - El mismo dato curioso se muestra siempre para la misma combinación
  - Evita el "parpadeo" de contenido al recargar

### 5. **Funciones de Captura de Información**
**Archivo:** `utils/welcome/input_data_validation.py`

- **`ask_for_sex()`, `ask_for_gender_identity()`, etc.:**
  - Cada función muestra un formulario específico
  - Al guardar, actualiza tanto `session_state` como Supabase
  - Marca `display_test[question_key] = True` para evitar repetición
  - Hace `st.rerun()` para continuar el flujo

- **`_save_info_to_db_and_session()`:**
  - Guarda en `session_state["test_info"]`
  - Actualiza Supabase usando `update_test_data_to_supabase()`
  - Marca la pregunta como "ya mostrada"

### 6. **Control de Flujo con `st.stop()`**
**Archivo:** `utils/welcome/input_data_validation.py`

- **`ask_for_next_missing_info()`** usa `st.stop()` después de mostrar el formulario
- **Evita loops infinitos:** Detiene la ejecución hasta que el usuario complete la información
- El rerun solo ocurre cuando el usuario presiona "Guardar"

---

## 🐛 Errores Cometidos y Soluciones

### **Error 1: Lógica de `display_test` Invertida**
**Problema:**
```python
# ❌ INCORRECTO: Se marcaba como True al mostrar, no al completar
if show_info_collector:
    ask_for_next_missing_info()
    st.session_state["display_test"][question_key] = True  # ❌ Muy temprano
```

**Solución:**
```python
# ✅ CORRECTO: Se marca solo cuando el usuario completa la información
def _save_info_to_db_and_session(..., subtest, question_index):
    # ... guardar información ...
    st.session_state["display_test"][question_key] = True  # ✅ Después de guardar
```

**Por qué funciona mejor:** Evita que se marque como "mostrado" antes de que el usuario complete la información, permitiendo que se muestre nuevamente si es necesario.

---

### **Error 2: Loop Infinito por Múltiples `st.rerun()`**
**Problema:**
```python
# ❌ INCORRECTO: Múltiples reruns causaban loops
def ask_for_next_missing_info():
    # ... mostrar formulario ...
    # No había st.stop(), así que continuaba ejecutando

def criterios_diagnosticos():
    if show_info_collector:
        ask_for_next_missing_info()
        continue_test()  # ❌ Otro rerun innecesario
```

**Solución:**
```python
# ✅ CORRECTO: st.stop() detiene la ejecución
def ask_for_next_missing_info():
    # ... mostrar formulario ...
    st.stop()  # ✅ Detiene aquí

def criterios_diagnosticos():
    if show_info_collector:
        ask_for_next_missing_info()
        # ✅ No necesita continue_test(), st.stop() ya detuvo
```

**Por qué funciona mejor:** `st.stop()` detiene la ejecución del script hasta que el usuario interactúe, evitando reruns infinitos y el "parpadeo" de contenido.

---

### **Error 3: Selección Aleatoria No Determinista**
**Problema:**
```python
# ❌ INCORRECTO: Cambiaba en cada render
curious_fact = random.choice(curious_facts_for_info_collector[key])
```

**Solución:**
```python
# ✅ CORRECTO: Determinista basado en contexto
deterministic_rng = random.Random(f"{test_id}_{subtest}_{question_index}_{key}_curious_fact")
fact_index = deterministic_rng.randint(0, len(facts_list) - 1)
curious_fact = facts_list[fact_index]
```

**Por qué funciona mejor:** El mismo dato curioso se muestra siempre para la misma combinación, evitando cambios visuales confusos al recargar.

---

### **Error 4: Verificación de Campos Faltantes Incompleta**
**Problema:**
```python
# ❌ INCORRECTO: Solo verificaba si existía, no si era None o vacío
for key, value in test_info.items():
    if value is None:  # ❌ No verificaba strings vacíos
        return key
```

**Solución:**
```python
# ✅ CORRECTO: Verifica None y strings vacíos
expected_fields = ["sex", "gender_identity", ...]  # Lista explícita
for key in expected_fields:
    value = test_info.get(key)
    if value is None or value == "":  # ✅ Verifica ambos casos
        return key
```

**Por qué funciona mejor:** Asegura que campos con strings vacíos también se consideren faltantes, y usa una lista explícita en lugar de iterar sobre todos los campos (algunos pueden ser None legítimamente).

---

### **Error 5: Inicialización Incompleta de Campos en Nuevo Test**
**Problema:**
```python
# ❌ INCORRECTO: Solo se guardaban campos del formulario inicial
test_info = {
    "id": test_id,
    "name": name,
    "email": email,
    # ❌ Campos faltantes no se inicializaban como None
}
```

**Solución:**
```python
# ✅ CORRECTO: Inicializa todos los campos esperados como None
default_fields = {
    "sex": None,
    "gender_identity": None,
    # ... todos los campos ...
}
test_info = {
    **default_fields,  # ✅ Primero valores por defecto
    **form_payload,    # ✅ Luego sobrescribir con lo del formulario
}
```

**Por qué funciona mejor:** `find_next_missing_info_key()` puede encontrar campos faltantes desde el inicio, no solo después de que se intenten usar.

---

## 🎯 Flujo Completo del Sistema

1. **Usuario inicia nuevo test** → Solo se capturan: nombre, email, fecha de nacimiento
2. **Usuario llega a una pregunta del cuestionario** → Sistema verifica si hay campos faltantes
3. **Si hay campos faltantes Y probabilidad aleatoria (30%)** → Muestra info collector
4. **Info collector muestra:**
   - Dato curioso determinista (siempre el mismo para esa pregunta)
   - Formulario del campo faltante
5. **Usuario completa y guarda** → Se actualiza `test_info` y Supabase
6. **Se marca pregunta como "ya mostrada"** → No se volverá a mostrar en esa pregunta
7. **Flujo continúa con el cuestionario** → Proceso se repite en otras preguntas

---

## 🔑 Conceptos Clave Aprendidos

1. **RNG Determinista:** Usar `random.Random(seed)` con una semilla fija permite tener aleatoriedad pero con resultados reproducibles.

2. **`st.stop()` vs `st.rerun()`:** 
   - `st.stop()`: Detiene la ejecución hasta interacción del usuario
   - `st.rerun()`: Reinicia el script desde el principio
   - Combinarlos correctamente evita loops infinitos

3. **Estado Persistente:** Usar `session_state` como diccionario anidado permite rastrear estado por pregunta sin conflictos.

4. **Separación de Responsabilidades:** 
   - Detección de campos faltantes → `find_next_missing_info_key()`
   - Decisión de mostrar → Lógica en `criterios_diagnosticos.py`
   - Mostrado y captura → `ask_for_next_missing_info()` y funciones `ask_for_*`

5. **Inicialización Explícita:** Inicializar todos los campos esperados como `None` desde el inicio facilita la detección de campos faltantes.

---

## 📊 Estructura de Datos Clave

```python
st.session_state = {
    "test_info": {
        "id": "...",
        "name": "...",
        "sex": None,  # Campo faltante
        "gender_identity": None,  # Campo faltante
        # ...
    },
    "display_test": {
        "test_id_subtest_0": True,  # Ya se mostró en pregunta 0
        "test_id_subtest_3": True,  # Ya se mostró en pregunta 3
        # ...
    },
    "subtest": {
        "question_index": 5,
        # ...
    }
}
```

---

## ✅ Resultado Final

- ✅ Info collector se muestra aleatoriamente (30% de probabilidad)
- ✅ No se repite en la misma pregunta
- ✅ Datos curiosos son deterministas (no cambian al recargar)
- ✅ No hay loops infinitos ni parpadeos
- ✅ Flujo suave y no intrusivo para el usuario
- ✅ Información se guarda correctamente en Supabase

