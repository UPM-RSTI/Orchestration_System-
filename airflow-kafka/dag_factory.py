from airflow import DAG
from datetime import datetime
from kafka import KafkaProducer, KafkaConsumer
import json
import logging
import requests
import os
import time

# Compatibilidad entre versiones de Airflow
try:
    from airflow.operators.python import PythonOperator
except ImportError:
    from airflow.providers.standard.operators.python import PythonOperator

# =============================================================================
# CONFIGURACIÓN GENERAL
# =============================================================================
BACKEND_URL = os.getenv("BACKEND_URL", "http://138.4.23.6:5667")
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "192.168.60.40:9092")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =============================================================================
# 1. LEER LOS PIPELINES DESDE FASTAPI
# =============================================================================
url_fastapi = f"{BACKEND_URL}/pipelines/all"

print(f"Intentando conectar a FastAPI en: {url_fastapi}")
respuesta = requests.get(url_fastapi, timeout=10)
respuesta.raise_for_status()
pipelines_json = respuesta.json()
print(f"✅ ¡Conexión exitosa! Pipelines descargados: {pipelines_json}")


# =============================================================================
# 2. FUNCIÓN PARA CONSULTAR EL ESTADO DE CONTROL DE LA EJECUCIÓN
# =============================================================================
def comprobar_estado_control(execution_id: str) -> str:
    """
    Consulta al backend si la ejecución está:
    - Running
    - Paused
    - Aborted
    """
    control_url = f"{BACKEND_URL}/executions/{execution_id}/control"

    try:
        response = requests.get(control_url, timeout=5)
        response.raise_for_status()
        data = response.json()
        estado = data.get("control_state", "Running")
        logging.info(f"🧭 Estado de control consultado para {execution_id}: {estado}")
        return estado
    except Exception as e:
        logging.warning(f"⚠️ No se pudo consultar control_state para {execution_id}: {e}")
        # Si falla la consulta, seguimos por defecto en Running para no bloquearlo todo
        return "Running"


# =============================================================================
# 3. WRAPPER DE EJECUCIÓN DEL MODELO
# =============================================================================
def wrapper_ejecutar_modelo(model_id, node_id, node_parameters=None, execution_input=None, **kwargs):
    logging.info(f"🚀 Iniciando nodo {node_id} (Modelo {model_id})")

    ti = kwargs["ti"]
    task = kwargs["task"]
    dag_run = kwargs["dag_run"]

    # execution_id lo recibimos desde el conf del dagRun lanzado por el backend
    execution_id = None
    if dag_run and dag_run.conf:
        execution_id = dag_run.conf.get("execution_id")

    # -------------------------------------------------------------------------
    # 1. ANTES DE LANZAR EL MODELO: comprobar pause / stop
    # -------------------------------------------------------------------------
    if execution_id:
        while True:
            estado_control = comprobar_estado_control(execution_id)

            if estado_control == "Paused":
                logging.info(
                    f"⏸️ Ejecución {execution_id} pausada. Esperando antes de lanzar {model_id}..."
                )
                time.sleep(5)
                continue

            if estado_control == "Aborted":
                raise Exception(f"🛑 Ejecución {execution_id} abortada antes de lanzar {model_id}")

            break

    # -------------------------------------------------------------------------
    # 2. RECUPERAR DATO DEL MODELO ANTERIOR (XCom)
    # -------------------------------------------------------------------------
    valor_entrada = None
    nodos_padre = task.upstream_task_ids

    if nodos_padre:
        for t_id in nodos_padre:
            res = ti.xcom_pull(task_ids=t_id)
            if res is not None:
                valor_entrada = res
                break
        logging.info(f"📥 Dato recuperado del nodo anterior: {valor_entrada}")
    else:
        logging.info("🟢 Nodo inicial, no hay valor de entrada previo.")

    # -------------------------------------------------------------------------
    # 3. ENVIAR ORDEN AL MODELO POR KAFKA
    # -------------------------------------------------------------------------
    topic_destino = f"control_{model_id}"

    producer = KafkaProducer(
        bootstrap_servers=[KAFKA_BOOTSTRAP],
        value_serializer=lambda v: json.dumps(v).encode("utf-8")
    )

    mensaje_orden = {
        "model_id": model_id,
        "node_id": node_id,
        "action": "start",
        "valor_entrada": valor_entrada,
        "execution_id": execution_id,
        "node_parameters": node_parameters or {},
        "execution_input": execution_input or {}
    }

    producer.send(topic_destino, value=mensaje_orden)
    producer.flush()

    logging.info(
        f"📤 Orden enviada a Kafka "
        f"(topic={topic_destino}, kafka={KAFKA_BOOTSTRAP}) "
        f"con valor={valor_entrada}"
    )

    # -------------------------------------------------------------------------
    # 4. ESPERAR RESPUESTA DEL MODELO EN TOPIC GLOBAL
    # -------------------------------------------------------------------------
    topic_escucha = "respuestas"

    consumer = KafkaConsumer(
        topic_escucha,
        bootstrap_servers=[KAFKA_BOOTSTRAP],
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
        auto_offset_reset="latest",
        consumer_timeout_ms=120000
    )

    logging.info(f"⏳ Esperando respuesta de {model_id} en topic '{topic_escucha}'...")

    for msg in consumer:
        datos = msg.value

        # Solo aceptamos la respuesta del nodo que estamos esperando
        if datos.get("node_id") == node_id and datos.get("status") == "success":
            resultado_final = datos.get("resultado_calculado")
            logging.info(f"✅ Respuesta recibida. Resultado calculado: {resultado_final}")
            consumer.close()

            # -----------------------------------------------------------------
            # 5. DESPUÉS DE RECIBIR RESPUESTA: comprobar si se ha abortado
            # -----------------------------------------------------------------
            if execution_id:
                estado_control = comprobar_estado_control(execution_id)
                if estado_control == "Aborted":
                    raise Exception(
                        f"🛑 Ejecución {execution_id} abortada tras completar {model_id}"
                    )

            # Se guarda en XCom para el siguiente nodo
            return resultado_final

    raise Exception(f"❌ Timeout esperando respuesta de {model_id} en el nodo {node_id}")


# =============================================================================
# 4. CONSTRUCCIÓN DINÁMICA DE DAGS
# =============================================================================
pipelines_list = []

if isinstance(pipelines_json, dict):
    for key, value in pipelines_json.items():
        value["pipeline_id"] = value.get("pipeline_id") or value.get("name") or key
        pipelines_list.append(value)
else:
    pipelines_list = pipelines_json

for pipeline_data in pipelines_list:
    pipeline_name = pipeline_data.get("pipeline_id")
    if not pipeline_name:
        continue

    dag = DAG(
        dag_id=pipeline_name,
        default_args={"owner": "ecysap-lab"},
        schedule=None,
        start_date=datetime(2025, 1, 1),
        catchup=False,
        tags=["ecysap", "visual"],
        is_paused_upon_creation=False
    )

    globals()[pipeline_name] = dag

    tareas = {}
    nodos = pipeline_data.get("pipeline_nodes") or pipeline_data.get("nodes", [])

    # -------------------------------------------------------------------------
    # A) CREAR LAS TASKS DEL DAG
    # -------------------------------------------------------------------------
    for nodo in nodos:
        m_id_raw = nodo.get("node_type") or nodo.get("modelId") or "unknown"
        m_id = str(m_id_raw).lower()

        node_id_real = str(
            nodo.get("instanceId")
            or nodo.get("node_id")
            or nodo.get("id", "unk")
        )

        tarea = PythonOperator(
            task_id=f"ejecutar_{m_id}_{node_id_real[-4:]}",
            python_callable=wrapper_ejecutar_modelo,
            op_args=[m_id, node_id_real, nodo.get("node_parameters", {}), nodo.get("execution_input", {})],
            dag=dag
        )

        tareas[node_id_real] = tarea

    # -------------------------------------------------------------------------
    # B) CREAR LAS DEPENDENCIAS ENTRE TASKS
    # -------------------------------------------------------------------------
    enlaces = pipeline_data.get("pipeline_connections") or pipeline_data.get("edges", [])

    for edge in enlaces:
        origen_id = str(edge.get("source_node_id") or edge.get("source"))
        destino_id = str(edge.get("target_node_id") or edge.get("target"))

        if origen_id in tareas and destino_id in tareas:
            tareas[origen_id] >> tareas[destino_id]

