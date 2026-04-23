from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timezone
import json
import requests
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
EXECUTIONS_DB = {}


def load_models():
    with open(MODELS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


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


@app.post("/pipelines")
def create_pipeline(payload: PipelineCreateRequest):
    models_index = get_models_index()
    node_index = {node.id: node for node in payload.nodes}

    errors = []

    for node in payload.nodes:
        if node.modelId not in models_index:
            errors.append(
                f"Node '{node.id}' references unknown model '{node.modelId}'"
            )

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

    return {
        "message": "Pipeline validado",
        "valid": is_valid,
        "pipeline": payload.model_dump(),
        "n_nodes": len(payload.nodes),
        "n_edges": len(payload.edges),
        "errors": errors,
    }


# @app.post("/executions")
# def create_execution(payload: ExecutionCreateRequest):
#     execution_id = str(uuid4())

#     execution = {
#         "execution_id": execution_id,
#         "pipeline_name": payload.pipelineName,
#         "status": "queued",
#         "progress_pct": 0,
#         "steps": [
#             {
#                 "id": node.id,
#                 "modelId": node.modelId,
#                 "status": "queued"
#             }
#             for node in payload.nodes
#         ],
#         "n_nodes": len(payload.nodes),
#         "n_edges": len(payload.edges),
#     }

#     EXECUTIONS_DB[execution_id] = execution

#     return {
#         "message": "Execution created",
#         **execution
#     }

@app.post("/executions")
def create_execution(payload: ExecutionCreateRequest):
    execution_id = str(uuid4())
    
    # 1. ¡CAMBIO CLAVE AQUÍ! Apuntamos SIEMPRE al DAG maestro dinámico
    dag_id = "dynamic_pipeline_executor" 
    
    # --- NUEVA LÓGICA AIRFLOW 3 (Tokens JWT) ---
    base_url = "http://138.4.21.13:18080"
    
    try:
        # Paso 1: Pedir permiso al portero (Obtener JWT Token)
        token_res = requests.post(
            f"{base_url}/auth/token", 
            json={"username": "airflow", "password": "airflow"}
        )
        token_res.raise_for_status() # Si falla el login, saltará al except
        
        token_data = token_res.json()
        jwt_token = token_data.get("token") or token_data.get("access_token")
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        # Paso 2: Entrar con la pulsera VIP (Disparar el DAG)
        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/json"
        }
        
        # 2. ¡CAMBIO CLAVE AQUÍ! Enviamos toda la estructura (nodes y edges) en el conf
        airflow_data = {
            "logical_date": now_iso,
            "conf": {
                "execution_id": execution_id,
                "pipeline_name": payload.pipelineName,
                "nodes": [node.model_dump() for node in payload.nodes],
                "edges": [edge.model_dump() for edge in payload.edges]
            }
        }
        
        response = requests.post(
            f"{base_url}/api/v2/dags/{dag_id}/dagRuns", 
            json=airflow_data, 
            headers=headers
        )
        response.raise_for_status() 
        print(f"¡DAG Maestro disparado con éxito para la ejecución {execution_id}!")
        
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Aviso: Fallo de conexión con Airflow: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print("Detalle del error devuelto por Airflow:", e.response.text)
    # -------------------------------------------

    # 3. Guardar el estado en la BD en memoria
    execution = {
        "execution_id": execution_id,
        "pipeline_name": payload.pipelineName,
        "status": "Running",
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

@app.get("/executions/{execution_id}")
def get_execution(execution_id: str):
    execution = EXECUTIONS_DB.get(execution_id)

    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found")

    return execution