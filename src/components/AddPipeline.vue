<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import pipelinesData from '../assets/pipelines.json';

const router = useRouter();

// Simulamos que el usuario ha hecho cambios (ponlo a false cuando guardes)
const isDirty = ref(true); 

// El nombre o ID actual de la pipeline
const pipelineId = ref('PIPE-SN-001');

// Lista completa de modelos disponibles (Unificado con la captura y el JSON Schema)
const availableModels = ref([
  { 
    id: 'm1', name: 'Cyber ISR', desc: 'Normalize sensor/telemetry and intelligence feeds.',
    inputs: ['Sensor nodes', 'Network telemetry'], outputs: ['Intel signal score'],
    intermediate: ['Cross correlation', 'Confidence min'],
    compatibleInputs: ['Model 2'], compatibleOutputs: ['Model 3'],
    parameters: { use_external_feeds: 1, feed_confidence_multiplier: 1.1, confidence_minimum: 0.55 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'n_detected_anomalies, intel_signal_score', visualization: 'Timeline, Heatmap' }
  },
  { 
    id: 'm2', name: 'Threat Generation', desc: 'Produce candidate threat scenarios (attackers, TTPs).',
    inputs: ['Intel signal score'], outputs: ['Threat Likelihood vectors'],
    intermediate: ['Adversary profiles', 'Complexity factor'],
    compatibleInputs: ['Model 1'], compatibleOutputs: ['Model 3'],
    parameters: { max_attack_steps: 5, complexity_factor: 4 },
    execution: { mode: 'Monte Carlo', duration: 1, intervention: 'Full Human Supervision' },
    outputConfig: { variables: 'threat_vector_score, scenario_probability_pct', visualization: 'Heatmap, Timeline, Graph' }
  },
  { 
    id: 'm3', name: 'Risk Assessment', desc: 'Compute probability, impact, MoS decrement per mission objective.',
    inputs: ['Threat Likelihood vectors'], outputs: ['Risk score'],
    intermediate: ['CIA weights', 'CVSS means'],
    compatibleInputs: ['Model 1', 'Model 2', 'Model 3', 'Model 4'], compatibleOutputs: ['Model 5', 'Model 6'],
    jsonFormat: '{\n  "threat_id": "T001",\n  "threat_name": "Phishing Attack",\n  "threat_category": "Social Engineering"\n}',
    parameters: { Confidentiality: 0.1, Integrity: 0.1, Availability: 0.1, Priority: 0.1, Status: 0.1 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'Risk Score, Mission degradation%', visualization: 'Heatmap, Timeline, Graph' }
  },
  { 
    id: 'm4', name: 'Exposure/Propagation Simulation', desc: 'Simulate lateral movement and mission propagation, compute cumulative mission impact (ΔMoS) per objective.',
    inputs: ['Risk score'], outputs: ['Exposure score'],
    intermediate: ['Propagation depth', 'Uncertainty analysis'],
    compatibleInputs: ['Model 3'], compatibleOutputs: ['Model 7', 'Model 8'],
    parameters: { max_propagation_depth: 6, result_aggregation_mode: 1 },
    execution: { mode: 'Monte Carlo', duration: 2, intervention: 'Semi Automated' },
    outputConfig: { variables: 'mission_degradation_pct, exposure_score', visualization: 'Heatmap, Timeline' }
  },
  { id: 'm5', name: 'Countermeasure Planner (Proactive)', desc: 'Evaluate mitigation alternatives, cost/effectiveness.', inputs: ['Exposure score'], outputs: ['Mitigation Score'], parameters: { Effectiveness: 0.8 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'Mitigation Score', visualization: 'Graph' } },
  { id: 'm6', name: 'Countermeasure Executor (Reactive)', desc: 'Generate recommended reactive actions (isolation, blacklists).', inputs: ['Mitigation Score'], outputs: ['Actions Applied'], parameters: { Isolation_Level: 0.9 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'Actions Applied', visualization: 'Timeline' } },
  { id: 'm7', name: 'Trade-off Optimizer', desc: 'Select countermeasure subset to maximize MoS subject to constraints (time, resources).', parameters: { Cost_Weight: 0.5, Time_Weight: 0.5 }, execution: { mode: 'Monte Carlo', duration: 3, intervention: 'Fully Automated' }, outputConfig: { variables: 'Optimization Metric', visualization: 'Heatmap' } },
  { id: 'm8', name: 'Visualization/ATT&CK Mapper', desc: 'Map detected TTPs to MITRE and produce heatmaps.', parameters: { Map_Depth: 1.0 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'TTP Coverage', visualization: 'Heatmap' } },
  { id: 'm9', name: 'Metrics Aggregator & Scorecard', desc: 'Compile objective scores and mission success probability.', parameters: { Aggregation_Weight: 1.0 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'Overall Score', visualization: 'Graph' } }
]);

// Lista reactiva que guarda los nodos que ya se han soltado en el lienzo
const canvasNodes = ref<any[]>([]);

// --- NUEVO: ESTADO DE LAS CONEXIONES ---
const connections = ref<{ id: string, source: number, target: number }[]>([]);
const isConnecting = ref(false);
const connectingSourceNode = ref<any | null>(null);
const tempLineX = ref(0);
const tempLineY = ref(0);
const NODE_WIDTH = 220; // Ancho fijo del nodo por CSS para calcular dónde acaba la línea

// --- SEPARAMOS LOS ESTADOS PARA SABER QUÉ PANEL MOSTRAR ---
const selectedLibraryModel = ref<any | null>(null); // Cuando clickas en la lista de arriba
const selectedCanvasNode = ref<any | null>(null);   // Cuando clickas en el lienzo de abajo

const selectLibraryModel = (model: any) => {
  selectedLibraryModel.value = model;
  selectedCanvasNode.value = null; // Cerramos el otro panel
};

// Selecciona un nodo para abrir el panel derecho con sus opciones
const selectCanvasNode = (node: any) => {
  selectedCanvasNode.value = node;
  selectedLibraryModel.value = null; // Cerramos el otro panel
};

// Utilidad para formatear los nombres de los sliders (ej: "Confidentiality" -> "Confidentiality Weight")
const formatParamLabel = (key: string) => {
  const formatted = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  return formatted.includes('Weight') || formatted.includes('Depth') || formatted.includes('Factor') ? formatted : `${formatted} Weight`;
};

// --- NAVEGACIÓN Y ALERTAS ---

// Comprueba si hay cambios sin guardar antes de salir. Si los hay, muestra una alerta.
// Si el usuario acepta (o no había cambios), lo devuelve a la página principal.
const handleBackOrCancel = () => {
  if (isDirty.value) {
    const confirmLeave = confirm("You have unsaved changes. Are you sure you want to leave?");
    if (!confirmLeave) return;
  }
  router.push('/');
};

// --- EDICIÓN DEL TÍTULO (H2) ---

// Se ejecuta al quitar el foco del título H2 editable. 
// Guarda el texto escrito y marca el documento como "modificado" (dirty).
const updatePipelineName = (event: Event) => {
  const target = event.target as HTMLElement;
  pipelineId.value = target.innerText.trim();
  isDirty.value = true;
};

// Se ejecuta al pulsar "Enter" mientras editas el título H2.
// Quita el foco (hace un blur) para evitar que se cree un salto de línea en el H2.
const handleEnter = (event: KeyboardEvent) => {
  const target = event.target as HTMLElement;
  target.blur();
};

// --- ESTADO DEL LIENZO (CÁMARA Y ZOOM) ---
const canvasRef = ref<HTMLElement | null>(null); // Referencia al div del lienzo en el HTML
const zoomLevel = ref(1); // Nivel de zoom (1 = 100%)
const panX = ref(0); // Posición X de la cámara (para mover el fondo)
const panY = ref(0); // Posición Y de la cámara (para mover el fondo)
const showSearch = ref(false); // Controla si se muestra el input de búsqueda
const canvasSearchQuery = ref(''); // Guarda el texto que estamos buscando

// Aumenta el nivel de zoom hasta un máximo del 200% (2)
const zoomIn = () => { zoomLevel.value = Math.min(zoomLevel.value + 0.1, 2); };

// Reduce el nivel de zoom hasta un mínimo del 40% (0.4)
const zoomOut = () => { zoomLevel.value = Math.max(zoomLevel.value - 0.1, 0.4); };

// Activa o desactiva el modo pantalla completa para el área del lienzo usando la API del navegador
const toggleFullscreen = () => {
  if (!document.fullscreenElement) {
    canvasRef.value?.requestFullscreen().catch(err => console.error(err));
  } else {
    document.exitFullscreen();
  }
};

// Comprueba si un nodo debe difuminarse (ponerse transparente) porque no coincide con la búsqueda
const isNodeDimmed = (nodeName: string) => {
  if (!canvasSearchQuery.value) return false;
  return !nodeName.toLowerCase().includes(canvasSearchQuery.value.toLowerCase());
};

// Utilidad para calcular coordenadas correctas del lienzo
const getCanvasCoords = (event: MouseEvent) => {
  const rect = canvasRef.value?.getBoundingClientRect();
  if (!rect) return { x: 0, y: 0 };
  return {
    x: (event.clientX - rect.left - panX.value) / zoomLevel.value,
    y: (event.clientY - rect.top - panY.value) / zoomLevel.value
  };
};

// --- LÓGICA DE CONEXIONES (SVG) ---
const startConnection = (node: any, event: MouseEvent) => {
  connectingSourceNode.value = node;
  isConnecting.value = true;
  const coords = getCanvasCoords(event);
  tempLineX.value = coords.x;
  tempLineY.value = coords.y;
};

const finishConnection = (targetNode: any) => {
  if (!isConnecting.value || !connectingSourceNode.value) return;

  // Evitamos conectar un nodo consigo mismo
  if (targetNode.instanceId === connectingSourceNode.value.instanceId) {
    cancelConnection();
    return;
  }

  // VALIDACIÓN ESTRICTA DE COMPATIBILIDAD DE DATOS
  const sourceOuts = connectingSourceNode.value.outputs || [];
  const targetIns = targetNode.inputs || [];

  if (sourceOuts.length > 0 && targetIns.length > 0) {
    const isCompatible = sourceOuts.some((out: string) => targetIns.includes(out));
    if (!isCompatible) {
      alert(`❌ INCOMPATIBLE CONNECTION\n\n"${connectingSourceNode.value.name}" outputs: [${sourceOuts.join(', ')}]\n"${targetNode.name}" requires: [${targetIns.join(', ')}]\n\nThey cannot be connected.`);
      cancelConnection();
      return;
    }
  }

  // Creamos la conexión oficial
  connections.value.push({
    id: `conn-${Date.now()}`,
    source: connectingSourceNode.value.instanceId,
    target: targetNode.instanceId
  });

  isDirty.value = true;
  cancelConnection();
};

const cancelConnection = () => {
  isConnecting.value = false;
  connectingSourceNode.value = null;
};

// Calcula la curva Bezier para las líneas conectadas
const calculatePath = (sourceId: number, targetId: number) => {
  const sourceNode = canvasNodes.value.find(n => n.instanceId === sourceId);
  const targetNode = canvasNodes.value.find(n => n.instanceId === targetId);
  if (!sourceNode || !targetNode) return '';

  const startX = sourceNode.x + (NODE_WIDTH / 2);
  const startY = sourceNode.y;
  const endX = targetNode.x - (NODE_WIDTH / 2);
  const endY = targetNode.y;

  return `M ${startX} ${startY} C ${startX + 60} ${startY}, ${endX - 60} ${endY}, ${endX} ${endY}`;
};

// Calcula la curva Bezier para la línea temporal que sigue al ratón
const calculateTempPath = () => {
  if (!connectingSourceNode.value) return '';
  const startX = connectingSourceNode.value.x + (NODE_WIDTH / 2);
  const startY = connectingSourceNode.value.y;
  return `M ${startX} ${startY} C ${startX + 60} ${startY}, ${tempLineX.value - 60} ${tempLineY.value}, ${tempLineX.value} ${tempLineY.value}`;
};

// --- LÓGICA DE ARRASTRE Y CÁMARA (DRAG & DROP Y PANNING) ---
let activeDragNode: any = null; // Nodo que estamos arrastrando en este momento
let offsetX = 0; // Distancia en X desde donde clicamos hasta la esquina del nodo
let offsetY = 0; // Distancia en Y desde donde clicamos hasta la esquina del nodo

let isPanning = false; // Indica si estamos moviendo el fondo (cámara)
let startPanX = 0; // Posición inicial X al empezar a mover la cámara
let startPanY = 0; // Posición inicial Y al empezar a mover la cámara

// Se ejecuta al arrastrar un modelo desde la lista izquierda. 
// Guarda el ID del modelo para saber qué estamos arrastrando.
const onDragStart = (event: DragEvent, model: any) => {
  if (event.dataTransfer) {
    event.dataTransfer.setData('modelId', model.id);
    event.dataTransfer.effectAllowed = 'copy';
  }
};

// Se ejecuta al soltar un modelo de la lista sobre el lienzo.
// Calcula la posición exacta donde cae teniendo en cuenta el zoom y la posición de la cámara.
const onDrop = (event: DragEvent) => {
  const modelId = event.dataTransfer?.getData('modelId');
  if (modelId) {
    const model = availableModels.value.find(m => m.id === modelId);
    if (model) {
      const coords = getCanvasCoords(event);

      // IMPORTANTE: Copiamos el objeto entero para poder editar sus parámetros sin afectar a otros iguales
      const newNodeInstance = JSON.parse(JSON.stringify(model));
      newNodeInstance.instanceId = Date.now() + Math.random();
      newNodeInstance.x = coords.x;
      newNodeInstance.y = coords.y;

      canvasNodes.value.push(newNodeInstance);
      selectCanvasNode(newNodeInstance); // Lo seleccionamos automáticamente al soltar
      isDirty.value = true;
    }
  }
};

// Se ejecuta al hacer clic en el FONDO VACÍO del lienzo.
// Deselecciona el nodo actual (cierra el panel derecho) y prepara la cámara para moverse.
const onCanvasMouseDown = (event: MouseEvent) => {
  selectedLibraryModel.value = null; 
  selectedCanvasNode.value = null; // Cerramos todos los paneles al hacer clic al vacío
  isPanning = true;
  startPanX = event.clientX - panX.value;
  startPanY = event.clientY - panY.value;
};

// Se ejecuta al hacer clic SOBRE UN NODO que ya está en el lienzo.
// Lo selecciona y calcula de dónde lo hemos agarrado para moverlo fluidamente.
const onNodeMouseDown = (node: any, event: MouseEvent) => {
  activeDragNode = node;
  selectCanvasNode(node); // Abre el panel de configuración
  
  const coords = getCanvasCoords(event);
  offsetX = coords.x - node.x;
  offsetY = coords.y - node.y;
};

// Se ejecuta constantemente mientras movemos el ratón por encima del lienzo.
// Si tenemos un nodo agarrado, lo mueve. Si estamos agarrando el fondo, mueve la cámara.
const onCanvasMouseMove = (event: MouseEvent) => {
  const coords = getCanvasCoords(event);
  
  if (isConnecting.value) {
    // Si estamos trazando una línea, actualizamos la posición final de la línea temporal
    tempLineX.value = coords.x;
    tempLineY.value = coords.y;
  } else if (activeDragNode) {
    // Mover un nodo
    activeDragNode.x = coords.x - offsetX;
    activeDragNode.y = coords.y - offsetY;
    isDirty.value = true;
  } else if (isPanning) {
    // Mover la cámara
    panX.value = event.clientX - startPanX;
    panY.value = event.clientY - startPanY;
  }
};

// Se ejecuta al soltar el botón del ratón.
// Detiene cualquier movimiento de nodo o de cámara que estuviéramos haciendo.
const onCanvasMouseUp = () => {
  activeDragNode = null;
  isPanning = false;
  if (isConnecting.value) {
    cancelConnection(); // Si soltamos la línea al vacío, la cancelamos
  }
};

// Función para eliminar el nodo seleccionado del lienzo y sus conexiones
const deleteSelectedNode = () => {
  if (selectedCanvasNode.value) {
    const idToDelete = selectedCanvasNode.value.instanceId;
    // Filtramos la lista para quitar el nodo que coincida con el instanceId seleccionado
    canvasNodes.value = canvasNodes.value.filter(
      node => node.instanceId !== idToDelete
    );
    // Filtramos para borrar también las líneas de conexión que iban a ese nodo
    connections.value = connections.value.filter(
      c => c.source !== idToDelete && c.target !== idToDelete
    );
    // Limpiamos la selección y cerramos el panel lateral
    selectedCanvasNode.value = null;
    isDirty.value = true;
  }
};

// Escuchador de teclado
const handleKeyDown = (event: KeyboardEvent) => {
  // Verificamos si la tecla es Delete o Backspace (Suprimir)
  if (event.key === 'Delete' || event.key === 'Backspace') {
    // Opcional: Evitar que borre si estás escribiendo en el título o en un input
    if ((event.target as HTMLElement).tagName !== 'INPUT' && 
        !(event.target as HTMLElement).isContentEditable) {
      deleteSelectedNode();
    }
  }
};

// Registramos el evento al montar el componente
onMounted(() => { window.addEventListener('keydown', handleKeyDown); });

// Limpiamos el evento al destruir el componente para evitar fugas de memoria
onUnmounted(() => { window.removeEventListener('keydown', handleKeyDown); });

// Se ejecuta al hacer clic en el botón de ayuda (el que no sabemos para qué sirve).
const handleHelpAlert = () => {
  window.alert('Preguntar para qué sirvo :)');
};

// --- GUARDAR PIPELINE (Falso Backend con LocalStorage) ---
const savePipeline = () => {
  const newPipeline = {
    pipeline_id: pipelineId.value,
    pipeline_description: "Custom pipeline designed visually in the editor.",
    mission_characterization_id: "MC-SILENTNODE-2025-01",
    classification_level: "unclassified",
    pipeline_execution_mode: "deterministic",
    pipeline_status: "planned",
    results_summary: "Pending execution...",
    metadata: {
      tags: ["custom", "draft"], // <-- Esto evitará el error del .slice()
      notes: "",
      created_at: new Date().toISOString(), // Fecha actual
      updated_at: new Date().toISOString(),
      created_by: "current-user",
      last_validated_at: null
    },
    pipeline_input: {},
    pipeline_nodes: canvasNodes.value, // Guardamos los nodos que has arrastrado
    pipeline_connections: connections.value // Guardamos las líneas que has dibujado
  };

  const savedData = localStorage.getItem('pipelines_db');
  let currentPipelines = savedData ? JSON.parse(savedData) : [...pipelinesData];

  currentPipelines.push(newPipeline);
  localStorage.setItem('pipelines_db', JSON.stringify(currentPipelines));

  isDirty.value = false;
  router.push('/');
};

</script>

<template>
  <div class="add-pipeline-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span>Available Pipelines</span> &gt; 
      <span>Available Pipelines MC-SILENTNODE-2025-01</span> &gt; 
      <span class="active">{{ pipelineId }}</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="handleBackOrCancel">&lt; Back</button>
      <button class="btn-primary" @click="savePipeline">Overview</button>
    </div>

    <div class="stepper-container">
      <div class="step completed">
        <div class="circle">1</div><span class="step-label">Problems</span>
      </div>
      <div class="step-line"></div>
      <div class="step completed">
        <div class="circle">2</div><span class="step-label">Mission Characterization</span>
      </div>
      <div class="step-line"></div>
      <div class="step active">
        <div class="circle">3</div><span class="step-label">Pipelines Design</span>
      </div>
    </div>

    <div class="pipeline-header">
      <h2 
        contenteditable="true" 
        class="editable-h2"
        v-text="pipelineId"
        @blur="updatePipelineName"
        @keydown.enter.prevent="handleEnter"
      ></h2>
      
      <div class="pipeline-actions">
        <button class="btn-outline-teal" @click="handleBackOrCancel">
          <img src="/public/actions/Close.svg"> Cancel
        </button>
        <button class="btn-primary" @click="savePipeline">
          <img src="/public/actions/Save.svg"> Save Changes
        </button>
        <button class="btn-outline-teal">
          <img src="/public/actions/Export.svg"> Export
        </button>
        <button class="btn-outline-teal">
          <img src="/public/actions/Play.svg"> Run
        </button>
      </div>
    </div>

    <div class="designer-layout">
      
      <div class="designer-main">
        
        <div class="panel-box models-box">
          <div class="box-header">
            <h3>Available Models</h3>
            <p>Drag and drop the entities to add items to the mission.</p>
          </div>
          <div class="models-list">
            <div 
              v-for="model in availableModels" 
              :key="model.id" 
              class="model-item"
              :class="{ 'is-selected': selectedLibraryModel?.id === model.id }"
              draggable="true"
              @dragstart="onDragStart($event, model)"
              @click="selectLibraryModel(model)"
            >
              <strong>{{ model.name }}</strong> - {{ model.desc }}
            </div>
          </div>
        </div>

        <div class="panel-box canvas-box">
          <div class="box-header">
            <h3>Mission Analysis Pipeline Viewer</h3>
          </div>
          
          <div 
            class="canvas-area" 
            ref="canvasRef"
            @dragover.prevent 
            @drop="onDrop"
            @mousedown.self="onCanvasMouseDown" 
            @mousemove="onCanvasMouseMove"
            @mouseup="onCanvasMouseUp"
            @mouseleave="onCanvasMouseUp"
          >
            <div class="canvas-controls">
              <button @click="handleHelpAlert">
                <img src="/public/actions/BotonQueNoSeQueHace.svg" alt="Preguntar @Chicas Indra">
              </button>
              <div class="search-wrapper">
                <button class="search-icon" @click="showSearch = !showSearch">
                  <img src="/public/Search.svg" alt="Search">
                </button>
                <input v-if="showSearch" v-model="canvasSearchQuery" type="text" placeholder="Find model..." class="canvas-search-input"/>
              </div>
              <button @click="zoomIn">+</button>
              <button @click="zoomOut">-</button>
              <button @click="toggleFullscreen">⛶</button>
            </div>

            <div 
              class="canvas-content" 
              :style="{ transform: `translate(${panX}px, ${panY}px) scale(${zoomLevel})` }"
            >
              <svg class="connections-layer">
                <defs>
                  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748B" />
                  </marker>
                </defs>
                
                <path 
                  v-for="conn in connections" :key="conn.id" 
                  :d="calculatePath(conn.source, conn.target)" 
                  stroke="#64748B" stroke-width="2" fill="none" marker-end="url(#arrow)" 
                />
                
                <path 
                  v-if="isConnecting" 
                  :d="calculateTempPath()" 
                  stroke="#0F92A3" stroke-width="2" stroke-dasharray="5,5" fill="none" 
                />
              </svg>

              <div 
                v-for="node in canvasNodes" 
                :key="node.instanceId"
                class="canvas-node"
                :class="{ 
                  'node-active': selectedCanvasNode?.instanceId === node.instanceId,
                  'node-dimmed': isNodeDimmed(node.name)
                }"
                :style="{ top: node.y + 'px', left: node.x + 'px' }"
                @mousedown.stop="onNodeMouseDown(node, $event)"
              >
                <div class="port port-in" @mouseup.stop="finishConnection(node)"></div>
                
                {{ node.name }}
                
                <div class="port port-out" @mousedown.stop="startConnection(node, $event)"></div>
              </div>
            </div>
            
            <div v-if="canvasNodes.length === 0" class="empty-canvas-text">
              Drop models here...
            </div>
          </div>
        </div>
      </div>

      <aside v-if="selectedLibraryModel" class="side-panel lib-panel">
        <div class="side-panel-header">
          <h3>{{ selectedLibraryModel.name }}</h3>
          <button class="close-btn" @click="selectedLibraryModel = null">✕</button>
        </div>
        <p class="panel-desc">{{ selectedLibraryModel.desc }}</p>
        
        <div class="config-section" v-if="selectedLibraryModel.inputs">
          <h4>Input Data Samples</h4>
          <span class="tag-gray" v-for="tag in selectedLibraryModel.inputs" :key="tag">{{ tag }}</span>
        </div>
        
        <div class="config-section" v-if="selectedLibraryModel.outputs">
          <h4>Output Data Samples</h4>
          <span class="tag-gray" v-for="tag in selectedLibraryModel.outputs" :key="tag">{{ tag }}</span>
        </div>

        <div class="config-section" v-if="selectedLibraryModel.intermediate">
          <h4>Intermediate Variables and Parameters</h4>
          <div class="tags-row">
            <span class="tag-gray" v-for="tag in selectedLibraryModel.intermediate" :key="tag">{{ tag }}</span>
          </div>
        </div>

        <div class="diagram-section">
          <div class="arrow">⟶</div>
          <div class="diagram-box"><strong>{{ selectedLibraryModel.name }}</strong></div>
          <div class="arrow">⟶</div>
        </div>

        <div class="compatibility-grid">
          <div v-if="selectedLibraryModel.compatibleInputs">
            <h4>Compatible Inputs</h4>
            <span class="tag-gray" v-for="tag in selectedLibraryModel.compatibleInputs" :key="tag">{{ tag }}</span>
          </div>
          <div v-if="selectedLibraryModel.compatibleOutputs">
            <h4>Compatible Output</h4>
            <span class="tag-gray" v-for="tag in selectedLibraryModel.compatibleOutputs" :key="tag">{{ tag }}</span>
          </div>
        </div>

        <div class="config-section code-preview" v-if="selectedLibraryModel.jsonFormat">
          <h4>Input Data Model Format</h4>
          <pre><code>{{ selectedLibraryModel.jsonFormat }}</code></pre>
        </div>
      </aside>

      <aside v-if="selectedCanvasNode" class="side-panel config-panel">
        <div class="side-panel-header">
          <h3>Configuration Panel</h3>
          <button class="close-btn" @click="selectedCanvasNode = null">✕</button>
        </div>

        <div class="config-group">
          <h4 class="group-title">Analysis Model</h4>
          <div class="form-field">
            <label>Name</label>
            <input type="text" v-model="selectedCanvasNode.name" class="input-text" />
          </div>
          
          <div class="slider-field" v-for="(val, key) in selectedCanvasNode.parameters" :key="key">
            <div class="slider-labels">
              <span>{{ formatParamLabel(key as string) }}:</span>
              <strong>{{ Number(selectedCanvasNode.parameters[key]).toFixed(1) }}</strong>
            </div>
            <input type="range" v-model.number="selectedCanvasNode.parameters[key]" min="0" max="1" step="0.1" class="slider-input" />
          </div>
        </div>

        <div class="config-group" v-if="selectedCanvasNode.execution">
          <h4 class="group-title">Simulation Model</h4>
          <div class="form-field">
            <label>Execution Mode</label>
            <select v-model="selectedCanvasNode.execution.mode" class="input-select">
              <option>Single Run</option>
              <option>Monte Carlo</option>
            </select>
          </div>
          <div class="form-field">
            <label>Duration (Hours)</label>
            <input type="number" v-model.number="selectedCanvasNode.execution.duration" class="input-text" min="1"/>
          </div>
          <div class="form-field">
            <label>Level of Human Intervention</label>
            <select v-model="selectedCanvasNode.execution.intervention" class="input-select">
              <option>Fully Automated</option>
              <option>Semi Automated</option>
              <option>Full Human Supervision</option>
            </select>
          </div>
        </div>

        <div class="config-group" v-if="selectedCanvasNode.outputConfig">
          <h4 class="group-title">Output Configuration</h4>
          <div class="form-field">
            <label>Variables</label>
            <select class="input-select"><option>{{ selectedCanvasNode.outputConfig.variables }}</option></select>
          </div>
          <div class="form-field">
            <label>Visualization Preferences</label>
            <select class="input-select"><option>{{ selectedCanvasNode.outputConfig.visualization }}</option></select>
          </div>
        </div>
      </aside>

    </div>
  </div>
</template>

<style scoped>
/* TODO TU CSS BASE INTACTO */
.add-pipeline-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

.breadcrumbs { font-size: 12px; color: #0F92A3; }
.breadcrumbs .active { color: #334155; }
.top-nav { display: flex; justify-content: space-between; align-items: center; }
.btn-back { background: none; border: none; color: #0F92A3; font-weight: 500; cursor: pointer; padding: 0; }

.btn-primary, .btn-outline-teal {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 4px;
  font-weight: 500;
  font-size: 13px;
  cursor: pointer;
  overflow: hidden; 
  transition: all 0.2s;
}

.btn-primary { background-color: #0F92A3; color: white; border: none; }
.btn-outline-teal { background: white; color: #0F92A3; border: 1px solid #0F92A3; }
.btn-primary:hover { background-color: #0d7a8a; }
.btn-outline-teal:hover { background-color: #F0FBFC; }
.btn-primary img, .btn-outline-teal img { width: 14px; height: 14px; transform: translateY(40px); transition: all 0.2s; }
.btn-primary img { filter: drop-shadow(white 0px -40px); }
.btn-outline-teal img { filter: drop-shadow(#0F92A3 0px -40px); }

.stepper-container { display: flex; align-items: center; justify-content: space-between; width: 100%; }
.step { display: flex; align-items: center; gap: 8px; color: #0F92A3; font-weight: 500; }
.step-line { flex-grow: 1; height: 1px; background-color: #CBD5E1; margin: 0 16px; }
.circle { width: 24px; height: 24px; border-radius: 50%; background-color: #0F92A3; color: white; display: flex; align-items: center; justify-content: center; font-size: 12px; }

.pipeline-header { display: flex; justify-content: space-between; align-items: center; margin-top: 8px; }
.pipeline-header h2 { margin: 0; font-size: 20px; color: #1E293B; }
.pipeline-actions { display: flex; gap: 8px; }

.designer-layout { display: flex; gap: 16px; flex-grow: 1; min-height: 600px; }
.designer-main { display: flex; flex-direction: column; gap: 16px; flex-grow: 1; }

.panel-box { background: white; border: 1px solid #CBD5E1; border-radius: 8px; display: flex; flex-direction: column; }
.box-header { padding: 12px 16px; border-bottom: 1px solid #F1F5F9; }
.box-header h3 { margin: 0; font-size: 16px; color: #1E293B; }
.box-header p { margin: 4px 0 0 0; font-size: 12px; color: #64748B; }

.models-list { padding: 12px; display: flex; flex-direction: column; gap: 8px; max-height: 200px; overflow-y: auto; }
.model-item { background: #F8FAFB; padding: 8px 12px; border-radius: 4px; font-size: 13px; color: #334155; cursor: grab; border: 1px solid transparent; }
.model-item:active { cursor: grabbing; }
.model-item:hover { background: #F1F5F9; }
.model-item.is-selected { background: #E0F7FA; border-color: #0F92A3; }

.canvas-box { flex-grow: 1; display: flex; flex-direction: column; min-height: 400px; }
.canvas-area { position: relative; flex-grow: 1; background: #F8FAFB; overflow: hidden; border-bottom-left-radius: 8px; border-bottom-right-radius: 8px; cursor: grab; }
.canvas-area:active { cursor: grabbing; }
.canvas-area:fullscreen { background: #F8FAFB; padding: 24px; }
.canvas-content { width: 100%; height: 100%; transform-origin: 0 0; position: relative; }

.canvas-controls { position: absolute; left: 16px; top: 16px; display: flex; flex-direction: column; background: white; border: 1px solid #CBD5E1; border-radius: 4px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); z-index: 10; }
.canvas-controls button { background: none; border: none; border-bottom: 1px solid #E2E8F0; padding: 8px 12px; cursor: pointer; color: #475569; font-weight: bold; font-size: 14px; }
.canvas-controls button:last-child { border-bottom: none; }
.canvas-controls button:hover { background-color: #F1F5F9; }

.search-wrapper { position: relative; border-bottom: 1px solid #E2E8F0; }
.search-wrapper button { border-bottom: none; }
.search-wrapper img { width: 14px; height: 14px; opacity: 0.7; }
.canvas-search-input { position: absolute; left: 100%; top: 0; margin-left: 8px; padding: 8px 12px; border: 1px solid #0F92A3; border-radius: 4px; outline: none; font-size: 12px; width: 150px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }

/* --- ESTILOS DE CONEXIONES Y NODOS --- */
.connections-layer { position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; overflow: visible; }

.canvas-node { 
  position: absolute; background: white; border: 1px solid #94A3B8; padding: 8px 16px; 
  border-radius: 4px; font-size: 12px; color: #1E293B; cursor: grab; 
  box-shadow: 0 2px 4px rgba(0,0,0,0.05); transform: translate(-50%, -50%); 
  user-select: none; transition: opacity 0.2s, box-shadow 0.2s;
  width: 220px; /* Ancho fijo clave para la posición de los puertos */
  text-align: center; z-index: 2;
}
.canvas-node:active { cursor: grabbing; }
.canvas-node.node-active { border-color: #0F92A3; box-shadow: 0 0 0 2px rgba(15, 146, 163, 0.2); z-index: 5; }
.canvas-node.node-dimmed { opacity: 0.2; pointer-events: none; }
.empty-canvas-text { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); color: #94A3B8; font-weight: 500; pointer-events: none; }

/* Los circulitos a los lados (Puertos) */
.port { position: absolute; top: 50%; width: 12px; height: 12px; background: #CBD5E1; border: 2px solid white; border-radius: 50%; transform: translateY(-50%); cursor: crosshair; transition: background 0.2s, transform 0.2s; pointer-events: auto; }
.port:hover { background: #0F92A3; transform: translateY(-50%) scale(1.3); }
.port-in { left: -6px; }
.port-out { right: -6px; }

/* --- PANELES LATERALES --- */
.side-panel { width: 320px; background: white; border: 1px solid #CBD5E1; border-radius: 8px; padding: 20px; display: flex; flex-direction: column; gap: 16px; flex-shrink: 0; box-shadow: -4px 0 15px rgba(0,0,0,0.02); overflow-y: auto; padding-bottom: 24px;}
.side-panel-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;}
.side-panel-header h3 { margin: 0; font-size: 18px; color: #1E293B; line-height: 1.3; font-weight: 600;}
.close-btn { background: none; border: none; color: #94A3B8; font-size: 16px; cursor: pointer; }
.panel-desc { font-size: 13px; color: #334155; margin: 0; line-height: 1.5; }
.config-section h4 { font-size: 11px; color: #64748B; margin: 0 0 8px 0; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;}
.tag-gray { display: inline-block; background: #F1F5F9; color: #475569; padding: 4px 8px; border-radius: 4px; border: 1px solid #E2E8F0; font-size: 11px; margin: 2px; }
.tags-row { display: flex; gap: 6px; flex-wrap: wrap; }
.diagram-section { display: flex; align-items: center; justify-content: center; gap: 12px; margin: 16px 0; color: #475569; }
.diagram-box { border: 1px solid #94A3B8; padding: 12px 16px; border-radius: 6px; font-size: 13px; color: #1E293B; background: white;}
.arrow { font-size: 20px; color: #64748B; }
.compatibility-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.compatibility-grid h4 { font-size: 11px; color: #64748B; margin: 0 0 8px 0; }
.code-preview pre { background: white; padding: 12px; border-radius: 6px; border: 1px solid #E2E8F0; font-size: 11px; color: #334155; overflow-x: auto; margin: 0; line-height: 1.4;}
.editable-h2 { margin: 0; font-size: 20px; color: #1E293B; outline: none; cursor: text; border-bottom: 1px dashed transparent; transition: border-color 0.2s; min-width: 150px; }
.editable-h2:hover, .editable-h2:focus { border-bottom-color: #94A3B8; }

.config-group { margin-bottom: 24px; }
.group-title { font-size: 15px; font-weight: 600; color: #1E293B; margin: 0 0 16px 0; padding-bottom: 8px; border-bottom: 1px solid #F1F5F9; }
.form-field { margin-bottom: 12px; display: flex; flex-direction: column; gap: 6px; }
.form-field label { font-size: 12px; color: #475569; }
.input-text, .input-select { width: 100%; padding: 8px 10px; border: 1px solid #CBD5E1; border-radius: 4px; font-size: 13px; color: #1E293B; outline: none; background: white;}
.input-text:focus, .input-select:focus { border-color: #0F92A3; }
.slider-field { margin-bottom: 16px; }
.slider-labels { display: flex; justify-content: space-between; font-size: 12px; color: #475569; margin-bottom: 6px; }
.slider-labels strong { color: #1E293B; }
.slider-input { appearance: none; width: 100%; height: 4px; background: #E2E8F0; border-radius: 2px; outline: none; }
.slider-input::-webkit-slider-thumb { -webkit-appearance: none; appearance: none; width: 16px; height: 16px; border-radius: 50%; background: white; border: 2px solid #0F92A3; cursor: pointer; }
.slider-input::-moz-range-thumb { width: 16px; height: 16px; border-radius: 50%; background: white; border: 2px solid #0F92A3; cursor: pointer; }
</style>