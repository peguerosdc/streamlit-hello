-- Auto-exported RPCs/triggers from live Supabase

-- === calculate_response_value_from_text ===
CREATE OR REPLACE FUNCTION public.calculate_response_value_from_text()
 RETURNS trigger
 LANGUAGE plpgsql
AS $function$
BEGIN
  -- Aquí va tu lógica CASE
  NEW.response_value := CASE
  -- Aquí mapeamos numeros en texto a numeros
    WHEN NEW.response_text ~ '^[0-9]+(\.[0-9]+)?$' THEN (NEW.response_text)::float

  -- Aqui la lógica en general para las escalas likert de frecuencia
    WHEN NEW.response_text = 'Muy frecuentemente' THEN 4
    WHEN NEW.response_text = 'Frecuentemente' THEN 3
    WHEN NEW.response_text = 'A veces' THEN 2
    WHEN NEW.response_text = 'Raramente' THEN 1
    WHEN NEW.response_text = 'Nunca' THEN 0

   -- Aqui la lógica en general para las escalas likert de acuerdo
    WHEN NEW.response_text = 'Totalmente de acuerdo' THEN 4
    WHEN NEW.response_text = 'De acuerdo' THEN 3
    WHEN NEW.response_text = 'Neutral' THEN 2
    WHEN NEW.response_text = 'En desacuerdo' THEN 1
    WHEN NEW.response_text = 'Totalmente en desacuerdo' THEN 0

  --Aquí la lógica para criterios diagnósticos
    WHEN NEW.subtest = 'criterios_diagnosticos' AND NEW.input_id = 'cd_2_v1' AND NEW.response_text = 'Sí' THEN 3
    WHEN NEW.subtest = 'criterios_diagnosticos' AND NEW.input_id = 'cd_2_v1' AND NEW.response_text = 'Si' THEN 3
    WHEN NEW.subtest = 'criterios_diagnosticos' AND NEW.input_id = 'cd_2_v1' AND NEW.response_text = 'No' THEN 0
    WHEN NEW.subtest = 'criterios_diagnosticos' AND NEW.input_id = 'cd_2_v1' AND NEW.response_text = 'No recuerdo' THEN 1

    WHEN NEW.subtest = 'criterios_diagnosticos' AND NEW.input_id = 'cd_3_v1' AND NEW.response_text = 'No recuerdo' THEN 2

  -- Aqui la logica para diagnostico diferencial
    WHEN NEW.subtest = 'diagnostico_diferencial' AND NEW.input_id = 'dd_1_v1' AND NEW.response_text = 'Desplegar motivos' THEN 1
    WHEN NEW.subtest = 'diagnostico_diferencial' AND NEW.input_id = 'dd_1_v1' AND NEW.response_text = 'No' THEN 0

    ELSE 0
  END;
  RETURN NEW;
END;
$function$


-- === complete_app_input_key ===
CREATE OR REPLACE FUNCTION public.complete_app_input_key()
 RETURNS trigger
 LANGUAGE plpgsql
AS $function$
BEGIN
  -- Solo si está en NULL
  IF NEW.app_input_key IS NULL THEN
    NEW.app_input_key := NEW.question_id || '_' || NEW.input_id;
  END IF;

  RETURN NEW;
END;
$function$


-- === find_answers_by_test_instance_id_prefix ===
CREATE OR REPLACE FUNCTION public.find_answers_by_test_instance_id_prefix(prefix text)
 RETURNS SETOF answers
 LANGUAGE sql
 STABLE
AS $function$
    select *
    from answers
    where test_instance_id::text ilike prefix || '%'
$function$


-- === find_answers_by_test_prefix ===
CREATE OR REPLACE FUNCTION public.find_answers_by_test_prefix(prefix text)
 RETURNS SETOF answers
 LANGUAGE sql
 STABLE
AS $function$
    select *
    from answers
    where test_instance_id::text ilike prefix || '%'
$function$


-- === find_test_instance_by_prefix ===
CREATE OR REPLACE FUNCTION public.find_test_instance_by_prefix(prefix text)
 RETURNS SETOF test_instances
 LANGUAGE sql
 STABLE
AS $function$
    select *
    from test_instances
    where id::text ilike prefix || '%'
    limit 1;
$function$


-- === update_answers_updated_at ===
CREATE OR REPLACE FUNCTION public.update_answers_updated_at()
 RETURNS trigger
 LANGUAGE plpgsql
AS $function$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$function$

