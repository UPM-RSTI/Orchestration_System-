import json
import logging
import os
import sys
from pathlib import Path

# Configuración de rutas para importar los módulos correctamente
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "Translator"))
sys.path.append(str(BASE_DIR / "MITRE"))

from kafka import KafkaConsumer, KafkaProducer

# Importamos el punto de entrada único y oficial en memoria del nuevo engage_mapper
from engage_mapper import run_engage_mapper_from_collection

logging.basicConfig(level=logging.INFO, format="%(asctime)s - [MODELO M24] - %(message)s")

MODEL_ID = "m24"
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "192.168.60.40:9092")


def map_from_payload(valor_entrada):
    """
    Recibe la colección de alertas procesadas procedentes del nodo M23
    vía pipeline (en memoria) y realiza el mapeo hacia la matriz MITRE Engage.
    """
    if valor_entrada is None:
        raise ValueError("No input data received from previous pipeline node (M23).")

    logging.info("Processing normalized alert collection in-memory using engage_mapper...")
    
    # Llamamos a la función nativa del script de Dani pasándole la colección en memoria.
    # El propio engage_mapper ya se encarga internamente de validar si viene bajo 
    # la clave "Normalized alerts", "alerts" o como lista directa.
    result = run_engage_mapper_from_collection(
        alert_collection=valor_entrada,
        alert_id=None,  # Selecciona la última o la alerta por defecto
        debug=True
    )
    
    return result


def run_daemon():
    logging.info("Encendiendo microservicio M24... Conectando a Kafka.")

    consumer = KafkaConsumer(
        f"control_{MODEL_ID}",
        bootstrap_servers=[KAFKA_BOOTSTRAP],
        group_id=f"grupo_{MODEL_ID}",
        auto_offset_reset="earliest",
        value_deserializer=lambda m: json.loads(m.decode("utf-8"))
    )

    producer = KafkaProducer(
        bootstrap_servers=[KAFKA_BOOTSTRAP],
        value_serializer=lambda v: json.dumps(v).encode("utf-8")
    )

    logging.info("Conectado. Esperando órdenes exclusivas en 'control_m24'...")

    for msg in consumer:
        datos = msg.value
        node_id = datos.get("node_id")
        valor_entrada = datos.get("valor_entrada")

        logging.info(f"Orden recibida. Ejecutando nodo: {node_id}")

        try:
            # Ejecuta la lógica pasando el resultado que arrastra la pipeline desde el M23
            resultado_calculado = map_from_payload(valor_entrada)

            resultado = {
                "model_id": MODEL_ID,
                "node_id": node_id,
                "status": "success",
                "resultado_calculado": resultado_calculado,
                "message": "Engage Mapper executed successfully"
            }
        except Exception as e:
            logging.error(f"Error procesando el mapeo a Engage: {str(e)}")
            resultado = {
                "model_id": MODEL_ID,
                "node_id": node_id,
                "status": "failed",
                "resultado_calculado": None,
                "message": f"Error in engage_mapper: {str(e)}"
            }

        # Envía la respuesta de vuelta al orquestador
        producer.send("respuestas", value=resultado)
        producer.flush()
        logging.info("Resultado enviado a Kafka respuestas.")


if __name__ == "__main__":
    run_daemon()