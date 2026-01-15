## Importación del logger personalizado
from src.logger.logger import get_logger

## Importación de la excepción personalizada
from src.exception.exception import CustomException

## Librería para manejo de datos en DataFrames
import pandas as pd

## Feature Store basado en Redis
from src.feature_store import RedisFeatureStore

## Utilidades de scikit-learn para split y búsqueda de hiperparámetros
from sklearn.model_selection import train_test_split, RandomizedSearchCV

## Modelo Random Forest
from sklearn.ensemble import RandomForestClassifier

## Librerías del sistema
import os
import pickle

## Métrica de evaluación
from sklearn.metrics import accuracy_score

## Inicialización del logger
logger = get_logger(__name__)


## Clase encargada del entrenamiento del modelo
class ModelTraining:

    ## Constructor de la clase
    def __init__(self, feature_store: RedisFeatureStore, model_save_path="artifacts/models/"):

        ## Feature Store (Redis)
        self.feature_store = feature_store

        ## Ruta donde se guardará el modelo entrenado
        self.model_save_path = model_save_path

        ## Variable para almacenar el modelo
        self.model = None

        ## Crear el directorio si no existe
        os.makedirs(self.model_save_path, exist_ok=True)

        logger.info("Model Training initialized...")

    ## Método para cargar datos desde Redis usando entity_ids
    def load_data_from_redis(self, entity_ids):
        try:
            logger.info("Extracting data from Redis")

            ## Lista donde se almacenarán las features
            data = []

            ## Iterar sobre cada entity_id
            for entity_id in entity_ids:

                ## Obtener features desde Redis
                features = self.feature_store.get_features(entity_id)

                ## Si existen features, se agregan
                if features:
                    data.append(features)
                else:
                    logger.warning("Feature not found")

            return data

        except Exception as e:
            logger.error(f"Error while loading data from Redis {e}")
            raise CustomException(str(e))

    ## Método para preparar los datos para entrenamiento
    def prepare_data(self):
        try:
            ## Obtener todos los entity_id almacenados en Redis
            entity_ids = self.feature_store.get_all_entity_ids()

            ## Dividir entity_ids en train y test
            train_entity_ids, test_entity_ids = train_test_split(
                entity_ids, test_size=0.2, random_state=42
            )

            ## Cargar datos desde Redis
            train_data = self.load_data_from_redis(train_entity_ids)
            test_data = self.load_data_from_redis(test_entity_ids)

            ## Convertir listas de diccionarios a DataFrame
            train_df = pd.DataFrame(train_data)
            test_df = pd.DataFrame(test_data)

            ## Separar features y target
            X_train = train_df.drop('Survived', axis=1)
            X_test = test_df.drop('Survived', axis=1)

            ## Variable objetivo
            y_train = train_df["Survived"]
            y_test = test_df["Survived"]

            logger.info(X_train.columns)
            logger.info("Preparation for Model Training completed")

            return X_train, X_test, y_train, y_test

        except Exception as e:
            logger.error(f"Error while preparing data {e}")
            raise CustomException(str(e))

    ## Método para búsqueda de hiperparámetros
    def hyperparamter_tuning(self, X_train, y_train):
        try:
            ## Espacio de búsqueda de hiperparámetros
            param_distributions = {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 20, 30],
                'min_samples_split': [2, 5],
                'min_samples_leaf': [1, 2]
            }

            ## Inicializar modelo base
            rf = RandomForestClassifier(random_state=42)

            ## Randomized Search para optimización
            random_search = RandomizedSearchCV(
                rf,
                param_distributions,
                n_iter=10,
                cv=3,
                scoring='accuracy',
                random_state=42
            )

            ## Entrenar búsqueda
            random_search.fit(X_train, y_train)

            logger.info(f"Best parameters : {random_search.best_params_}")

            ## Retornar el mejor modelo encontrado
            return random_search.best_estimator_

        except Exception as e:
            logger.error(f"Error while hyperparameter tuning {e}")
            raise CustomException(str(e))

    ## Método para entrenar el modelo y evaluarlo
    def train_and_evaluate(self, X_train, y_train, X_test, y_test):
        try:
            ## Obtener el mejor modelo
            best_rf = self.hyperparamter_tuning(X_train, y_train)

            ## Predicciones sobre el conjunto de test
            y_pred = best_rf.predict(X_test)

            ## Calcular accuracy
            accuracy = accuracy_score(y_test, y_pred)

            logger.info(f"Accuracy is {accuracy}")

            ## Guardar el modelo entrenado
            self.save_model(best_rf)

            return accuracy

        except Exception as e:
            logger.error(f"Error while model training {e}")
            raise CustomException(str(e))

    ## Método para guardar el modelo entrenado
    def save_model(self, model):
        try:
            ## Nombre del archivo del modelo
            model_filename = f"{self.model_save_path}random_forest_model.pkl"

            ## Guardar el modelo con pickle
            with open(model_filename, 'wb') as model_file:
                pickle.dump(model, model_file)

            logger.info(f"Model saved at {model_filename}")

        except Exception as e:
            logger.error(f"Error while model saving {e}")
            raise CustomException(str(e))

    ## Pipeline completo de entrenamiento
    def run(self):
        try:
            logger.info("Starting Model Training Pipeline....")

            ## Preparar datos
            X_train, X_test, y_train, y_test = self.prepare_data()

            ## Entrenar y evaluar modelo
            accuracy = self.train_and_evaluate(X_train, y_train, X_test, y_test)

            logger.info("End of Model Training pipeline...")

        except Exception as e:
            logger.error(f"Error while model training pipeline {e}")
            raise CustomException(str(e))


## Punto de entrada principal
if __name__ == "__main__":

    ## Inicializar Feature Store (Redis)
    feature_store = RedisFeatureStore()

    ## Inicializar entrenamiento del modelo
    model_trainer = ModelTraining(feature_store)

    ## Ejecutar pipeline completo
    model_trainer.run()
