import psycopg2
import os
import pandas as pd
from psycopg2.extras import RealDictCursor
import dotenv
dotenv.load_dotenv()

def connect_to_db():
    print("Connecting to database...")
    print(os.getenv("DB_HOST"))
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),        
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode="require"
    )
    return conn

def run_query_with_params(sql_placeholder: str, params_dict: dict):
    # Convertir el diccionario a una tupla en el orden de los placeholders %s
    # En Python 3.7+, los diccionarios mantienen el orden de inserción
    # Extraemos los valores en el orden en que aparecen en el diccionario
    params_tuple = tuple(params_dict.values())
    print(f"SQL: {sql_placeholder}")
    print(f"Params: {params_tuple}")
    conn = connect_to_db()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql_placeholder, params_tuple)
        rows = cur.fetchall()
    conn.close()
    return pd.DataFrame(rows)
