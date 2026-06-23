# Orchestration System TFM

This repository contains the implementation developed for the Master's Thesis on the design and development of a cybersecurity model orchestration system. The project is framed within the **ECYSAP-EYE** context and provides a software architecture to define, execute and monitor analytical pipelines composed of heterogeneous models.

The system is divided into two main components:

* **Frontend**: a web interface developed with **Vue 3** and **Vite** that allows users to design pipelines, launch executions, monitor their status and visualize results.
* **Backend**: a service developed in **Python** with **FastAPI** that manages pipeline definitions, execution control, communication with Airflow and retrieval of execution data.

## Repository structure

```text
.
├── backend/         # FastAPI service
├── src/             # Vue frontend source code
├── public/          # Static frontend assets
├── package.json     # Frontend dependencies
├── docker-compose.yml
└── README.md
```

## Main features

* Visual design of analytical pipelines
* Validation of nodes and connections
* Execution control through a REST API
* Monitoring of execution states and logs
* Results visualization through a dedicated view
* Integration with Apache Airflow and Apache Kafka

## Frontend

The frontend is implemented with **Vue 3** and built with **Vite**.

### Install dependencies

```sh
npm install
```

### Run in development mode

```sh
npm run dev
```

### Build for production

```sh
npm run build
```

### Run with Docker

If Docker Compose is available, the frontend can also be launched as a container:

```sh
docker compose up -d
```

By default, the interface is exposed on port `10081`.

### Frontend configuration

The frontend communicates with the backend through the `BACKEND_URL` configured in the main views. In the current development setup, the backend URL is:

```js
http://localhost:5667
```

In addition, the frontend expects the files `models.json` and `pipelines.json` to be available in the assets path used by the project.

## Backend

The backend is implemented with **FastAPI** and exposed on port `5667`.

### Create and activate the virtual environment

From the `backend/` directory:

```sh
python -m venv venv
```

On Windows PowerShell:

```sh
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```sh
pip install -r requirements.txt
```

### Run the backend

```sh
uvicorn main:app --host 0.0.0.0 --port 5667
```

### Backend responsibilities

The backend is responsible for:

* loading available models and pipelines
* validating pipeline definitions
* registering executions
* communicating with Apache Airflow
* exposing execution status, tasks and logs
* storing intermediate and final results in memory during execution

### Backend configuration

The backend uses the pipeline and model catalogues stored in:

* `models.json`
* `pipelines.json`

It also communicates with the Airflow environment through its REST API. In the current setup, the Airflow base URL is:

```text
http://138.4.21.13:19080
```

## Airflow and Kafka integration

Although they are not part of this repository as frontend/backend source code, the system is designed to operate together with:

* **Apache Airflow** as orchestration engine
* **Apache Kafka** as communication layer between Airflow and analytical models

The Airflow environment dynamically generates DAGs from pipeline definitions, while Kafka is used to publish execution orders and collect model results.

## Development context

This project was developed as part of a **Master's Thesis in Cybersecurity** at **ETSIT-UPM**. Its purpose is to provide a functional basis for orchestrating cybersecurity models in structured analytical pipelines, enabling reproducible execution and supervision in decision-support scenarios.

## License

This repository is intended for academic and research purposes. Add the corresponding license here if needed.
