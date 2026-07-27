-- Auto-exported from live Supabase (read-only dump)

-- === answered_questions_scores ===
CREATE OR REPLACE VIEW public.answered_questions_scores AS
 SELECT a.question_id,
    a.test_instance_id,
    a.subtest,
    'actual'::text AS caso,
    max(a.response_value) AS score
   FROM answers a
  WHERE a.subtest = 'criterios_diagnosticos'::text AND a.input_id = 'cd_1_v1'::text
  GROUP BY a.question_id, a.test_instance_id, a.subtest
UNION ALL
 SELECT a.question_id,
    a.test_instance_id,
    a.subtest,
    'infancia'::text AS caso,
        CASE
            WHEN max(a.response_value) FILTER (WHERE a.input_id = 'cd_2_v1'::text) = 0::numeric THEN 0::numeric
            WHEN max(a.response_value) FILTER (WHERE a.input_id = 'cd_2_v1'::text) = 1::numeric THEN 1::numeric
            WHEN max(a.response_value) FILTER (WHERE a.input_id = 'cd_2_v1'::text) = 3::numeric THEN max(a.response_value) FILTER (WHERE a.input_id = 'cd_3_v1'::text)
            ELSE NULL::numeric
        END AS score
   FROM answers a
  WHERE a.subtest = 'criterios_diagnosticos'::text
  GROUP BY a.question_id, a.test_instance_id, a.subtest
UNION ALL
 SELECT a.question_id,
    a.test_instance_id,
    a.subtest,
    'tdah'::text AS caso,
    max(a.response_value) AS score
   FROM answers a
  WHERE a.subtest = 'diagnostico_diferencial'::text AND a.input_id = 'dd_tdah_v1'::text
  GROUP BY a.question_id, a.test_instance_id, a.subtest
UNION ALL
 SELECT a.question_id,
    a.test_instance_id,
    a.subtest,
    'dim'::text AS caso,
    max(a.response_value) AS score
   FROM answers a
  WHERE a.subtest = 'diagnostico_diferencial'::text AND a.input_id = 'dd_dim_v1'::text
  GROUP BY a.question_id, a.test_instance_id, a.subtest
UNION ALL
 SELECT a.question_id,
    a.test_instance_id,
    a.subtest,
    'actual'::text AS caso,
    max(a.response_value) AS score
   FROM answers a
  WHERE a.subtest = ANY (ARRAY['factores_agudizantes_y_atenuantes'::text, 'comorbilidad_tp'::text])
  GROUP BY a.question_id, a.test_instance_id, a.subtest;;

-- === avg_test_score_by_dimension ===
CREATE OR REPLACE VIEW public.avg_test_score_by_dimension AS
 SELECT q.dimension,
    a.test_instance_id,
    avg(a.response_value::integer) AS score
   FROM questions q
     JOIN fake_answers a ON q.id = a.question_id
  GROUP BY q.dimension, a.test_instance_id;;

-- === demographics_and_dimensions_scores ===
CREATE OR REPLACE VIEW public.demographics_and_dimensions_scores AS
 WITH base AS (
         SELECT ti.id,
            ti.sex,
            ti.birthdate,
            EXTRACT(year FROM age(now(), ti.birthdate::timestamp with time zone)) AS age,
            ti.gender_identity,
            ti.education_level,
            ti.occupation,
            ti.country,
            ti.city,
            ti.zipcode,
            ti.neurodivergent_label,
            ti.diagnostic_history,
            ti.referral_code,
            ti.paid_package,
            ti.is_data_fake,
            sd.subtest,
            sd.dimension,
            sd.caso,
            sd.total_score,
            sd.avg_score
           FROM test_instances ti
             JOIN scores_by_dimension sd ON sd.test_instance_id = ti.id
        )
 SELECT id,
    sex,
    birthdate,
    age,
    gender_identity,
    education_level,
    occupation,
    country,
    city,
    zipcode,
    neurodivergent_label,
    diagnostic_history,
    referral_code,
    paid_package,
    is_data_fake,
    subtest,
    dimension,
    caso,
    total_score,
    avg_score,
        CASE
            WHEN age < 18::numeric THEN 'menor de 18'::text
            WHEN age < 26::numeric THEN '18-25'::text
            WHEN age < 36::numeric THEN '26-35'::text
            WHEN age < 46::numeric THEN '36-45'::text
            WHEN age < 56::numeric THEN '46-55'::text
            WHEN age < 66::numeric THEN '56-65'::text
            WHEN age < 76::numeric THEN '66-75'::text
            WHEN age < 86::numeric THEN '76-85'::text
            WHEN age < 96::numeric THEN '86-95'::text
            WHEN age < 106::numeric THEN '96-105'::text
            ELSE 'mayor de 105'::text
        END AS age_group
   FROM base b;;

-- === demographics_and_dimensions_scores_with_sphere ===
CREATE OR REPLACE VIEW public.demographics_and_dimensions_scores_with_sphere AS
 WITH base AS (
         SELECT ti.id,
            ti.sex,
            ti.birthdate,
            EXTRACT(year FROM age(now(), ti.birthdate::timestamp with time zone)) AS age,
            ti.gender_identity,
            ti.education_level,
            ti.occupation,
            ti.country,
            ti.city,
            ti.zipcode,
            ti.neurodivergent_label,
            ti.diagnostic_history,
            ti.referral_code,
            ti.paid_package,
            ti.is_data_fake,
            sd.subtest,
            sd.dimension,
            sd.sphere,
            sd.caso,
            sd.total_score,
            sd.avg_score
           FROM test_instances ti
             JOIN scores_by_dimension_and_sphere sd ON sd.test_instance_id = ti.id
        )
 SELECT id,
    sex,
    birthdate,
    age,
    gender_identity,
    education_level,
    occupation,
    country,
    city,
    zipcode,
    neurodivergent_label,
    diagnostic_history,
    referral_code,
    paid_package,
    is_data_fake,
    subtest,
    dimension,
    sphere,
    caso,
    total_score,
    avg_score,
        CASE
            WHEN age < 18::numeric THEN 'menor de 18'::text
            WHEN age < 26::numeric THEN '18-25'::text
            WHEN age < 36::numeric THEN '26-35'::text
            WHEN age < 46::numeric THEN '36-45'::text
            WHEN age < 56::numeric THEN '46-55'::text
            WHEN age < 66::numeric THEN '56-65'::text
            WHEN age < 76::numeric THEN '66-75'::text
            WHEN age < 86::numeric THEN '76-85'::text
            WHEN age < 96::numeric THEN '86-95'::text
            WHEN age < 106::numeric THEN '96-105'::text
            ELSE 'mayor de 105'::text
        END AS age_group
   FROM base b;;

-- === demographics_and_subdimensions_scores ===
CREATE OR REPLACE VIEW public.demographics_and_subdimensions_scores AS
 WITH base AS (
         SELECT ti.id,
            ti.sex,
            ti.birthdate,
            EXTRACT(year FROM age(now(), ti.birthdate::timestamp with time zone)) AS age,
            ti.gender_identity,
            ti.education_level,
            ti.occupation,
            ti.country,
            ti.city,
            ti.zipcode,
            ti.neurodivergent_label,
            ti.diagnostic_history,
            ti.referral_code,
            ti.paid_package,
            ti.is_data_fake,
            sd.subtest,
            sd.u_subdimension AS subdimension,
            sd.caso,
            sd.total_score,
            sd.avg_score
           FROM test_instances ti
             JOIN scores_by_subdimension sd ON sd.test_instance_id = ti.id
        )
 SELECT id,
    sex,
    birthdate,
    age,
    gender_identity,
    education_level,
    occupation,
    country,
    city,
    zipcode,
    neurodivergent_label,
    diagnostic_history,
    referral_code,
    paid_package,
    is_data_fake,
    subtest,
    subdimension,
    caso,
    total_score,
    avg_score,
        CASE
            WHEN age < 18::numeric THEN 'menor de 18'::text
            WHEN age < 26::numeric THEN '18-25'::text
            WHEN age < 36::numeric THEN '26-35'::text
            WHEN age < 46::numeric THEN '36-45'::text
            WHEN age < 56::numeric THEN '46-55'::text
            WHEN age < 66::numeric THEN '56-65'::text
            WHEN age < 76::numeric THEN '66-75'::text
            WHEN age < 86::numeric THEN '76-85'::text
            WHEN age < 96::numeric THEN '86-95'::text
            WHEN age < 106::numeric THEN '96-105'::text
            ELSE 'mayor de 105'::text
        END AS age_group
   FROM base b;;

-- === demographics_and_subdimensions_scores_with_sphere ===
CREATE OR REPLACE VIEW public.demographics_and_subdimensions_scores_with_sphere AS
 WITH base AS (
         SELECT ti.id,
            ti.sex,
            ti.birthdate,
            EXTRACT(year FROM age(now(), ti.birthdate::timestamp with time zone)) AS age,
            ti.gender_identity,
            ti.education_level,
            ti.occupation,
            ti.country,
            ti.city,
            ti.zipcode,
            ti.neurodivergent_label,
            ti.diagnostic_history,
            ti.referral_code,
            ti.paid_package,
            ti.is_data_fake,
            sd.subtest,
            sd.u_subdimension AS subdimension,
            sd.sphere,
            sd.caso,
            sd.total_score,
            sd.avg_score
           FROM test_instances ti
             JOIN scores_by_subdimension_and_sphere sd ON sd.test_instance_id = ti.id
        )
 SELECT id,
    sex,
    birthdate,
    age,
    gender_identity,
    education_level,
    occupation,
    country,
    city,
    zipcode,
    neurodivergent_label,
    diagnostic_history,
    referral_code,
    paid_package,
    is_data_fake,
    subtest,
    subdimension,
    sphere,
    caso,
    total_score,
    avg_score,
        CASE
            WHEN age < 18::numeric THEN 'menor de 18'::text
            WHEN age < 26::numeric THEN '18-25'::text
            WHEN age < 36::numeric THEN '26-35'::text
            WHEN age < 46::numeric THEN '36-45'::text
            WHEN age < 56::numeric THEN '46-55'::text
            WHEN age < 66::numeric THEN '56-65'::text
            WHEN age < 76::numeric THEN '66-75'::text
            WHEN age < 86::numeric THEN '76-85'::text
            WHEN age < 96::numeric THEN '86-95'::text
            WHEN age < 106::numeric THEN '96-105'::text
            ELSE 'mayor de 105'::text
        END AS age_group
   FROM base b;;

-- === fake_scores_by_dimension ===
CREATE OR REPLACE VIEW public.fake_scores_by_dimension AS
 SELECT q.subtest,
    q.dimension,
    a.test_instance_id,
    sum(a.response_value::integer) AS total_score,
    avg(a.response_value::integer) AS avg_score,
    count(*) AS count
   FROM questions q
     JOIN fake_answers a ON q.id = a.question_id
  GROUP BY q.subtest, q.dimension, a.test_instance_id;;

-- === fake_scores_by_subdimension ===
CREATE OR REPLACE VIEW public.fake_scores_by_subdimension AS
 SELECT q.subtest,
    q.subdimension,
    a.test_instance_id,
    sum(a.response_value::integer) AS total_score,
    avg(a.response_value::integer) AS avg_score,
    count(*) AS count
   FROM questions q
     JOIN fake_answers a ON q.id = a.question_id
  GROUP BY q.subtest, q.subdimension, a.test_instance_id;;

-- === question_completion ===
CREATE OR REPLACE VIEW public.question_completion AS
 SELECT q.id AS question_id,
    q.subtest,
    a.test_instance_id,
    count(*) FILTER (WHERE i.is_mandatory) AS mandatory_total,
    count(*) FILTER (WHERE i.is_mandatory AND a.input_id IS NOT NULL) AS mandatory_answered,
        CASE
            WHEN count(*) FILTER (WHERE i.is_mandatory) > 0 AND count(*) FILTER (WHERE i.is_mandatory AND a.input_id IS NOT NULL) = count(*) FILTER (WHERE i.is_mandatory) THEN true
            ELSE false
        END AS is_question_complete
   FROM questions q
     JOIN input_structures i ON q.structures_group_id = i.group_id
     LEFT JOIN answers a ON a.input_id = i.input_id AND a.test_instance_id IS NOT NULL
  GROUP BY q.id, q.subtest, a.test_instance_id;;

-- === question_completion_status ===
CREATE OR REPLACE VIEW public.question_completion_status AS
 WITH latest_answers AS (
         SELECT DISTINCT ON (a.test_instance_id, a.question_id, a.input_id) a.test_instance_id,
            a.question_id,
            a.input_id,
            a.response_text,
            a.response_value,
            COALESCE(a.updated_at, a.created_at) AS ts
           FROM answers a
          ORDER BY a.test_instance_id, a.question_id, a.input_id, (COALESCE(a.updated_at, a.created_at)) DESC
        ), active_tests AS (
         SELECT test_instances.id AS test_instance_id
           FROM test_instances
        )
 SELECT t.test_instance_id,
    q.subtest,
    q.id AS question_id,
    q.item_number,
    count(*) FILTER (WHERE s.is_mandatory) AS mandatory_total,
    count(la.input_id) FILTER (WHERE s.is_mandatory AND (la.response_text IS NOT NULL OR la.response_value IS NOT NULL)) AS mandatory_answered,
    count(la.input_id) FILTER (WHERE s.is_mandatory AND (la.response_text IS NOT NULL OR la.response_value IS NOT NULL)) = count(*) FILTER (WHERE s.is_mandatory) AND count(*) FILTER (WHERE s.is_mandatory) > 0 AS is_answered
   FROM active_tests t
     CROSS JOIN questions q
     JOIN input_structures s ON s.group_id = q.structures_group_id
     LEFT JOIN latest_answers la ON la.test_instance_id = t.test_instance_id AND la.question_id = q.id AND la.input_id = s.input_id
  GROUP BY t.test_instance_id, q.subtest, q.id, q.item_number;;

-- === questions_with_inputs ===
CREATE OR REPLACE VIEW public.questions_with_inputs AS
 SELECT q.id AS question_id,
    i.input_id,
    i.input_order,
    q.text,
    q.specified_text_for_input_structures AS text_json,
    q.subtest,
    q.dimension,
    q.dimension_description,
    q.subdimension,
    i.input_type,
    i.input_text,
    i.upper_markdown,
    i.lower_markdown,
    i.options,
    i.default_text_value,
    i.logic_structure_dependencies,
    i.should_save_immediately AS save_immediately,
    i.vspace_size,
    i.should_add_divider AS add_divider,
    i.is_mandatory,
    q.structures_group_id
   FROM questions q
     JOIN input_structures i ON q.structures_group_id = i.group_id;;

-- === scores_by_dimension ===
CREATE OR REPLACE VIEW public.scores_by_dimension AS
 SELECT q.subtest,
    q.dimension,
    a.test_instance_id,
    a.caso,
    sum(a.score) AS total_score,
    avg(a.score) AS avg_score,
    count(*) AS count
   FROM questions q
     JOIN answered_questions_scores a ON q.id = a.question_id
  GROUP BY q.subtest, q.dimension, a.test_instance_id, a.caso;;

-- === scores_by_dimension_and_sphere ===
CREATE OR REPLACE VIEW public.scores_by_dimension_and_sphere AS
 SELECT q.subtest,
    q.dimension,
    q.sphere,
    a.test_instance_id,
    a.caso,
    sum(a.score) AS total_score,
    avg(a.score) AS avg_score,
    count(*) AS count
   FROM questions q
     JOIN answered_questions_scores a ON q.id = a.question_id
  GROUP BY q.subtest, q.dimension, a.test_instance_id, a.caso, q.sphere;;

-- === scores_by_subdimension ===
CREATE OR REPLACE VIEW public.scores_by_subdimension AS
 SELECT q.subtest,
    q.u_subdimension,
    a.test_instance_id,
    a.caso,
    sum(a.score) AS total_score,
    avg(a.score) AS avg_score,
    count(*) AS count
   FROM ( SELECT qs.id,
            qs.subtest,
            qs.dimension,
            qs.dimension_description,
            qs.subdimension,
            qs.subdimension_description,
            qs.item_number,
            qs.text,
            qs.target_age_group,
            qs.tags,
            qs.reference,
            qs.rationale,
            qs.created_at,
            qs.structures_group_id,
            qs.specified_text_for_input_structures,
            concat(qs.dimension, '_', qs.subdimension) AS u_subdimension
           FROM questions qs) q
     JOIN answered_questions_scores a ON q.id = a.question_id
  GROUP BY q.subtest, q.u_subdimension, a.test_instance_id, a.caso;;

-- === scores_by_subdimension_and_sphere ===
CREATE OR REPLACE VIEW public.scores_by_subdimension_and_sphere AS
 SELECT q.subtest,
    q.u_subdimension,
    q.sphere,
    a.test_instance_id,
    a.caso,
    sum(a.score) AS total_score,
    avg(a.score) AS avg_score,
    count(*) AS count
   FROM ( SELECT qs.id,
            qs.subtest,
            qs.dimension,
            qs.dimension_description,
            qs.subdimension,
            qs.subdimension_description,
            qs.item_number,
            qs.text,
            qs.target_age_group,
            qs.tags,
            qs.reference,
            qs.rationale,
            qs.created_at,
            qs.structures_group_id,
            qs.specified_text_for_input_structures,
            qs.sphere,
            concat(qs.dimension, '_', qs.subdimension) AS u_subdimension
           FROM questions qs) q
     JOIN answered_questions_scores a ON q.id = a.question_id
  GROUP BY q.subtest, q.u_subdimension, a.test_instance_id, a.caso, q.sphere;;

-- === subtest_completion ===
CREATE OR REPLACE VIEW public.subtest_completion AS
 SELECT test_instance_id,
    subtest,
    count(*) AS questions_total,
    count(*) FILTER (WHERE is_answered) AS questions_completed,
    bool_and(is_answered) AS is_subtest_complete,
    array_agg(question_id ORDER BY item_number) FILTER (WHERE NOT is_answered) AS incomplete_questions
   FROM question_completion_status qcs
  GROUP BY test_instance_id, subtest;;

-- === test_scores_by_dimension ===
CREATE OR REPLACE VIEW public.test_scores_by_dimension AS
 SELECT a.subtest,
    q.dimension,
    a.test_instance_id,
    sum(a.response_value::integer) AS total_score,
    avg(a.response_value::integer) AS avg_score,
    count(*) AS count
   FROM questions q
     JOIN fake_answers a ON q.id = a.question_id
  GROUP BY a.subtest, q.dimension, a.test_instance_id;;
