## Importación de la clase DAG para definir el workflow
from airflow import DAG

## Operador para descargar archivos desde Google Cloud Storage (GCS) al sistema local
from airflow.providers.google.cloud.transfers.gcs_to_local import GCSToLocalFilesystemOperator

## Operador para listar objetos dentro de un bucket de GCS
from airflow.providers.google.cloud.operators.gcs import GCSListObjectsOperator

## Operador para ejecutar funciones Python personalizadas
from airflow.operators.python import PythonOperator

## Hook base de Airflow para obtener conexiones definidas en la UI (Admin → Connections)
from airflow.hooks.base_hook import BaseHook

## Importación para manejar fechas en Airflow
from datetime import datetime

## Pandas para manipulación de datos
import pandas as pd

## SQLAlchemy para crear el engine de conexión a PostgreSQL
import sqlalchemy


## -----------------------------
## TRANSFORM & LOAD STEP
## -----------------------------
## Esta función:
## 1. Obtiene la conexión a PostgreSQL desde Airflow
## 2. Crea un engine SQLAlchemy
## 3. Lee el CSV descargado
## 4. Inserta los datos en una tabla PostgreSQL
def load_to_sql(file_path):

    ## Obtener la conexión correcta desde Airflow
    conn = BaseHook.get_connection('postgress')

    ## Crear el engine de SQLAlchemy (FORMA CORRECTA)
    engine = sqlalchemy.create_engine(
        f"postgresql+psycopg2://{conn.login}:{conn.password}"
        f"@{conn.host}:{conn.port}/{conn.schema}"
    )

    ## Leer el archivo CSV descargado desde GCS
    df = pd.read_csv(file_path)

    ## Cargar el DataFrame a PostgreSQL
    ## - name="titanic": nombre de la tabla
    ## - if_exists="replace": borra y recrea la tabla
    ## - index=False: no guarda el índice del DataFrame
    df.to_sql(
        name="titanic",
        con=engine,
        if_exists="replace",
        index=False
    )


## -----------------------------
## DEFINICIÓN DEL DAG
## -----------------------------
with DAG(
    ## Identificador único del DAG en Airflow
    dag_id="extract_titanic_data",

    ## No se ejecuta automáticamente (solo manual)
    schedule_interval=None,

    ## Fecha de inicio del DAG
    start_date=datetime(2023, 1, 1),

    ## Evita ejecuciones retroactivas
    catchup=False,
) as dag:

    ## -----------------------------
    ## EXTRACT STEP
    ## -----------------------------

    ## Tarea para listar los archivos disponibles en el bucket de GCS
    list_files = GCSListObjectsOperator(
        task_id="list_files",
        bucket="predictionetl",
    )

    ## Tarea para descargar el archivo CSV desde GCS al sistema local del contenedor
    download_file = GCSToLocalFilesystemOperator(
        task_id="download_file",
        bucket="predictionetl",
        object_name="Titanic-Dataset.csv",
        filename="/tmp/Titanic-Dataset.csv",
    )

    ## -----------------------------
    ## TRANSFORM & LOAD STEP
    ## -----------------------------

    ## Tarea Python que llama a la función load_to_sql
    load_data = PythonOperator(
        task_id="load_to_sql",
        python_callable=load_to_sql,
        op_kwargs={"file_path": "/tmp/Titanic-Dataset.csv"}
    )

    ## Definición del orden de ejecución de las tareas
    list_files >> download_file >> load_data
