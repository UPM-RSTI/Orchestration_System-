from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timezone
import json
import requests
import os
import urllib.parse
from pathlib import Path
from uuid import uuid4

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"
        # "http://labserver05.lab.dit.upm.es:5668",
        # "http://127.0.0.1:5668",
        # "http://localhost:5668",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODELS_PATH = Path("/home/labadmin/ECYSAP-EYE/src/assets/models.json")
PIPELINES_PATH = Path("/home/labadmin/ECYSAP-EYE/src/assets/pipelines.json")
EXECUTIONS_DB = {}
PIPELINES_DB = {}


def load_models():
    with open(MODELS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
    
if PIPELINES_PATH.exists():
    try:
        with open(PIPELINES_PATH, "r", encoding="utf-8") as f:
            pipelines_data = json.load(f)
            for p in pipelines_data:
                # Soporta tanto el esquema nuevo (pipeline_id) como el antiguo (name)
                p_id = p.get("pipeline_id") or p.get("name") 
                if p_id:
                    PIPELINES_DB[p_id] = p
        print(f"{len(PIPELINES_DB)} pipelines de ejemplo cargados desde {PIPELINES_PATH.name}")
    except Exception as e:
        print(f" Error cargando el archivo de pipelines: {e}")    


def get_models_index():
    models = load_models()
    return {model["id"]: model for model in models}


class PipelineNode(BaseModel):
    id: str
    modelId: str


class PipelineEdge(BaseModel):
    source: str
    target: str


class PipelineCreateRequest(BaseModel):
    name: str
    nodes: list[PipelineNode]
    edges: list[PipelineEdge]


class ExecutionCreateRequest(BaseModel):
    pipelineName: str
    nodes: list[PipelineNode]
    edges: list[PipelineEdge]


@app.get("/")
def root():
    return {"message": "Backend ECYSAP-EYE funcionando"}


@app.get("/models")
def get_models():
    return load_models()


@app.get("/models/{model_id}")
def get_model(model_id: str):
    models = load_models()

    for model in models:
        if model.get("id") == model_id:
            return model

    raise HTTPException(status_code=404, detail=f"Model '{model_id}' not found")


# @app.post("/pipelines")
# def create_pipeline(payload: PipelineCreateRequest):
#     models_index = get_models_index()
#     node_index = {node.id: node for node in payload.nodes}

#     errors = []

#     for node in payload.nodes:
#         if node.modelId not in models_index:
#             errors.append(
#                 f"Node '{node.id}' references unknown model '{node.modelId}'"
#             )

#     for edge in payload.edges:
#         if edge.source not in node_index:
#             errors.append(f"Edge source node '{edge.source}' does not exist")
#             continue

#         if edge.target not in node_index:
#             errors.append(f"Edge target node '{edge.target}' does not exist")
#             continue

#         source_node = node_index[edge.source]
#         target_node = node_index[edge.target]

#         if source_node.modelId not in models_index or target_node.modelId not in models_index:
#             continue

#         source_model = models_index[source_node.modelId]
#         target_model = models_index[target_node.modelId]

#         source_compatible_outputs = source_model.get("compatibleOutputs", [])
#         target_compatible_inputs = target_model.get("compatibleInputs", [])

#         if target_node.modelId not in source_compatible_outputs:
#             errors.append(
#                 f"Invalid connection: model '{source_node.modelId}' cannot connect to '{target_node.modelId}' "
#                 f"(not present in compatibleOutputs)"
#             )

#         if source_node.modelId not in target_compatible_inputs:
#             errors.append(
#                 f"Invalid connection: model '{target_node.modelId}' does not accept input from '{source_node.modelId}' "
#                 f"(not present in compatibleInputs)"
#             )

#     is_valid = len(errors) == 0

#     return {
#         "message": "Pipeline validado",
#         "valid": is_valid,
#         "pipeline": payload.model_dump(),
#         "n_nodes": len(payload.nodes),
#         "n_edges": len(payload.edges),
#         "errors": errors,
#     }

# ---------------------------------------------------------
# ENDPOINT PARA GUARDAR EL PIPELINE DESDE VUE
# ---------------------------------------------------------
@app.post("/pipelines")
def create_pipeline(payload: PipelineCreateRequest):
    models_index = get_models_index()
    node_index = {node.id: node for node in payload.nodes}
    errors = []

    # Validamos nodos
    for node in payload.nodes:
        if node.modelId not in models_index:
            errors.append(f"Node '{node.id}' references unknown model '{node.modelId}'")

    # Validamos conexiones (edges)
    for edge in payload.edges:
        if edge.source not in node_index:
            errors.append(f"Edge source node '{edge.source}' does not exist")
            continue

        if edge.target not in node_index:
            errors.append(f"Edge target node '{edge.target}' does not exist")
            continue

        source_node = node_index[edge.source]
        target_node = node_index[edge.target]

        if source_node.modelId not in models_index or target_node.modelId not in models_index:
            continue

        source_model = models_index[source_node.modelId]
        target_model = models_index[target_node.modelId]

        source_compatible_outputs = source_model.get("compatibleOutputs", [])
        target_compatible_inputs = target_model.get("compatibleInputs", [])

        if target_node.modelId not in source_compatible_outputs:
            errors.append(
                f"Invalid connection: model '{source_node.modelId}' cannot connect to '{target_node.modelId}' "
                f"(not present in compatibleOutputs)"
            )

        if source_node.modelId not in target_compatible_inputs:
            errors.append(
                f"Invalid connection: model '{target_node.modelId}' does not accept input from '{source_node.modelId}' "
                f"(not present in compatibleInputs)"
            )

    is_valid = len(errors) == 0

    # SI ES VÁLIDO, LO GUARDAMOS EN LA MEMORIA DE FASTAPI
    if is_valid:
        PIPELINES_DB[payload.name] = {
            "pipeline_id": payload.name,
            "nodes": [node.model_dump() for node in payload.nodes],
            "edges": [edge.model_dump() for edge in payload.edges]
        }
        print(f" Pipeline '{payload.name}' guardado en la memoria de FastAPI.")

    return {
        "message": "Pipeline validado y guardado",
        "valid": is_valid,
        "pipeline": payload.model_dump(),
        "n_nodes": len(payload.nodes),
        "n_edges": len(payload.edges),
        "errors": errors,
    }

# ---------------------------------------------------------
# ENDPOINT QUE USARÁ AIRFLOW PARA LEER LOS PLANOS
# ---------------------------------------------------------
@app.get("/pipelines/all")
def get_all_pipelines():
    return PIPELINES_DB


# ---------------------------------------------------------
# ENDPOINT QUE USARÁ AIRFLOW PARA EJECUTAR PIPELINES
# ---------------------------------------------------------
@app.post("/executions")
def create_execution(payload: ExecutionCreateRequest):
    execution_id = str(uuid4())
    
    # ¡CLAVE! El DAG que buscamos se llama exactamente como tu pipeline (Ej: PIPE-NEW-001)
    dag_id = payload.pipelineName 
    
    base_url = "http://138.4.21.13:18080"
    dag_run_id = None
    
    try:
        # 1. Pedir permiso a Airflow (Obtener JWT Token)
        token_res = requests.post(f"{base_url}/auth/token", json={"username": "airflow", "password": "airflow"})
        token_res.raise_for_status()
        jwt_token = token_res.json().get("token") or token_res.json().get("access_token")
        
        # 2. Disparar el DAG visual
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        headers = {"Authorization": f"Bearer {jwt_token}", "Content-Type": "application/json"}
        
        # Ya no mandamos los nodos aquí, porque Airflow ya los ha dibujado antes
        airflow_data = {
            "logical_date": now_iso,
            "conf": {"execution_id": execution_id}
        }
        
        response = requests.post(
            f"{base_url}/api/v2/dags/{dag_id}/dagRuns",
            json=airflow_data,
            headers=headers
        )
        response.raise_for_status()
        airflow_run = response.json()
        dag_run_id = airflow_run.get("dag_run_id")
        print(f" ¡Ejecución '{execution_id}' lanzada con éxito en el DAG {dag_id}!")
        print(f" dag_run_id de Airflow: {dag_run_id}")
        
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Aviso: Fallo de conexión con Airflow al disparar: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print("Detalle del error:", e.response.text)

    # 3. Guardar el estado en tu base de datos en memoria (para el Front)
    execution = {
        "execution_id": execution_id,
        "pipeline_name": payload.pipelineName,
        "dag_id": dag_id,
        "dag_run_id": dag_run_id,

        # status representa el estado visible/general de la ejecución.
        # Normalmente se actualizará con el estado real que devuelve Airflow:
        # running, success, failed, etc.
        "status": "Running" if dag_run_id else "Error",


        # control_state representa la orden manual enviada desde el frontend.
        # Se usa para controlar Pause, Resume y Stop sin mezclarlo con
        # el estado real de Airflow.
        # Running -> la ejecución puede continuar
        # Paused  -> Airflow debe esperar antes de lanzar el siguiente modelo
        # Aborted -> Airflow debe detener el workflow
        "control_state": "Running" if dag_run_id else "Error",

        "progress_pct": 0,
        "steps": [
            {
                "id": node.id,
                "modelId": node.modelId,
                "status": "queued"
            }
            for node in payload.nodes
        ],
        "n_nodes": len(payload.nodes),
        "n_edges": len(payload.edges),
    }

    EXECUTIONS_DB[execution_id] = execution

    return {
        "message": f"Execution created and forwarded to Airflow for DAG {dag_id}",
        **execution
    }



# ---------------------------------------------------------
# ENDPOINT PARA CONSULTAR EL ESTADO REAL DE UNA EJECUCIÓN
# ---------------------------------------------------------
# Este endpoint:
# 1. Busca la ejecución interna por execution_id
# 2. Recupera su dag_id y dag_run_id
# 3. Consulta en Airflow el estado real del Dag Run
# 4. Consulta las task instances reales
# 5. Calcula un progreso real en función de las tasks completadas
# Esto servirá para:
# - mostrar el estado real en el Executor
# - mostrar un progress_pct real
# - preparar el coloreado de cajas con datos reales
@app.get("/executions/{execution_id}")
def get_execution(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found")

    dag_id = execution.get("dag_id")
    dag_run_id = execution.get("dag_run_id")

    if not dag_id or not dag_run_id:
        return execution

    base_url = "http://138.4.21.13:18080"

    try:
        # 1. Obtener token JWT de Airflow
        token_res = requests.post(
            f"{base_url}/auth/token",
            json={"username": "airflow", "password": "airflow"}
        )
        token_res.raise_for_status()
        jwt_token = token_res.json().get("token") or token_res.json().get("access_token")

        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/json"
        }

        # AÑADIR ESTA LÍNEA PARA CODIFICAR EL ID
        safe_run_id = urllib.parse.quote(dag_run_id)

        # 2. Consultar el estado del Dag Run (USAR safe_run_id)
        run_response = requests.get(
            f"{base_url}/api/v2/dags/{dag_id}/dagRuns/{safe_run_id}",
            headers=headers
        )
        run_response.raise_for_status()
        airflow_run = run_response.json()

        # 3. Consultar las task instances reales (USAR safe_run_id)
        tasks_response = requests.get(
            f"{base_url}/api/v2/dags/{dag_id}/dagRuns/{safe_run_id}/taskInstances",
            headers=headers
        )
        tasks_response.raise_for_status()
        airflow_tasks = tasks_response.json()
        tasks = airflow_tasks.get("task_instances", []) if isinstance(airflow_tasks, dict) else airflow_tasks

        # 4. Calcular progreso real
        total_tasks = len(tasks)
        finished_tasks = sum(1 for t in tasks if t.get("state") == "success")
        progress_pct = round((finished_tasks / total_tasks) * 100, 2) if total_tasks > 0 else 0

        # 5. Actualizar la ejecución interna con datos reales
        # execution["status"] = airflow_run.get("state", execution.get("status"))
        #execution["progress_pct"] = progress_pct
        #execution["steps"] = [
            #{
            #    "task_id": t.get("task_id"),
            #    "state": t.get("state")
            #}
            #for t in tasks
        #]
        # 5. Actualizar la ejecución interna con datos reales
        airflow_state = airflow_run.get("state", execution.get("status"))
        control_state = execution.get("control_state")

        # status es el estado visible para el frontend.
        #
        # Si el usuario ha pedido Pause o Stop desde el frontend,
        # respetamos control_state para que Airflow no pise ese estado
        # con su estado interno "running".
        #
        # Si no hay ninguna orden manual activa, usamos el estado real
        # que devuelve Airflow.
        if control_state in ["Paused", "Aborted"]:
            execution["status"] = control_state
        else:
            execution["status"] = airflow_state

        execution["progress_pct"] = progress_pct

        execution["steps"] = [
            {
                "task_id": t.get("task_id"),
                "state": t.get("state")
            }
            for t in tasks
        ]

        return execution

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error consultando estado real en Airflow: {e}")
        if hasattr(e, "response") and e.response is not None:
            print("Detalle del error:", e.response.text)
        return execution


# ---------------------------------------------------------
# ENDPOINT PARA CONSULTAR LAS TASKS REALES DE UNA EJECUCIÓN
# ---------------------------------------------------------
# Este endpoint:
# 1. Busca en la memoria de FastAPI la ejecución interna por execution_id
# 2. Recupera su dag_id y dag_run_id reales de Airflow
# 3. Pide a Airflow las task instances de ese Dag Run
# 4. Devuelve al frontend el estado real de cada task
# Esto servirá para:
# - colorear cajas en el Executor
# - mostrar progreso real
# - preparar el acceso a logs por task_id
@app.get("/executions/{execution_id}/tasks")
def get_execution_tasks(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found")

    dag_id = execution.get("dag_id")
    dag_run_id = execution.get("dag_run_id")

    if not dag_id or not dag_run_id:
        raise HTTPException(status_code=400, detail="Execution is not linked to a valid Airflow Dag Run")

    base_url = "http://138.4.21.13:18080"

    try:
        token_res = requests.post(
            f"{base_url}/auth/token",
            json={"username": "airflow", "password": "airflow"}
        )
        token_res.raise_for_status()
        jwt_token = token_res.json().get("token") or token_res.json().get("access_token")

        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/json"
        }

        safe_run_id = urllib.parse.quote(dag_run_id)

        response = requests.get(
            f"{base_url}/api/v2/dags/{dag_id}/dagRuns/{safe_run_id}/taskInstances",
            headers=headers
        )
        response.raise_for_status()

        airflow_tasks = response.json()
        tasks = airflow_tasks.get("task_instances", []) if isinstance(airflow_tasks, dict) else airflow_tasks
        return {
            "execution_id": execution_id,
            "dag_id": dag_id,
            "dag_run_id": dag_run_id,
            "tasks": tasks
        }

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error consultando tasks en Airflow: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print("Detalle del error:", e.response.text)
        raise HTTPException(status_code=502, detail="Could not retrieve task instances from Airflow")


# ---------------------------------------------------------
# ENDPOINT PARA CONSULTAR LOS LOGS REALES DE UNA TASK
# ---------------------------------------------------------
# Este endpoint:
# 1. Busca la ejecución interna por execution_id
# 2. Recupera su dag_id y dag_run_id
# 3. Consulta en Airflow los logs reales de una task concreta
# 4. Devuelve una lista simple de líneas/eventos al frontend
# Esto servirá para:
# - dejar de mockear el panel de logs
# - mostrar trazas reales por nodo/tarea
@app.get("/executions/{execution_id}/logs/{task_id}")
def get_execution_task_logs(execution_id: str, task_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found")

    dag_id = execution.get("dag_id")
    dag_run_id = execution.get("dag_run_id")

    if not dag_id or not dag_run_id:
        raise HTTPException(
            status_code=400,
            detail="Execution is not linked to a valid Airflow Dag Run"
        )

    base_url = "http://138.4.21.13:18080"

    try:
        # 1. Obtener token JWT
        token_res = requests.post(
            f"{base_url}/auth/token",
            json={"username": "airflow", "password": "airflow"}
        )
        token_res.raise_for_status()
        jwt_token = token_res.json().get("token") or token_res.json().get("access_token")

        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/json"
        }

        safe_run_id = urllib.parse.quote(dag_run_id)

        # 2. Pedir logs de la task concreta (USAR safe_run_id)
        response = requests.get(
            f"{base_url}/api/v2/dags/{dag_id}/dagRuns/{safe_run_id}/taskInstances/{task_id}/logs/1",
            headers=headers
        )
        response.raise_for_status()

        # 3. Normalizar la respuesta para el frontend
        content_type = response.headers.get("content-type", "")

        if "application/json" in content_type:
            log_data = response.json()
            log_lines = log_data.get("content", [])
            continuation_token = log_data.get("continuation_token")
        else:
            log_lines = response.text.splitlines()
            continuation_token = None

        return {
            "execution_id": execution_id,
            "dag_id": dag_id,
            "dag_run_id": dag_run_id,
            "task_id": task_id,
            "log_lines": log_lines,
            "continuation_token": continuation_token
        }

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error consultando logs en Airflow: {e}")
        if hasattr(e, "response") and e.response is not None:
            print("Detalle del error:", e.response.text)
        raise HTTPException(status_code=502, detail="Could not retrieve task logs from Airflow")


# ---------------------------------------------------------
# ENDPOINTS DE CONTROL DE EJECUCIÓN
# ---------------------------------------------------------
# Estos endpoints permiten que los botones del frontend controlen
# manualmente una ejecución ya creada.
#
# Diferencia entre status y control_state:
#
# - status:
#   Estado visible/general que se devuelve al frontend.
#   Sirve para mostrar Running, Paused, Aborted, success, failed, etc.
#
# - control_state:
#   Estado de control interno solicitado por el usuario.
#   Lo consultará Airflow antes de lanzar el siguiente modelo.
#
#   Running -> Airflow puede continuar ejecutando modelos.
#   Paused  -> Airflow debe esperar antes de lanzar el siguiente modelo.
#   Aborted -> Airflow debe detener el workflow.
# ---------------------------------------------------------


# ---------------------------------------------------------
# PAUSE
# ---------------------------------------------------------
# Este endpoint se llamará cuando el usuario pulse el botón Pause.
# No mata el modelo que ya está ejecutándose.
# Lo que hace es marcar la ejecución como Paused.
# Después, Airflow consultará control_state antes de lanzar
# el siguiente modelo. Si ve Paused, esperará.
# ---------------------------------------------------------
@app.post("/executions/{execution_id}/pause")
def pause_execution(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=404,
            detail=f"Execution '{execution_id}' not found"
        )

    if execution.get("status", "").lower() in ["success", "finished", "failed", "error", "aborted"]:
        raise HTTPException(
            status_code=400,
            detail="Execution is already finished and cannot be paused"
        )

    # status es el estado visible para el frontend.
    execution["status"] = "Paused"

    # control_state es la orden interna que consultará Airflow.
    execution["control_state"] = "Paused"

    return {
        "message": "Execution pause requested",
        "execution_id": execution_id,
        "status": execution["status"],
        "control_state": execution["control_state"]
    }


# ---------------------------------------------------------
# RESUME
# ---------------------------------------------------------
# Este endpoint se llamará cuando la ejecución esté pausada y el usuario vuelva a pulsar Play.
# Resume significa "reanudar".
# Cambia control_state de Paused a Running.
# Con esto, Airflow deja de esperar y puede lanzar el siguiente modelo.
# ---------------------------------------------------------
@app.post("/executions/{execution_id}/resume")
def resume_execution(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=404,
            detail=f"Execution '{execution_id}' not found"
        )

    if execution.get("control_state") != "Paused":
        raise HTTPException(
            status_code=400,
            detail="Execution is not paused"
        )

    # status vuelve a mostrarse como Running en el frontend.
    execution["status"] = "Running"

    # control_state vuelve a Running para que Airflow continúe.
    execution["control_state"] = "Running"

    return {
        "message": "Execution resumed",
        "execution_id": execution_id,
        "status": execution["status"],
        "control_state": execution["control_state"]
    }


# ---------------------------------------------------------
# STOP
# ---------------------------------------------------------
# Este endpoint se llamará cuando el usuario pulse Stop.
# Marca la ejecución como Aborted.
# A partir de este estado, el frontend solo debería permitir Restart.
# Airflow, cuando consulte control_state, verá Aborted y no deberá
# seguir lanzando nuevos modelos.
# ---------------------------------------------------------
@app.post("/executions/{execution_id}/stop")
def stop_execution(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=404,
            detail=f"Execution '{execution_id}' not found"
        )

    # status visible para el frontend.
    execution["status"] = "Aborted"

    # control_state interno para que Airflow detenga el workflow.
    execution["control_state"] = "Aborted"

    return {
        "message": "Execution stop requested",
        "execution_id": execution_id,
        "status": execution["status"],
        "control_state": execution["control_state"]
    }


# ---------------------------------------------------------
# CONTROL
# ---------------------------------------------------------
# Este endpoint lo consultará Airflow antes de lanzar cada modelo.
# Sirve para saber si debe:
# - continuar normalmente,
# - esperar porque la ejecución está pausada,
# - abortar porque el usuario ha pulsado Stop.
# El frontend no necesita usarlo directamente.
# Está pensado para la comunicación interna Backend-Airflow.
# ---------------------------------------------------------
@app.get("/executions/{execution_id}/control")
def get_execution_control_state(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=404,
            detail=f"Execution '{execution_id}' not found"
        )

    return {
        "execution_id": execution_id,

        # status es el estado general/visible de la ejecución.
        "status": execution.get("status"),

        # control_state es la orden real de control.
        # Este campo es el que Airflow debe consultar.
        "control_state": execution.get(
            "control_state",
            execution.get("status", "Running")
        )
    }