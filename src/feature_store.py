import redis
import json

# Clase que implementa un Feature Store usando Redis
class RedisFeatureStore:
    # Constructor: inicializa la conexión a Redis
    def __init__(self , host="localhost" , port = 6379 , db=0):

        # Cliente Redis con respuestas decodificadas a string
        self.client = redis.StrictRedis(
            host=host,
            port=port,
            db=db,
            decode_responses=True
        )

    # Método para almacenar features de una entidad (fila por fila)
    def store_features(self, entity_id, features):
        # Se construye la clave con el id de la entidad
        key = f"entity:{entity_id}:features"
        
        # Se guardan las features en Redis como JSON
        self.client.set(key, json.dumps(features))

    # Método para obtener las features de una entidad
    def get_features(self, entity_id):
        # Se construye la clave de Redis
        key = f"entity:{entity_id}:features"
        
        # Se obtiene el valor asociado a la clave
        features = self.client.get(key)
        
        # Si existen features, se convierten de JSON a diccionario
        if features:
            return json.loads(features)
        
        # Si no existen, se devuelve None
        return None
    
    # Método para almacenar múltiples entidades (batch)
    def store_batch_features(self, batch_data):
        # batch_data es un diccionario {entity_id: features}
        for entity_id, features in batch_data.items():
            self.store_features(entity_id, features)

    # Método para obtener features de múltiples entidades
    def get_batch_features(self, entity_ids):
        # Diccionario donde se almacenarán los resultados
        batch_features = {}
        
        # Se recorren los ids de entidades
        for entity_id in entity_ids:
            batch_features[entity_id] = self.get_features(entity_id)
        
        return batch_features
    
    # Método para obtener todos los entity_id almacenados en Redis
    def get_all_entity_ids(self):
        # Se buscan todas las claves que sigan el patrón entity:*:features
        keys = self.client.keys('entity:*:features')

        # Se extrae el entity_id de cada clave
        # Ejemplo de clave: entity:123:features
        entity_ids = [key.split(':')[1] for key in keys]
        
        return entity_ids
