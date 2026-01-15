# Librería para manipulación de datos en forma de DataFrame
import pandas as pd

# Función para dividir datasets (aunque aquí no se usa directamente)
from sklearn.model_selection import train_test_split

# SMOTE para balancear clases desbalanceadas
from imblearn.over_sampling import SMOTE

# Feature Store basado en Redis
from src.feature_store import RedisFeatureStore

# Logger personalizado
from src.logger.logger import get_logger

# Manejo de excepciones personalizadas
from src.exception.exception import CustomException

# Rutas de archivos (train y test)
from config.paths_config import *

# Inicialización del logger
logger = get_logger(__name__)


# Clase principal para procesamiento de datos
class DataProcessing:

    # Constructor de la clase
    def __init__(self, train_data_path, test_data_path, feature_store: RedisFeatureStore):

        # Ruta del dataset de entrenamiento
        self.train_data_path = train_data_path

        # Ruta del dataset de test
        self.test_data_path = test_data_path

        # Variables para almacenar los datos
        self.data = None
        self.test_data = None

        # Variables para entrenamiento y test
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None

        # Variables para datos balanceados
        self.X_resampled = None
        self.y_resampled = None

        # Feature Store (Redis)
        self.feature_store = feature_store

        logger.info("Your Data Processing is initialized...")

    # Método para cargar los datos desde CSV
    def load_data(self):
        try:
            # Lectura del dataset de entrenamiento
            self.data = pd.read_csv(self.train_data_path)

            # Lectura del dataset de test
            self.test_data = pd.read_csv(self.test_data_path)

            logger.info("Read the data successfully")

        except Exception as e:
            logger.error(f"Error while reading data {e}")
            raise CustomException(str(e))

    # Método de preprocesamiento y feature engineering
    def preprocess_data(self):
        try:
            # Rellenar valores faltantes en Age con la mediana
            self.data['Age'] = self.data['Age'].fillna(self.data['Age'].median())

            # Rellenar valores faltantes en Embarked con la moda
            self.data['Embarked'] = self.data['Embarked'].fillna(
                self.data['Embarked'].mode()[0]
            )

            # Rellenar valores faltantes en Fare con la mediana
            self.data['Fare'] = self.data['Fare'].fillna(self.data['Fare'].median())

            # Convertir la variable Sex a numérica
            self.data['Sex'] = self.data['Sex'].map({'male': 0, 'female': 1})

            # Convertir Embarked a códigos numéricos
            self.data['Embarked'] = self.data['Embarked'].astype('category').cat.codes

            # Crear feature Family size
            self.data['Familysize'] = self.data['SibSp'] + self.data['Parch'] + 1

            # Crear feature Isalone (1 si viaja solo)
            self.data['Isalone'] = (self.data['Familysize'] == 1).astype(int)

            # Crear feature HasCabin (1 si tiene cabina)
            self.data['HasCabin'] = self.data['Cabin'].notnull().astype(int)

            # Extraer título del nombre y mapearlo
            self.data['Title'] = self.data['Name'].str.extract(
            r' ([A-Za-z]+)\.', expand=False
            ).map(
                {'Mr': 0, 'Miss': 1, 'Mrs': 2, 'Master': 3, 'Rare': 4}
            ).fillna(4)

            # Feature cruzada: clase * tarifa
            self.data['Pclass_Fare'] = self.data['Pclass'] * self.data['Fare']

            # Feature cruzada: edad * tarifa
            self.data['Age_Fare'] = self.data['Age'] * self.data['Fare']

            logger.info("Data Preprocessing done...")

        except Exception as e:
            logger.error(f"Error while preprocessing data {e}")
            raise CustomException(str(e))

    # Método para manejar el desbalanceo de clases con SMOTE
    def handle_imbalance_data(self):
        try:
            # Selección de features
            X = self.data[
                [
                    'Pclass', 'Sex', 'Age', 'Fare', 'Embarked',
                    'Familysize', 'Isalone', 'HasCabin',
                    'Title', 'Pclass_Fare', 'Age_Fare'
                ]
            ]

            # Variable objetivo
            y = self.data['Survived']

            # Inicialización de SMOTE
            smote = SMOTE(random_state=42)

            # Balanceo del dataset
            self.X_resampled, self.y_resampled = smote.fit_resample(X, y)

            logger.info("Handled imbalance data successfully...")

        except Exception as e:
            logger.error(f"Error while imbalanced handling data {e}")
            raise CustomException(str(e))

    # Método para almacenar features en Redis (Feature Store)
    def store_feature_in_redis(self):
        try:
            # Diccionario para almacenar todas las entidades
            batch_data = {}

            # Iterar fila por fila del dataset
            for idx, row in self.data.iterrows():

                # ID único de la entidad (PassengerId)
                entity_id = row["PassengerId"]

                # Features procesadas de la entidad
                features = {
                    "Age": row['Age'],
                    "Fare": row["Fare"],
                    "Pclass": row["Pclass"],
                    "Sex": row["Sex"],
                    "Embarked": row["Embarked"],
                    "Familysize": row["Familysize"],
                    "Isalone": row["Isalone"],
                    "HasCabin": row["HasCabin"],
                    "Title": row["Title"],
                    "Pclass_Fare": row["Pclass_Fare"],
                    "Age_Fare": row["Age_Fare"],
                    "Survived": row["Survived"]
                }

                # Guardar en el batch
                batch_data[entity_id] = features

            # Almacenar todas las entidades en Redis
            self.feature_store.store_batch_features(batch_data)

            logger.info("Data has been fed into Feature Store..")

        except Exception as e:
            logger.error(f"Error while feature storing data {e}")
            raise CustomException(str(e))

    # Método para recuperar features desde Redis
    def retrive_feature_redis_store(self, entity_id):

        # Obtener features por entity_id
        features = self.feature_store.get_features(entity_id)

        if features:
            return features

        return None

    # Pipeline completo de procesamiento
    def run(self):
        try:
            logger.info("Starting our Data Processing Pipeline...")

            self.load_data()
            self.preprocess_data()
            self.handle_imbalance_data()
            self.store_feature_in_redis()

            logger.info("End of pipeline Data Processing...")

        except Exception as e:
            logger.error(f"Error while Data Processing Pipeline {e}")
            raise CustomException(str(e))


# Punto de entrada del script
if __name__ == "__main__":

    # Inicialización del Feature Store (Redis)
    feature_store = RedisFeatureStore()

    # Inicialización del pipeline de datos
    data_processor = DataProcessing(TRAIN_PATH, TEST_PATH, feature_store)

    # Ejecutar pipeline completo
    data_processor.run()

    # Recuperar features de un pasajero desde Redis
    print(data_processor.retrive_feature_redis_store(entity_id=332))

