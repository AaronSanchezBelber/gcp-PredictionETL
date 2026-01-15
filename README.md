GCP
- bucket (mantener el acceso publico)
- service account (rols IAM: propitario, storage admin, storage visual) (generar key en formato json para permisos)
- bicket, tres puntos dar el service account y los 2 roles de storage

ENT
- venv
- requirements.txt
- .gitignore
- .env
- repositorio
- template.py estructura de carpetas 
project/
│
├── artifacts/
├── config/
│   ├── __init__.py
│   ├── config.yaml
│   └── paths_config.py
│
├── custom_jenkins/
│   └── Dockerfile
│
├── logs/
├── notebook/
│   └── notebook.ipynb
│
├── pipeline/
│   └── __init__.py
│
├── src/
│   ├── __init__.py
│
│   ├── logger/
│   │   ├── __init__.py
│   │   └── logger.py
│
│   ├── exception/
│   │   ├── __init__.py
│   │   └── exception.py
│
│   ├── data_ingestion.py
│   ├── data_processing.py
│   ├── base_model.py
│   └── model_training.py
│
├── static/
│   └── styles.css
│
├── templates/
│   └── index.html
│
├── Dockerfile
├── Jenkinsfile
├── requirements.txt
├── README.md
└── .gitignore


- el setup.py sirve para instalar todos los requerimients y para que todo se reconozca como paquetes

### Astro
- astro dev init para inicial el etl
- subir el json de gcp a la carpeta include, para dar permisos
- ir a astro config poner codigo yalm
- hacer un docker file en la raiz:
FROM quay.io/astronomer/astro-runtime:12.6.0

RUN pip install apache-airflow-providers-google

- astro dev start para hacer un docker container
- te tirar airflow en el puerto 8080 y le daras admin-conexion(hay que meter datos desde el bucket de GCP)
- en el notebook pones keyfile (el path ya sabes que esat descargado en descargas) y scopes: https://www.googleapis.com/auth/cloud-platform
- haces otra conexcion para postgress pones el host que es el nombre de container (mlops-prediction-etl-2026_c84dc2-postgres-1) el usuario, contraseña y el puerto y la database

- ir DAGS, la caropeta dags cramos un .py (extract_data...). rellenamos todo lo corresponiendte al bucket al nombre del archivo en mi caso .csv etx y hacelos un flujo de dags para cargar. Vamos a DAGs y xutamos

-Ahora ya tenemos los datos en un DB ahora los cargaremos en el proyecto. Iremos a config/database_config.py crearemos configuracion los paths 
- src/data_ingestion-py unac lase para iniciar la conexion

- usar redis para:
✅ CON Redis. basicamente se ahoorar pasos en memoria ram para hacer la pipeline mas rapida.

Las features ya están:
Limpias,
Transformadas,
Listas para usar