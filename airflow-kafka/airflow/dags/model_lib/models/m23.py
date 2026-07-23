import json
import logging
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "Translator"))
sys.path.append(str(BASE_DIR / "MITRE"))

from kafka import KafkaConsumer, KafkaProducer

# Importamos exclusivamente lo que el NUEVO translator.py expone en memoria
from translator import translate_alerts, parse_alert_content

logging.basicConfig(level=logging.INFO, format="%(asctime)s - [MODELO M23] - %(message)s")

MODEL_ID = "m23"
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "192.168.60.40:9092")


def build_translator_config(node_parameters: dict) -> dict:
    """
    Construye el diccionario de configuración dinámico extrayendo los datos
    del Frontend (node_parameters) o aplicando los fallbacks por defecto.
    """
    # Adaptado a la nueva estructura de scores independientes que espera Dani
    return {
        "field_mapping": {
            "name": node_parameters.get("name_field") or "rule.description",
            "description": node_parameters.get("description_field") or "rule.description",
            "ttps": node_parameters.get("ttps_field") or "rule.mitre.id",
            "alert_type": node_parameters.get("alert_type_field") or "tags.engage.alert_type",
            "max_cvss_base_score": node_parameters.get("max_cvss_base_score_field") or "tags.engage.acceptable_risk.max_cvss_base_score",
            "max_impact_subscore": node_parameters.get("max_impact_subscore_field") or "tags.engage.acceptable_risk.max_impact_subscore",
            "max_exploitability_subscore": node_parameters.get("max_exploitability_subscore_field") or "tags.engage.acceptable_risk.max_exploitability_subscore",
            "payload_context": node_parameters.get("payload_context_fields") or ["rule.id"],
        }
    }


def translate_from_payload(valor_entrada, node_parameters: dict, execution_input: dict = None):
    execution_input = execution_input or {}

    raw_alert_from_front = execution_input.get("alert_json")

    # Prioridad de entrada de la alerta SIEM:
    # 1) Alerta importada/pegada desde el panel del Frontend (execution_input)
    if raw_alert_from_front:
        logging.info("Using raw SIEM alert imported from execution panel.")
        # Si viene como string, la parseamos con la función interna de Dani
        if isinstance(raw_alert_from_front, str):
            raw_alert_data = parse_alert_content(raw_alert_from_front)
        else:
            raw_alert_data = raw_alert_from_front

    # 2) valor_entrada recibido de forma secuencial desde un nodo previo de la pipeline
    elif valor_entrada is not None:
        logging.info("Using raw SIEM alert received as pipeline input.")
        if isinstance(valor_entrada, str):
            raw_alert_data = parse_alert_content(valor_entrada)
        else:
            raw_alert_data = valor_entrada

    # 3) Caso de pruebas o Fallback (Mantenemos un mock básico en memoria por seguridad)
    else:
        logging.info("No raw SIEM input received. Using an in-memory basic fallback alert.")
        raw_alert_data = {
            "rule": {"id": "fallback-123", "description": "Fallback Alert: No data provided"},
            "tags": {
                "engage": {
                    "alert_type": "expose",
                    "acceptable_risk": {
                        "max_cvss_base_score": 7.5,
                        "max_impact_subscore": 6.0,
                        "max_exploitability_subscore": 3.0
                    }
                }
            }
        }

    # Construimos la configuración de mapeo dinámica
    config = build_translator_config(node_parameters)

    # Llamamos a la nueva función de Dani que trabaja 100% en memoria
    # No le pasamos el tercer parámetro (existing_alerts) para que procese esta tanda limpia de forma atómica
    output = translate_alerts(raw_alert_data=raw_alert_data, config=config)
    
    return output


def run_daemon():
    logging.info("Encendiendo microservicio M23... Conectando a Kafka.")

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

    logging.info("Conectado. Esperando órdenes exclusivas en 'control_m23'...")

    for msg in consumer:
        datos = msg.value
        node_id = datos.get("node_id")
        valor_entrada = datos.get("valor_entrada")
        node_parameters = datos.get("node_parameters", {})
        execution_input = datos.get("execution_input", {})

        logging.info(f"Orden recibida. Ejecutando nodo: {node_id}")

        try:
            resultado_calculado = translate_from_payload(
                valor_entrada,
                node_parameters,
                execution_input
            )

            resultado = {
                "model_id": MODEL_ID,
                "node_id": node_id,
                "status": "success",
                "resultado_calculado": resultado_calculado,
                "message": "Alert Translator executed successfully"
            }
        except Exception as e:
            logging.error(f"Error procesando la traducción: {str(e)}")
            resultado = {
                "model_id": MODEL_ID,
                "node_id": node_id,
                "status": "failed",
                "resultado_calculado": None,
                "message": f"Error in translator: {str(e)}"
            }

        producer.send("respuestas", value=resultado)
        producer.flush()
        logging.info("Resultado enviado a Kafka respuestas.")


if __name__ == "__main__":
    run_daemon()